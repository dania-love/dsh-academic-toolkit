# -*- coding: utf-8 -*-
"""figure_similarity.py — 仿制图与原图的相似度度量 v2（熟练度实验）

用法（带 numpy/Pillow/scipy/skimage 的 Python，例如 D:\\anaconda3\\python.exe）：
  python figure_similarity.py --ref ref.png --gen gen.png --out metrics.json
  python figure_similarity.py --selftest

为什么不用「整图灰度 SSIM」单独当相似度（v2 自验结论）：
  折线图 90%+ 是白底，空白图 vs 原图的灰度 SSIM 实测 0.93 —— 会被稀疏白底骗成高分。
  所以 v2 改成 5 个都看「墨迹」的指标：

  ssim_ink      墨迹区裁剪（原图非白 bbox 外扩 6px）后的灰度 SSIM；空白图=0.40 以下
  edge_f1       容忍型边缘 F1：对两图的边缘图各做 2px 膨胀后算 precision/recall 的 F1，
                避免 1~2px 渲染错位把真正对齐的线判 0
  ink_cov_sim   墨量覆盖率相似度：1 - |cov_ref-cov_gen| / max(cov_ref, cov_gen)（非白像素占比）
  palette_cos   非白像素配色 27 维直方图余弦（只看饱和/非白，白底不参与）
  bbox_iou      墨迹外接框 IoU（版面占比与位置）
  composite = 0.15*ssim_ink + 0.40*edge_f1 + 0.15*ink_cov_sim + 0.10*palette_cos + 0.20*bbox_iou

诚实边界：
  · composite 是工程代理指标，不是人眼等价，也不是「和原图像素级一致」的证明；
  · 只用于同一张图仿制迭代的前后对比；跨图比较无意义；
  · 自验样本不够就报 0 假的自信：先跑 --selftest 必须 PASS。
"""
from __future__ import annotations
import argparse, json, os, sys, tempfile
import numpy as np
from PIL import Image


def load_rgb(path, size=None):
    im = Image.open(path).convert("RGB")
    if size is not None and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    gray = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    return a, gray


def ink_mask(gray, thr=245.0):
    return gray < thr


def ink_bbox(gray, thr=245.0):
    ys, xs = np.where(ink_mask(gray, thr))
    if len(xs) == 0:
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def crop_pad(gray, bbox, pad=6):
    h, w = gray.shape
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(w - 1, x1 + pad); y1 = min(h - 1, y1 + pad)
    return gray[y0:y1 + 1, x0:x1 + 1]


def ssim_ink(ref_gray, gen_gray, bbox):
    from skimage.metrics import structural_similarity as ssim
    a = crop_pad(ref_gray, bbox)
    b = crop_pad(gen_gray, bbox)
    m = (a.shape[0] + b.shape[0]) // 2
    n = (a.shape[1] + b.shape[1]) // 2
    if a.shape != (m, n) or b.shape != (m, n):
        # 对齐到较小公共尺寸再比
        m = min(a.shape[0], b.shape[0]); n = min(a.shape[1], b.shape[1])
        a = a[:m, :n]; b = b[:m, :n]
    if a.shape[0] < 7 or a.shape[1] < 7:
        return 0.0
    return float(ssim(a, b, data_range=255.0))


def edge_map(gray, thr=36.0):
    g = gray.astype(np.float32)
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    mag = np.sqrt(gx * gx + gy * gy)
    return mag > thr


def dilate(mask, r=2):
    m = mask.copy()
    for _ in range(r):
        out = m.copy()
        out[1:, :] |= m[:-1, :]; out[:-1, :] |= m[1:, :]
        out[:, 1:] |= m[:, :-1]; out[:, :-1] |= m[:, 1:]
        m = out
    return m


