# 2annotate：論文雙欄導讀

把一篇論文整理成自己讀的導讀網頁。左欄是英中對照的原文，重點依類別上色；右欄逐段說明這段在說什麼、讀懂它需要的背景。

![導讀網頁：左欄英中對照與高亮，右欄逐段導讀](../../docs/images/annotate.png)

截圖用的是一篇為示範編寫的虛構論文（[`examples/annotate-demo`](../../examples/annotate-demo)），內容與數字都不是真實研究。

## 頁面上有什麼

- **英中對照＋技術高亮**：核心概念、既有問題、本文解法、方法細節、實驗結果各一個顏色，頁首有圖例。
- **逐段導讀**：每段標出它在論文裡的角色（問題定義、方法提出、結果分析……），用白話重述主張，再補上讀懂這段需要的背景。
- **表格**：完整呈現並固定在段落上方，捲動到提及某一列的段落時，那一列會自動標示。
- **圖片**：論文的圖由你自己截圖放進 `figures/`，頁面上先留佔位卡片；放進去後可以點一下放大。
- **公式**：以 LaTeX 撰寫，由 KaTeX 渲染。
- **技術貢獻總覽**：頁尾整理問題缺口、貢獻、一句話總結，以及技術演化路徑圖或魚骨圖。

## 用法

在 Claude 裡上傳論文 PDF，說「整理這篇我自己看」「做這篇的導讀」。Claude 會產出 `paper.json`、`tables/table_N.json`、`generate.py` 與 `style.css`，在本機執行：

```bash
python generate.py paper.json   # → paper.html
```

要重現上面的截圖：

```bash
cp skills/2annotate/assets/style.css examples/annotate-demo/
python skills/2annotate/scripts/generate.py examples/annotate-demo/paper.json
```

`paper.json` 的欄位見 [`paper_schema.json`](references/paper_schema.json)，表格的擷取方式見 [`table_extraction.md`](references/table_extraction.md)。給 Claude 的完整指示在 [`SKILL.md`](SKILL.md)。
