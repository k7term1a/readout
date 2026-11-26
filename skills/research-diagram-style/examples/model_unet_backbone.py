"""範例：模型 backbone 圖。UNet 骨幹，旁邊展開重複使用的 ConvBlock。

執行：python model_unet_backbone.py   → 同資料夾產生 model_unet_backbone.png / .svg
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from diagram_kit import Canvas

c = Canvas(9.0, 11.6)

c.text(0.4, 0.35, "(a)  UNet 骨幹", size=10, weight="bold", ha="left")
c.text(0.4, 0.82, "（編碼端與解碼端各兩層）", size=8, ha="left")

# 主幹由下往上：輸入在最下面、輸出在最上面
layers = c.stack(0.5, 10.15, 3.3, 0.55, 0.27, [
    ("ConvBlock 16", "conv"), ("AvgPool ↓2", "pool"),
    ("ConvBlock 32", "conv"), ("AvgPool ↓2", "pool"),
    ("ConvBlock 64", "conv"), ("Upsample + Concat", "pool"),
    ("ConvBlock 32", "conv"), ("Upsample + Concat", "pool"),
    ("ConvBlock 16", "conv"), ("Conv 1×1", "conv"),
])
first, last = layers[0], layers[-1]
c.arrow((first.cx, 10.55), first.b)
c.text(first.cx, 10.80, "輸入 3 ch · 64×64", size=9)
c.arrow(last.t, (last.cx, last.y - 0.42))
c.text(last.cx, last.y - 0.65, "輸出 1 ch", size=9)

# skip connection：從編碼端右側繞出去，接到對應的 Upsample + Concat
c.arrow(layers[0].r, layers[7].r, via="hvh", mid=4.5)
c.arrow(layers[2].r, layers[5].r, via="hvh", mid=4.15)

# 把重複用到的 ConvBlock 展開畫在旁邊
c.group(5.0, 2.7, 3.6, 6.55, title="ConvBlock")
c.stack(5.3, 9.0, 3.0, 0.55, 0.22, [
    ("Conv 3×3", "conv"), ("GroupNorm", "norm"), ("SiLU", "norm"), ("Dropout2d", "norm"),
    ("Conv 3×3", "conv"), ("GroupNorm", "norm"), ("SiLU", "norm"),
])

c.text(0.4, 11.25, "ConvBlock 後的數字是輸出通道數", size=7.5, ha="left")

c.save(os.path.join(HERE, "model_unet_backbone"))