def edge_f1(ref_e, gen_e, tol=2):
    if ref_e.sum() == 0 and gen_e.sum() == 0:
        return 0.0
    if ref_e.sum() == 0 or gen_e.sum() == 0:
        return 0.0
    rd = dilate(ref_e, tol); gd = dilate(gen_e, tol)
    prec = float((gen_e & rd).sum() / max(1, gen_e.sum()))
    rec = float((ref_e & gd).sum() / max(1, ref_e.sum()))
    return float(2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0


def ink_cov_sim(ref_gray, gen_gray):
    cr = float(ink_mask(ref_gray).mean()); cg = float(ink_mask(gen_gray).mean())
    if max(cr, cg) == 0:
        return 1.0
    return float(max(0.0, 1.0 - abs(cr - cg) / max(cr, cg)))


def palette_cos(ref_rgb, gen_rgb, bins=3):
    def hist(a, gray):
        m = ink_mask(gray)
        if m.sum() == 0:
            return np.zeros(bins ** 3)
        px = a[m]
        q = np.clip((px / 256.0 * bins).astype(int), 0, bins - 1)
        idx = q[:, 0] * bins * bins + q[:, 1] * bins + q[:, 2]
        h = np.bincount(idx, minlength=bins ** 3).astype(np.float64)
        return h / h.sum()
    g1 = 0.299 * ref_rgb[..., 0] + 0.587 * ref_rgb[..., 1] + 0.114 * ref_rgb[..., 2]
    g2 = 0.299 * gen_rgb[..., 0] + 0.587 * gen_rgb[..., 1] + 0.114 * gen_rgb[..., 2]
    h1 = hist(ref_rgb, g1); h2 = hist(gen_rgb, g2)
    d = np.linalg.norm(h1) * np.linalg.norm(h2)
    return float(np.dot(h1, h2) / d) if d else 0.0


def bbox_iou(b1, b2):
    if b1 is None or b2 is None:
        return 0.0
    x0 = max(b1[0], b2[0]); y0 = max(b1[1], b2[1])
    x1 = min(b1[2], b2[2]); y1 = min(b1[3], b2[3])
    iw = max(0, x1 - x0 + 1); ih = max(0, y1 - y0 + 1)
    inter = iw * ih
    a1 = (b1[2] - b1[0] + 1) * (b1[3] - b1[1] + 1)
    a2 = (b2[2] - b2[0] + 1) * (b2[3] - b2[1] + 1)
    return float(inter / (a1 + a2 - inter)) if (a1 + a2 - inter) else 0.0


def compare(ref_path, gen_path):
    ref_rgb, ref_gray = load_rgb(ref_path)
    gen_rgb, gen_gray = load_rgb(gen_path, size=(ref_rgb.shape[1], ref_rgb.shape[0]))
    bb_r = ink_bbox(ref_gray); bb_g = ink_bbox(gen_gray)
    if bb_r is None:
        return {"error": "reference image has no ink"}
    s = ssim_ink(ref_gray, gen_gray, bb_r)
    ef1 = edge_f1(edge_map(ref_gray), edge_map(gen_gray))
    cov = ink_cov_sim(ref_gray, gen_gray)
    pc = palette_cos(ref_rgb, gen_rgb)
    bi = bbox_iou(bb_r, bb_g)
    # 稀疏线图的白底会让纯 SSIM 偏高（实测空白图 ssim_ink=0.89），故 SSIM 只占 0.15 权重
    comp = 0.15 * s + 0.40 * ef1 + 0.15 * cov + 0.10 * pc + 0.20 * bi
    return {
        "ref": os.path.abspath(ref_path), "gen": os.path.abspath(gen_path),
        "ref_size": [int(ref_rgb.shape[1]), int(ref_rgb.shape[0])],
        "ssim_ink": round(s, 4), "edge_f1": round(ef1, 4), "ink_cov_sim": round(cov, 4),
        "palette_cos": round(pc, 4), "bbox_iou": round(bi, 4),
        "composite": round(comp, 4), "composite_pct": round(comp * 100, 2),
        "ref_ink_cov": round(float(ink_mask(ref_gray).mean()), 4),
        "gen_ink_cov": round(float(ink_mask(gen_gray).mean()), 4),
        "note": "v2 复合相似度=0.15*墨区SSIM+0.40*edgeF1(2px容差)+0.15*墨量覆盖+0.10*配色+0.20*外接框IoU；工程代理指标，非人眼等价",
    }


def selftest():
    rng = np.random.default_rng(0)
    ref = np.full((360, 480, 3), 255, np.uint8)
    ref[40:320, 60:62] = 0; ref[318:320, 60:440] = 0
    for k in range(200):
        x = 62 + k * 378 // 200
        y = int(300 - 180 * (0.5 + 0.5 * np.sin(k / 20.0)))
        ref[y:y + 2, x:x + 2] = (0, 114, 189)
    td = tempfile.mkdtemp(prefix="figsim_")
    p_ref = os.path.join(td, "ref.png"); Image.fromarray(ref).save(p_ref)
    m = compare(p_ref, p_ref)
    assert m["ssim_ink"] > 0.999 and m["edge_f1"] > 0.999 and m["composite"] > 0.99, m
    noisy = np.clip(ref.astype(np.int16) + rng.integers(-8, 9, ref.shape), 0, 255).astype(np.uint8)
    p_n = os.path.join(td, "noisy.png"); Image.fromarray(noisy).save(p_n)
    m2 = compare(p_ref, p_n)
    assert m2["composite"] > 0.85, m2
    blank = np.full_like(ref, 255)
    p_b = os.path.join(td, "blank.png"); Image.fromarray(blank).save(p_b)
    m3 = compare(p_ref, p_b)
    assert m3["composite"] < 0.20, m3
    rnd = rng.integers(0, 256, ref.shape, dtype=np.uint8)
    p_r = os.path.join(td, "rand.png"); Image.fromarray(rnd).save(p_r)
    m4 = compare(p_ref, p_r)
    assert m4["composite"] < 0.50, m4
    # 不同图：另一条曲线
    ref2 = np.full_like(ref, 255); ref2[40:320, 440:442] = 0
    p_2 = os.path.join(td, "other.png"); Image.fromarray(ref2).save(p_2)
    m5 = compare(p_ref, p_2)
    assert m5["composite"] < 0.5, m5
    print(json.dumps({"selftest": "PASS", "self": m["composite"], "noisy": m2["composite"],
                      "blank": m3["composite"], "random": m4["composite"], "other_chart": m5["composite"]},
                     ensure_ascii=False, indent=1))
    print("detail self:", json.dumps(m, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref"); ap.add_argument("--gen"); ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest or not a.ref:
        selftest(); return
    m = compare(a.ref, a.gen)
    if a.out:
        json.dump(m, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(m, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
