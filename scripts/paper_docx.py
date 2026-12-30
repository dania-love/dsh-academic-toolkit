#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
paper_docx.py — 样式驱动的中文/英文论文 docx 生成器（python-docx 1.2.0）

设计目标（「人改不崩」）：
  * 所有段落格式来自命名段落样式：正文、标题1/2/3、摘要、关键词、图题、表题、参考文献…
    （word/styles.xml 里定义；段落只用 pStyle，不写直接字体/字号/间距/缩进）。
  * 页面：A4（zh-journal）或 letter（ieee-tran）、页边距来自
    <包根>/specs/format_presets.json。
  * 分节双栏：第 1 节单栏（题名/作者/摘要/关键词），连续分节符后的第 2 节双栏正文。
  * 标题编号：numbering.xml 多级列表绑定到 标题1/2/3 样式的 numPr（不是手打「1.」「1.1」）。
  * 图表题注：SEQ 域编号（图1/表1 或 Fig./TABLE），正文 [[fig:label]] / [[tab:label]]
    处插入 REF 域（书签交叉引用）。题注编号/引用初值已缓存，可在 Word/WPS 中 F9 更新。
  * 三线表：tblBorders 顶/底 1.5pt、表头行单元格下边框 0.5pt、左右/内部竖线/内部横线 nil。
  * 图片居中（段落样式「图片」），图题在图下；表题在表上。

输入 JSON 结构（支持章节树；blocks 内可放 paragraph / figure / table）：
{
  "language": "zh",
  "title": "论文题名",
  "authors": ["作者甲", "作者乙"],
  "affiliations": ["单位，城市 邮编"],
  "corresponding": "通信作者：name@example.com",           // 可选
  "abstract": "摘要正文……",
  "keywords": ["关键词1", "关键词2", "关键词3"],
  "abstract_en": "English abstract ...",                    // 可选
  "keywords_en": ["keyword1", "keyword2"],                  // 可选
  "sections": [
    {"title": "引言", "paragraphs": ["正文段落……（可含 [[fig:arch]]、[[tab:res]]）"],
     "children": [
       {"title": "研究背景", "paragraphs": ["……"], "children": [
          {"title": "问题定义", "paragraphs": ["……"]}
       ]}
     ]},
    {"title": "方法", "blocks": [
       {"type": "figure", "path": "sample_fig.png", "caption": "示例图", "label": "arch", "width_pt": 200}
    ]},
    {"title": "实验", "blocks": [
       {"type": "table", "caption": "示例表", "label": "res",
        "header": ["方法", "准确率", "召回率"], "rows": [["基线", "0.80", "0.78"], ["本文", "0.86", "0.84"]]}
    ]}
  ],
  "references": ["[1] ……", "[2] ……"],
  "references_title": "参考文献"
}
（也可用平铺 section 的 "level": 1/2/3 字段，或每节用 "blocks": [{"type":"paragraph","text":"…"}]；
 图片路径相对 JSON 文件目录或绝对路径。）

CLI:
  python.exe paper_docx.py --input sample-zh.json --output sample-zh.docx --preset zh-journal
API:
  from paper_docx import build_document
  build_document(data, out_path, preset="zh-journal", base_dir=None, preset_path=None)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from copy import deepcopy

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PRESETS = os.path.join(_ROOT_DIR, "specs", "format_presets.json")

PARA_STYLE_NAMES = [
    "题名", "作者", "单位", "英文摘要", "英文关键词", "摘要", "关键词",
    "正文", "标题1", "标题2", "标题3", "图片", "图题", "表题",
    "表格文字", "参考文献标题", "参考文献", "页脚", "分节符",
]
CHAR_STYLE_NAMES = ["摘要标签", "关键词标签", "资料标签", "表格表头"]

# 每个样式一个稳定 ASCII styleId（Word 兼容），显示名仍是中文
STYLE_IDS = {
    "题名": "PaperTitle", "作者": "PaperAuthor", "单位": "PaperAffiliation",
    "摘要": "PaperAbstract", "关键词": "PaperKeywords",
    "英文摘要": "PaperAbstractEn", "英文关键词": "PaperKeywordsEn",
    "正文": "PaperBody", "标题1": "PaperHeading1", "标题2": "PaperHeading2",
    "标题3": "PaperHeading3", "图片": "PaperFigureImage",
    "图题": "PaperCaptionFigure", "表题": "PaperCaptionTable",
    "表格文字": "PaperTableText", "参考文献标题": "PaperRefTitle",
    "参考文献": "PaperReference", "页脚": "PaperFooter", "分节符": "PaperSectionBreak",
    "摘要标签": "PaperAbstractLabel", "关键词标签": "PaperKeywordsLabel",
    "资料标签": "PaperDataLabel", "表格表头": "PaperTableHeader",
}


# ---------------------------------------------------------------------------
# 预设读取与配置
# ---------------------------------------------------------------------------
def _pget(params, *keys):
    """取 preset 参数叶的 value（params[sec][key...]['value']）。"""
    cur = params
    for k in keys:
        cur = cur[k]
    if isinstance(cur, dict) and "value" in cur:
        return cur["value"]
    return cur


