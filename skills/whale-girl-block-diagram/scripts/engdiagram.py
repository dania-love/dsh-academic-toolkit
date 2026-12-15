#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
engdiagram.py —— 工程图渲染器（流程图 / 软件分层图 / 系统框图）

为什么不用现成的库：
    2026-10-21 把候选都试了一遍。blockdiag 3.0.0 在 Pillow 12 上直接崩
    （源码还在调 ttfont.getsize() 和 Image.ANTIALIAS，两个都已被 Pillow 删掉）；
    diagrams / graphviz / pydot 都要 dot.exe，官方 Windows 只给安装器，要管理员；
    svg_schematic 是 GPL 且只出 SVG；mermaid 要么发到 mermaid.ink（内容出网），
    要么装一套 puppeteer/chromium。真正能保证「只走水平/垂直线」的，
    只有自己画 —— 而正交布线恰恰是主人最在意的一条。

三类图、三种规范：
    Flow  —— 工程/业务流程图：起止圆角、处理矩形、判定菱形、输入输出平行四边形，
             主流自上而下，判定支路标「是/否」，回环走外侧通道。
    Board —— 软件分层/模块图：横带分层，带内并排模块，层间细箭头。
    Block —— 系统框图（硬件）：复用同目录 blockdiagram.py 的主控居中那一套。

统一规范：微软雅黑、2 倍画布下采样（插进 Word 不发虚）、线宽 2、
节点尺寸按类型固定、图内不画图题（图题交给 Word）。

