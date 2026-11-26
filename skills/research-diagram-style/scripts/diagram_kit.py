"""diagram_kit — 計畫書／成果報告用的流程圖與模型架構圖繪圖元件。

座標一律是公分，原點在左上角，y 向下；字級是 pt。畫布寬度就是圖放進 Word 的寬度，
所以這裡寫的字級就是印出來的字級。

    from diagram_kit import Canvas
    c = Canvas(16, 9.9)                      # 寬 16 cm、高 9.9 cm
    p = c.panel(0.15, 0.25, 15.7, 4.0, "離線建置", color="green")
    a = c.box(0.4, 2.1, 2.25, 0.9, "原始資料\n2015 起")
    b = c.box(3.2, 2.35, 2.25, 0.9, "前處理\n對齊與清洗")
    c.arrow(a.r, b.l)
    c.save("fig_flow")                       # 產生 fig_flow.png（300 dpi）與 fig_flow.svg

風格規格見 references/style-spec.md。
"""
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle, Wedge

for _s in (sys.stdout, sys.stderr):   # Windows 主控台預設 cp950，檢查訊息會變亂碼
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

INK = "#111111"
GREY_TEXT = "#555555"

# 分組底色（流程圖）。
PANEL = {
    "green": "#E2EFDA",   # 資料／離線建置
    "yellow": "#FFF2CC",  # 線上／每日運作
    "peach": "#FBE3D6",   # 最佳化／排程／預測模型
    "purple": "#EDE3F3",  # 影像／知識庫／撰寫輸出
    "grey": "#EDEDED",    # 語言模型／其他
    "white": "#FFFFFF",
    "none": "none",
}
# 分組框線色，只有 solid 框線時使用。
PANEL_EDGE = {
    "green": "#7AA66A", "yellow": "#D9B45A", "peach": "#D99A6C",
    "purple": "#A58CC0", "grey": "#A6A6A6", "white": "#7F7F7F", "none": "#7F7F7F",
}
# 模型架構圖的層色。
ROLE = {
    "conv": "#FFE0B2",    # 卷積、ConvBlock、UNet 等主要運算
    "norm": "#EEF5C8",    # 正規化、活化函數、dropout、遮罩
    "linear": "#D6E4F5",  # 全連接、投影
    "pool": "#E8DEF2",    # 池化、上採樣、沿維度平均
    "io": "#F8D7DA",      # concat、embedding、輸入端的組合
    "out": "#D5E8D4",     # 取樣、softmax、輸出端
    "group": "#F2F2F2",   # 重複區塊的外框
    "white": "#FFFFFF",
}
BLOCK_EDGE = "#444444"
# 三色分層示意圖：深色框線＋同色系淺底＋同色標題字。
ACCENT = {
    "blue": ("#2E6DB4", "#EAF1FA"),
    "orange": ("#C9731F", "#FCF1E6"),
    "green": ("#3A8F5C", "#EAF5EE"),
    "grey": ("#8A8A8A", "#F5F5F5"),
}

THEMES = {
    # 微軟正黑體、白底黑框方塊、粉彩分組底色。
    "report": dict(
        family=["Microsoft JhengHei", "Noto Sans CJK TC", "PingFang TC", "DejaVu Sans"],
        weight="normal", size=8, box_lw=1.0, arrow_lw=0.9,
        offline="#C55A11", panel_edge="#A6A6A6", panel_lw=1.0,
    ),
    # 黑白畫法：標楷體＋Times New Roman 粗體、粗黑框、灰色虛線分組框。
    "classic": dict(
        family=["Times New Roman", "DFKai-SB", "BiauKai", "DejaVu Serif"],
        weight="normal", size=9, box_lw=1.5, arrow_lw=1.3,
        offline="#111111", panel_edge="#7F7F7F", panel_lw=1.6,
    ),
}

_FONT_FILES = [
    "C:/Windows/Fonts/msjh.ttc", "C:/Windows/Fonts/msjhbd.ttc",
    "C:/Windows/Fonts/kaiu.ttf", "C:/Windows/Fonts/times.ttf", "C:/Windows/Fonts/timesbd.ttf",
]


def _pt(size):
    """pt 換成公分。"""
    return size / 72 * 2.54


