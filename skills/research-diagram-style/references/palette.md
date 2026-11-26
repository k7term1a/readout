# 色票

`diagram_kit.py` 裡的 `PANEL`、`ROLE`、`ACCENT` 就是這張表。

## 線與字

| 用途 | 色碼 |
|---|---|
| 方塊框線、箭頭、文字 | `#111111` |
| 模型層框線 | `#444444` |
| 次要文字（卡片內的補充） | `#555555` |
| 分組框虛線 | `#A6A6A6` |
| 離線產物供線上使用（虛線箭頭） | `#C55A11` |

## 流程圖分組底色（`panel` 的 `color`）

| 名稱 | 色碼 | 適合用在 | 同色系實線框（`border="solid"`） |
|---|---|---|---|
| `green` | `#E2EFDA` | 離線建置、資料前處理、資料與證據 | `#7AA66A` |
| `yellow` | `#FFF2CC` | 線上運作、每日運作、代理人、工具呼叫 | `#D9B45A` |
| `peach` | `#FBE3D6` | 排程、最佳化、預測模型 | `#D99A6C` |
| `purple` | `#EDE3F3` | 影像、知識庫、撰寫與輸出 | `#A58CC0` |
| `grey` | `#EDEDED` | 語言模型、解析、其他 | `#A6A6A6` |

同一份文件裡，一個模組從頭到尾用同一個底色：總覽圖裡某模組是綠色，後面單獨畫那個模組的細部圖時仍然是綠色。新文件先在總覽圖決定每個模組的顏色，後面的細部圖沿用。

綠色與黃色另有一層固定語意：**綠＝離線、黃＝線上**。

## 模型層顏色（`block` 的 `role`）

| role | 色碼 | 用在 |
|---|---|---|
| `conv` | `#FFE0B2` | Conv、Attention、ConvBlock、UNet 等主要運算 |
| `norm` | `#EEF5C8` | GroupNorm、LayerNorm、Add & Norm、活化函數、Dropout、遮罩 |
| `linear` | `#D6E4F5` | Linear、Feed Forward、投影 |
| `pool` | `#E8DEF2` | 池化、上採樣、沿維度平均 |
| `io` | `#F8D7DA` | Concat、Embedding、輸入端的組合 |
| `out` | `#D5E8D4` | Softmax、取樣、最終產出 |
| `group` | `#F2F2F2` | 重複區塊外框（框線 `#777777`） |

這組配色與 Transformer 原論文的架構圖是同一路：Attention 橘、Feed Forward 藍、Add & Norm 黃綠、Embedding 粉紅、Softmax 綠。

## 分層示意卡片（`card` 的 `accent`）

| 名稱 | 框線／標題字 | 底色 |
|---|---|---|
| `blue` | `#2E6DB4` | `#EAF1FA` |
| `orange` | `#C9731F` | `#FCF1E6` |
| `green` | `#3A8F5C` | `#EAF5EE` |
| `grey` | `#8A8A8A` | `#F5F5F5` |

## 黑白畫法（`theme="classic"`）

不用色票。方塊白底黑框，分組框是灰色虛線（`#7F7F7F`）加白底或淺灰底（`#D9D9D9`）。