def _font_token(value, default):
    """从预设的人类可读字体串里取实际字体名（SimSun/SimHei/KaiTi/FangSong/Times New Roman）。"""
    if not value:
        return default
    s = str(value)
    for name in ["SimSun", "SimHei", "KaiTi", "FangSong", "Microsoft YaHei", "Times New Roman", "Arial", "Helvetica"]:
        if name.lower() in s.lower():
            return name
    if "宋体" in s:
        return "SimSun"
    if "黑体" in s:
        return "SimHei"
    if "楷体" in s:
        return "KaiTi"
    if "仿宋" in s:
        return "FangSong"
    return default


def load_preset(preset_name="zh-journal", preset_path=DEFAULT_PRESETS):
    with open(preset_path, "r", encoding="utf-8") as fh:
        doc = json.load(fh)
    if preset_name not in doc["presets"]:
        raise KeyError("preset not found: %s (available: %s)" % (preset_name, list(doc["presets"])))
    return doc["presets"][preset_name]["parameters"]


def _build_config(preset_name, params, preset_path):
    """把 preset 的 value 归一化成生成器用的配置字典。"""
    p = params
    cfg = {"preset": preset_name, "preset_path": preset_path}
    is_zh = (preset_name == "zh-journal")
    cfg["lang"] = "zh" if is_zh else "en"

    # 页面
    page = _pget(p, "page", "size")
    cfg["page_w_pt"] = float(page.get("width_pt", 595.28))
    cfg["page_h_pt"] = float(page.get("height_pt", 841.89))
    mg = _pget(p, "page", "margins")
    cfg["margin_pt"] = {
        "left": float(mg.get("left_pt", 56.7)),
        "right": float(mg.get("right_pt", 56.7)),
        "top": float(mg.get("top_pt", 64.5)),
        "bottom": float(mg.get("bottom_pt", 56.7)),
    }
    cfg["columns_body"] = int(_pget(p, "columns", "body"))
    cfg["columns_front"] = int(_pget(p, "columns", "front_matter"))
    cfg["column_gap_pt"] = float(_pget(p, "columns", "column_gap_pt"))

    # 正文
    body = p["body"]
    _bf = body.get("font_cjk") or body.get("font") or {}
    _bf_val = _bf.get("value") if isinstance(_bf, dict) and "value" in _bf else _bf
    cfg["body_font_cjk"] = _font_token(_bf_val, "SimSun")
    _bl = body.get("font_latin") or {}
    _bl_val = _bl.get("value") if isinstance(_bl, dict) and "value" in _bl else _bl
    cfg["body_font_latin"] = _font_token(_bl_val, "Times New Roman")
    cfg["body_size_pt"] = float(body["size_pt"]["value"])
    ls = body["line_spacing"]["value"]
    cfg["body_line_pt"] = float(ls.get("pt", 15.9) if isinstance(ls, dict) else ls)
    ind = body["first_line_indent"]["value"]
    cfg["body_indent_pt"] = float(ind.get("pt", 21.0) if isinstance(ind, dict) else ind)
    _ba = body.get("align")
    cfg["body_align"] = str(_ba["value"] if isinstance(_ba, dict) and "value" in _ba else (_ba or "justify"))

    # 题名/作者/单位
    def _opt_val(node, key):
        v = node.get(key)
        if isinstance(v, dict) and "value" in v:
            return v["value"]
        return v
    cfg["title_size_pt"] = float(_pget(p, "title", "size_pt"))
    _title_font = _opt_val(p["title"], "font_cjk") or _opt_val(p["title"], "font") or ("SimHei" if is_zh else "Times New Roman")
    cfg["title_font_cjk"] = _font_token(_title_font, "SimHei" if is_zh else "Times New Roman")
    cfg["title_align"] = str(_pget(p, "title", "align")) if "align" in p["title"] else "center"
    cfg["authors_size_pt"] = float(_pget(p, "authors", "size_pt"))
    _auth_font = _opt_val(p["authors"], "font_cjk") or _opt_val(p["authors"], "font") or ("KaiTi" if is_zh else "SimSun")
    cfg["authors_font_cjk"] = _font_token(_auth_font, "KaiTi" if is_zh else "SimSun")
    if "affiliation" in p:
        _aff_sz = _opt_val(p["affiliation"], "size_pt")
        cfg["aff_size_pt"] = float(_aff_sz) if isinstance(_aff_sz, (int, float)) else 9.0
        _aff_font = _opt_val(p["affiliation"], "font_cjk") or _opt_val(p["affiliation"], "font") or "SimSun"
        cfg["aff_font_cjk"] = _font_token(_aff_font, "SimSun")
    else:
        cfg["aff_size_pt"] = 9.0
        cfg["aff_font_cjk"] = "SimSun"

    # 摘要/关键词
    cfg["abs_size_pt"] = float(_pget(p, "abstract", "size_pt"))
    cfg["abs_label"] = "摘要：" if is_zh else "Abstract—"
    cfg["kw_size_pt"] = float(_pget(p, "keywords", "size_pt"))
    cfg["kw_label"] = "关键词：" if is_zh else "Index Terms—"
    cfg["kw_sep"] = "；" if is_zh else ", "
    cfg["abs_font_cjk"] = "FangSong" if is_zh else "SimSun"

    # 标题
    cfg["head_size"] = {}
    cfg["head_font_cjk"] = "SimHei" if is_zh else "Times New Roman"
    for lv, key in [(1, "level1"), (2, "level2"), (3, "level3")]:
        if is_zh:
            hnode = p["headings"][key]["value"]
            cfg["head_size"][lv] = float(hnode.get("size_pt", 12.0 if lv == 1 else 10.5))
        else:
            cfg["head_size"][lv] = 10.0
    cfg["head_numbering"] = [
        {"numFmt": "decimal", "lvlText": "%1"},
        {"numFmt": "decimal", "lvlText": "%1.%2"},
        {"numFmt": "decimal", "lvlText": "%1.%2.%3"},
    ]
    if not is_zh:
        cfg["head_numbering"] = [
            {"numFmt": "upperRoman", "lvlText": "%1."},
            {"numFmt": "upperLetter", "lvlText": "%2."},
            {"numFmt": "decimal", "lvlText": "%3)"},
        ]
        cfg["head_font_latin"] = "Times New Roman"
    else:
        cfg["head_font_latin"] = "Times New Roman"

    # 图表题注
    cfg["fig_caption_size_pt"] = float(_pget(p, "captions", "figure", "size_pt"))
    cfg["tab_caption_size_pt"] = float(_pget(p, "captions", "table", "size_pt"))
    cfg["fig_label"] = "图" if is_zh else "Fig. "
    cfg["tab_label"] = "表" if is_zh else "TABLE "
    cfg["fig_label_sep"] = " " if is_zh else ". "
    cfg["tab_label_sep"] = " " if is_zh else " "
    cfg["caption_font_cjk"] = "SimHei" if is_zh else "Times New Roman"

    # 参考文献
    cfg["ref_size_pt"] = float(_pget(p, "references", "entry_size_pt"))
    cfg["ref_font_cjk"] = "SimSun" if is_zh else "SimSun"
    cfg["ref_font_latin"] = "Times New Roman"
    cfg["refs_title"] = "参考文献" if is_zh else "REFERENCES"

    # 三线表线宽
    cfg["table_top_pt"] = 1.5
    cfg["table_header_pt"] = 0.5
    cfg["table_bottom_pt"] = 1.5
    return cfg


