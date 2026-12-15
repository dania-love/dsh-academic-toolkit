# -*- coding: utf-8 -*-
"""
blockdiagram.py — 正交方块图渲染器（Pillow）

设计目标：用代码保证几何约束，避免手搓坐标出错。
  * 连线只有纯水平、纯垂直或单拐点直角折线；**绝不产生斜线**（line() 会断言）
  * **不画箭头**
  * 连线两端精确落在区块边框上（起点=小区块边界，终点=大区块边界）
  * 连线起点默认取小区块边框中心

用法：
    from blockdiagram import Canvas, CORE, PERI_L
    c = Canvas(1900, 1720, title="图1 xxx")
    big = c.box(760, 490, 380, 620, ["STM32F103C8T6", "主控单元"], fill=CORE, size=40)
    b   = c.box(120, 180, 350, 135, "按键模块", fill=PERI_L)
    c.link_h(b, big)                    # 自动判定走向
    c.label(600, 230, "GPIO输入")        # 通道上的信号名
    c.save("out.png")
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ---------- 字体 ----------
_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\Deng.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]
FONT_PATH = next((p for p in _CANDIDATES if os.path.exists(p)), None)
FONT_BOLD = next((p for p in [r"C:\Windows\Fonts\msyhbd.ttc",
                              r"C:\Windows\Fonts\simhei.ttf"] if os.path.exists(p)), None)

# ---------- 配色 ----------
WHITE = (255, 255, 255)
GRID = (233, 239, 245)
CORE = (198, 220, 240)      # 主控单元（核心大区块）
PERI_L = (226, 238, 250)    # 左侧外围
PERI_R = (226, 245, 230)    # 右侧外围
PERI_T = (241, 234, 251)    # 上侧外围
PERI_B = (252, 242, 226)    # 下侧外围
PERI_X = (238, 238, 238)    # 预留/可选
TERM = (222, 243, 228)      # 开始/结束
DEC = (252, 247, 214)       # 判断菱形
EDGE = (32, 32, 32)
LINE = (24, 24, 24)
TXT = (20, 20, 20)
LBL = (45, 45, 45)


class Box:
    def __init__(self, x, y, w, h, text, fill=None, rounded=False, radius=26):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.text = text if isinstance(text, list) else [text]
        self.fill, self.rounded, self.radius = fill, rounded, radius

    @property
    def l(self): return self.x
    @property
    def r(self): return self.x + self.w
    @property
    def t(self): return self.y
    @property
    def b(self): return self.y + self.h
    @property
    def cx(self): return self.x + self.w / 2.0
    @property
    def cy(self): return self.y + self.h / 2.0

    def __repr__(self):
        return f"Box({self.x},{self.y},{self.w}x{self.h},{self.text})"


class Diamond(Box):
    """判断框（菱形）"""
    pass


class Canvas:
    def __init__(self, width, height, title=None, bg=WHITE, grid=True,
                 grid_step=50, scale=1):
        self.W, self.H = width, height
        self.scale = scale
        self.img = Image.new("RGB", (width * scale, height * scale), bg)
        self.d = ImageDraw.Draw(self.img)
        self._fonts = {}

        if grid:
            g = grid_step * scale
            for x in range(0, width * scale, g):
                self.d.line([(x, 0), (x, height * scale)], fill=GRID, width=1)
            for y in range(0, height * scale, g):
                self.d.line([(0, y), (width * scale, y)], fill=GRID, width=1)

        if title:
            self.title(title)

    # ---------- 字体 ----------
    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self._fonts:
            path = (FONT_BOLD or FONT_PATH) if bold else FONT_PATH
            if path is None:
                raise RuntimeError("找不到中文字体，请设置 blockdiagram.FONT_PATH")
            self._fonts[key] = ImageFont.truetype(path, size * self.scale)
        return self._fonts[key]

    def S(self, v):
        return v * self.scale

    # ---------- 区块 ----------
    def box(self, x, y, w, h, text, fill=PERI_L, rounded=False, radius=26,
            size=32, bold=False, width=3, cls=Box, lh=None):
        b = cls(x, y, w, h, text, fill if fill else WHITE, rounded, radius)
        x0, y0, x1, y1 = self.S(x), self.S(y), self.S(x + w), self.S(y + h)
        if rounded:
            self.d.rounded_rectangle([x0, y0, x1, y1], radius=self.S(radius),
                                     fill=b.fill, outline=EDGE, width=self.S(width))
        else:
            self.d.rectangle([x0, y0, x1, y1], fill=b.fill, outline=EDGE,
                             width=self.S(width))
        self._text_center(b, size=size, bold=bold, lh=lh)
        return b

    def diamond(self, cx, cy, w, h, text, fill=DEC, size=30, width=3):
        b = Diamond(cx - w / 2.0, cy - h / 2.0, w, h, text, fill, False, 0)
        pts = [(self.S(cx), self.S(cy - h / 2.0)), (self.S(cx + w / 2.0), self.S(cy)),
               (self.S(cx), self.S(cy + h / 2.0)), (self.S(cx - w / 2.0), self.S(cy))]
        self.d.polygon(pts, fill=fill, outline=EDGE, width=self.S(width))
        self._text_center(b, size=size)
        return b

    def _text_center(self, b, size=32, bold=False, lh=None):
        f = self.font(size, bold)
        lines = b.text
        step = (lh if lh else size + 12) * self.scale
        y = self.S(b.cy) - step * len(lines) / 2.0
        for ln in lines:
            bb = self.d.textbbox((0, 0), ln, font=f)
            self.d.text((self.S(b.cx) - (bb[2] - bb[0]) / 2.0 - bb[0], y), ln,
                        font=f, fill=TXT)
            y += step

    # ---------- 连线（约束集中在这里） ----------
    def line(self, x1, y1, x2, y2, width=3, color=LINE, dash=None):
        """只允许正交：dx==0 或 dy==0，否则抛错，防止误画斜线。
        dash=(实线长度, 空白长度) 可画虚线（预留接口用），仍是正交线段。"""
        dx, dy = abs(x2 - x1), abs(y2 - y1)
        if dx > 0.6 and dy > 0.6:
            raise ValueError("禁止斜线: (%.1f,%.1f)->(%.1f,%.1f) dx=%.1f dy=%.1f"
                             % (x1, y1, x2, y2, dx, dy))
        if not dash:
            self.d.line([(self.S(x1), self.S(y1)), (self.S(x2), self.S(y2))],
                        fill=color, width=self.S(width))
            return
        # 虚线：沿主方向逐段绘制
        on, off = dash
        if dy <= 0.6:                      # 水平
            x = min(x1, x2); xe = max(x1, x2); y = y1
            while x < xe:
                seg = min(on, xe - x)
                self.d.line([(self.S(x), self.S(y)), (self.S(x + seg), self.S(y))],
                            fill=color, width=self.S(width))
                x += on + off
        else:                              # 垂直
            y = min(y1, y2); ye = max(y1, y2); x = x1
            while y < ye:
                seg = min(on, ye - y)
                self.d.line([(self.S(x), self.S(y)), (self.S(x), self.S(y + seg))],
                            fill=color, width=self.S(width))
                y += on + off

    def polyline(self, pts, width=3, color=LINE, dash=None):
        """直角折线：逐段校验，每段必须水平或垂直。"""
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.line(x1, y1, x2, y2, width=width, color=color, dash=dash)

    def link_h(self, small, big, width=3, y=None, dash=None):
        """小区块（在左或右）→ 大区块：纯水平直线，起点=小区块边框中心高度。"""
        yy = small.cy if y is None else y
        if small.cx < big.cx:
            self.line(small.r, yy, big.l, yy, width=width, dash=dash)
        else:
            self.line(small.l, yy, big.r, yy, width=width, dash=dash)

    def link_v(self, small, big, width=3, x=None, dash=None):
        """小区块（在上或下）→ 大区块：纯垂直直线。"""
        xx = small.cx if x is None else x
        if small.cy < big.cy:
            self.line(xx, small.b, xx, big.t, width=width, dash=dash)
        else:
            self.line(xx, small.t, xx, big.b, width=width, dash=dash)

    def link_L_hv(self, small, big, width=3):
        """
        直角折线：垂直出小区块 → 拐点 → 水平进入大区块的 左/右 边框。
        （小区块在大区块的正上/正下方，但横向错开时使用）
        """
        midy = small.b if small.cy < big.cy else small.t
        endy = big.t if small.cy < big.cy else big.b
        endx = big.l if small.cx < big.cx else big.r
        self.polyline([(small.cx, midy), (small.cx, endy), (endx, endy)], width=width)

    def link_L_vh(self, small, big, width=3):
        """
        直角折线：水平出小区块 → 拐点 → 垂直进入大区块的 上/下 边框。
        """
        endx = big.l if small.cx < big.cx else big.r
        endy = big.t if small.cy < big.cy else big.b
        x0 = small.r if small.cx < big.cx else small.l
        self.polyline([(x0, small.cy), (endx, small.cy), (endx, endy)], width=width)

    # ---------- 文字 ----------
    def label(self, x, y, text, size=26, vertical=False, color=LBL, anchor='center'):
        f = self.font(size)
        if vertical:
            tmp = Image.new("RGBA", (self.S(700), self.S(70)), (0, 0, 0, 0))
            td = ImageDraw.Draw(tmp)
            bb = td.textbbox((0, 0), text, font=f)
            td.text((0, 0), text, font=f, fill=color)
            tmp = tmp.crop((0, 0, max(bb[2] + 2, 2), max(bb[3] + 4, 2)))
            tmp = tmp.rotate(90, expand=True)
            self.img.paste(tmp, (int(self.S(x) - tmp.width / 2.0),
                                 int(self.S(y) - tmp.height / 2.0)), tmp)
            return
        bb = self.d.textbbox((0, 0), text, font=f)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        px, py = self.S(x), self.S(y)
        if anchor == 'center':
            px -= w / 2.0; py -= h / 2.0
        elif anchor == 'right':
            px -= w; py -= h / 2.0
        else:
            py -= h / 2.0
        self.d.text((px - bb[0], py - bb[1]), text, font=f, fill=color)

    def text(self, x, y, s, size=30, bold=False, color=TXT, anchor='left'):
        f = self.font(size, bold)
        bb = self.d.textbbox((0, 0), s, font=f)
        px, py = self.S(x), self.S(y)
        if anchor == 'center':
            px -= (bb[2] - bb[0]) / 2.0
        elif anchor == 'right':
            px -= (bb[2] - bb[0])
        self.d.text((px - bb[0], py - bb[1]), s, font=f, fill=color)

    def text_block(self, cx, cy, items, gap=14):
        """在同一中心点排版多行（各行可不同字号）。
        items: [(text, size, bold), ...]  以整体垂直居中。"""
        metrics = []
        for t, size, bold in items:
            f = self.font(size, bold)
            bb = self.d.textbbox((0, 0), t, font=f)
            metrics.append((t, f, bb, (bb[3] - bb[1]) + self.S(gap)))
        total = sum(m[3] for m in metrics)
        y = self.S(cy) - total / 2.0
        for t, f, bb, h in metrics:
            self.d.text((self.S(cx) - (bb[2] - bb[0]) / 2.0 - bb[0], y - bb[1]),
                        t, font=f, fill=TXT)
            y += h

    def title(self, text, size=44, y=40):
        self.text(self.W / 2.0, self.S(y) / self.scale, text, size=size,
                  bold=True, anchor='center')

    # ---------- 输出 ----------
    def save(self, path):
        self.img.save(path, "PNG")
        print("saved", path, self.img.size)
        return path
