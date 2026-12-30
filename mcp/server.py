#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dsh-academic-mcp — academic-toolkit 出图 / 文档工具的 MCP stdio server.

零第三方依赖（Python 3.8+ 标准库）。随 dsh-academic-toolkit 发布。
协议：MCP over stdio（每行一条 JSON-RPC 2.0）。支持 initialize / ping /
tools/list / tools/call；不提供 resources。

环境变量：
  ACADEMIC_TOOLKIT_ROOT  学术包根目录（默认本文件上两级）
  MATLAB_EXE             MATLAB 可执行文件（默认 PATH 里的 matlab）
  WIN32_PY               Origin COM 用的 Python（须带 pywin32；默认当前解释器）
  ACADEMIC_DOCX_PY       paper_docx.py 用的 Python（须带 python-docx）
  ACADEMIC_MCP_TMP       子进程临时目录（默认 <包根>/.mcp-tmp；避免落到系统盘）
  ACADEMIC_MCP_ALLOW_SYSTEM_DRIVE=1  允许写 C 盘（默认拒绝）
"""
from __future__ import annotations

import base64
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

try:
    import winreg  # Windows only
except ImportError:  # pragma: no cover
    winreg = None

SERVER_NAME = "dsh-academic-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2025-06-18"
ROOT = os.path.abspath(
    os.environ.get("ACADEMIC_TOOLKIT_ROOT")
    or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)
MATLAB_SCRIPT = os.path.join(ROOT, "MATLAB使用", "paper_figure_matlab.py")
ORIGIN_SCRIPT = os.path.join(ROOT, "origin使用", "paper_figure_origin.py")
SIM_SCRIPT = os.path.join(ROOT, "MATLAB使用", "figure_similarity.py")
DOCX_SCRIPT = os.path.join(ROOT, "scripts", "paper_docx.py")


class ToolError(Exception):
    pass


# ---------------------------------------------------------------- io helpers

def _python_for(kind):
    if kind == "origin":
        return os.environ.get("WIN32_PY") or sys.executable
    if kind == "docx":
        for key in ("ACADEMIC_DOCX_PY", "DSH_PY"):
            cand = os.environ.get(key)
            if cand and os.path.isfile(cand):
                return cand
        return sys.executable
    return sys.executable


def _scratch_dir():
    d = os.environ.get("ACADEMIC_MCP_TMP") or os.path.join(ROOT, ".mcp-tmp")
    os.makedirs(d, exist_ok=True)
    return d


def _child_env():
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    scratch = _scratch_dir()
    env["TMP"] = scratch
    env["TEMP"] = scratch
    env["TMPDIR"] = scratch
    return env


def _run(cmd, timeout, cwd=None):
    t0 = time.time()
    try:
        p = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout, cwd=cwd, env=_child_env(),
        )
        return p.returncode, p.stdout or "", p.stderr or "", time.time() - t0
    except subprocess.TimeoutExpired as e:
        out = e.stdout if isinstance(e.stdout, str) else ""
        err = e.stderr if isinstance(e.stderr, str) else ""
        return -9, out, (err + "\ntimeout after %ss" % timeout).strip(), time.time() - t0
    except FileNotFoundError as e:
        return -2, "", "executable not found: %s" % e, time.time() - t0


def _need_abs(path, label):
    if not isinstance(path, str) or not path.strip():
        raise ToolError("%s 必填，且必须是绝对路径" % label)
    if not os.path.isabs(path):
        raise ToolError("%s 必须是绝对路径：%s" % (label, path))
    return os.path.normpath(path)


def _need_exists(path, label):
    p = _need_abs(path, label)
    if not os.path.exists(p):
        raise ToolError("%s 不存在：%s" % (label, p))
    return p


def _assert_output_allowed(path, label):
    drive = os.path.splitdrive(os.path.abspath(path))[0]
    if drive.upper() == "C:" and os.environ.get("ACADEMIC_MCP_ALLOW_SYSTEM_DRIVE") != "1":
        raise ToolError(
            "%s 位于 C 盘（%s），被只读规则拒绝；请改用 D/E 盘路径（确需写入请显式设置 "
            "ACADEMIC_MCP_ALLOW_SYSTEM_DRIVE=1）" % (label, os.path.abspath(path))
        )


def _parse_json(text):
    """Return the last JSON object found in text, or None."""
    if not text:
        return None
    dec = json.JSONDecoder()
    idx = 0
    best = None
    while True:
        idx = text.find("{", idx)
        if idx < 0:
            break
        try:
            obj, end = dec.raw_decode(text[idx:])
            if isinstance(obj, dict):
                best = obj
            idx += end
        except Exception:
            idx += 1
    return best


def _tail(text, n=2000):
    text = (text or "").strip()
    return text[-n:] if len(text) > n else text


def _image_content(png_path):
    with open(png_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("ascii")
    return {"type": "image", "data": data, "mimeType": "image/png"}


def _payload(ok, outputs=None, message="", **extra):
    p = {"ok": bool(ok), "outputs": list(outputs or []), "message": message}
    p.update(extra)
    return p


# ------------------------------------------------------------------- schemas

_ANNOT_READ = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
_ANNOT_WRITE = {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False}
_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "ok": {"type": "boolean"},
        "outputs": {"type": "array", "items": {"type": "string"}},
        "message": {"type": "string"},
    },
    "required": ["ok"],
    "additionalProperties": True,
}

MATLAB_TYPES = ["line", "bar", "scatter", "line_symbol", "area", "stem", "box", "hist", "heatmap", "subplots"]
ORIGIN_TYPES = ["line", "scatter", "line_symbol", "bar", "area", "box"]
VENUES = ["zh-journal", "ieee-tran", "ieee-access", "none"]

TOOLS = [
    {
        "name": "academic_engines_status",
        "title": "学术引擎可用性",
        "description": (
            "查询学术出图引擎的真实可用性：MATLAB 可执行文件、Origin COM（win32com + ProgID 注册）、"
            "python-docx 与相似度度量依赖。做图或生成论文前先调用它确认引擎可用，再选 "
            "academic_figure_matlab / academic_figure_origin。只读、不启动任何软件。"
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "outputSchema": _OUTPUT_SCHEMA,
        "annotations": _ANNOT_READ,
    },
    {
        "name": "academic_figure_matlab",
        "title": "MATLAB 论文数据图",
        "description": (
            "用 MATLAB 引擎绘制论文级数据图（封装 paper_figure_matlab.py）：line/bar/scatter/line_symbol/"
            "area/stem/box/hist/heatmap/subplots；支持 --spec 多面板、--style acad|default|origin、--venue "
            "版式、误差棒（<y>_sd/_sem/_ci95 自动识别）、对数轴、矢量 PDF+PNG 导出，并写出可复跑的 .m 脚本与 "
            "meta。科研/学术数据图优先用本工具，不要用 matplotlib。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "outdir": {"type": "string", "description": "必需。输出目录绝对路径（自动创建；必须是 D/E 盘）。"},
                "stem": {"type": "string", "description": "输出文件名主体（不含扩展名）；不传时用数据文件名，spec 模式默认 figure。"},
                "data": {"type": "string", "description": "CSV 数据文件绝对路径（与 spec 至少给一个）。"},
                "spec": {"type": "string", "description": "复杂图 spec JSON 绝对路径（多面板/自定义；给了 spec 时忽略 data 与 type）。"},
                "type": {"type": "string", "enum": MATLAB_TYPES, "default": "line", "description": "基础图型（data 模式生效）。"},
                "x": {"type": "string", "description": "x 列名（默认第一列）。"},
                "y": {"type": "string", "description": "y 列名，逗号分隔，如 loss,acc。"},
                "xlabel": {"type": "string", "description": "x 轴标题（含单位）。"},
                "ylabel": {"type": "string", "description": "y 轴标题（含单位）。"},
                "title": {"type": "string", "description": "图标题。"},
                "legend": {"type": "string", "description": "图例名，逗号分隔，如 Loss,Accuracy。"},
                "formats": {"type": "string", "default": "pdf,png", "description": "导出格式，逗号分隔：pdf,png,eps,svg,tif 等。"},
                "dpi": {"type": "integer", "default": 300, "description": "位图分辨率。"},
                "style": {"type": "string", "enum": ["acad", "default", "origin"], "default": "acad", "description": "样式：acad 学术 / default MATLAB 默认 / origin 仿 Origin 版式。"},
                "venue": {"type": "string", "enum": VENUES, "default": "none", "description": "版式预设（期刊宽度/字号/线宽）；none=不套期刊。"},
                "layout": {"type": "string", "enum": ["single", "double"], "default": "single", "description": "单栏/双栏版式。"},
                "width_cm": {"type": "number", "description": "画布宽度 cm（覆盖预设）。"},
                "height_cm": {"type": "number", "description": "画布高度 cm（默认 7.112）。"},
                "xlim": {"type": "string", "description": "x 轴范围，如 0,100（逗号分隔）。"},
                "ylim": {"type": "string", "description": "y 轴范围，如 0,1。"},
                "logx": {"type": "boolean", "default": False, "description": "x 对数轴。"},
                "logy": {"type": "boolean", "default": False, "description": "y 对数轴。"},
                "grid": {"type": "boolean", "default": False, "description": "显示网格。"},
                "error": {"type": "string", "enum": ["auto", "none"], "default": "auto", "description": "误差棒自动识别（auto）或关闭（none）。"},
                "matrix_csv": {"type": "string", "description": "heatmap 数值矩阵 CSV 绝对路径。"},
                "xlabels": {"type": "string", "description": "heatmap x 轴标签，逗号分隔。"},
                "ylabels": {"type": "string", "description": "heatmap y 轴标签，逗号分隔。"},
                "bins": {"type": "integer", "description": "直方图柱子数（0=自动）。"},
                "matlab": {"type": "string", "description": "覆盖 MATLAB 可执行文件路径（默认 MATLAB_EXE 环境变量或 PATH 里的 matlab）。"},
                "timeout_s": {"type": "integer", "default": 300, "description": "MATLAB -batch 超时秒数（冷启动约 15-60 秒）。"},
                "include_preview": {"type": "boolean", "default": True, "description": "是否把生成的 PNG 作为图片内容返回，供模型自检画面。"},
            },
            "required": ["outdir"],
            "additionalProperties": False,
        },
        "outputSchema": _OUTPUT_SCHEMA,
        "annotations": _ANNOT_WRITE,
    },
    {
        "name": "academic_figure_origin",
        "title": "Origin COM 论文数据图",
        "description": (
            "用 Origin COM 绘制数据图（封装 paper_figure_origin.py，LabTalk）：line/scatter/line_symbol/bar/area/box；"
            "支持图例（|| 分隔多行）、对数轴、轴范围、线宽、画布尺寸、网格、PDF/PNG 导出与 origin meta。"
            "用户点名 Origin、要 Origin 版式/模板/工程文件时用本工具；默认学术成图优先 academic_figure_matlab。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "csv": {"type": "string", "description": "必需。CSV 数据文件绝对路径。"},
                "outdir": {"type": "string", "description": "必需。输出目录绝对路径（自动创建；必须是 D/E 盘）。"},
                "stem": {"type": "string", "description": "输出文件名主体（不含扩展名）；不传时用 CSV 文件名。"},
                "type": {"type": "string", "enum": ORIGIN_TYPES, "default": "line", "description": "图型。"},
                "x": {"type": "string", "description": "x 列名（默认第一列）。"},
                "y": {"type": "string", "description": "y 列名，逗号分隔。"},
                "xlabel": {"type": "string", "description": "x 轴标题。"},
                "ylabel": {"type": "string", "description": "y 轴标题。"},
                "title": {"type": "string", "description": "图标题。"},
                "legend": {"type": "string", "description": "图例文字；多序列用 || 分隔，如 \\l(1) Loss||\\l(2) Accuracy；不传用列名。"},
                "formats": {"type": "string", "default": "pdf,png", "description": "导出格式，逗号分隔：pdf,png 等可被 expGraph 支持的格式。"},
                "style": {"type": "string", "enum": ["acad", "origin"], "default": "acad", "description": "样式预设。"},
                "progid": {"type": "string", "default": "Origin.ApplicationSI", "description": "Origin COM ProgID。"},
                "xlim": {"type": "string", "description": "x 轴范围，如 0,100。"},
                "ylim": {"type": "string", "description": "y 轴范围，如 0,1。"},
                "logx": {"type": "boolean", "default": False, "description": "x 对数轴。"},
                "logy": {"type": "boolean", "default": False, "description": "y 对数轴。"},
                "line_width": {"type": "number", "description": "线宽（0=默认）。"},
                "width_cm": {"type": "number", "description": "页面宽度 cm（0=默认）。"},
                "height_cm": {"type": "number", "description": "页面高度 cm（0=默认）。"},
                "no_legend": {"type": "boolean", "default": False, "description": "不显示图例。"},
                "grid": {"type": "boolean", "default": False, "description": "显示主/次网格。"},
                "timeout_s": {"type": "integer", "default": 240, "description": "超时秒数（首次 COM Dispatch 约 11 秒）。"},
                "include_preview": {"type": "boolean", "default": True, "description": "是否把生成的 PNG 作为图片内容返回。"},
            },
            "required": ["csv", "outdir"],
            "additionalProperties": False,
        },
        "outputSchema": _OUTPUT_SCHEMA,
        "annotations": _ANNOT_WRITE,
    },
    {
        "name": "academic_figure_similarity",
        "title": "图相似度度量",
        "description": (
            "比较参考图 ref 与生成图 gen 的复合相似度（墨区 SSIM + 边缘 F1 + 墨量覆盖 + 配色 + 外接框 IoU），"
            "返回 composite（0-1）与各分量；仿制/迭代校准论文图时做客观对照。可选 out 把指标写成 JSON。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "ref": {"type": "string", "description": "参考图绝对路径（PNG/JPG）。"},
                "gen": {"type": "string", "description": "生成图绝对路径（PNG/JPG）。"},
                "out": {"type": "string", "description": "可选：指标 JSON 输出绝对路径（D/E 盘）。"},
            },
            "required": ["ref", "gen"],
            "additionalProperties": False,
        },
        "outputSchema": _OUTPUT_SCHEMA,
        "annotations": _ANNOT_WRITE,
    },
    {
        "name": "academic_docx",
        "title": "论文 docx 生成",
        "description": (
            "由 JSON 输入生成样式驱动的中文/英文论文 docx（封装 paper_docx.py；支持章节树、图题/表题/三线表、"
            "域编号交叉引用、双栏排版）。input 与 output 用绝对路径；preset 可选 zh-journal / ieee-tran。"
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "input": {"type": "string", "description": "输入 JSON 绝对路径（结构见 scripts/paper_docx.py 头部注释）。"},
                "output": {"type": "string", "description": "输出 .docx 绝对路径（D/E 盘）。"},
                "preset": {"type": "string", "enum": ["zh-journal", "ieee-tran"], "default": "zh-journal", "description": "版式预设。"},
                "presets": {"type": "string", "description": "可选：format_presets.json 绝对路径（默认包内 specs/format_presets.json）。"},
            },
            "required": ["input", "output"],
            "additionalProperties": False,
        },
        "outputSchema": _OUTPUT_SCHEMA,
        "annotations": _ANNOT_WRITE,
    },
]

INSTRUCTIONS = (
    "学术包 MCP（dsh-academic-toolkit）：封装论文级数据图与论文 docx 生成。\n"
    "选型规则：科研/学术数据图优先调用 academic_figure_matlab（MATLAB -batch：line/bar/scatter/box/hist/heatmap、"
    "多面板 spec、误差棒、矢量 PDF+PNG、写出 .m 与 meta）；需要 Origin 版式/模板/工程文件或用户点名 Origin 时调用 "
    "academic_figure_origin（Origin COM）；只有两者都不可用（先 academic_engines_status 确认）或用户明确点名 "
    "matplotlib/Python 时才回落包内 scripts/paper_figure.py，并在交付里说明原因。\n"
    "通用 MATLAB 执行/测试/工具箱查询可走 MATLAB 官方 MCP（evaluate_matlab_code / run_matlab_file / "
    "run_matlab_test_file / check_matlab_code / detect_matlab_toolboxes）。\n"
    "路径：所有输入输出用绝对路径；输出目录/输出文件不能位于 C 盘。\n"
    "出图工具默认返回 PNG 预览（include_preview=true）：先看预览自检，再交付；报告输出文件路径与 meta，保证可复现。"
)


# ------------------------------------------------------------------ handlers

def tool_engines_status(args):
    info = {}

    matlab_exe = os.environ.get("MATLAB_EXE") or shutil.which("matlab")
    if matlab_exe and not os.path.isfile(matlab_exe):
        matlab_exe = shutil.which(matlab_exe) or matlab_exe
    info["matlab"] = {"exe": matlab_exe, "available": bool(matlab_exe and os.path.isfile(matlab_exe)),
                      "source": "MATLAB_EXE" if os.environ.get("MATLAB_EXE") else ("PATH" if shutil.which("matlab") else None)}

    origin_py = _python_for("origin")
    rc, _, err, _ = _run([origin_py, "-c", "import win32com"], 30)
    registered = None
    if winreg is not None:
        try:
            with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "Origin.ApplicationSI"):
                registered = True
        except OSError:
            registered = False
    info["origin"] = {"python": origin_py, "python_exists": os.path.isfile(origin_py), "win32com": rc == 0,
                      "progid": "Origin.ApplicationSI", "progid_registered": registered,
                      "error": None if rc == 0 else _tail(err, 300)}

    docx_py = _python_for("docx")
    rc2, _, err2, _ = _run([docx_py, "-c", "import docx"], 30)
    info["docx"] = {"python": docx_py, "python_exists": os.path.isfile(docx_py), "python_docx": rc2 == 0,
                    "error": None if rc2 == 0 else _tail(err2, 300)}

    info["similarity"] = {
        "python": sys.executable,
        "numpy": importlib.util.find_spec("numpy") is not None,
        "PIL": importlib.util.find_spec("PIL") is not None,
    }
    info["root"] = ROOT
    info["scripts"] = {
        "matlab": os.path.isfile(MATLAB_SCRIPT),
        "origin": os.path.isfile(ORIGIN_SCRIPT),
        "similarity": os.path.isfile(SIM_SCRIPT),
        "docx": os.path.isfile(DOCX_SCRIPT),
    }
    info["scratch"] = _scratch_dir()

    m_ok = info["matlab"]["available"]
    o_ok = info["origin"]["win32com"] and bool(info["origin"]["progid_registered"] is not False)
    d_ok = info["docx"]["python_docx"]
    msg = "MATLAB=%s | Origin(win32com=%s, progid_registered=%s, python=%s) | docx(python-docx=%s) | similarity(numpy=%s, PIL=%s)" % (
        "OK" if m_ok else "unavailable",
        info["origin"]["win32com"], info["origin"]["progid_registered"], os.path.basename(origin_py),
        d_ok, info["similarity"]["numpy"], info["similarity"]["PIL"],
    )
    return _payload(True, outputs=[], message=msg, engines=info), []


def _figure_outputs(meta, outdir, stem, engine):
    outputs = []
    if isinstance(meta, dict):
        mo = meta.get("outputs")
        if isinstance(mo, dict):
            outputs += [v for v in mo.values() if isinstance(v, str)]
        elif isinstance(mo, list):
            outputs += [v for v in mo if isinstance(v, str)]
        mfile = meta.get("mfile")
        if isinstance(mfile, str) and mfile not in outputs:
            outputs.append(mfile)
    if engine == "matlab":
        meta_name = stem + ".matlab.meta.json"
    else:
        meta_name = stem + ".origin.meta.json"
    meta_path = os.path.join(outdir, meta_name)
    if os.path.exists(meta_path) and meta_path not in outputs:
        outputs.append(meta_path)
    return outputs, meta_path


def tool_figure_matlab(args):
    outdir = _need_abs(args.get("outdir"), "outdir")
    _assert_output_allowed(outdir, "outdir")
    os.makedirs(outdir, exist_ok=True)
    data = args.get("data")
    spec = args.get("spec")
    data = _need_exists(data, "data") if data else None
    spec = _need_exists(spec, "spec") if spec else None
    if not data and not spec:
        raise ToolError("data（CSV）与 spec（JSON）至少给一个")
    stem = args.get("stem")
    if stem is not None:
        stem = str(stem).strip()
        if not stem or any(ch in stem for ch in '/\\:*?"<>|'):
            raise ToolError("stem 不能为空且不能包含路径/非法字符")

    timeout_s = int(args.get("timeout_s") or 300)
    cmd = [_python_for("default"), MATLAB_SCRIPT]
    if spec:
        cmd += ["--spec", spec]
    else:
        cmd += ["--data", data]
        if args.get("type"):
            cmd += ["--type", args["type"]]
    pairs = [
        ("--x", "x"), ("--y", "y"), ("--xlabel", "xlabel"), ("--ylabel", "ylabel"), ("--title", "title"),
        ("--legend", "legend"), ("--outdir", "outdir"), ("--stem", "stem"), ("--formats", "formats"),
        ("--style", "style"), ("--venue", "venue"), ("--layout", "layout"),
        ("--width-cm", "width_cm"), ("--height-cm", "height_cm"), ("--xlim", "xlim"), ("--ylim", "ylim"),
        ("--error", "error"), ("--matrix-csv", "matrix_csv"), ("--xlabels", "xlabels"), ("--ylabels", "ylabels"),
        ("--matlab", "matlab"),
    ]
    for flag, key in pairs:
        v = args.get(key)
        if v is not None and v != "":
            if key == "outdir":
                v = outdir
            elif key == "matrix_csv":
                v = _need_exists(v, "matrix_csv")
            cmd += [flag, str(v)]
    if args.get("dpi") is not None:
        cmd += ["--dpi", str(int(args["dpi"]))]
    if args.get("bins") is not None:
        cmd += ["--bins", str(int(args["bins"]))]
    for flag in ("logx", "logy", "grid"):
        if args.get(flag):
            cmd.append("--" + flag)
    cmd += ["--timeout", str(timeout_s)]

    rc, out, err, elapsed = _run(cmd, timeout_s + 45)
    meta = _parse_json(out)
    if spec:
        stem_eff = stem or "figure"
    else:
        stem_eff = stem or os.path.splitext(os.path.basename(data))[0]
    outputs, meta_path = _figure_outputs(meta, outdir, stem_eff, "matlab")
    missing = [p for p in outputs if not os.path.exists(p)]
    ok = rc == 0 and not missing and (meta is not None)
    previews = []
    if ok and args.get("include_preview", True):
        png = None
        mo = meta.get("outputs") if isinstance(meta, dict) else None
        if isinstance(mo, dict) and isinstance(mo.get("png"), str):
            png = mo["png"]
        if png and os.path.exists(png):
            previews.append(png)
    msg = "MATLAB 出图%s（%.1fs，rc=%s）" % ("成功" if ok else "失败", elapsed, rc)
    if missing:
        msg += "；缺少输出：" + ", ".join(os.path.basename(p) for p in missing)
    payload = _payload(ok, outputs, msg, engine="matlab", elapsed_s=round(elapsed, 1), returncode=rc,
                       meta=meta, stderr_tail=_tail(err), stdout_tail=None if meta else _tail(out))
    return payload, previews


def tool_figure_origin(args):
    csv = _need_exists(args.get("csv"), "csv")
    outdir = _need_abs(args.get("outdir"), "outdir")
    _assert_output_allowed(outdir, "outdir")
    os.makedirs(outdir, exist_ok=True)
    stem = args.get("stem")
    if stem is not None:
        stem = str(stem).strip()
        if not stem or any(ch in stem for ch in '/\\:*?"<>|'):
            raise ToolError("stem 不能为空且不能包含路径/非法字符")
    timeout_s = int(args.get("timeout_s") or 240)
    cmd = [_python_for("origin"), ORIGIN_SCRIPT, "--csv", csv, "--outdir", outdir]
    pairs = [
        ("--type", "type"), ("--x", "x"), ("--y", "y"), ("--xlabel", "xlabel"), ("--ylabel", "ylabel"),
        ("--title", "title"), ("--legend", "legend"), ("--formats", "formats"), ("--style", "style"),
        ("--progid", "progid"), ("--xlim", "xlim"), ("--ylim", "ylim"), ("--line-width", "line_width"),
        ("--width-cm", "width_cm"), ("--height-cm", "height_cm"),
    ]
    for flag, key in pairs:
        v = args.get(key)
        if v is not None and v != "" and v != 0:
            cmd += [flag, str(v)]
    if stem:
        cmd += ["--stem", stem]
    for flag in ("logx", "logy", "no_legend", "grid"):
        if args.get(flag):
            cmd.append("--" + flag)

    rc, out, err, elapsed = _run(cmd, timeout_s)
    meta = _parse_json(out)
    stem_eff = stem or os.path.splitext(os.path.basename(csv))[0]
    outputs, meta_path = _figure_outputs(meta, outdir, stem_eff, "origin")
    missing = [p for p in outputs if not os.path.exists(p)]
    ok = rc == 0 and not missing and (meta is not None)
    previews = []
    if ok and args.get("include_preview", True):
        png = None
        mo = meta.get("outputs") if isinstance(meta, dict) else None
        if isinstance(mo, dict) and isinstance(mo.get("png"), str):
            png = mo["png"]
        if png and os.path.exists(png):
            previews.append(png)
    msg = "Origin 出图%s（%.1fs，rc=%s）" % ("成功" if ok else "失败", elapsed, rc)
    if missing:
        msg += "；缺少输出：" + ", ".join(os.path.basename(p) for p in missing)
    payload = _payload(ok, outputs, msg, engine="origin", elapsed_s=round(elapsed, 1), returncode=rc,
                       meta=meta, stderr_tail=_tail(err), stdout_tail=None if meta else _tail(out))
    return payload, previews


def tool_figure_similarity(args):
    ref = _need_exists(args.get("ref"), "ref")
    gen = _need_exists(args.get("gen"), "gen")
    out = args.get("out")
    cmd = [_python_for("default"), SIM_SCRIPT, "--ref", ref, "--gen", gen]
    if out:
        out = _need_abs(out, "out")
        _assert_output_allowed(out, "out")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        cmd += ["--out", out]
    rc, stdout, err, elapsed = _run(cmd, 120)
    metrics = _parse_json(stdout)
    ok = rc == 0 and isinstance(metrics, dict)
    outputs = [out] if out and os.path.exists(out) else []
    msg = "相似度计算%s（%.1fs，rc=%s）" % ("成功" if ok else "失败", elapsed, rc)
    payload = _payload(ok, outputs, msg, engine="similarity", elapsed_s=round(elapsed, 1),
                       returncode=rc, metrics=metrics, stderr_tail=_tail(err),
                       stdout_tail=None if metrics is not None else _tail(stdout))
    return payload, []


def tool_docx(args):
    src = _need_exists(args.get("input"), "input")
    out = _need_abs(args.get("output"), "output")
    _assert_output_allowed(out, "output")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    preset = args.get("preset") or "zh-journal"
    presets = args.get("presets")
    if presets:
        presets = _need_exists(presets, "presets")
    else:
        presets = os.path.join(ROOT, "specs", "format_presets.json")
    cmd = [_python_for("docx"), DOCX_SCRIPT, "--input", src, "--output", out,
           "--preset", preset, "--presets", presets]
    rc, stdout, err, elapsed = _run(cmd, 180)
    exists = os.path.exists(out)
    ok = rc == 0 and exists
    msg = "论文 docx 生成%s（%.1fs，rc=%s）" % ("成功" if ok else "失败", elapsed, rc)
    payload = _payload(ok, [out] if exists else [], msg, engine="docx", elapsed_s=round(elapsed, 1),
                       returncode=rc, stderr_tail=_tail(err), stdout_tail=_tail(stdout))
    return payload, []


HANDLERS = {
    "academic_engines_status": tool_engines_status,
    "academic_figure_matlab": tool_figure_matlab,
    "academic_figure_origin": tool_figure_origin,
    "academic_figure_similarity": tool_figure_similarity,
    "academic_docx": tool_docx,
}


# -------------------------------------------------------------------- server

def _mcp_call_result(payload, preview_paths, is_error):
    content = [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=1)}]
    for p in preview_paths or []:
        try:
            content.append(_image_content(p))
        except Exception as e:  # pragma: no cover
            content.append({"type": "text", "text": "preview failed: %s" % e})
    res = {"content": content, "structuredContent": payload}
    if is_error:
        res["isError"] = True
    return res


def _call_tool(name, arguments):
    handler = HANDLERS.get(name)
    if handler is None:
        return _mcp_call_result(_payload(False, [], "unknown tool: %s" % name), [], True)
    if not isinstance(arguments, dict):
        return _mcp_call_result(_payload(False, [], "arguments must be an object"), [], True)
    try:
        payload, previews = handler(arguments)
    except ToolError as e:
        return _mcp_call_result(_payload(False, [], str(e)), [], True)
    except Exception as e:
        return _mcp_call_result(_payload(False, [], "%s: %s" % (type(e).__name__, e)), [], True)
    is_error = not bool(payload.get("ok"))
    return _mcp_call_result(payload, previews, is_error)


def _write(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _handle(msg):
    if not isinstance(msg, dict):
        return None
    method = msg.get("method")
    mid = msg.get("id")
    if method is None:
        return None
    if "id" not in msg:
        return None  # notification: no response
    params = msg.get("params") if isinstance(msg.get("params"), dict) else {}

    if method == "initialize":
        requested = params.get("protocolVersion")
        # Advertise only versions this server actually implements; a client
        # asking for a newer revision (e.g. 2026-07-28) falls back to this one.
        known = {"2024-11-05", "2025-03-26", "2025-06-18"}
        version = requested if requested in known else PROTOCOL_VERSION
        result = {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": INSTRUCTIONS,
        }
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments")
        if arguments is None:
            arguments = {}
        return {"jsonrpc": "2.0", "id": mid, "result": _call_tool(name, arguments)}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "Method not found: %s" % method}}


def main():
    try:
        sys.stdin.reconfigure(encoding="utf-8")
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            continue
        resp = _handle(msg)
        if resp is not None:
            _write(resp)


if __name__ == "__main__":
    main()