# ---------------------------------------------------------------------------
# XML 辅助
# ---------------------------------------------------------------------------
def _make_el(tag, **attrs):
    el = OxmlElement(tag)
    for k, v in attrs.items():
        el.set(qn("w:" + k), str(v))
    return el


def _set_style_east_asia(style, font_name):
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:eastAsia"), font_name)
    # 西文字体已由 style.font.name 设置；补 cs 以兼容
    rFonts.set(qn("w:cs"), rFonts.get(qn("w:ascii"), font_name))


def _set_exact_line(style, line_pt):
    pf = style.paragraph_format
    pf.line_spacing = Pt(line_pt)
    pPr = style.element.get_or_add_pPr()
    sp = pPr.find(qn("w:spacing"))
    if sp is not None:
        sp.set(qn("w:lineRule"), "exact")
        sp.set(qn("w:line"), str(int(round(line_pt * 20))))


def _set_chars_indent(style, first_line_pt=None, font_size_pt=10.5, hanging_pt=None):
    pf = style.paragraph_format
    pPr = style.element.get_or_add_pPr()
    if hanging_pt is not None:
        pf.left_indent = Pt(hanging_pt)
        pf.first_line_indent = Pt(-hanging_pt)
        ind = pPr.find(qn("w:ind"))
        if ind is not None:
            ind.set(qn("w:hangingChars"), str(int(round(hanging_pt / font_size_pt * 100))))
        return
    if first_line_pt is not None:
        pf.first_line_indent = Pt(first_line_pt)
        ind = pPr.find(qn("w:ind"))
        if ind is not None:
            ind.set(qn("w:firstLine"), str(int(round(first_line_pt * 20))))
            ind.set(qn("w:firstLineChars"), str(int(round(first_line_pt / font_size_pt * 100))))


def _add_numpr_to_pPr(pPr, num_id, ilvl):
    numPr = OxmlElement("w:numPr")
    ilvl_el = _make_el("w:ilvl", val=ilvl)
    numid_el = _make_el("w:numId", val=num_id)
    numPr.append(ilvl_el)
    numPr.append(numid_el)
    successors = [
        "w:suppressLineNumbers", "w:pBdr", "w:shd", "w:tabs", "w:suppressAutoHyphens",
        "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct",
        "w:autoSpaceDE", "w:autoSpaceDN", "w:bidi", "w:adjustRightInd",
        "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
        "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection",
        "w:textAlignment", "w:textboxTightWrap", "w:outlineLvl", "w:divId",
        "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
    ]
    pPr.insert_element_before(numPr, *successors)


def _add_outline_lvl(pPr, val):
    el = _make_el("w:outlineLvl", val=val)
    successors = ["w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange"]
    pPr.insert_element_before(el, *successors)


def _add_bookmark(paragraph, name, bid):
    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bid))
    start.set(qn("w:name"), name)
    paragraph._p.append(start)


def _end_bookmark(paragraph, bid):
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bid))
    paragraph._p.append(end)


def _add_field(paragraph, instruction, cached_text):
    """复杂域（begin/instrText/separate/result/end）；所有 run 不带直接 rPr，继承段落样式。"""
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r1._r.append(fc)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    it.text = instruction
    r2._r.append(it)
    r3 = paragraph.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate"); r3._r.append(fc)
    paragraph.add_run(cached_text)
    r5 = paragraph.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end"); r5._r.append(fc)


