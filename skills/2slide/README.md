# 2slide：論文報告簡報

把論文內容做成實驗室風格的 .pptx 初稿。文字放在文字方塊、架構圖用原生圖形繪製，之後可以在 PowerPoint 裡繼續修改。

## 導覽列與封面

![單排（左）與雙排（右）](../../docs/images/nav.png)

兩種導覽列（單排／雙排）× 三種密度（文字型／平衡型／圖像型），可以任意搭配，同一份內容不用重寫。

![置中封面（左）與論文封面（右）](../../docs/images/covers.png)

詳見 [簡報風格：導覽列、封面、密度](../../docs/styles.md)。

## 強調重點

![結論橫條：點擊前（左）與點擊後（右）](../../docs/images/conclusion.png)

![截圖標註：依序出現，最後回到統整畫面](../../docs/images/marks.png)

詳見 [強調重點：結論橫條與截圖標註](../../docs/emphasis.md)。

## 架構圖與時間軸

![全貌 → 逐一聚焦 → 沿用同一張圖並換掉一個元件](../../docs/images/diagram.png)

![時間軸](../../docs/images/timeline.png)

詳見 [架構圖、漸進聚焦、時間軸](../../docs/diagrams.md)。

以上截圖皆來自範例與自製假圖，不含論文截圖。

## 用法

在 Claude 裡上傳論文 PDF，說「幫我做這篇的 lab meeting 簡報，用單排、平衡型」。Claude 會把內容寫成 `deck.json`，再渲染成 .pptx，並附上「顏色 → 概念」對照表。

只要渲染器的話可以直接用命令列：

```bash
uv tool install git+https://github.com/k7term1a/readout
readout-slide deck.json -o talk.pptx --nav double --density visual
readout-slide deck.json -o talk.pptx --all-densities   # 一次輸出三種密度
readout-slide deck.json -o talk.pptx --keyframes       # 不用動畫，每一下點擊拆成一頁（匯出 PDF 用）
```

`deck.json` 的完整欄位見 [`spec.md`](references/spec.md)，視覺規範見 [`style.md`](references/style.md)，敘事結構見 [`narratives.md`](references/narratives.md)。給 Claude 的完整指示在 [`SKILL.md`](SKILL.md)。
