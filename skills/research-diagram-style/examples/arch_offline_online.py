"""範例：系統架構圖（Offline / Online 兩層）。內容是一個通用的「文件問答＋預測」系統，
當作新系統架構圖的起點。

執行：python arch_offline_online.py            → 微軟正黑體、粉彩底色（report）
      python arch_offline_online.py classic    → 標楷體＋Times、黑白
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from diagram_kit import Canvas

theme = sys.argv[1] if len(sys.argv) > 1 else "report"
classic = theme == "classic"
c = Canvas(16, 11.9, theme=theme)


def col(name):
    """黑白畫法不上底色，分組只靠虛線框。"""
    return "white" if classic else name


# 外層兩個大框：白底、灰實線，標題用「英文（中文）」
c.panel(0.1, 0.1, 15.8, 6.0, "Offline（離線建置）", color="white", border="solid", title_size=10)
c.panel(0.1, 6.3, 15.8, 5.5, "Online（每次查詢）", color="white", border="solid", title_size=10)

# Offline：每個模組一欄、一個底色，欄內由上往下
cols = [("知識庫", "green", 3.0), ("預測模型", "peach", 7.2), ("語言模型", "grey", 11.4)]
bottoms = []
for title, color, x in cols:
    c.panel(x, 0.75, 3.9, 5.1, title, color=col(color), border="dashed" if classic else "solid")
for (title, color, x), (top, mid, bot) in zip(cols, [
    ("規範文件\nPDF · 網頁", "切段與向量化\n依章節切段", "檢索索引\n附原文出處"),
    ("歷史紀錄\n2015–2024", "模型訓練\n訓練與驗證", "預測模型\n輸出各方案分數"),
    ("開放權重模型\n約 8B 參數", "候選模型評估\n中文 · 工具呼叫", "本地部署\n提示範本固定格式"),
]):
    a = (c.box if color == "grey" else c.cylinder)(x + 0.3, 1.35, 3.3, 1.05, top, bold_first=True)
    b = c.box(x + 0.3, 2.95, 3.3, 0.95, mid, bold_first=True)
    d = c.box(x + 0.3, 4.55, 3.3, 0.95, bot, bold_first=True)
    c.arrow(a.b, b.t)
    c.arrow(b.b, d.t)
    bottoms.append(d)

# Online：使用者在左，代理人核心是一條橫跨的長方塊，工具在上方一字排開
c.person(1.45, 7.1, "使用者")
ask = c.box(0.2, 9.3, 2.6, 0.9, "提問\n問題 · 相關條件", bold_first=True)
c.panel(3.0, 6.95, 12.3, 3.75, "AI 代理人", color=col("yellow"), border="dashed" if classic else "solid",
        title_pos="bl")
core = c.box(3.3, 9.4, 11.7, 0.7, "代理人核心：解析問題 → 規劃並呼叫工具 → 彙整撰寫", bold_first=True)
c.arrow(ask.r, core.l)
tools = []
for (title, color, x), text in zip(cols, ["文件檢索\n條文段落與出處", "預測\n各方案分數",
                                          "語言模型\n撰寫回覆草稿"]):
    t = c.box(x + 0.3, 7.5, 3.3, 0.95, text, bold_first=True)
    c.arrow(t.b, (t.cx, core.y), both=True)          # 工具與核心之間是雙向箭頭
    tools.append(t)

# 離線產物供線上使用：橘色虛線由上框垂直接到下框
for d, t in zip(bottoms, tools):
    c.arrow(d.b, t.t, style="offline")

out = c.box(core.cx - 2.1, 10.8, 4.2, 0.88, "結構化回覆\n附引用出處", bold_first=True)
c.arrow(core.b, out.t)

c.save(os.path.join(HERE, "arch_offline_online" + ("_classic" if classic else "")))