用法见文件末尾 __main__ 里的三个例子。
"""
from __future__ import annotations

import os
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

FONT_PATH = r'C:\Windows\Fonts\msyh.ttc'
FONT_BOLD = r'C:\Windows\Fonts\msyhbd.ttc'

INK = (0, 0, 0)
FILL = (255, 255, 255)
GREY = (110, 110, 110)
LINE_W = 2           # 设计像素（画的时候乘 SS）
SCALE = 2            # 超采样倍数：画完缩一半，边缘才干净


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_PATH, int(size * SCALE))


class Canvas:
    """所有坐标都按「设计像素」给；内部乘 SCALE 画，最后缩回去。"""

    def __init__(self, width: int, height: int, bg=(255, 255, 255)):
        self.w, self.h = width, height
        self.img = Image.new('RGB', (width * SCALE, height * SCALE), bg)
        self.d = ImageDraw.Draw(self.img)

    # ── 基本图元（坐标进来先放大）
    def _s(self, box):
        x0, y0, x1, y1 = box
        return [x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE]

    def text(self, xy, s, size=18, bold=False, fill=INK, anchor='mm'):
        f = font(size, bold)
        x, y = xy
        self.d.multiline_text((x * SCALE, y * SCALE), s, font=f, fill=fill,
                              anchor=anchor, align='center', spacing=int(size * 0.45 * SCALE))

    def rect(self, box, r=0, fill=FILL, outline=INK, w=LINE_W):
        b = self._s(box)
        if r:
            self.d.rounded_rectangle(b, radius=r * SCALE, fill=fill, outline=outline, width=int(w * SCALE))
        else:
            self.d.rectangle(b, fill=fill, outline=outline, width=int(w * SCALE))

    def diamond(self, box, fill=FILL, outline=INK, w=LINE_W):
        x0, y0, x1, y1 = box
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        pts = [(cx, y0), (x1, cy), (cx, y1), (x0, cy)]
        self.d.polygon([(x * SCALE, y * SCALE) for x, y in pts], fill=fill, outline=outline,
                       width=int(w * SCALE))

    def para(self, box, skew=14, fill=FILL, outline=INK, w=LINE_W):
        x0, y0, x1, y1 = box
        pts = [(x0 + skew, y0), (x1, y0), (x1 - skew, y1), (x0, y1)]
        self.d.polygon([(x * SCALE, y * SCALE) for x, y in pts], fill=fill, outline=outline,
                       width=int(w * SCALE))

    def ellipse(self, box, fill=FILL, outline=INK, w=LINE_W):
        self.d.ellipse(self._s(box), fill=fill, outline=outline, width=int(w * SCALE))

    # ── 线
    def polyline(self, pts, w=LINE_W, arrow=False, color=INK):
        spts = [(x * SCALE, y * SCALE) for x, y in pts]
        self.d.line(spts, fill=color, width=int(w * SCALE), joint='curve')
        if arrow and len(pts) >= 2:
            self._arrowhead(pts[-2], pts[-1], color, w)

    def _arrowhead(self, p0, p1, color=INK, w=LINE_W):
        import math
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L
        size = 9 + w
        bx, by = p1[0] - ux * size, p1[1] - uy * size
        px, py = -uy, ux
        half = size * 0.42
        tri = [(p1[0] * SCALE, p1[1] * SCALE),
               ((bx + px * half) * SCALE, (by + py * half) * SCALE),
               ((bx - px * half) * SCALE, (by - py * half) * SCALE)]
        self.d.polygon(tri, fill=color)

    def save(self, path: str):
        os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
        out = self.img.resize((self.w, self.h), Image.LANCZOS)
        out.save(path, dpi=(220, 220))
        return path


# ─────────────────────────────────────────────────────────── 流程图


class Node:
    def __init__(self, kind, text, col, row, w, h):
        self.kind, self.text, self.col, self.row = kind, text, col, row
        self.w, self.h = w, h
        self.x0 = self.y0 = 0.0
        self.x1 = self.y1 = 0.0

    @property
    def cx(self):
        return (self.x0 + self.x1) / 2

    @property
    def cy(self):
        return (self.y0 + self.y1) / 2

    def side(self, name):
        return {
            'top': (self.cx, self.y0), 'bottom': (self.cx, self.y1),
            'left': (self.x0, self.cy), 'right': (self.x1, self.cy),
            'center': (self.cx, self.cy),
        }[name]


class Flow:
    """竖向主流 + 侧向支路的流程图。节点按加入顺序排行，col=0 是主列。"""

    SPEC = {  # 类型 → (宽, 高, 圆角)
        'start': (150, 52, 26),
        'end': (150, 52, 26),
        'proc': (210, 62, 0),
        'sub': (210, 62, 0),
        'decision': (190, 104, 0),
        'io': (210, 62, 0),
    }

    def __init__(self, width=760, margin=40, gap_y=46, gap_x=64):
        self.w = width
        self.margin = margin
        self.gap_y, self.gap_x = gap_y, gap_x
        self.nodes: list[Node] = []
        self.edges: list[tuple] = []
        self._row_cursor = 0
        self._labels = []

    # ── 加节点
    def _add(self, kind, text, col=0, row=None, w=None, h=None):
        sw, sh, _ = self.SPEC[kind]
        if row is None:
            if col == 0:
                row = self._row_cursor
                self._row_cursor += 1
            else:
                row = max(0, self._row_cursor - 1)
        n = Node(kind, text, col, row, w or sw, h or sh)
        self.nodes.append(n)
        return n

    def start(self, text='开始', **kw):
        return self._add('start', text, **kw)

    def end(self, text='结束', **kw):
        return self._add('end', text, **kw)

    def proc(self, text, **kw):
        return self._add('proc', text, **kw)

    def sub(self, text, **kw):
        """预定义过程（双竖线框）。"""
        n = self._add('sub', text, **kw)
        n.kind = 'sub'
        return n

    def io(self, text, **kw):
        return self._add('io', text, **kw)

    def decision(self, text, **kw):
        return self._add('decision', text, **kw)

    def link(self, a: Node, b: Node, label='', side='auto', dashed=False, route='auto'):
        self.edges.append((a, b, label, side, dashed, route))

    def side_branch(self, src: Node, text: str, label: str, side='right',
                    kind='proc', back_to: Node | None = None, back_label=''):
        """判定框的侧支：在判定框旁边放一个盒子，必要时再绕回上游。"""
        col = 1 if side == 'right' else -1
        n = self._add(kind, text, col=col, row=src.row)
        self.link(src, n, label=label, side=side)
        if back_to is not None:
            self.link(n, back_to, label=back_label, side=side, route='loop')
        return n

    def note(self, xy, s, size=13):
        self._labels.append((xy, s, size))

    # ── 布局
    def _layout(self):
        rows = {}
        for n in self.nodes:
            rows.setdefault(n.row, []).append(n)
        # 行高 / 行 y
        y = self.margin
        row_y = {}
        for r in sorted(rows):
            h = max(n.h for n in rows[r])
            for n in rows[r]:
                n.y0 = y + (h - n.h) / 2
                n.y1 = n.y0 + n.h
            row_y[r] = (y, y + h)
            y += h + self.gap_y
        self.height = y - self.gap_y + self.margin
        # 列宽 / 列 x（0 列居中，正列在右，负列在左）
        cols = sorted({n.col for n in self.nodes})
        left_w = max([n.w for n in self.nodes if n.col < 0] or [0])
        right_w = max([n.w for n in self.nodes if n.col > 0] or [0])
        cx = self.w / 2
        col_cx = {0: cx}
        if left_w:
            col_cx[-1] = self.margin + 34 + left_w / 2
        if right_w:
            # 右边留 34 的通道：回环线要从这里绕，不留就会被画布切掉
            col_cx[1] = self.w - self.margin - 34 - right_w / 2
        for c in cols:
            if c not in col_cx:
                col_cx[c] = cx + c * (right_w + self.gap_x)
        for n in self.nodes:
            n.x0 = col_cx[n.col] - n.w / 2
            n.x1 = n.x0 + n.w
        # 内容居中：有侧支的时候主轴会偏左，整体平移一下视觉才平衡
        min_x = min(n.x0 for n in self.nodes) - 40
        max_x = max(n.x1 for n in self.nodes) + 40
        dx = (self.w - (max_x - min_x)) / 2 - min_x
        if abs(dx) > 0.5:
            for n in self.nodes:
                n.x0 += dx
                n.x1 += dx

    # ── 画
    def _draw_node(self, c: Canvas, n: Node):
        box = (n.x0, n.y0, n.x1, n.y1)
        if n.kind in ('start', 'end'):
            c.rect(box, r=self.SPEC['start'][2])
        elif n.kind == 'decision':
            c.diamond(box)
        elif n.kind == 'io':
            c.para(box)
        elif n.kind == 'sub':
            c.rect(box)
            c.d.line([((n.x0 + 7) * SCALE, n.y0 * SCALE), ((n.x0 + 7) * SCALE, n.y1 * SCALE)],
                     fill=INK, width=int(LINE_W * SCALE))
            c.d.line([((n.x1 - 7) * SCALE, n.y0 * SCALE), ((n.x1 - 7) * SCALE, n.y1 * SCALE)],
                     fill=INK, width=int(LINE_W * SCALE))
        else:
            c.rect(box)
        c.text((n.cx, n.cy), n.text, size=17)

    def _route(self, a: Node, b: Node, side, route):
        """返回折线点。全部只走水平/垂直。"""
        if route == 'loop' or (a.col == b.col and b.row <= a.row):
            # 回环：从源下沿出来，走外侧通道绕回去（源在右列就走右外侧，反之走左外侧）
            if a.col > 0 or (a.col == 0 and b.col > 0):
                ch = max(a.x1, b.x1) + 28
                # 侧支从右边出线最干净：不用在盒子底下先兜一小段
                start = a.side('right') if a.col > 0 else (a.cx, a.y1)
                if a.col > 0:
                    return [start, (ch, a.cy), (ch, b.cy), (b.x1, b.cy)]
                return [start, (a.cx, a.y1 + 16), (ch, a.y1 + 16), (ch, b.cy), (b.x1, b.cy)]
            ch = min(a.x0, b.x0) - 28
            return [(a.cx, a.y1), (a.cx, a.y1 + 16), (ch, a.y1 + 16), (ch, b.cy), (b.x0, b.cy)]
        if a.col == b.col:
            if b.row > a.row:
                return [a.side('bottom'), b.side('top')]
            return self._route(a, b, side, 'loop')
        # 不同列：先横后竖（判定框从左右顶点出线）
        if b.col > a.col:
            p0, p1 = a.side('right'), b.side('left')
        else:
            p0, p1 = a.side('left'), b.side('right')
        mid = (p0[0] + p1[0]) / 2
        return [p0, (mid, p0[1]), (mid, p1[1]), p1]

    def render(self, title: str | None = None) -> Canvas:
        self._layout()
        c = Canvas(self.w, int(self.height))
        for n in self.nodes:
            self._draw_node(c, n)
        for a, b, label, side, dashed, route in self.edges:
            pts = self._route(a, b, side, route)
            if dashed:
                # 虚线：按段切开画
                for i in range(len(pts) - 1):
                    self._dash(c, pts[i], pts[i + 1])
                c._arrowhead(pts[-2], pts[-1])
            else:
                c.polyline(pts, arrow=True)
            if label:
                # 标在第一段的旁边：竖线放右边，横线放上面 —— 别压在线上
                (x0, y0), (x1, y1) = pts[0], pts[1]
                if abs(x0 - x1) < 0.5:
                    c.text((x0 + 10, (y0 + y1) / 2), label, size=14, anchor='lm')
                else:
                    c.text(((x0 + x1) / 2, y0 - 9), label, size=14, anchor='mb')
        for xy, s, size in self._labels:
            c.text(xy, s, size=size)
        if title:
            c.text((self.w / 2, 18), title, size=18, bold=True)
        return c

    def _dash(self, c: Canvas, p0, p1, dash=7, gap=5):
        import math
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        if not L:
            return
        ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        t = 0.0
        while t < L:
            e = min(t + dash, L)
            c.polyline([(p0[0] + ux * t, p0[1] + uy * t), (p0[0] + ux * e, p0[1] + uy * e)])
            t = e + gap

    def save(self, path: str, title: str | None = None):
        return self.render(title).save(path)


# ─────────────────────────────────────────────────────────── 软件分层图


class Board:
    """横带分层：每层一条带子，带内并排盒子，层与层之间画细箭头。"""

    def __init__(self, width=900, margin=36, band_gap=26, box_gap=18):
        self.w = width
        self.margin = margin
        self.band_gap = band_gap
        self.box_gap = box_gap
        self.layers = []  # (name, [ (id, text) ], band_h)

    def layer(self, name: str, items: Iterable[str], h: int = 74):
        lst = [(str(i), t) for i, t in enumerate(items)]
        self.layers.append((name, lst, h))
        return lst

    def link(self, a_text: str, b_text: str, label: str = ''):
        self._links = getattr(self, '_links', [])
        self._links.append((a_text, b_text, label))

    def render(self) -> Canvas:
        n = len(self.layers)
        label_w = 110
        height = self.margin * 2 + sum(h for _, _, h in self.layers) + self.band_gap * max(0, n - 1)
        c = Canvas(self.w, int(height))
        # 记录每个盒子的位置，供连线用
        pos = {}
        y = self.margin
        inner_left = self.margin + label_w
        inner_right = self.w - self.margin
        for name, items, h in self.layers:
            # 层名（竖排太麻烦，直接做成左侧标签条）
            c.rect((self.margin, y, self.margin + label_w - 12, y + h), fill=(242, 244, 247))
            c.text((self.margin + (label_w - 12) / 2, y + h / 2), name, size=15, bold=True)
            k = len(items) or 1
            bw = (inner_right - inner_left - self.box_gap * (k - 1)) / k
            for i, (_, text) in enumerate(items):
                x0 = inner_left + i * (bw + self.box_gap)
                c.rect((x0, y, x0 + bw, y + h), r=6)
                c.text((x0 + bw / 2, y + h / 2), text, size=15)
                pos[text] = (x0 + bw / 2, y, y + h)
            y += h + self.band_gap
        for a, b, label in getattr(self, '_links', []):
            if a not in pos or b not in pos:
                continue
            ax, _, ay1 = pos[a]
            bx, by0, _ = pos[b]
            if abs(ax - bx) < 4:
                c.polyline([(ax, ay1), (bx, by0)], w=1, arrow=True)
            else:
                mid = (ay1 + by0) / 2
                c.polyline([(ax, ay1), (ax, mid), (bx, mid), (bx, by0)], w=1, arrow=True)
            if label:
                c.text(((ax + bx) / 2, (ay1 + by0) / 2 - 9), label, size=12)
        return c

    def save(self, path: str):
        return self.render().save(path)


# ─────────────────────────────────────────────────────────── 例子

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    os.makedirs(out, exist_ok=True)

    # ① 工程项目流程图：带判定、支路、回环
    f = Flow(width=860, margin=44)
    n1 = f.start('开始')
    n2 = f.proc('需求分析与指标分解')
    n3 = f.proc('方案设计 / 选型')
    n4 = f.decision('评审通过？')
    n5 = f.side_branch(n4, '修改方案', '否', side='right', back_to=n3)
    n6 = f.proc('详细设计与实现')
    n7 = f.decision('测试合格？')
    n8 = f.side_branch(n7, '定位并修复', '否', side='right', back_to=n6)
    n9 = f.io('输出报告与交付物')
    n10 = f.end('结束')
    f.link(n1, n2)
    f.link(n2, n3)
    f.link(n3, n4)
    f.link(n4, n6, label='是')
    f.link(n6, n7)
    f.link(n7, n9, label='是')
    f.link(n9, n10)
    f.save(os.path.join(out, 'demo-flow.png'))

    # ② 软件分层图
    b = Board(width=900)
    b.layer('表现层', ['桌宠窗口', 'QQ 消息', '网页控制台'])
    b.layer('接口层', ['本地宿主 19528', 'QQ 桥 19600', '群聊桥 3100'])
    b.layer('能力层', ['61 个 skill', '记忆与库', '画图 / Office'])
    b.layer('底座', ['DSH 内核', 'NapCat', '守护进程'])
    b.save(os.path.join(out, 'demo-board.png'))

    # ③ 硬件系统框图交给 blockdiagram.py（主控居中那一套）
    print('done →', out)
