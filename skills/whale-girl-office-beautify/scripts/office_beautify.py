#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
office_beautify.py —— 只管外观、不碰一个字的 Word/PPT 美化引擎

为什么自己写，而不是找一个「美化库」：
    2026-10-21 把 PyPI 和 GitHub 翻了一遍，没有任何一个库满足「就地改样式 + 证明没动文字」。
    现成的要么是「重新生成一份文档」（docxtpl / pptx-template，会改内容），
    要么是商业库（Aspose / Spire，收费且加水印），要么是 GUI 工具。
    真正决定「好不好看」的是规则表，那本来就该是自己的资产。
    所以：python-docx / python-pptx 只当「读写的手」，规则和保险自己写。

三条铁律：
    ① 只碰样式树（rPr / pPr / sectPr / tblPr / theme），**绝不碰 w:t 与 a:t**；
    ② 动手前先把原文文字抽出来存指纹，动完再抽一次比对，不一致就整份回滚、报错退出；
    ③ 永远先备份成 <名字>.bak-时间戳，出了问题一个 ren 就回来。

用法：
    python office_beautify.py beautify 报告.docx                 # 就地美化（自动备份）
    python office_beautify.py beautify 汇报.pptx --profile deck
    python office_beautify.py beautify 报告.docx --out 新版.docx  # 另存
    python office_beautify.py beautify 报告.docx --dry           # 只看会改什么，不写盘
    python office_beautify.py check 原稿.docx 美化后.docx         # 只校验文字有没有变
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import unicodedata
import zipfile
from datetime import datetime

from lxml import etree

# ─────────────────────────────────────────────────────────── 命名空间

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = {'w': W, 'a': A, 'p': P, 'r': R}


def w(tag):
    return '{%s}%s' % (W, tag)


def a(tag):
    return '{%s}%s' % (A, tag)


def p(tag):
    return '{%s}%s' % (P, tag)


# ─────────────────────────────────────────────────────────── 设计令牌

PROFILES = {
    # 通用技术报告 / 课程设计 / 项目文档：中文黑体宋体，西文 Times，1.5 倍行距
    'clean': {
        'body_ea': '宋体', 'body_latin': 'Times New Roman', 'body_size': 12, 'line': 1.5,
        'indent_chars': 2, 'space_before': 0, 'space_after': 6,
        'head_ea': '微软雅黑', 'head_latin': 'Arial',
        'h1': 18, 'h2': 15, 'h3': 13, 'h4': 12, 'h5': 12, 'h6': 12, 'title': 24,
        'caption_size': 10.5, 'table_size': 10.5,
        'accent': '1F4E79', 'muted': '595959',
        'margin': (2.54, 2.54, 3.17, 3.17),  # 上 下 左 右 cm
    },
    # 公文：仿宋正文、黑体标题、3.7/3.5/2.8/2.6 的版心
    'official': {
        'body_ea': '仿宋', 'body_latin': 'Times New Roman', 'body_size': 16, 'line': 1.5,
        'indent_chars': 2, 'space_before': 0, 'space_after': 0,
        'head_ea': '黑体', 'head_latin': 'Arial',
        'h1': 22, 'h2': 16, 'h3': 16, 'h4': 16, 'h5': 16, 'h6': 16, 'title': 22,
        'caption_size': 14, 'table_size': 14,
        'accent': '000000', 'muted': '404040',
        'margin': (3.7, 3.5, 2.8, 2.6),
    },
    # 学术论文：宋体小四、标题黑体、1.5 倍行距、首行缩进 2 字符
    'academic': {
        'body_ea': '宋体', 'body_latin': 'Times New Roman', 'body_size': 12, 'line': 1.5,
        'indent_chars': 2, 'space_before': 0, 'space_after': 0,
        'head_ea': '黑体', 'head_latin': 'Times New Roman',
        'h1': 16, 'h2': 14, 'h3': 12, 'h4': 12, 'h5': 12, 'h6': 12, 'title': 22,
        'caption_size': 10.5, 'table_size': 10.5,
        'accent': '000000', 'muted': '404040',
        'margin': (2.54, 2.54, 3.17, 3.17),
    },
    # PPT：标题 32、正文 18、微软雅黑，行距 1.2（投影上看要松一点）
    'deck': {
        'body_ea': '微软雅黑', 'body_latin': 'Arial', 'body_size': 18, 'line': 1.2,
        'indent_chars': 0, 'space_before': 6, 'space_after': 6,
        'head_ea': '微软雅黑', 'head_latin': 'Arial',
        'h1': 32, 'h2': 26, 'h3': 22, 'h4': 20, 'h5': 18, 'h6': 18, 'title': 34,
        'caption_size': 14, 'table_size': 14,
        'accent': '1F4E79', 'muted': '595959',
        'margin': (2.54, 2.54, 3.17, 3.17),
    },
}

