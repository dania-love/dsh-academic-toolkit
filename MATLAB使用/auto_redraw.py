#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""auto_redraw.py — 论文图「矢量图元反演 → MATLAB 自动重绘 → 相似度度量 → 参数扫描选优」一体化工具（2026-12-24）

来源：熟练度实验（168 张 ref_clean 自动重绘，见 通用学术插件包/knowledge/09）。把实验里的
geom_extract_v2 + calib_make + figure_similarity 封成一条命令，便于日后复用。

用法（一条命令出图 + 度量）：
  D:\\anaconda3\\python.exe auto_redraw.py redraw ^
      --pdf "D:\\path\\paper.pdf" --page 11 --rect 23.5,64.7,271.5,259.4 ^
      --outdir out --stem fig20 [--calibrate] [--dpi 200]

子命令：
  extract   从 PDF 指定页/裁剪框抽矢量图元 → geom.json（自动换 PyMuPDF 解释器）
  render    读 geom.json → 生成 .m → 跑 MATLAB -batch → PNG（+ 可选参数变体）
  score     用 figure_similarity.compare 对比参考图/生成图
  redraw    extract + render 一步（--calibrate 时再跑 8 变体扫描取最优并重新渲染）
  best      打印/写出某 idx 的最优参数（自 168 张实验表）

说明：
  · 抽取依赖 PyMuPDF（本机 DSH python + pylibs）；本脚本检测缺失时自动用
    D:\\DeepSeek harness\\resources\\runtime\\primary-runtime\\dependencies\\python\\python.exe 重执行 extract。
  · render 用 MATLAB -batch（默认 PATH 里的 matlab，可用 MATLAB_EXE 指定）；画布 = 裁剪框(pt)×dpi/72。
  · 参数乘子：cw 曲线线宽、sw 短描边线宽、gw 网格线宽、ms 标记/点大小、ts 文本字号。
  · 相似度 composite = 0.15·墨区SSIM + 0.40·edgeF1(2px) + 0.15·墨量覆盖 + 0.10·配色 + 0.20·外接框IoU；
    工程代理指标，非人眼等价。168 张实验分布（未校准中位 85.5 → 逐图校准后 87.7）；不要承诺必然 >95。