def _text_width(s, size):
    """估計一行字的寬度（公分），只用在圖例排版。"""
    em = sum(1.0 if ord(ch) > 0x2E7F else 0.55 for ch in s)
    return em * _pt(size)


class Node:
    """一個方塊。l / r / t / b 是四邊中點，side() 取邊上任意位置。"""

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    @property
    def cx(self): return self.x + self.w / 2
    @property
    def cy(self): return self.y + self.h / 2
    @property
    def l(self): return (self.x, self.cy)
    @property
    def r(self): return (self.x + self.w, self.cy)
    @property
    def t(self): return (self.cx, self.y)
    @property
    def b(self): return (self.cx, self.y + self.h)

    def side(self, which, frac=0.5):
        """which 是 'l' 'r' 't' 'b'；frac 是沿該邊由左到右（或由上到下）的比例。"""
        if which == "t": return (self.x + self.w * frac, self.y)
        if which == "b": return (self.x + self.w * frac, self.y + self.h)
        if which == "l": return (self.x, self.y + self.h * frac)
        return (self.x + self.w, self.y + self.h * frac)


class Canvas:
    def __init__(self, width_cm=16, height_cm=9, theme="report"):
        self.W, self.H = width_cm, height_cm
        self.theme = dict(THEMES[theme])
        for f in _FONT_FILES:
            if os.path.exists(f):
                try:
                    fm.fontManager.addfont(f)
                except Exception:
                    pass
        have = {f.name for f in fm.fontManager.ttflist}
        family = [f for f in self.theme["family"] if f in have]
        if not any(f in have for f in self.theme["family"][:2]):
            print(f"  [check] 找不到 {self.theme['family'][:2]}，中文可能變成方框；請安裝字型或改 THEMES")
        plt.rcParams["font.family"] = family or ["DejaVu Sans"]
        plt.rcParams["mathtext.fontset"] = "dejavusans" if theme == "report" else "stix"
        plt.rcParams["svg.fonttype"] = "none"   # SVG 裡保留文字，之後可在 Inkscape / PowerPoint 改字
        self.fig = plt.figure(figsize=(width_cm / 2.54, height_cm / 2.54))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, width_cm)
        self.ax.set_ylim(height_cm, 0)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self._z = 1
        self._checks = []   # (text artists, node, 說明) 存檔時檢查文字有沒有超出方塊
        self._boxes = []
        self._paths = []

    # ---------- 基本元件 ----------
    def _nz(self):
        self._z += 1
        return self._z

    def text(self, x, y, s, size=None, weight=None, color=INK, ha="center", va="center", style="normal"):
        """自由文字：輸入輸出標註、維度、小註。"""
        return self.ax.text(x, y, s, fontsize=size or self.theme["size"], color=color, ha=ha, va=va,
                            fontweight=weight or self.theme["weight"], fontstyle=style, zorder=self._nz())

    def _lines(self, node, text, size, bold_first, color, sub_color=None, align="center", pad=0.15):
        size = size or self.theme["size"]
        lines = text.split("\n")
        step = _pt(size) * 1.2
        y0 = node.cy - step * (len(lines) - 1) / 2
        arts = []
        for i, line in enumerate(lines):
            w = "bold" if (bold_first and i == 0) else self.theme["weight"]
            col = color if (i == 0 or not sub_color) else sub_color
            x = node.cx if align == "center" else node.x + pad
            arts.append(self.ax.text(x, y0 + i * step, line, fontsize=size, color=col, fontweight=w,
                                     ha=align, va="center_baseline", zorder=self._nz()))
        self._checks.append((arts, node, lines[0]))
        return arts

    def box(self, x, y, w, h, text="", size=None, bold_first=False, fill="#FFFFFF", edge=INK, lw=None,
            dashed=False, align="center"):
        """流程圖的步驟方塊：白底、黑框、直角。bold_first=True 時第一行粗體當標題、其餘行當說明。"""
        n = Node(x, y, w, h)
        self.ax.add_patch(Rectangle((x, y), w, h, fc=fill, ec=edge, lw=lw or self.theme["box_lw"],
                                    ls=(0, (4, 2.5)) if dashed else "-", zorder=self._nz()))
        if text:
            self._lines(n, text, size, bold_first, INK, align=align)
        self._boxes.append(n)
        return n

    def block(self, x, y, w, h, text="", role="conv", size=None, bold_first=False, radius=0.08):
        """模型架構圖的層：粉彩底、深灰框、小圓角。role 見 ROLE，同一種運算用同一個顏色。"""
        n = Node(x, y, w, h)
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                         fc=ROLE.get(role, role), ec=BLOCK_EDGE, lw=1.0, zorder=self._nz()))
        if text:
            self._lines(n, text, size or 9, bold_first, INK)
        self._boxes.append(n)
        return n

    def group(self, x, y, w, h, title=None, times=None, radius=0.15):
        """模型圖裡的重複區塊外框（淺灰圓角）。title 寫在框內上方，times 例如 '×4' 寫在框外右側。"""
        n = Node(x, y, w, h)
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                         fc=ROLE["group"], ec="#777777", lw=1.0, zorder=self._nz()))
        if title:
            self.text(n.cx, y + 0.38, title, size=9, weight="bold")
        if times:
            self.text(x + w + 0.12, n.cy, times, size=9, ha="left")
        return n

    def panel(self, x, y, w, h, title=None, color="green", border="dashed", title_pos="tl",
              title_size=None, title_color=INK, radius=0.08):
        """分組底色框。border: 'dashed'（灰虛線）、'solid'（同色系實線）、
        'none'。title_pos: 'tl' 左上、'bl' 左下、'tr' 右上。"""
        n = Node(x, y, w, h)
        fc = PANEL.get(color, color)
        if border == "dashed":
            ec, ls, lw = self.theme["panel_edge"], (0, (4, 2.5)), self.theme["panel_lw"]
        elif border == "solid":
            ec, ls, lw = PANEL_EDGE.get(color, "#7F7F7F"), "-", 1.2
        else:
            ec, ls, lw = "none", "-", 0
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                         fc=fc, ec=ec, lw=lw, ls=ls, zorder=self._nz()))
        if title:
            size = title_size or self.theme["size"] + 0.5
            ty = y + 0.33 if title_pos[0] == "t" else y + h - 0.33
            if title_pos[1] == "l":
                self.text(x + 0.22, ty, title, size=size, weight="bold", color=title_color, ha="left")
            else:
                self.text(x + w - 0.22, ty, title, size=size, weight="bold", color=title_color, ha="right")
        return n

    def card(self, x, y, w, h, title, body="", accent="blue", size=None, radius=0.12):
        """三色分層示意圖的卡片：深色粗框、同色淺底、同色粗體標題、深灰內文靠左。"""
        edge, fill = ACCENT[accent]
        n = Node(x, y, w, h)
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                         fc=fill, ec=edge, lw=1.6, zorder=self._nz()))
        size = size or self.theme["size"]
        step = _pt(size) * 1.5
        self.text(x + 0.3, y + 0.42, title, size=size + 1.5, weight="bold", color=edge, ha="left")
        for i, line in enumerate(body.split("\n") if body else []):
            self.text(x + 0.3, y + 0.42 + step * (i + 1.3), line, size=size, color="#333333", ha="left")
        self._boxes.append(n)
        return n

    def cylinder(self, x, y, w, h, text="", size=None, bold_first=False, cap=0.22):
        """資料庫／資料集（圓柱）。"""
        n = Node(x, y, w, h)
        lw = self.theme["box_lw"]
        z = self._nz()
        self.ax.add_patch(Ellipse((n.cx, y + h - cap / 2), w, cap, fc="#FFFFFF", ec=INK, lw=lw, zorder=z))
        self.ax.add_patch(Rectangle((x, y + cap / 2), w, h - cap, fc="#FFFFFF", ec="none", zorder=z + 0.1))
        for xx in (x, x + w):
            self.ax.add_line(Line2D([xx, xx], [y + cap / 2, y + h - cap / 2], color=INK, lw=lw, zorder=z + 0.2))
        self.ax.add_patch(Ellipse((n.cx, y + cap / 2), w, cap, fc="#FFFFFF", ec=INK, lw=lw, zorder=z + 0.3))
        self._z = int(z + 1)
        if text:
            shifted = Node(x, y + cap / 2, w, h - cap / 2)
            self._lines(shifted, text, size, bold_first, INK)
            self._checks[-1] = (self._checks[-1][0], n, self._checks[-1][2])
        self._boxes.append(n)
        return n

    def person(self, cx, y, label="", size=None, scale=1.0):
        """使用者圖示：圓頭加半圓肩膀的線條圖，標籤寫在下方。"""
        r = 0.28 * scale
        z = self._nz()
        self.ax.add_patch(Wedge((cx, y + r * 4.1), r * 1.75, 180, 360, fc="#FFFFFF", ec=INK,
                                lw=1.4, zorder=z))
        self.ax.add_patch(Circle((cx, y + r), r, fc="#FFFFFF", ec=INK, lw=1.4, zorder=z + 0.1))
        self.ax.add_line(Line2D([cx - r * 1.75, cx + r * 1.75], [y + r * 4.1, y + r * 4.1], color=INK,
                                lw=1.4, zorder=z + 0.1))
        if label:
            self.text(cx, y + r * 4.1 + 0.3, label, size=size, weight="bold")
        return Node(cx - r * 1.75, y, r * 3.5, r * 4.1)

    def plus(self, cx, cy, r=0.17, symbol="+"):
        """殘差相加／合流的圓圈節點。"""
        self.ax.add_patch(Circle((cx, cy), r, fc="#FFFFFF", ec=BLOCK_EDGE, lw=1.0, zorder=self._nz()))
        self.ax.text(cx, cy, symbol, fontsize=8, ha="center", va="center_baseline", color=INK,
                     zorder=self._nz())
        return Node(cx - r, cy - r, 2 * r, 2 * r)

    # ---------- 連線 ----------
    def path(self, points, style="flow", head=True, both=False, label=None, label_at=None,
             label_size=None, label_color=INK, color=None, lw=None):
        """折線箭頭。style: 'flow' 黑實線；'offline' 橘色虛線（離線產物供線上使用）；'soft' 灰實線。
        所有轉折都走水平或垂直，箭頭是實心小三角。"""
        col = color or {"flow": INK, "offline": self.theme["offline"], "soft": "#8A8A8A"}[style]
        lw = lw or self.theme["arrow_lw"]
        ls = (0, (4, 2.5)) if style == "offline" else "-"
        hl, hw = 0.13 + lw * 0.03, 0.045 + lw * 0.015
        pts = [tuple(p) for p in points]
        self._paths.append(pts)

        def trim(p_end, p_prev):
            d = math.hypot(p_end[0] - p_prev[0], p_end[1] - p_prev[1]) or 1
            return (p_end[0] - (p_end[0] - p_prev[0]) / d * hl * 0.8,
                    p_end[1] - (p_end[1] - p_prev[1]) / d * hl * 0.8)

        line = list(pts)
        if head:
            line[-1] = trim(pts[-1], pts[-2])
        if both:
            line[0] = trim(pts[0], pts[1])
        z = self._nz()
        self.ax.add_line(Line2D([p[0] for p in line], [p[1] for p in line], color=col, lw=lw, ls=ls,
                                solid_joinstyle="miter", solid_capstyle="butt", dash_capstyle="butt",
                                zorder=z))

        def tri(p_end, p_prev):
            d = math.hypot(p_end[0] - p_prev[0], p_end[1] - p_prev[1]) or 1
            ux, uy = (p_end[0] - p_prev[0]) / d, (p_end[1] - p_prev[1]) / d
            bx, by = p_end[0] - ux * hl, p_end[1] - uy * hl
            self.ax.add_patch(Polygon([p_end, (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)],
                                      closed=True, fc=col, ec=col, lw=0.3, zorder=z + 0.1))
        if head:
            tri(pts[-1], pts[-2])
        if both:
            tri(pts[0], pts[1])
        if label:
            lx, ly = label_at or ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2 - 0.2)
            self.text(lx, ly, label, size=label_size or self.theme["size"] - 0.5, color=label_color,
                      weight="normal")

    def arrow(self, p0, p1, via=None, mid=None, **kw):
        """兩點之間的箭頭。via: None 直線；'hv' 先水平後垂直；'vh' 先垂直後水平；
        'hvh' 水平—垂直—水平（mid 是中段的 x）；'vhv' 垂直—水平—垂直（mid 是中段的 y）。"""
        (x0, y0), (x1, y1) = p0, p1
        if via == "hv":
            pts = [p0, (x1, y0), p1]
        elif via == "vh":
            pts = [p0, (x0, y1), p1]
        elif via == "hvh":
            m = (x0 + x1) / 2 if mid is None else mid
            pts = [p0, (m, y0), (m, y1), p1]
        elif via == "vhv":
            m = (y0 + y1) / 2 if mid is None else mid
            pts = [p0, (x0, m), (x1, m), p1]
        else:
            pts = [p0, p1]
        self.path(pts, **kw)

    def dot(self, x, y, r=0.06):
        """分岔／匯流處的實心小圓點。"""
        self.ax.add_patch(Circle((x, y), r, fc=INK, ec=INK, zorder=self._nz()))

    def stack(self, x, y_bottom, w, h, gap, items, size=None):
        """由下往上疊一串層並自動接上箭頭（模型架構圖的主幹）。
        items 是 [(文字, role), ...]，第一個在最下面。回傳 Node 清單。"""
        nodes = []
        for i, (text, role) in enumerate(items):
            y = y_bottom - h - i * (h + gap)
            nodes.append(self.block(x, y, w, h, text, role=role, size=size))
            if i:
                self.arrow(nodes[i - 1].t, nodes[i].b)
        return nodes

    # ---------- 圖例與輸出 ----------
    def legend(self, y, items=(("flow", "資料 / 流程"), ("offline", "離線產物供線上使用")),
               x_center=None, size=None, gap=1.3):
        """圖例放在圖的正下方置中，每項是一小段箭頭加說明。只有用到兩種以上線型時才需要。"""
        size = size or self.theme["size"] - 0.5
        seg = 0.75
        widths = [seg + 0.15 + _text_width(lbl, size) for _, lbl in items]
        total = sum(widths) + gap * (len(items) - 1)
        x = (x_center if x_center is not None else self.W / 2) - total / 2
        for (style, lbl), wd in zip(items, widths):
            self.path([(x, y), (x + seg, y)], style=style)
            self.text(x + seg + 0.15, y, lbl, size=size, ha="left", weight="normal")
            x += wd + gap

    def check(self):
        """回傳排版問題清單：文字超出方塊、方塊互相重疊、元件超出畫布。"""
        self.fig.canvas.draw()
        inv = self.ax.transData.inverted()
        issues = []
        for arts, n, name in self._checks:
            for a in arts:
                bb = a.get_window_extent()
                (x0, y0), (x1, y1) = inv.transform((bb.x0, bb.y0)), inv.transform((bb.x1, bb.y1))
                if abs(x1 - x0) > n.w - 0.08:
                    issues.append(f"文字比方塊寬：「{a.get_text()}」寬 {abs(x1 - x0):.2f} cm，方塊寬 {n.w:.2f} cm")
            total_h = len(arts) * _pt(arts[0].get_fontsize()) * 1.2
            if total_h > n.h - 0.04:
                issues.append(f"文字比方塊高：「{name}…」共 {len(arts)} 行，需要 {total_h:.2f} cm，方塊高 {n.h:.2f} cm")
        for pts in self._paths:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if abs(x0 - x1) > 0.02 and abs(y0 - y1) > 0.02:
                    issues.append(f"斜線：({x0:.2f}, {y0:.2f}) → ({x1:.2f}, {y1:.2f})，請對齊兩端或用 via= 走直角")
        bs = self._boxes
        for i in range(len(bs)):
            a = bs[i]
            if a.x < 0 or a.y < 0 or a.x + a.w > self.W or a.y + a.h > self.H:
                issues.append(f"方塊超出畫布：({a.x:.2f}, {a.y:.2f}, {a.w:.2f}, {a.h:.2f})")
            for b in bs[i + 1:]:
                if a.x < b.x + b.w and b.x < a.x + a.w and a.y < b.y + b.h and b.y < a.y + a.h:
                    issues.append(f"方塊重疊：({a.x:.2f}, {a.y:.2f}) 與 ({b.x:.2f}, {b.y:.2f})")
        return issues

    def save(self, stem, dpi=300, formats=("png", "svg")):
        """存成 stem.png（300 dpi）與 stem.svg，並印出排版檢查結果。"""
        issues = self.check()
        for ext in formats:
            self.fig.savefig(f"{stem}.{ext}", dpi=dpi, facecolor="white")
        plt.close(self.fig)
        print(f"saved {stem}.({', '.join(formats)})  {self.W} x {self.H} cm")
        for s in issues:
            print("  [check]", s)
        if not issues:
            print("  [check] 沒有文字溢出或方塊重疊")
        return issues