TWIP_PER_CM = 567.0


# ─────────────────────────────────────────────────────────── 文字指纹（保险丝）

TEXT_TAGS = {
    'docx': ['word/document.xml'],
    'pptx': [],
}
DOC_TEXT_TAGS = [
    'word/document.xml',
]
DOC_EXTRA_RE = re.compile(r'^word/(header\d*|footer\d*|footnotes|endnotes|comments)\.xml$')


def _norm(s: str) -> str:
    if s is None:
        return ''
    s = unicodedata.normalize('NFC', s)
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    s = s.replace('\u00a0', ' ').replace('\u200b', '').replace('\u00ad', '')
    return s


def docx_texts(path: str) -> list[str]:
    """把 docx 里所有能算「内容」的文字按文档顺序抽出来（含页眉页脚、脚注、批注）。"""
    out = []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n == 'word/document.xml' or DOC_EXTRA_RE.match(n)]
        # document.xml 放最前，其余按名字排序，保证两次抽取顺序一致
        names.sort(key=lambda n: (n != 'word/document.xml', n))
        for n in names:
            root = etree.fromstring(z.read(n))
            # 只取叶子里的文字，按出现顺序拼
            for el in root.iter():
                if el.tag == w('t') and el.text:
                    out.append(_norm(el.text))
                elif el.tag == w('tab'):
                    out.append('\t')
                elif el.tag in (w('br'), w('cr')):
                    out.append('\n')
    return out


def pptx_texts(path: str) -> list[str]:
    """所有幻灯片 + 备注里的 a:t，按 sldId 顺序。"""
    out = []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.match(r'^ppt/(slides|notesSlides)/[^/]+\.xml$', n)]

        def key(n):
            kind = 0 if '/slides/' in n else 1
            m = re.search(r'(\d+)\.xml$', n)
            return (kind, int(m.group(1)) if m else 0)

        for n in sorted(names, key=key):
            root = etree.fromstring(z.read(n))
            for el in root.iter():
                if el.tag == a('t') and el.text:
                    out.append(_norm(el.text))
                elif el.tag == a('br'):
                    out.append('\n')
    return out


def fingerprint(path: str) -> dict:
    ext = os.path.splitext(path)[1].lower()
    if ext == '.docx':
        texts = docx_texts(path)
    elif ext == '.pptx':
        texts = pptx_texts(path)
    else:
        raise SystemExit('只认 .docx / .pptx：' + path)
    joined = '\n'.join(texts)
    return {
        'count': len(texts),
        'chars': len(joined.replace('\n', '').replace('\t', '')),
        'sha256': hashlib.sha256(joined.encode('utf-8')).hexdigest(),
        'texts': texts,
    }