def _to_roman(n):
    vals = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
            (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = []
    for v, s in vals:
        while n >= v:
            out.append(s); n -= v
    return "".join(out)


def _to_letter(n):
    return chr(ord("A") + (n - 1) % 26)


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------
class PaperDocxBuilder:
    def __init__(self, preset="zh-journal", preset_path=DEFAULT_PRESETS, base_dir=None):
        self.preset = preset
        self.preset_path = preset_path
        self.base_dir = base_dir
        params = load_preset(preset, preset_path)
        self.params = params
        self.cfg = _build_config(preset, params, preset_path)
        self.doc = Document()
        self.styles = {}
        self._bm_id = 100
        self._refs = {}          # "fig:label"/"tab:label" -> {no, bookmark}
        self._counters = {"Figure": 0, "Table": 0}
        self._num_id = None
        self._setup_section_stage1()
        self._create_numbering()
        self._create_styles()
        self._setup_footer(self.doc.sections[0])
        self._set_core_props()

    # ---- 页面/节 ----
    def _apply_page(self, sec):
        from docx.shared import Pt
        sec.page_width = Pt(self.cfg["page_w_pt"])
        sec.page_height = Pt(self.cfg["page_h_pt"])
        m = self.cfg["margin_pt"]
        sec.left_margin = Pt(m["left"])
        sec.right_margin = Pt(m["right"])
        sec.top_margin = Pt(m["top"])
        sec.bottom_margin = Pt(m["bottom"])

    def _set_cols(self, sec, num, space_pt):
        sectPr = sec._sectPr
        cols = sectPr.find(qn("w:cols"))
        if cols is None:
            cols = OxmlElement("w:cols")
            successors = ["w:formProt", "w:vAlign", "w:noEndnote", "w:titlePg",
                          "w:textDirection", "w:bidi", "w:rtlGutter", "w:docGrid",
                          "w:printerSettings", "w:sectPrChange"]
            sectPr.insert_element_before(cols, *successors)
        cols.set(qn("w:num"), str(int(num)))
        cols.set(qn("w:space"), str(int(round(space_pt * 20))))
        cols.set(qn("w:equalWidth"), "1")

    def _setup_section_stage1(self):
        sec = self.doc.sections[0]
        self._apply_page(sec)
        self._set_cols(sec, self.cfg["columns_front"], self.cfg["column_gap_pt"])

    def _setup_footer(self, sec):
        sec.footer.is_linked_to_previous = False
        footer = sec.footer
        p = footer.paragraphs[0]
        p.style = self.styles["页脚"]
        _add_field(p, " PAGE ", "1")

    # ---- 编号（多级列表）----
    def _create_numbering(self):
        numbering = self.doc.part.numbering_part.element
        existing_abs = [int(e.get(qn("w:abstractNumId"))) for e in numbering.findall(qn("w:abstractNum"))]
        existing_num = [int(e.get(qn("w:numId"))) for e in numbering.findall(qn("w:num"))]
        abs_id = (max(existing_abs) + 1) if existing_abs else 0
        num_id = (max(existing_num) + 1) if existing_num else 1

        abs_el = OxmlElement("w:abstractNum")
        abs_el.set(qn("w:abstractNumId"), str(abs_id))
        mlt = _make_el("w:multiLevelType", val="multilevel")
        abs_el.append(mlt)
        for ilvl, spec in enumerate(self.cfg["head_numbering"]):
            lvl = OxmlElement("w:lvl")
            lvl.set(qn("w:ilvl"), str(ilvl))
            start = _make_el("w:start", val=1)
            fmt = _make_el("w:numFmt", val=spec["numFmt"])
            suff = _make_el("w:suff", val="space")
            txt = _make_el("w:lvlText", val=spec["lvlText"])
            jc = _make_el("w:lvlJc", val="left")
            pPr = OxmlElement("w:pPr")
            ind = _make_el("w:ind", left=0, firstLine=0)
            pPr.append(ind)
            for child in [start, fmt, suff, txt, jc, pPr]:
                lvl.append(child)
            abs_el.append(lvl)
        # abstractNum 必须排在 num 之前
        nums = numbering.findall(qn("w:num"))
        if nums:
            numbering.insert(list(numbering).index(nums[0]), abs_el)
        else:
            numbering.append(abs_el)
        num_el = OxmlElement("w:num")
        num_el.set(qn("w:numId"), str(num_id))
        ab = OxmlElement("w:abstractNumId")
        ab.set(qn("w:val"), str(abs_id))
        num_el.append(ab)
        numbering.append(num_el)
        self._num_id = num_id

    # ---- 样式 ----
    def _add_par_style(self, name, style_id, *, latin="Times New Roman", east="SimSun",
                       size_pt=10.5, bold=False, italic=False, align=None,
                       line_pt=None, before_pt=0, after_pt=0,
                       first_line_pt=None, hanging_pt=None, keep_next=False,
                       keep_together=True, num_ilvl=None, outline_lvl=None,
                       space_ratio_chars=False):
        st = self.doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = self.doc.styles["Normal"]
        st.element.set(qn("w:styleId"), style_id)
        st.font.name = latin
        st.font.size = Pt(size_pt)
        if bold:
            st.font.bold = True
        if italic:
            st.font.italic = True
        _set_style_east_asia(st, east)
        pf = st.paragraph_format
        if align is not None:
            pf.alignment = align
        if before_pt or after_pt:
            pf.space_before = Pt(before_pt)
            pf.space_after = Pt(after_pt)
        else:
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
        pf.keep_with_next = bool(keep_next)
        pf.keep_together = bool(keep_together)
        if line_pt is not None:
            _set_exact_line(st, line_pt)
        if hanging_pt is not None:
            _set_chars_indent(st, font_size_pt=size_pt, hanging_pt=hanging_pt)
        elif first_line_pt is not None:
            _set_chars_indent(st, first_line_pt=first_line_pt, font_size_pt=size_pt)
        pPr = st.element.get_or_add_pPr()
        if num_ilvl is not None:
            _add_numpr_to_pPr(pPr, self._num_id, num_ilvl)
        if outline_lvl is not None:
            _add_outline_lvl(pPr, outline_lvl)
        self.styles[name] = st
        return st

    def _add_char_style(self, name, style_id, *, latin="Times New Roman", east="SimHei", bold=False):
        st = self.doc.styles.add_style(name, WD_STYLE_TYPE.CHARACTER)
        st.element.set(qn("w:styleId"), style_id)
        st.font.name = latin
        if bold:
            st.font.bold = True
        _set_style_east_asia(st, east)
        self.styles[name] = st
        return st

    def _create_styles(self):
        c = self.cfg
        # Normal：兜底样式，和正文一致（用户新建段落也不会歪）
        try:
            normal = self.doc.styles["Normal"]
            normal.font.name = c["body_font_latin"]
            normal.font.size = Pt(c["body_size_pt"])
            _set_style_east_asia(normal, c["body_font_cjk"])
            npf = normal.paragraph_format
            npf.space_before = Pt(0); npf.space_after = Pt(0)
            npf.line_spacing = Pt(c["body_line_pt"])
            nsp = normal.element.get_or_add_pPr().find(qn("w:spacing"))
            if nsp is not None:
                nsp.set(qn("w:lineRule"), "exact")
                nsp.set(qn("w:line"), str(int(round(c["body_line_pt"] * 20))))
        except Exception:
            pass

        align_title = WD_ALIGN_PARAGRAPH.CENTER if str(c.get("title_align", "center")).lower() == "center" else WD_ALIGN_PARAGRAPH.LEFT

        self._add_par_style("题名", STYLE_IDS["题名"], latin=c["body_font_latin"], east=c["title_font_cjk"],
                            size_pt=c["title_size_pt"], align=align_title, line_pt=c["title_size_pt"] * 1.2,
                            before_pt=0, after_pt=12, keep_next=True)
        self._add_par_style("作者", STYLE_IDS["作者"], latin=c["body_font_latin"], east=c["authors_font_cjk"],
                            size_pt=c["authors_size_pt"], align=WD_ALIGN_PARAGRAPH.CENTER,
                            line_pt=c["authors_size_pt"] * 1.2, before_pt=0, after_pt=4, keep_next=True)
        self._add_par_style("单位", STYLE_IDS["单位"], latin=c["body_font_latin"], east=c["aff_font_cjk"],
                            size_pt=c["aff_size_pt"], align=WD_ALIGN_PARAGRAPH.CENTER,
                            line_pt=c["aff_size_pt"] * 1.3, before_pt=0, after_pt=6, keep_next=False)

        # 正文
        body_align = WD_ALIGN_PARAGRAPH.JUSTIFY
        self._add_par_style("正文", STYLE_IDS["正文"], latin=c["body_font_latin"], east=c["body_font_cjk"],
                            size_pt=c["body_size_pt"], align=body_align,
                            line_pt=c["body_line_pt"], after_pt=0,
                            first_line_pt=c["body_indent_pt"])

        # 摘要 / 关键词 / 英文摘要 / 英文关键词
        for nm, sid, size, east, lbl in [
            ("摘要", STYLE_IDS["摘要"], c["abs_size_pt"], c["abs_font_cjk"], c["abs_label"]),
            ("关键词", STYLE_IDS["关键词"], c["kw_size_pt"], c["abs_font_cjk"], c["kw_label"]),
        ]:
            self._add_par_style(nm, sid, latin=c["body_font_latin"], east=east, size_pt=size,
                                align=WD_ALIGN_PARAGRAPH.JUSTIFY, line_pt=size * 1.45,
                                before_pt=2, after_pt=2, keep_next=False)
        self._add_par_style("英文摘要", STYLE_IDS["英文摘要"], latin="Times New Roman", east="Times New Roman",
                            size_pt=c["abs_size_pt"], align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                            line_pt=c["abs_size_pt"] * 1.45, before_pt=2, after_pt=2)
        self._add_par_style("英文关键词", STYLE_IDS["英文关键词"], latin="Times New Roman", east="Times New Roman",
                            size_pt=c["kw_size_pt"], align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                            line_pt=c["kw_size_pt"] * 1.45, before_pt=2, after_pt=2)

        # 标题 1/2/3（编号绑定到样式）
        for lv, nm in [(1, "标题1"), (2, "标题2"), (3, "标题3")]:
            align = WD_ALIGN_PARAGRAPH.LEFT
            self._add_par_style(nm, STYLE_IDS[nm],
                                latin=c["head_font_latin"], east=c["head_font_cjk"],
                                size_pt=c["head_size"][lv],
                                bold=(lv == 1 and c["lang"] == "en"),
                                italic=(c["lang"] == "en" and lv >= 2),
                                align=align,
                                line_pt=c["head_size"][lv] * 1.3,
                                before_pt=10 if lv == 1 else 6,
                                after_pt=4,
                                keep_next=True,
                                num_ilvl=lv - 1, outline_lvl=lv - 1)

        # 图片/图题/表题/表格文字
        self._add_par_style("图片", STYLE_IDS["图片"], latin=c["body_font_latin"], east=c["body_font_cjk"],
                            size_pt=c["body_size_pt"], align=WD_ALIGN_PARAGRAPH.CENTER,
                            line_pt=12, before_pt=6, after_pt=2, keep_next=True)
        self._add_par_style("图题", STYLE_IDS["图题"], latin=c["body_font_latin"], east=c["caption_font_cjk"],
                            size_pt=c["fig_caption_size_pt"], align=WD_ALIGN_PARAGRAPH.CENTER,
                            line_pt=c["fig_caption_size_pt"] * 1.35, before_pt=0, after_pt=6)
        self._add_par_style("表题", STYLE_IDS["表题"], latin=c["body_font_latin"], east=c["caption_font_cjk"],
                            size_pt=c["tab_caption_size_pt"], align=WD_ALIGN_PARAGRAPH.CENTER,
                            line_pt=c["tab_caption_size_pt"] * 1.35, before_pt=6, after_pt=3, keep_next=True)
        self._add_par_style("表格文字", STYLE_IDS["表格文字"], latin=c["body_font_latin"], east=c["body_font_cjk"],
                            size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, line_pt=12, before_pt=0, after_pt=0)

        # 参考文献
        self._add_par_style("参考文献标题", STYLE_IDS["参考文献标题"], latin=c["body_font_latin"], east=c["title_font_cjk"],
                            size_pt=c["head_size"][1], align=WD_ALIGN_PARAGRAPH.LEFT,
                            line_pt=c["head_size"][1] * 1.3, before_pt=10, after_pt=4, keep_next=True)
        self._add_par_style("参考文献", STYLE_IDS["参考文献"], latin=c["ref_font_latin"], east=c["ref_font_cjk"],
                            size_pt=c["ref_size_pt"], align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                            line_pt=c["ref_size_pt"] * 1.45, hanging_pt=c["ref_size_pt"] * 2.0,
                            before_pt=0, after_pt=0)

        # 页脚 / 分节符
        self._add_par_style("页脚", STYLE_IDS["页脚"], latin=c["body_font_latin"], east="SimSun",
                            size_pt=9.0, align=WD_ALIGN_PARAGRAPH.CENTER, line_pt=11, before_pt=0, after_pt=0)
        self._add_par_style("分节符", STYLE_IDS["分节符"], latin=c["body_font_latin"], east=c["body_font_cjk"],
                            size_pt=1.0, align=WD_ALIGN_PARAGRAPH.LEFT, line_pt=1.0, before_pt=0, after_pt=0)

        # 字符样式
        self._add_char_style("摘要标签", STYLE_IDS["摘要标签"], latin=c["body_font_latin"], east=c["caption_font_cjk"])
        self._add_char_style("关键词标签", STYLE_IDS["关键词标签"], latin=c["body_font_latin"], east=c["caption_font_cjk"])
        self._add_char_style("资料标签", STYLE_IDS["资料标签"], latin=c["body_font_latin"], east=c["caption_font_cjk"])
        self._add_char_style("表格表头", STYLE_IDS["表格表头"], latin=c["body_font_latin"], east=c["caption_font_cjk"], bold=True)

    def _set_core_props(self):
        cp = self.doc.core_properties
        cp.title = "Paper"
        cp.author = "paper_docx.py"
        cp.comments = "generated by paper_docx.py (style-driven docx)"

    # ---- 引用与预扫描 ----
    def _sanitize(self, s):
        s = re.sub(r"[^A-Za-z0-9_]", "", s or "")
        return s[:30]

    def _prescan(self, data):
        """给 figure/table 预分配编号与书签，供正文 REF 使用。"""
        figs = []
        tabs = []

        def walk_sections(sections, depth=1):
            for sec in sections or []:
                for b in sec.get("blocks", []) or []:
                    t = b.get("type")
                    if t == "figure":
                        figs.append(b)
                    elif t == "table":
                        tabs.append(b)
                walk_sections(sec.get("children", []), depth + 1)

        walk_sections(data.get("sections", []))
        self._figs = figs
        self._tabs = tabs
        for i, b in enumerate(figs, 1):
            label = b.get("label") or ("auto%d" % i)
            tag = self._sanitize(label)
            bm = "fig_%s" % (tag if tag else "auto%d" % i)
            # 保证书签唯一
            while any(v["bookmark"] == bm for v in self._refs.values()):
                bm += "_x"
            b["_no"] = i
            b["_bookmark"] = bm
            self._refs["fig:%s" % label] = {"no": i, "bookmark": bm, "kind": "fig"}
        for i, b in enumerate(tabs, 1):
            label = b.get("label") or ("auto%d" % i)
            tag = self._sanitize(label)
            bm = "tab_%s" % (tag if tag else "auto%d" % i)
            while any(v["bookmark"] == bm for v in self._refs.values()):
                bm += "_x"
            b["_no"] = i
            b["_bookmark"] = bm
            self._refs["tab:%s" % label] = {"no": i, "bookmark": bm, "kind": "tab"}

    def _add_text_runs(self, p, text):
        """写入文本；把 [[fig:label]] / [[tab:label]] 转成 REF 域，其余为普通 run（无直接格式）。"""
        if text is None:
            return
        text = str(text)
        parts = re.split(r"(\[\[(?:fig|tab):[^\]]+\]\])", text)
        for part in parts:
            if not part:
                continue
            m = re.fullmatch(r"\[\[(fig|tab):([^\]]+)\]\]", part)
            if m:
                key = "%s:%s" % (m.group(1), m.group(2))
                info = self._refs.get(key)
                if info:
                    _add_field(p, " REF %s \\h " % info["bookmark"], str(info["no"]))
                else:
                    p.add_run(part)
            else:
                p.add_run(part)

    # ---- 内容块 ----
    def _para(self, text, style_name, with_refs=True):
        p = self.doc.add_paragraph(style=self.styles[style_name])
        if with_refs:
            self._add_text_runs(p, text)
        else:
            p.add_run(str(text))
        return p

    def _labeled_para(self, label, content, style_name, label_char_style, size=None):
        p = self.doc.add_paragraph(style=self.styles[style_name])
        r = p.add_run(label)
        r.style = self.styles[label_char_style]
        self._add_text_runs(p, content)
        return p

    def _add_front_matter(self, data):
        c = self.cfg
        p = self._para(data.get("title", ""), "题名")
        authors = data.get("authors") or []
        if authors:
            self._para("，".join(authors) if c["lang"] == "zh" else ", ".join(authors), "作者")
        affs = data.get("affiliations") or []
        for a in affs:
            self._para(a, "单位")
        if data.get("corresponding"):
            self._para(data["corresponding"], "单位")
        if data.get("abstract"):
            self._labeled_para(c["abs_label"], data["abstract"], "摘要", "摘要标签")
        kws = data.get("keywords") or []
        if kws:
            self._labeled_para(c["kw_label"], c["kw_sep"].join(kws), "关键词", "关键词标签")
        if data.get("abstract_en"):
            p = self.doc.add_paragraph(style=self.styles["英文摘要"])
            r = p.add_run("Abstract—")
            r.style = self.styles["资料标签"]
            p.add_run(data["abstract_en"])
        if data.get("keywords_en"):
            p = self.doc.add_paragraph(style=self.styles["英文关键词"])
            r = p.add_run("Index Terms—")
            r.style = self.styles["资料标签"]
            p.add_run(", ".join(data["keywords_en"]))

    def _start_body_section(self):
        sec = self.doc.add_section(WD_SECTION.CONTINUOUS)
        # add_section 会在正文末尾放一个含 sectPr 的空段落；设为极小的「分节符」样式
        last_p = self.doc.paragraphs[-1]
        last_p.style = self.styles["分节符"]
        self._apply_page(sec)
        self._set_cols(sec, self.cfg["columns_body"], self.cfg["column_gap_pt"])
        self._setup_footer(sec)
        self.body_section = sec

    def _add_figure(self, block):
        c = self.cfg
        path = block.get("path", "")
        if path and not os.path.isabs(path):
            base = self.base_dir or os.getcwd()
            path = os.path.join(base, path)
        p = self.doc.add_paragraph(style=self.styles["图片"])
        if path and os.path.exists(path):
            run = p.add_run()
            width = block.get("width_pt")
            if width:
                run.add_picture(path, width=Pt(float(width)))
            else:
                run.add_picture(path, width=Pt(max(140.0, self._column_width() * 0.9)))
        else:
            p.add_run("[图片缺失: %s]" % path)
        # 图题在图下
        cap = self.doc.add_paragraph(style=self.styles["图题"])
        cap.add_run(c["fig_label"])
        _add_bookmark(cap, block["_bookmark"], self._bm_id); self._bm_id += 1
        num = block["_no"]
        if c["lang"] == "zh":
            _add_field(cap, " SEQ Figure \\* ARABIC ", str(num))
        else:
            _add_field(cap, " SEQ Figure \\* ARABIC ", str(num))
        _end_bookmark(cap, self._bm_id - 1)
        cap.add_run(c["fig_label_sep"] + str(block.get("caption", "")))

    def _add_table(self, block):
        c = self.cfg
        header = block.get("header") or []
        rows = block.get("rows") or []
        if not header and rows:
            header = rows[0]; rows = rows[1:]
        ncols = len(header) if header else (len(rows[0]) if rows else 1)
        # 表题在表上
        cap = self.doc.add_paragraph(style=self.styles["表题"])
        cap.add_run(c["tab_label"])
        _add_bookmark(cap, block["_bookmark"], self._bm_id); self._bm_id += 1
        num = block["_no"]
        if c["lang"] == "zh":
            _add_field(cap, " SEQ Table \\* ARABIC ", str(num))
        else:
            _add_field(cap, " SEQ Table \\* ROMAN ", _to_roman(num))
        _end_bookmark(cap, self._bm_id - 1)
        cap.add_run(c["tab_label_sep"] + str(block.get("caption", "")))

        table = self.doc.add_table(rows=(1 if header else 0) + len(rows), cols=ncols)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True
        self._style_three_line_table(table, has_header=bool(header))

        if header:
            tr = table.rows[0]
            # 表头跨页重复
            trPr = tr._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
            for j, text in enumerate(header):
                cell = tr.cells[j]
                cell.paragraphs[0].style = self.styles["表格文字"]
                run = cell.paragraphs[0].add_run(str(text))
                run.style = self.styles["表格表头"]
            self._header_bottom_border(tr)
        for i, row in enumerate(rows, start=1 if header else 0):
            for j in range(ncols):
                text = row[j] if j < len(row) else ""
                cell = table.rows[i].cells[j]
                cell.paragraphs[0].style = self.styles["表格文字"]
                cell.paragraphs[0].add_run(str(text))

    def _column_width(self):
        m = self.cfg["margin_pt"]
        w = self.cfg["page_w_pt"] - m["left"] - m["right"]
        n = max(1, self.cfg["columns_body"])
        return (w - self.cfg["column_gap_pt"] * (n - 1)) / n

    def _style_three_line_table(self, table, has_header=True):
        """三线表：tblBorders 顶/底 single，左右/内部横/内部竖 nil；表头行单元格下边框另加。"""
        tbl = table._tbl
        tblPr = tbl.tblPr
        # 去掉可能存在的表格样式（避免 Table Grid 全框线）
        for st in tblPr.findall(qn("w:tblStyle")):
            tblPr.remove(st)
        # 删掉旧 borders
        for old in tblPr.findall(qn("w:tblBorders")):
            tblPr.remove(old)
        borders = OxmlElement("w:tblBorders")
        def edge(tag, val, sz=None):
            e = OxmlElement("w:" + tag)
            e.set(qn("w:val"), val)
            if sz is not None:
                e.set(qn("w:sz"), str(sz))
                e.set(qn("w:space"), "0")
                e.set(qn("w:color"), "000000")
            borders.append(e)
        edge("top", "single", int(round(self.cfg["table_top_pt"] * 8)))   # 1.5pt -> sz 12
        edge("left", "nil")
        edge("bottom", "single", int(round(self.cfg["table_bottom_pt"] * 8)))
        edge("right", "nil")
        edge("insideH", "nil")
        edge("insideV", "nil")
        # tblBorders 的顺序：top,left,bottom,right,insideH,insideV；插入到 tblW 后（tblPr 子元素顺序）
        successors = ["w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription"]
        # 若已有 tblBorders 位置
        tblPr.insert_element_before(borders, *successors)

    def _header_bottom_border(self, row):
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcBorders")):
                tcPr.remove(old)
            tcb = OxmlElement("w:tcBorders")
            b = OxmlElement("w:bottom")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), str(int(round(self.cfg["table_header_pt"] * 8))))  # 0.5pt -> sz 4
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "000000")
            tcb.append(b)
            tcPr.append(tcb)

    # ---- 遍历章节树 ----
    def _write_sections(self, sections, depth=1):
        for sec in sections or []:
            level = int(sec.get("level", depth))
            level = min(3, max(1, level))
            title = sec.get("title", "")
            if title:
                self._para(title, "标题%d" % level, with_refs=False)
            for txt in sec.get("paragraphs", []) or []:
                self._para(txt, "正文")
            for b in sec.get("blocks", []) or []:
                typ = b.get("type")
                if typ == "paragraph" or "text" in b and "type" not in b:
                    self._para(b.get("text", ""), "正文")
                elif typ == "figure":
                    self._add_figure(b)
                elif typ == "table":
                    self._add_table(b)
                else:
                    # 未知块按正文
                    if b.get("text"):
                        self._para(b["text"], "正文")
            self._write_sections(sec.get("children", []), level + 1)

    def _add_references(self, data):
        refs = data.get("references") or []
        if not refs:
            return
        self._para(data.get("references_title") or self.cfg["refs_title"], "参考文献标题", with_refs=False)
        for ref in refs:
            p = self.doc.add_paragraph(style=self.styles["参考文献"])
            p.add_run(str(ref))

    # ---- 主入口 ----
    def build(self, data, out_path):
        data = deepcopy(data)
        self._prescan(data)
        self._add_front_matter(data)
        self._start_body_section()
        self._write_sections(data.get("sections", []))
        self._add_references(data)
        self.doc.core_properties.title = data.get("title", "Paper")
        out_path = os.path.abspath(out_path)
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        self.doc.save(out_path)
        return out_path


def build_document(data, out_path, preset="zh-journal", base_dir=None,
                   preset_path=DEFAULT_PRESETS):
    """API：把 dict 数据生成 docx；返回输出绝对路径。"""
    builder = PaperDocxBuilder(preset=preset, preset_path=preset_path, base_dir=base_dir)
    return builder.build(data, out_path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="样式驱动的论文 docx 生成器（paper_docx.py）")
    ap.add_argument("--input", required=True, help="输入 JSON 文件")
    ap.add_argument("--output", required=True, help="输出 .docx 路径")
    ap.add_argument("--preset", default="zh-journal", choices=["zh-journal", "ieee-tran"],
                    help="排版预设（默认 zh-journal）")
    ap.add_argument("--presets", default=DEFAULT_PRESETS, help="format_presets.json 路径")
    args = ap.parse_args(argv)
    with open(args.input, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    base_dir = os.path.dirname(os.path.abspath(args.input))
    out = build_document(data, args.output, preset=args.preset, base_dir=base_dir,
                         preset_path=args.presets)
    print("OK:", out, "| preset:", args.preset)
    return 0


if __name__ == "__main__":
    sys.exit(main())
