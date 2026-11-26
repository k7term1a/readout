# research-diagram-style：正式文件的流程圖與模型架構圖

用一套固定的畫法畫計畫書、成果報告裡的流程圖、系統架構圖與模型 backbone 圖。產出是一支 Python 腳本（matplotlib）加上 300 dpi PNG 與 SVG；腳本就是圖的原始檔，要改圖就改腳本重跑。

## 有沒有 skill 的差別

同一段文字描述，各交給一個沒有 skill 的 Claude 和一個有 skill 的 Claude 畫。三個案例的內容都是測試用的假資料。

### 流程圖

請求：資料清洗流程，七個步驟，其中插補模型是事先離線訓練好的。

| 沒有 skill | 使用 skill |
|---|---|
| ![流程圖：沒有 skill](../../docs/images/diagram-flow-without.png) | ![流程圖：使用 skill](../../docs/images/diagram-flow-with.png) |

沒有 skill 時畫成由上到下的直排，顏色塗在方塊上；使用 skill 時是由左到右、白底黑框，顏色只留給背後的分組，離線訓練的模型用橘色虛線接進來。

### 模型 backbone 圖

請求：ViT 影像分類器，patch 切分與投影、Transformer Encoder ×12、分類頭。

| 沒有 skill | 使用 skill |
|---|---|
| <img src="../../docs/images/diagram-model-without.png" alt="backbone 圖：沒有 skill" width="450"> | <img src="../../docs/images/diagram-model-with.png" alt="backbone 圖：使用 skill" width="302"> |

兩邊結構都正確。沒有 skill 時由上到下，Encoder 另外展開在右側；使用 skill 時由下到上（輸入在最下、輸出在最上），重複的區塊用灰框加「×12」包在主幹裡，輸入輸出不畫成方塊，同一種運算固定同一個顏色（三個 LayerNorm 同色、Linear 與 MLP 同色）。

### 系統架構圖

請求：離線三個模組各自產出一個模型或索引，線上由 LLM 代理人呼叫三個工具。

| 沒有 skill | 使用 skill |
|---|---|
| ![系統架構圖：沒有 skill](../../docs/images/diagram-arch-without.png) | ![系統架構圖：使用 skill](../../docs/images/diagram-arch-with.png) |

使用 skill 時固定是上下兩層 Offline／Online，離線每個模組一個色塊欄，使用者是人形圖示，離線產物以橘色虛線垂直接到線上對應的工具。

沒有 skill 時畫出來的圖本身也是乾淨可用的；skill 的作用是把畫法固定下來，讓同一份文件裡的圖一致。

## 評測數字

每個案例 10 條檢核，有、無 skill 各跑一次：

| 案例 | 使用 skill | 沒有 skill |
|---|---|---|
| 流程圖 | 10 / 10 | 7 / 10 |
| 模型 backbone 圖 | 10 / 10 | 8 / 10 |
| 系統架構圖 | 10 / 10 | 6 / 10 |

讀這張表要注意：

- 檢核分兩類。「通用品質」（有 PNG 與原始檔、中文不缺字、文字不溢出、連線走直角）兩邊都全過；差距全部來自「風格」類檢核與有沒有附圖說。風格類檢核是照這個 skill 的規格寫的，量的是「像不像這套畫法」，不是「圖好不好」。
- 每組只跑一次，沒有重複；評分是看圖逐條判定，不是獨立的評分者。
- 使用 skill 平均多用約 18% 的 token（讀規格與範例），時間相近；畫圖腳本較短（63–105 行對 143–174 行）。

測試案例在 [`evals/`](evals)。

## 兩種主題

| `report`（預設） | `classic` |
|---|---|
| ![report 主題](examples/arch_offline_online.png) | ![classic 主題](examples/arch_offline_online_classic.png) |
| 微軟正黑體、粉彩分組底色 | 標楷體＋Times New Roman、黑白、灰虛線分組框 |

## 用法

跟 Claude 說「畫一張流程圖」「畫這個模型的 backbone 圖」「畫系統架構圖」，並描述步驟或貼上方法段落；不需要上傳論文。Claude 會在你的專案裡寫一支腳本並執行：

```python
from diagram_kit import Canvas

c = Canvas(16, 4)                                   # 寬、高（cm）
c.panel(0.15, 0.25, 15.7, 3.0, "資料前處理", color="green")
a = c.box(0.5, 1.2, 3.0, 1.2, "原始資料\n2015–2024")
b = c.box(4.2, 1.2, 3.0, 1.2, "清洗與對齊\n每 6 h")
c.arrow(a.r, b.l)
c.save("fig01_preprocess")                          # → fig01_preprocess.png / .svg
```

存檔時會檢查文字有沒有超出方塊、方塊有沒有重疊、有沒有斜線，並印出來。

需要 Python 3.9 以上與 matplotlib。風格規格見 [`style-spec.md`](references/style-spec.md)，色票見 [`palette.md`](references/palette.md)，範例腳本在 [`examples/`](examples)。給 Claude 的完整指示在 [`SKILL.md`](SKILL.md)。