def diff_fingerprints(a: dict, b: dict) -> dict:
    """逐段比对，给出「第几段、原是什么、现在是什么」——出事时看得懂。"""
    ta, tb = a['texts'], b['texts']
    same = a['sha256'] == b['sha256'] and a['count'] == b['count']
    first = None
    if not same:
        for i in range(min(len(ta), len(tb))):
            if ta[i] != tb[i]:
                first = {'index': i, 'before': ta[i][:120], 'after': tb[i][:120]}
                break
        if first is None and len(ta) != len(tb):
            first = {'index': min(len(ta), len(tb)), 'before': '(少)' if len(ta) < len(tb) else ta[-1][:120],
                     'after': '(多)' if len(tb) > len(ta) else tb[-1][:120]}
    return {
        'same': same,
        'before': {'count': a['count'], 'chars': a['chars'], 'sha256': a['sha256']},
        'after': {'count': b['count'], 'chars': b['chars'], 'sha256': b['sha256']},
        'first_diff': first,
    }


# ─────────────────────────────────────────────────────────── docx 工具


def set_rfonts(rPr, latin: str | None, ea: str | None):
    """中文字体三属性 + 去掉主题属性（不去掉就永远不生效 —— 主题属性优先级更高）。"""
    if rPr is None:
        return
    rf = rPr.find(w('rFonts'))
    if rf is None:
        rf = etree.SubElement(rPr, w('rFonts'))
    if latin:
        rf.set(w('ascii'), latin)
        rf.set(w('hAnsi'), latin)
        rf.set(w('cs'), latin)
    if ea:
        rf.set(w('eastAsia'), ea)
        rf.set(w('hint'), 'eastAsia')
    for attr in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
        if rf.get(w(attr)) is not None:
            del rf.attrib[w(attr)]


def set_or_replace(parent, tag, attrs: dict):
    el = parent.find(w(tag))
    if el is None:
        el = etree.SubElement(parent, w(tag))
    for k, v in attrs.items():
        el.set(w(k), str(v))
    return el


def set_ppr_spacing(pPr, before_pt, after_pt, line_mult, rule='auto'):
    attrs = {}
    if before_pt is not None:
        attrs['before'] = int(round(before_pt * 20))
    if after_pt is not None:
        attrs['after'] = int(round(after_pt * 20))
    if line_mult:
        attrs['line'] = int(round(line_mult * 240))
        attrs['lineRule'] = rule
    set_or_replace(pPr, 'spacing', attrs)


def set_cjk_paragraph(pPr):
    """避头尾、中西文自动间距、允许标点溢出 —— 中文排版的三件小事。"""
    for tag, val in (('kinsoku', '1'), ('overflowPunct', '1'), ('autoSpaceDE', '1'), ('autoSpaceDN', '1')):
        el = pPr.find(w(tag))
        if el is None:
            el = etree.SubElement(pPr, w(tag))
        el.set(w('val'), val)


def clear_indent(pPr):
    ind = pPr.find(w('ind'))
    if ind is not None:
        pPr.remove(ind)


def set_first_line_chars(pPr, chars: int, size_pt: float):
    """首行缩进按「字符」给（firstLineChars），字号变了也不会缩错。"""
    ind = pPr.find(w('ind'))
    if ind is None:
        ind = etree.SubElement(pPr, w('ind'))
    ind.set(w('firstLineChars'), str(int(chars * 100)))
    ind.set(w('firstLine'), str(int(round(chars * size_pt * 20))))
    for k in ('hanging', 'hangingChars'):
        if ind.get(w(k)) is not None:
            del ind.attrib[w(k)]


# ─────────────────────────────────────────────────────────── docx 美化

HEAD_RE = re.compile(r'^(heading|标题)\s*([1-6])$', re.I)


def para_role(p, doc) -> tuple[str, int]:
    """判断这段是标题几、还是正文/题注/列表。只读样式名，不改任何东西。"""
    try:
        name = (p.style.name or '').strip()
    except Exception:
        name = ''
    low = name.lower()
    m = HEAD_RE.match(low) or HEAD_RE.match(name)
    if m:
        return 'h', int(m.group(2))
    if low in ('title', '标题') or name in ('Title', '文章标题'):
        return 'title', 0
    if 'subtitle' in low or '副标题' in name:
        return 'subtitle', 0
    if low in ('caption', '题注') or 'caption' in low or '题注' in name:
        return 'caption', 0
    if 'list' in low or '列表' in name:
        return 'list', 0
    return 'body', 0