"""
from __future__ import annotations
import argparse, json, math, os, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
MATLAB = os.environ.get("MATLAB_EXE") or shutil.which("matlab") or "matlab"
DSH_PY = os.environ.get("DSH_PY") or ""
PYLIBS = os.environ.get("AUTO_REDRAW_PYLIBS") or os.environ.get("PYLIBS") or ""
DPI = 200.0
SCALE = DPI / 72.0


def _hex_to_rgb(_v):
    """v52：PyMuPDF span color 整数 0xRRGGBB → [r,g,b]（0-1）。"""
    try:
        _i = int(_v)
        return [round(((0xFF0000 & _i) >> 16) / 255.0, 3), round(((0xFF00 & _i) >> 8) / 255.0, 3), round((0xFF & _i) / 255.0, 3)]
    except Exception:
        return None

VARIANTS = {
    "base": {},
    "ts090": {"ts": 0.90}, "cw085": {"cw": 0.85}, "cw115": {"cw": 1.15},
    "sw120": {"sw": 1.20}, "ms085": {"ms": 0.85}, "gw075": {"gw": 0.75}, "ms115": {"ms": 1.15}, "cw130": {"cw": 1.30},
    # 2026-12-24 v20 补：细线宽区间（粗网格 ±15% 漏掉了 0.45~0.75；实测 10 cw060→95.13、145 cw095→95.04、40 cw050→95.04）
    "cw045": {"cw": 0.45}, "cw050": {"cw": 0.50}, "cw055": {"cw": 0.55}, "cw060": {"cw": 0.60},
    "cw065": {"cw": 0.65}, "cw070": {"cw": 0.70}, "cw075": {"cw": 0.75}, "cw080": {"cw": 0.80},
    "cw095": {"cw": 0.95}, "cw125": {"cw": 1.25},
    "ts090_cw060": {"ts": 0.90, "cw": 0.60}, "ts090_cw070": {"ts": 0.90, "cw": 0.70},
    # v28：微点线（dashes on<1pt）颜色向白混合 α（PDF 抗锯齿观感），逐图试 0.55/0.75 取优
    "dl055": {"dash_light": 0.55}, "dl075": {"dash_light": 0.75},
    # v48：中间系数（补 ts 0.9~1.1 / cw 0.9~1.25 的盲区；实测 69/70 ts105→95.33、0 ts105→95.43、55 ts095→95.10）
    "ts095": {"ts": 0.95}, "ts105": {"ts": 1.05}, "ts110": {"ts": 1.10},
    "cw090": {"cw": 0.90}, "cw105": {"cw": 1.05}, "cw110": {"cw": 1.10},
    "ms090": {"ms": 0.90}, "ms110": {"ms": 1.10}, "sw110": {"sw": 1.10}, "gw090": {"gw": 0.90}, "gw110": {"gw": 1.10},
}


def _ensure_pymupdf():
    try:
        import pymupdf  # noqa: F401
        return
    except Exception:
        pass
    if os.path.isfile(DSH_PY) and os.name == "nt":
        env = dict(os.environ)
        env["PYTHONPATH"] = (env.get("PYTHONPATH", "") + os.pathsep if env.get("PYTHONPATH") else "") + PYLIBS
        subprocess.check_call([DSH_PY, os.path.abspath(__file__)] + sys.argv[1:], env=env)
        raise SystemExit(0)
    raise SystemExit("缺少 PyMuPDF：请用带 pymupdf 的 Python + PYTHONPATH=pylibs 运行 extract")


# ---------------- extraction (geometry) ----------------
def rdp(points, eps):
    if len(points) < 3:
        return points
    keep = [False] * len(points); keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        ax, ay = points[a]; bx, by = points[b]
        dx, dy = bx - ax, by - ay; den = math.hypot(dx, dy)
        best = -1.0; bi = -1
        for i in range(a + 1, b):
            px, py = points[i]
            d = math.hypot(px - ax, py - ay) if den == 0 else abs(dy * px - dx * py + bx * ay - by * ax) / den
            if d > best:
                best = d; bi = i
        if best > eps:
            keep[bi] = True; stack.append((a, bi)); stack.append((bi, b))
    return [p for p, k in zip(points, keep) if k]


def parse_dashes(ds):
    """'[ 4.763 2.858 ] 0' → [4.763, 2.858]（pt）；无虚线返回 None。"""
    if not ds:
        return None
    t = str(ds).strip()
    if not t.startswith("["):
        return None
    j = t.find("]")
    inner = t[1:j].strip()
    if not inner or inner in ("0", "0.0"):
        return None
    try:
        arr = [float(x) for x in inner.split()]
    except Exception:
        return None
    return arr if arr else None

def path_points_split(d):
    """多子路径拆分（v14 修复）：一条 drawing 内可能有多条互不相连的线段（如 99 的竖网格线：
    每条一个 l 段，终点与下一条起点不同）。原 path_points 直接首尾相接 → 斜线伪影。
    这里遇到不连续点就切成新子路径，调用方逐条处理。"""
    paths = []; pts = []; cur = None

    def flush():
        nonlocal pts
        if pts:
            paths.append(pts)
        pts = []

    for it in d.get("items") or []:
        k = it[0]
        if k == "l":
            p1, p2 = it[1], it[2]
            if cur is not None and (abs(cur[0] - p1.x) > 1e-6 or abs(cur[1] - p1.y) > 1e-6):
                flush()
            if cur is None or (abs(cur[0] - p1.x) > 1e-6 or abs(cur[1] - p1.y) > 1e-6):
                pts.append((p1.x, p1.y))
            pts.append((p2.x, p2.y)); cur = (p2.x, p2.y)
        elif k == "c":
            p1, p2, p3, p4 = it[1], it[2], it[3], it[4]
            if cur is not None and (abs(cur[0] - p1.x) > 1e-6 or abs(cur[1] - p1.y) > 1e-6):
                flush()
            if cur is None or (abs(cur[0] - p1.x) > 1e-6 or abs(cur[1] - p1.y) > 1e-6):
                pts.append((p1.x, p1.y))
            for t in (0.25, 0.5, 0.75, 1.0):
                mt = 1 - t
                pts.append((mt**3*p1.x + 3*mt*mt*t*p2.x + 3*mt*t*t*p3.x + t**3*p4.x,
                            mt**3*p1.y + 3*mt*mt*t*p2.y + 3*mt*t*t*p3.y + t**3*p4.y))
            cur = (p4.x, p4.y)
        elif k == "re":
            flush(); r = it[1]; pts.extend([(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1), (r.x0, r.y0)]); cur = (r.x0, r.y0)
        elif k == "qu":
            flush(); q = it[1]; pts.extend([(q.ul.x, q.ul.y), (q.ur.x, q.ur.y), (q.lr.x, q.lr.y), (q.ll.x, q.ll.y), (q.ul.x, q.ul.y)]); cur = (q.ul.x, q.ul.y)
    flush()
    return paths


def path_points(d):
    out = []
    for p in path_points_split(d):
        out.extend(p)
    return out


def extract_geom(pdf, page_no, rect_pt, idx=0, meta=None, geom_out=None):
    """rect_pt=(x0,y0,x1,y1) PDF 坐标；返回与实验 geom2 同结构的 dict。"""
    import pymupdf
    from pymupdf import open as popen, Rect
    doc = popen(pdf); page = doc[page_no - 1]; rect = Rect(*rect_pt)
    ox, oy = rect.x0, rect.y0; W = rect.width * SCALE; H = rect.height * SCALE

    def px(p):
        return [round((p[0] - ox) * SCALE, 2), round((p[1] - oy) * SCALE, 2)]

    out = {"idx": idx, "doc": os.path.basename(pdf), "page": page_no, "rect": list(rect_pt),
           "W": round(W), "H": round(H), "dpi": DPI, "curves": [], "hlines": [], "vlines": [], "markers": [], "rects": [], "segs": [], "texts": [], "images": [], "stats": {}}
    # v25: 嵌入位图（如背景色带）——记录 xref 并导出成 PNG，供 make_m 用 image() 贴回
    try:
        _imgdir = os.path.join(os.path.dirname(os.path.abspath(geom_out)) if geom_out else os.getcwd(), "images")
        os.makedirs(_imgdir, exist_ok=True)
        for _im in page.get_image_info(xrefs=True):
            _b = _im.get("bbox")
            if not _b or not Rect(*_b).intersects(rect):
                continue
            _ib = Rect(*_b) & rect
            if _ib.width * _ib.height <= 0.01 * rect.width * rect.height:
                continue
            _e = {"bbox": px([_ib.x0, _ib.y0]) + px([_ib.x1, _ib.y1]), "w": _im.get("width"), "h": _im.get("height"), "xref": _im.get("xref")}
            _xr = _im.get("xref")
            if _xr:
                try:
                    _pix = pymupdf.Pixmap(doc, _xr)
                    if _pix.n >= 5 or _pix.n == 4:
                        _pix = pymupdf.Pixmap(pymupdf.csRGB, _pix)
                    _fn = "%s_%d.png" % (os.path.splitext(os.path.basename(geom_out))[0], len(out["images"]))
                    _pix.save(os.path.join(_imgdir, _fn))
                    _e["file"] = os.path.join(_imgdir, _fn).replace("\\", "/")
                except Exception as _ex:
                    _e["error"] = str(_ex)[:80]
            out["images"].append(_e)
    except Exception:
        pass
    # v40：用 extended drawings 并跟踪 clip scissor（按 level 作用域：clip level L 作用于 level L+1 的 drawing）
    _ext_all = None
    try:
        _ext_all = page.get_drawings(extended=True)
    except Exception:
        _ext_all = None
    _clip_cur = None
    _clip_lv = None
    def _iter_drawings():
        nonlocal _clip_cur, _clip_lv
        if _ext_all is None:
            for _d in page.get_drawings():
                yield _d
            return
        for _d in _ext_all:
            if _d.get("type") == "clip":
                if _clip_lv is None or _d.get("level", 0) <= _clip_lv:
                    _clip_cur = _d.get("scissor")
                    _clip_lv = _d.get("level", 0)
                continue
            yield _d
    for d in _iter_drawings():
        # v44：当前 clip scissor 与目标 rect 完全不相交 → 该 drawing 在目标区域不可见，跳过
        try:
            if _clip_cur is not None and not pymupdf.Rect(_clip_cur).intersects(rect) and not __import__("os").environ.get("GEOM_NO_SCISSOR_SKIP"):
                continue
        except Exception:
            pass
        r = d["rect"]
        # 零面积矩形（纯水平/垂直线段，height=0 或 width=0）会让 Rect.intersects() 恒为 False。
        # 对这类线段型 rect 改按“线段是否落在裁剪框内”判（v11 根因修复，2026-12-24）。
        is_line = (r.width <= 0.05 or r.height <= 0.05)
        if is_line:
            if r.width <= 0.05:  # vertical
                ok = (rect.y0 <= r.y0 <= rect.y1) and (rect.x0 <= r.x0 <= rect.x1)
            else:  # horizontal
                ok = (rect.x0 <= r.x0 <= rect.x1) and (rect.y0 <= r.y0 <= rect.y1)
            if not ok:
                continue
            rr = r & rect
            if rr.width <= 0.05 and rr.height <= 0.05:
                # 线段求交后仍是零宽/零高：保留原始 r 的尺寸供后续按线段分支处理
                rr = r
        else:
            if not r.intersects(rect):
                continue
            rr = r & rect
            if rr.width <= 0.05 and rr.height <= 0.05:
                continue
        typ = d.get("type"); col = d.get("color"); fill = d.get("fill"); items = d.get("items") or []; w = d.get("width") or 0.0
        # v24 修复 4：小尺寸描边标记（type="s"、items>=4、<=12pt、近正方形）→ markers（如 42 的红色圆点 3.3×3.3pt）
        if typ == "s" and col and len(items) >= 4 and rr.width <= 12 and rr.height <= 12 and rr.width > 0.5 and rr.height > 0.5 and abs(rr.width - rr.height) < 0.5 * max(rr.width, rr.height):
            _pp = path_points(d)
            if len(_pp) >= 2:
                _xs = [_q[0] for _q in _pp]; _ys = [_q[1] for _q in _pp]
                _cx = (min(_xs) + max(_xs)) / 2 - ox; _cy = (min(_ys) + max(_ys)) / 2 - oy
                _r = ((max(_xs) - min(_xs)) * SCALE) / 2
                out["markers"].append({"x": round(_cx * SCALE, 2), "y": round(_cy * SCALE, 2), "r": round(_r, 2), "fill": [round(v, 3) for v in col[:3]], "stroke": True})
            continue
        # v29：极平坦曲线（height<=4pt 的近水平彩色折线）也是数据曲线 → 放宽到 height>0.5
        _has_c = any((it[0] if isinstance(it, (list, tuple)) else None) == "c" for it in items)
        _bezier = (typ == "s" and col and len(items) >= 2 and _has_c and (rr.width > 10 or rr.height > 10) and rr.width > 0.5 and rr.height > 0.5)
        if _bezier or (typ == "s" and col and len(items) >= 4 and rr.width > 10 and rr.height > 0.5):
            def _clip_poly(_points, _sc):
                if not _sc:
                    return [_points]
                x0, y0, x1, y1 = _sc
                out_ = []; cur_ = []
                for (px_, py_) in _points:
                    if x0 <= px_ <= x1 and y0 <= py_ <= y1:
                        cur_.append((px_, py_))
                    else:
                        if cur_:
                            out_.append(cur_); cur_ = []
                if cur_:
                    out_.append(cur_)
                return out_
            _use_clip = (_clip_cur is not None and d.get("level", 0) == (_clip_lv or 0) + 1)
            _subs = []
            for pts in path_points_split(d):
                for seg in _clip_poly(pts, _clip_cur if _use_clip else None):
                    _subs.append(seg)
            for pts in _subs:
                if len(pts) < 2:
                    continue
                simp = rdp(pts, 0.25)
                if len(simp) > 5000:
                    step = len(simp) / 5000.0; simp = [simp[int(i * step)] for i in range(5000)] + [simp[-1]]
                _d = parse_dashes(d.get("dashes"))
                _c = {"pts": [px(p) for p in simp], "color": [round(v, 3) for v in col[:3]], "width": round(w, 2), "n_orig": len(pts)}
                if _d: _c["dashes"] = _d
                out["curves"].append(_c)
            continue
        if typ == "s" and col and len(items) <= 2:
            for pts in path_points_split(d):
                if len(pts) >= 1:
                    _d = parse_dashes(d.get("dashes"))
                    _sd = {"pts": [px(q) for q in pts], "color": [round(v, 3) for v in col[:3]], "width": round(w, 2), "w": round(rr.width * SCALE, 1), "h": round(rr.height * SCALE, 1)}
                    if _d: _sd["dashes"] = _d
                    out["segs"].append(_sd)
            continue
        if typ == "s" and col and (rr.height < 2.5 or rr.width < 2.5):
            wd = rr.width * SCALE; hg = rr.height * SCALE
            if wd > 0.45 * W and hg < 0.06 * H:
                out["hlines"].append({"y": round(((rr.y0 + rr.y1) / 2 - oy) * SCALE, 2), "x1": round((rr.x0 - ox) * SCALE, 2), "x2": round((rr.x1 - ox) * SCALE, 2), "color": [round(v, 3) for v in col[:3]], "w": round(hg, 2)})
            elif hg > 0.45 * H and wd < 0.06 * W:
                out["vlines"].append({"x": round(((rr.x0 + rr.x1) / 2 - ox) * SCALE, 2), "y1": round((rr.y0 - oy) * SCALE, 2), "y2": round((rr.y1 - oy) * SCALE, 2), "color": [round(v, 3) for v in col[:3]], "w": round(wd, 2)})
            continue
        if typ in ("f", "fs") and fill is not None:
            wd = rr.width * SCALE; hg = rr.height * SCALE
            if (wd > 0.45 * W and hg < 2.5) or (hg > 0.45 * H and wd < 2.5):
                if wd >= hg:
                    out["hlines"].append({"y": round(((rr.y0 + rr.y1) / 2 - oy) * SCALE, 2), "x1": round((rr.x0 - ox) * SCALE, 2), "x2": round((rr.x1 - ox) * SCALE, 2), "color": [round(v, 3) for v in fill[:3]], "w": round(hg, 2)})
                else:
                    out["vlines"].append({"x": round(((rr.x0 + rr.x1) / 2 - ox) * SCALE, 2), "y1": round((rr.y0 - oy) * SCALE, 2), "y2": round((rr.y1 - oy) * SCALE, 2), "color": [round(v, 3) for v in fill[:3]], "w": round(wd, 2)})
                continue
            colr = fill[:3]; sat = max(colr) - min(colr)
            if 1.5 < wd < 22 and 1.5 < hg < 22 and abs(wd - hg) < 6 and sat > 0.15:
                out["markers"].append({"x": round(((rr.x0 + rr.x1) / 2 - ox) * SCALE, 2), "y": round(((rr.y0 + rr.y1) / 2 - oy) * SCALE, 2), "r": round(max(wd, hg) / 2, 2), "fill": [round(v, 3) for v in fill[:3]]})
                continue
            # v30：fill 路径内常含多个独立字形轮廓（子路径）→ 逐个单独成 rect（否则拼成一条折线、patch 时互相覆盖成乱码）
            for _sp in path_points_split(d):
                if len(_sp) < 3:
                    continue
                simp = rdp(_sp, 0.06)
                if len(simp) > 600:
                    step = len(simp) / 600.0; simp = [simp[int(i * step)] for i in range(600)] + [simp[-1]]
                out["rects"].append({"pts": [px(p) for p in simp], "fill": [round(v, 3) for v in fill[:3]], "w": round(wd, 1), "h": round(hg, 1)})
            continue
    # extended: group clip rects → tiled grid lines (opacity→gray)
    try:
        ext = page.get_drawings(extended=True)
        for d in ext:
            if d.get("type") != "group" or "rect" not in d:
                continue
            rr = d["rect"]
            if not rr.intersects(rect) or (rr.width <= 0.05 and rr.height <= 0.05):
                continue
            op = float(d.get("opacity", 1.0) or 1.0)
            g = 1.0 - 0.44 * op
            lw = max(0.3, rr.width * SCALE) if rr.width < 0.8 else max(0.3, rr.height * SCALE)
            if rr.width < 0.8 and rr.height > 5:
                out["vlines"].append({"x": round(((rr.x0 + rr.x1) / 2 - ox) * SCALE, 2), "y1": round((rr.y0 - oy) * SCALE, 2), "y2": round((rr.y1 - oy) * SCALE, 2), "color": [round(g, 3)] * 3, "w": round(lw, 2), "from_group": True})
            elif rr.height < 0.8 and rr.width > 5:
                out["hlines"].append({"y": round(((rr.y0 + rr.y1) / 2 - oy) * SCALE, 2), "x1": round((rr.x0 - ox) * SCALE, 2), "x2": round((rr.x1 - ox) * SCALE, 2), "color": [round(g, 3)] * 3, "w": round(lw, 2), "from_group": True})
    except Exception:
        pass
    try:
        # v35：rawdict。旋转行整行合并成一个 text（记 rot + 中心锚点）；水平 span 按字符 y 中心聚簇再按 x 间隙切分（把混进 x 刻度的 y 轴 "0" 归回 y 轴）
        import math as _math
        td = page.get_text("rawdict", clip=rect)
        for b in td.get("blocks", []):
            if b.get("type") != 0:
                continue
            for l in b.get("lines", []):
                _dx, _dy = l.get("dir", (1.0, 0.0))
                _rot = round(_math.degrees(_math.atan2(-_dy, _dx)), 1)
                if abs(_rot) > 0.5:
                    _chars = []
                    for s in l.get("spans", []):
                        _chars.extend(s.get("chars", []))
                    if not _chars:
                        continue
                    _t = "".join(c["c"] for c in _chars).strip()
                    if not _t:
                        continue
                    _bb = l["bbox"]
                    out["texts"].append({"text": _t.replace("\xa0", " "),
                                         "x": round(((_bb[0] + _bb[2]) / 2 - ox) * SCALE, 1),
                                         "y": round(((_bb[1] + _bb[3]) / 2 - oy) * SCALE, 1),
                                         "size": round(l.get("spans", [{}])[0].get("size", 8) * SCALE, 1),
                                         "rot": _rot, "anchor": "center",
                                         "color": _hex_to_rgb(l.get("spans", [{}])[0].get("color", 0))})
                    continue
                for s in l.get("spans", []):
                    _chars = s.get("chars", [])
                    if not _chars:
                        continue
                    _clusters = []
                    for _c in _chars:
                        _bb = _c["bbox"]; _yc = (_bb[1] + _bb[3]) / 2
                        _sz = _c.get("size") or s.get("size") or 8
                        if _clusters and abs(_yc - _clusters[-1]["yc"]) <= 0.25 * _sz:
                            _clusters[-1]["chars"].append(_c)
                        else:
                            _clusters.append({"yc": _yc, "chars": [_c]})
                    for _cl in _clusters:
                        _runs = []; _cur = []
                        for _c in _cl["chars"]:
                            _ch = _c["c"]; _bb = _c["bbox"]
                            _sz = _c.get("size") or s.get("size") or 8
                            if _ch.isspace() or _ch == "\xa0":
                                if _cur: _runs.append(_cur); _cur = []
                                continue
                            if _cur and (_bb[0] - _cur[-1]["bbox"][2]) > 0.45 * _sz:
                                _runs.append(_cur); _cur = []
                            _cur.append(_c)
                        if _cur: _runs.append(_cur)
                        for _r in _runs:
                            _t = "".join(q["c"] for q in _r).strip()
                            if not _t:
                                continue
                            _x0 = min(q["bbox"][0] for q in _r); _y0 = min(q["bbox"][1] for q in _r)
                            out["texts"].append({"text": _t, "x": round((_x0 - ox) * SCALE, 1), "y": round((_y0 - oy) * SCALE, 1),
                                                 "size": round(s.get("size", 8) * SCALE, 1),
                                                 "color": _hex_to_rgb(s.get("color", 0))})
    except Exception:
        pass
    out["stats"] = {"n_curves": len(out["curves"]), "n_hlines": len(out["hlines"]), "n_vlines": len(out["vlines"]), "n_markers": len(out["markers"]), "n_rects": len(out["rects"]), "n_segs": len(out["segs"]), "n_texts": len(out["texts"])}
    return out


# ---------------- make .m ----------------
def rgb(c):
    return "[%.3f %.3f %.3f]" % (c[0], c[1], c[2])


def mpath(pts):
    return ",".join("%.1f" % p[0] for p in pts), ",".join("%.1f" % p[1] for p in pts)


def _dash_style(dashes):
    """dashes (pt on-list) → MATLAB LineStyle string or None。合法值: - -- : -. none"""
    if not dashes:
        return None
    try:
        arr = [float(x) for x in dashes if float(x) > 0]
    except Exception:
        return None
    if not arr:
        return None
    if len(arr) >= 4:
        return '-.'
    return ':' if arr[0] < 2.0 else '--'


def make_m(g, out_png, P=None):
    """P: cw/sw/gw/ms/ts 乘子（默认全 1）。返回 MATLAB 脚本文本。"""
    P = P or {}
    W, H = g["W"], g["H"]; L = []
    L.append("%% auto_redraw (vec trace redraw) — 2026-12-24; 画布 = 裁剪区×200dpi")
    L.append("fig=figure('Visible','off','Color','w','Units','inches','Position',[0 0 %.4f %.4f]);" % (W / 200.0, H / 200.0))
    L.append("ax=axes('Position',[0 0 1 1]); hold on; axis off;")
    L.append("xlim([0 %.1f]); ylim([0 %.1f]); set(ax,'YDir','reverse');" % (W, H))
    for _im in g.get("images", []):
        _f = _im.get("file")
        if not _f:
            continue
        _bb = _im["bbox"]
        L.append("img=imread('%s');" % str(_f).replace("\\", "/"))
        L.append("image([%.2f %.2f],[%.2f %.2f],img);" % (_bb[0], _bb[2], _bb[1], _bb[3]))
    for r in g["rects"]:
        xs, ys = mpath(r["pts"])
        L.append("patch([%s],[%s],%s,'EdgeColor','none','LineJoin','round');" % (xs, ys, rgb(r["fill"])))

    def grid_style(h):
        if h.get("from_group") and sum(h["color"]) / 3.0 < 0.85:
            return ",'LineStyle',':','Marker','none'"
        return ""

    def lw_pt(h):
        if h.get("from_group"):
            return max(0.3, h["w"])
        return max(0.15, h["w"] * 72.0 / 200.0)

    for h in g["hlines"]:
        L.append("plot([%.2f %.2f],[%.2f %.2f],'Color',%s,'LineWidth',%.2f%s);" % (h["x1"], h["x2"], h["y"], h["y"], rgb(h["color"]), lw_pt(h) * P.get("gw", 1.0), grid_style(h)))
    for v in g["vlines"]:
        L.append("plot([%.2f %.2f],[%.2f %.2f],'Color',%s,'LineWidth',%.2f%s);" % (v["x"], v["x"], v["y1"], v["y2"], rgb(v["color"]), lw_pt(v) * P.get("gw", 1.0), grid_style(v)))
    for sg in g.get("segs", []):
        pts = sg.get("pts", [])
        if len(pts) == 1:
            L.append("plot(%.2f,%.2f,'.','Color',%s,'MarkerSize',%.1f);" % (pts[0][0], pts[0][1], rgb(sg["color"]), max(2.0, sg["w"] * 0.55) * P.get("ms", 1.0)))
        elif len(pts) >= 2:
            xs, ys = mpath(pts)
            _ls = _dash_style(sg.get("dashes"))
            _lsc = ",'LineStyle','%s'" % _ls if _ls else ""
            _col = sg["color"]
            _d = sg.get("dashes")
            if _d and _d[0] < 1.0 and sum(_d) < 3.0 and P.get("dash_light", 0.0) > 0:
                # v28：微点线（on<1pt）PDF 抗锯齿后显浅灰，源色常是纯黑 → 向白混合 α 模拟
                a = P.get("dash_light", 0.0)
                _col = [round(c + (1.0 - c) * a, 3) for c in _col]
            L.append("plot([%s],[%s],'Color',%s,'LineWidth',%.2f%s);" % (xs, ys, rgb(_col), max(0.3, sg["width"]) * P.get("sw", 1.0), _lsc))
    for c in g["curves"]:
        pts = c["pts"]
        if len(pts) < 2:
            continue
        xs, ys = mpath(pts)
        _ls = _dash_style(c.get("dashes"))
        _lsc = ",'LineStyle','%s'" % _ls if _ls else ""
        _ccol = c["color"]
        _cd = c.get("dashes")
        if _cd and _cd[0] < 1.0 and sum(_cd) < 3.0 and P.get("dash_light", 0.0) > 0:
            a = P.get("dash_light", 0.0)
            _ccol = [round(q + (1.0 - q) * a, 3) for q in _ccol]
        L.append("plot([%s],[%s],'Color',%s,'LineWidth',%.2f%s);" % (xs, ys, rgb(_ccol), max(0.4, c["width"]) * P.get("cw", 1.0), _lsc))

    def sat_col(mk):
        f = mk["fill"]; return max(f) - min(f) > 0.15
    for mk in [m for m in g["markers"] if sat_col(m)]:
        rr = mk["r"] * P.get("ms", 1.0)
        cx = [mk["x"] + rr * math.cos(2 * math.pi * k / 16) for k in range(17)]
        cy = [mk["y"] + rr * math.sin(2 * math.pi * k / 16) for k in range(17)]
        L.append("patch([%s],[%s],%s,'EdgeColor','none');" % (" ".join("%.2f" % q for q in cx), " ".join("%.2f" % q for q in cy), rgb(mk["fill"])))
    for t in g["texts"]:
        s = t["text"].replace("'", "''")
        if t.get("anchor") == "center":
            _tc = rgb(t.get("color")) if t.get("color") else "[0 0 0]"
            L.append("text(%.1f,%.1f,'%s','FontSize',%.1f,'FontName','Helvetica','HorizontalAlignment','center','VerticalAlignment','middle','Rotation',%.1f,'Interpreter','none','Color',%s);" % (t["x"], t["y"], s, max(1.5, t["size"] * 72 / 200.0) * P.get("ts", 1.0), t.get("rot", 90), (_tc)))
        else:
            _tc = rgb(t.get("color")) if t.get("color") else "[0 0 0]"
            L.append("text(%.1f,%.1f,'%s','FontSize',%.1f,'FontName','Helvetica','VerticalAlignment','top','Interpreter','none','Color',%s);" % (t["x"], t["y"], s, max(1.5, t["size"] * 72 / 200.0) * P.get("ts", 1.0), (_tc)))
    L.append("print(fig,'-dpng','-r200','%s'); close(fig);" % out_png.replace("\\", "/"))
    return "\n".join(L) + "\n"


def run_matlab(mfiles, timeout=900):
    """一次 -batch 跑多个 .m；返回 (returncode, tail)。"""
    run = []
    for mp in mfiles:
        run.append("try, run('%s'); catch ME, fprintf('ERR %%s: %%s\\n', '%s', ME.message); end" % (mp.replace("\\", "/"), os.path.basename(mp)))
    runner = os.path.join(os.path.dirname(mfiles[0]), "run_auto_redraw.m") if mfiles else None
    open(runner, "w", encoding="utf-8").write("\n".join(run) + "\n")
    r = subprocess.run([MATLAB, "-batch", "run('%s')" % runner.replace("\\", "/")], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "")[-300:] + (r.stderr or "")[-300:]


def _score_module():
    p = os.path.join(HERE, "figure_similarity.py")
    import importlib.util
    spec = importlib.util.spec_from_file_location("figsim", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def cmd_extract(a):
    _ensure_pymupdf()
    rect = [float(x) for x in a.rect.split(",")]
    os.makedirs(a.outdir, exist_ok=True)
    _go = os.path.join(a.outdir, a.stem + ".geom.json")
    g = extract_geom(a.pdf, a.page, rect, idx=a.idx, geom_out=_go)
    os.makedirs(a.outdir, exist_ok=True)
    op = os.path.join(a.outdir, a.stem + ".geom.json")
    json.dump(g, open(op, "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"geom": op, **g["stats"]}, ensure_ascii=False))


def _align_canvas_to_ref(g, ref_path):
    """v46：画布 W/H 对齐参考 PNG 的精确像素尺寸（geom 的 W/H 常比 ref 小 1~2px → 输出 resize 误差）"""
    try:
        from PIL import Image
        rw, rh = Image.open(ref_path).size
        g = dict(g); g["W"] = rw; g["H"] = rh
    except Exception:
        pass
    return g


def cmd_render(a):
    g = json.load(open(a.geom, encoding="utf-8")) if a.geom else json.load(open(os.path.join(a.outdir, a.stem + ".geom.json"), encoding="utf-8"))
    if getattr(a, "ref", None):
        g = _align_canvas_to_ref(g, a.ref)
    os.makedirs(a.outdir, exist_ok=True)
    out = os.path.join(a.outdir, a.stem + ".png")
    mp = os.path.join(a.outdir, a.stem + ".m")
    open(mp, "w", encoding="utf-8").write(make_m(g, out, {}))
    rc, tail = run_matlab([mp])
    print(json.dumps({"rc": rc, "png": out, "m": mp, "exists": os.path.exists(out), "tail": tail[-200:]}, ensure_ascii=False))


def cmd_score(a):
    fs = _score_module()
    m = fs.compare(a.ref, a.gen)
    if a.out:
        json.dump(m, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: m.get(k) for k in ("composite_pct", "ssim_ink", "edge_f1", "ink_cov_sim", "palette_cos", "bbox_iou")}, ensure_ascii=False))


def cmd_redraw(a):
    # 1) extract
    ns = argparse.Namespace(**vars(a))
    if a.rect:
        cmd_extract(ns)
    geom = os.path.join(a.outdir, a.stem + ".geom.json")
    if not os.path.exists(geom):
        raise SystemExit("缺 geom：先 --rect 抽取或提供已有 geom")
    g = json.load(open(geom, encoding="utf-8"))
    if a.ref:
        g = _align_canvas_to_ref(g, a.ref)
    os.makedirs(a.outdir, exist_ok=True)
    out = os.path.join(a.outdir, a.stem + ".png")
    mp = os.path.join(a.outdir, a.stem + ".m")
    open(mp, "w", encoding="utf-8").write(make_m(g, out, {}))
    rc, tail = run_matlab([mp])
    res = {"rc": rc, "png": out, "m": mp}
    if a.ref:
        fs = _score_module()
        try:
            m = fs.compare(a.ref, out); res["score"] = m["composite_pct"]; res["metrics"] = {k: m[k] for k in ("ssim_ink", "edge_f1", "ink_cov_sim", "palette_cos", "bbox_iou")}
        except Exception as e:
            res["score_error"] = str(e)[:200]
    if a.calibrate:
        # 8 单因素变体（在 base 上），一次 MATLAB 跑完再评分取最优
        d = os.path.join(a.outdir, "_variants"); os.makedirs(d, exist_ok=True)
        mfs = []
        for name, P in VARIANTS.items():
            if name == "base":
                continue
            op = os.path.join(d, name + ".png"); mpv = os.path.join(d, name + ".m")
            open(mpv, "w", encoding="utf-8").write(make_m(g, op, P)); mfs.append(mpv)
        rc2, _ = run_matlab(mfs)
        fs = _score_module()
        best = ("base", res.get("score", 0)); allr = {"base": res.get("score")}
        for name in VARIANTS:
            if name == "base":
                continue
            p = os.path.join(d, name + ".png")
            if os.path.exists(p) and a.ref:
                try:
                    c = fs.compare(a.ref, p)["composite_pct"]; allr[name] = round(c, 2)
                    if c > best[1]:
                        best = (name, c)
                except Exception:
                    pass
        res["variants"] = allr; res["best"] = best[0]; res["best_score"] = round(best[1], 2)
        if best[0] != "base":
            final_png = os.path.join(a.outdir, a.stem + ".best.png"); final_m = os.path.join(a.outdir, a.stem + ".best.m")
            open(final_m, "w", encoding="utf-8").write(make_m(g, final_png, VARIANTS[best[0]])); run_matlab([final_m])
            res["best_png"] = final_png; res["best_m"] = final_m
    print(json.dumps(res, ensure_ascii=False, indent=1))


def cmd_best(a):
    cands = [os.environ.get("AUTO_REDRAW_BEST"),
             os.path.join(HERE, "examples", "auto168_best_params.json")]
    tbl = next((p for p in cands if p and os.path.exists(p)), None)
    if not tbl:
        raise SystemExit("没有最优参数表（用 AUTO_REDRAW_BEST 指定）: " + " | ".join(str(c) for c in cands))
    d = json.load(open(tbl, encoding="utf-8"))
    if a.idx is None:
        print(json.dumps({k: {"params": v["params"], "composite_pct": v["composite_pct"]} for k, v in list(d.items())[:5]}, ensure_ascii=False, indent=1))
        return
    print(json.dumps(d.get(str(a.idx)), ensure_ascii=False, indent=1))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="论文图矢量反演→MATLAB 重绘→度量→参数扫描（auto_redraw v1）")
    sub = ap.add_subparsers(dest="cmd")
    pe = sub.add_parser("extract"); pe.add_argument("--pdf", required=True); pe.add_argument("--page", type=int, required=True); pe.add_argument("--rect", required=True, help="x0,y0,x1,y1 (pt)"); pe.add_argument("--outdir", required=True); pe.add_argument("--stem", required=True); pe.add_argument("--idx", type=int, default=0)
    pr = sub.add_parser("render"); pr.add_argument("--geom", default=None); pr.add_argument("--outdir", required=True); pr.add_argument("--stem", required=True)
    ps = sub.add_parser("score"); ps.add_argument("--ref", required=True); ps.add_argument("--gen", required=True); ps.add_argument("--out", default=None)
    pd = sub.add_parser("redraw"); pd.add_argument("--pdf", default=None); pd.add_argument("--page", type=int, default=1); pd.add_argument("--rect", default=None); pd.add_argument("--ref", default=None); pd.add_argument("--outdir", required=True); pd.add_argument("--stem", required=True); pd.add_argument("--idx", type=int, default=0); pd.add_argument("--calibrate", action="store_true")
    pb = sub.add_parser("best"); pb.add_argument("--idx", type=int, default=None)
    a = ap.parse_args()
    if a.cmd == "extract":
        cmd_extract(a)
    elif a.cmd == "render":
        cmd_render(a)
    elif a.cmd == "score":
        cmd_score(a)
    elif a.cmd == "redraw":
        cmd_redraw(a)
    elif a.cmd == "best":
        cmd_best(a)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
