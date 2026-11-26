---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

畫一張模型架構圖（backbone 圖）給報告用。模型是 ViT 影像分類器：輸入影像 224×224×3，切成 16×16 的 patch 共 196 個，各自經 Linear 投影成 768 維；前面接一個 [CLS] token，再加上 position embedding；接著是 Transformer Encoder 重複 12 層，每層是 LayerNorm → Multi-Head Self-Attention → 殘差相加 → LayerNorm → MLP → 殘差相加；最後取 [CLS] 的輸出，經 LayerNorm 和 Linear，softmax 輸出 1000 類的機率。