def beautify_docx(src: str, out: str, prof: dict, dry: bool, report: dict) -> None:
    from docx import Document
    from docx.shared import Pt, Cm

    doc = Document(src)
    changes = {'paragraphs': 0, 'runs': 0, 'styles': 0, 'tables': 0, 'images': 0, 'sections': 0}

    # ---- 1. 页面：版心 + 中文行网格关掉（行网格会把行距量化，1.5 倍会变成固定值）
    for sec in doc.sections:
        top, bottom, left, right = prof['margin']
        sec.top_margin = Cm(top)
        sec.bottom_margin = Cm(bottom)
        sec.left_margin = Cm(left)
        sec.right_margin = Cm(right)
        sectPr = sec._sectPr
        grid = sectPr.find(w('docGrid'))
        if grid is not None:
            grid.set(w('type'), 'none')
        changes['sections'] += 1

    # ---- 2. 样式表：Normal / Heading 1-6 / Title / Caption
    st = doc.styles
    normal = st['Normal']
    normal.font.size = Pt(prof['body_size'])
    n_rpr = normal.element.get_or_add_rPr()
    set_rfonts(n_rpr, prof['body_latin'], prof['body_ea'])
    n_ppr = normal.element.get_or_add_pPr()
    set_ppr_spacing(n_ppr, prof['space_before'], prof['space_after'], prof['line'])
    set_cjk_paragraph(n_ppr)
    changes['styles'] += 1

    for lvl in range(1, 7):
        try:
            s = st['Heading %d' % lvl]
        except KeyError:
            continue
        size = prof['h%d' % lvl]
        s.font.size = Pt(size)
        s.font.bold = True
        s.font.italic = False
        set_rfonts(s.element.get_or_add_rPr(), prof['head_latin'], prof['head_ea'])
        ppr = s.element.get_or_add_pPr()
        before = 18 if lvl == 1 else (12 if lvl == 2 else 9)
        set_ppr_spacing(ppr, before, 6, 1.3)
        clear_indent(ppr)
        changes['styles'] += 1

    try:
        t = st['Title']
        t.font.size = Pt(prof['title'])
        t.font.bold = True
        set_rfonts(t.element.get_or_add_rPr(), prof['head_latin'], prof['head_ea'])
        changes['styles'] += 1
    except KeyError:
        pass

    try:
        cap = st['Caption']
        cap.font.size = Pt(prof['caption_size'])
        cap.font.bold = False
        cap.font.italic = False
        set_rfonts(cap.element.get_or_add_rPr(), prof['body_latin'], prof['body_ea'])
        changes['styles'] += 1
    except KeyError:
        pass

    # ---- 3. 逐段：先按角色给样式，再清掉段内直接格式（直接格式会盖住样式）
    def each_paragraph(container):
        for p in container.paragraphs:
            yield p
        for tb in container.tables:
            for row in tb.rows:
                for cell in row.cells:
                    for p in each_paragraph(cell):
                        yield p

    for p in each_paragraph(doc):
        role, lvl = para_role(p, doc)
        ppr = p._p.get_or_add_pPr()
        text = (p.text or '').strip()

        if role == 'h':
            if text:
                try:
                    p.style = doc.styles['Heading %d' % lvl]
                except KeyError:
                    pass
            clear_indent(ppr)
            set_ppr_spacing(ppr, 18 if lvl == 1 else (12 if lvl == 2 else 9), 6, 1.3)
        elif role in ('title', 'subtitle'):
            clear_indent(ppr)
            for r_ in p.runs:
                r_.font.size = Pt(prof['title'] if role == 'title' else prof['h2'])
                r_.font.bold = True
                set_rfonts(r_._r.get_or_add_rPr(), prof['head_latin'], prof['head_ea'])
        elif role == 'caption':
            clear_indent(ppr)
            set_ppr_spacing(ppr, 3, 3, 1.2)
            for r_ in p.runs:
                r_.font.size = Pt(prof['caption_size'])
                set_rfonts(r_._r.get_or_add_rPr(), prof['body_latin'], prof['body_ea'])
        elif role == 'list':
            clear_indent(ppr)
            set_ppr_spacing(ppr, prof['space_before'], 3, prof['line'])
        else:
            set_ppr_spacing(ppr, prof['space_before'], prof['space_after'], prof['line'])
            set_cjk_paragraph(ppr)
            if text and prof['indent_chars'] and p.alignment is None and not p.style.name.lower().startswith('list'):
                set_first_line_chars(ppr, prof['indent_chars'], prof['body_size'])

        # 段内每个 run：字体统一（只改字体与字号，不动 text）
        for r_ in p.runs:
            rpr = r_._r.get_or_add_rPr()
            set_rfonts(rpr, prof['body_latin'], prof['body_ea'])
            if role == 'body' and r_.font.size is None:
                r_.font.size = Pt(prof['body_size'])
            changes['runs'] += 1
        changes['paragraphs'] += 1

    # ---- 4. 表格：三线表（顶/底 1.5 磅，表头下 0.75 磅，无竖线），表头加粗
    for tb in doc.tables:
        tbl = tb._tbl
        tblPr = tbl.tblPr if tbl.tblPr is not None else etree.SubElement(tbl, w('tblPr'))
        borders = tblPr.find(w('tblBorders'))
        if borders is None:
            borders = etree.SubElement(tblPr, w('tblBorders'))
        for child in list(borders):
            borders.remove(child)
        for edge, sz in (('top', 12), ('bottom', 12), ('insideH', 4), ('left', 0), ('right', 0), ('insideV', 0)):
            el = etree.SubElement(borders, w(edge))
            if sz:
                el.set(w('val'), 'single')
                el.set(w('sz'), str(sz))
                el.set(w('space'), '0')
                el.set(w('color'), '000000')
            else:
                el.set(w('val'), 'nil')
        # 表头行：加粗 + 浅底（只改格式，不改字）
        if len(tb.rows) > 0:
            for cell in tb.rows[0].cells:
                for p in cell.paragraphs:
                    clear_indent(p._p.get_or_add_pPr())
                    for r_ in p.runs:
                        r_.font.bold = True
                        r_.font.size = Pt(prof['table_size'])
                        set_rfonts(r_._r.get_or_add_rPr(), prof['body_latin'], prof['head_ea'])
        changes['tables'] += 1

    # ---- 5. 图片：超出版心的缩到版心宽，居中（只改尺寸，不裁不删）
    text_w_emu = None
    try:
        sec = doc.sections[0]
        text_w_emu = int(sec.page_width - sec.left_margin - sec.right_margin)
    except Exception:
        pass
    if text_w_emu:
        for shape in doc.inline_shapes:
            try:
                if shape.width and shape.width > text_w_emu:
                    ratio = text_w_emu / float(shape.width)
                    shape.width = int(shape.width * ratio)
                    shape.height = int(shape.height * ratio)
                    changes['images'] += 1
            except Exception:
                pass

    report['changes'] = changes
    if dry:
        return
    doc.save(out)


