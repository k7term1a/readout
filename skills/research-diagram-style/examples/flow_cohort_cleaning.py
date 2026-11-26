"""範例：流程圖。資料清洗流程，上列篩選、下列插補與切分，離線訓練的插補模型用橘色虛線接進來。
人數為示意用的假資料。

執行：python flow_cohort_cleaning.py   → 同資料夾產生 flow_cohort_cleaning.png / .svg
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from diagram_kit import Canvas

c = Canvas(16, 6.9)

# 上列：研究世代篩選（由左到右）
c.panel(0.15, 0.25, 15.7, 2.2, "研究世代篩選", color="yellow")

GAP = 0.5
Y1, H1 = 0.85, 1.3
texts1 = [
    (3.0, "醫院電子病歷\n2003–2021\n約 120,000 人"),
    (3.3, "篩選第二型糖尿病\nICD-10 E11\n58,400 人"),
    (4.2, "排除 index date 前\n已 ESKD 或 eGFR < 15\n剩 51,200 人"),
    (3.1, "排除追蹤不足 90 天\n剩 43,270 人"),
]
row1, x = [], 0.45
for w, t in texts1:
    row1.append(c.box(x, Y1, w, H1, t))
    x += w + GAP
for a, b in zip(row1, row1[1:]):
    c.arrow(a.r, b.l)

# 下列左：離線建置（插補模型事先訓練好）
Y2 = 2.95            # 下列分組框的上緣
CY = Y2 + 1.75       # 下列主鏈的中心線
c.panel(0.15, Y2, 5.3, 3.2, "離線建置（事先完成）", color="green")
src = c.box(0.45, CY - 0.5, 1.9, 1.0, "電子病歷\n2003–2015")
mice = c.box(2.85, CY - 0.5, 2.3, 1.0, "MICE 插補模型\n訓練完成後固定")
c.arrow(src.r, mice.l)

# 下列右：插補與資料切分
c.panel(5.75, Y2, 10.1, 3.2, "插補與資料切分", color="yellow", title_pos="tr")
imp = c.box(6.05, CY - 0.65, 2.3, 1.3, "檢驗值缺漏插補\n套用 MICE 模型\n（不重新訓練）")
lm = c.box(8.75, CY - 0.65, 2.5, 1.3, "landmark 切分\n觀察窗 3 年\ngap 90 天")
sp = c.box(11.65, CY - 0.45, 1.7, 0.9, "資料切分\n70 / 15 / 15")
outs = [c.box(13.75, CY + dy - 0.3, 1.8, 0.6, t)
        for dy, t in [(-0.85, "訓練集 70%"), (0.0, "驗證集 15%"), (0.85, "測試集 15%")]]

c.arrow(imp.r, lm.l)
c.arrow(lm.r, sp.l)
for o in outs:                                   # 同一條垂直幹線分出三個結果
    c.arrow(sp.r, o.l, via="hvh", mid=13.55)

# 上列末端接到下列開頭：走兩個分組框之間的空隙
c.arrow(row1[-1].b, imp.t, via="vhv", mid=2.7)

# 離線產物供清洗時使用：橘色虛線
c.arrow(mice.r, imp.l, style="offline")

c.legend(6.5, items=(("flow", "資料 / 流程"), ("offline", "離線產物供清洗時使用")))
c.save(os.path.join(HERE, "flow_cohort_cleaning"))