# ─────────────────────────────────────────────────────────── pptx 美化


def pptx_set_run_font(rPr, latin: str, ea: str):
    """a:rPr 的子元素顺序有 schema 要求，latin → ea → cs 必须挨着且靠后。"""
    for tag, face in (('latin', latin), ('ea', ea), ('cs', latin)):
        el = rPr.find(a(tag))
        if el is None:
            el = etree.SubElement(rPr, a(tag))
        el.set('typeface', face)


def pptx_fix_order(rPr):
    """把 latin/ea/cs 挪到 schema 允许的位置（ln/fill/effect 之后，其它之前）。"""
    order = ['ln', 'noFill', 'solidFill', 'gradFill', 'blipFill', 'pattFill', 'grpFill',
             'effectLst', 'effectDag', 'highlight', 'uLnTx', 'uLn', 'uFillTx', 'uFill',
             'latin', 'ea', 'cs', 'sym', 'hlinkClick', 'hlinkMouseOver', 'rtl', 'extLst']
    kids = list(rPr)
    kids.sort(key=lambda e: order.index(etree.QName(e).localname) if etree.QName(e).localname in order else 99)
    for k in kids:
        rPr.remove(k)
    for k in kids:
        rPr.append(k)


def beautify_pptx(src: str, out: str, prof: dict, dry: bool, report: dict) -> None:
    from pptx import Presentation
    from pptx.util import Pt

    prs = Presentation(src)
    changes = {'slides': 0, 'shapes': 0, 'runs': 0, 'tables': 0, 'paragraphs': 0}

    def walk(shapes):
        for sh in shapes:
            if sh.shape_type == 6:  # group
                for x in walk(sh.shapes):
                    yield x
            else:
                yield sh

    for slide in prs.slides:
        for sh in walk(slide.shapes):
            # 表格
            if getattr(sh, 'has_table', False) and sh.has_table:
                for ri, row in enumerate(sh.table.rows):
                    for cell in row.cells:
                        for para in cell.text_frame.paragraphs:
                            para.line_spacing = prof['line']
                            para.space_before = Pt(2)
                            para.space_after = Pt(2)
                            for r_ in para.runs:
                                r_.font.size = Pt(prof['table_size'])
                                ppr = r_._r.get_or_add_rPr()
                                pptx_set_run_font(ppr, prof['body_latin'], prof['body_ea'])
                                pptx_fix_order(ppr)
                                if ri == 0:
                                    r_.font.bold = True
                                changes['runs'] += 1
                            changes['paragraphs'] += 1
                changes['tables'] += 1
                continue

            if not getattr(sh, 'has_text_frame', False) or not sh.has_text_frame:
                continue
            tf = sh.text_frame
            # 文本框：留白收紧到 0.1 英寸，自动换行开着，不缩字号
            try:
                tf.margin_left = Pt(7)
                tf.margin_right = Pt(7)
                tf.margin_top = Pt(4)
                tf.margin_bottom = Pt(4)
                tf.word_wrap = True
            except Exception:
                pass
            is_title = False
            try:
                is_title = sh.is_placeholder and sh.placeholder_format.type in (1, 3)  # TITLE, CENTER_TITLE
            except Exception:
                pass
            for para in tf.paragraphs:
                if not (para.text or '').strip():
                    continue
                para.line_spacing = prof['line']
                para.space_before = Pt(0 if is_title else prof['space_before'])
                para.space_after = Pt(0 if is_title else prof['space_after'])
                for r_ in para.runs:
                    rpr = r_._r.get_or_add_rPr()
                    pptx_set_run_font(rpr, prof['head_latin'] if is_title else prof['body_latin'],
                                      prof['head_ea'] if is_title else prof['body_ea'])
                    pptx_fix_order(rpr)
                    if r_.font.size is None:
                        r_.font.size = Pt(prof['h1'] if is_title else prof['body_size'])
                    if is_title:
                        r_.font.bold = True
                    changes['runs'] += 1
                changes['paragraphs'] += 1
            changes['shapes'] += 1
        changes['slides'] += 1

    # 母版里的标题/正文样式也统一（这样新加页不会又变回默认字体）
    for master in prs.slide_masters:
        tx = master.element.find('.//' + p('txStyles'))
        if tx is None:
            continue
        for tag in ('titleStyle', 'bodyStyle'):
            st = tx.find(p(tag))
            if st is None:
                continue
            for lvl in st.findall(a('lvl1pPr')) + st.findall(a('lvl2pPr')):
                d = lvl.find(a('defRPr'))
                if d is None:
                    d = etree.SubElement(lvl, a('defRPr'))
                pptx_set_run_font(d, prof['head_latin'] if tag == 'titleStyle' else prof['body_latin'],
                                  prof['head_ea'] if tag == 'titleStyle' else prof['body_ea'])
                pptx_fix_order(d)

    report['changes'] = changes
    if dry:
        return
    prs.save(out)


# ─────────────────────────────────────────────────────────── 主流程


def backup(path: str) -> str:
    stem, ext = os.path.splitext(path)
    dst = '%s.bak-%s%s' % (stem, datetime.now().strftime('%Y%m%d-%H%M%S'), ext)
    shutil.copy2(path, dst)
    return dst


def cmd_beautify(args) -> int:
    src = os.path.abspath(args.file)
    if not os.path.exists(src):
        print(json.dumps({'ok': False, 'error': '文件不存在: ' + src}, ensure_ascii=False))
        return 2
    ext = os.path.splitext(src)[1].lower()
    if ext not in ('.docx', '.pptx'):
        print(json.dumps({'ok': False, 'error': '只认 .docx / .pptx'}, ensure_ascii=False))
        return 2

    prof_name = args.profile or ('deck' if ext == '.pptx' else 'clean')
    prof = PROFILES[prof_name]

    before = fingerprint(src)
    report = {'ok': True, 'file': src, 'profile': prof_name, 'dry': bool(args.dry)}

    out = os.path.abspath(args.out) if args.out else src
    work = src if args.dry else out
    if args.dry:
        # 演练：写到临时文件，检查完就删
        work = os.path.join(os.path.dirname(src), '.beautify-preview' + ext)

    # 就地改的时候先备份：guard 失败要能一个 ren 回来
    backup_path = None
    if not args.dry and out == src:
        backup_path = backup(src)

    try:
        if ext == '.docx':
            beautify_docx(src, work, prof, args.dry, report)
        else:
            beautify_pptx(src, work, prof, args.dry, report)
    except Exception as e:
        if backup_path:
            shutil.copy2(backup_path, src)
        report['ok'] = False
        report['error'] = type(e).__name__ + ': ' + str(e)
        report['rolled_back'] = bool(backup_path)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 3

    if args.dry:
        try:
            os.remove(work)
        except OSError:
            pass
        report['fingerprint'] = {'count': before['count'], 'chars': before['chars'], 'sha256': before['sha256']}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    # ---- 写盘后的保险：文字必须一模一样
    after = fingerprint(out)
    d = diff_fingerprints(before, after)
    report['guard'] = d
    if not d['same']:
        if backup_path:
            shutil.copy2(backup_path, src)
        elif os.path.exists(out) and out != src:
            os.remove(out)
        report['ok'] = False
        report['error'] = '文字被改动了 → 已回滚，原文件没变'
        report['rolled_back'] = True
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 4

    report['backup'] = backup_path
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


def cmd_check(args) -> int:
    a_p, b_p = os.path.abspath(args.a), os.path.abspath(args.b)
    fa, fb = fingerprint(a_p), fingerprint(b_p)
    d = diff_fingerprints(fa, fb)
    print(json.dumps(d, ensure_ascii=False, indent=2))
    return 0 if d['same'] else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='只改外观、不动文字的 Word/PPT 美化')
    sub = ap.add_subparsers(dest='cmd', required=True)

    b = sub.add_parser('beautify', help='美化一份 docx/pptx')
    b.add_argument('file')
    b.add_argument('--out', default=None, help='另存到哪（默认就地）')
    b.add_argument('--profile', default=None, choices=sorted(PROFILES.keys()))
    b.add_argument('--dry', action='store_true', help='只报告会改什么，不写盘')
    b.set_defaults(func=cmd_beautify)

    c = sub.add_parser('check', help='校验两份文件的文字是否一致')
    c.add_argument('a')
    c.add_argument('b')
    c.set_defaults(func=cmd_check)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
