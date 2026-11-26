---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

計畫書要一張系統架構圖，內文是標楷體以外的一般報告版面就好。系統分離線和線上。離線有三塊：(1) 歷史訂單資料庫 → LSTM 需求預測模型訓練 → 需求預測模型；(2) 產線機台資料 → OR-Tools 求最佳排程當標籤 → cGAN 訓練 → 排程生成模型；(3) 廠內規範文件 → 切段建索引 → 檢索索引。線上是：廠務人員提問 → LLM 代理人依序呼叫需求預測、排程生成、文件檢索三個工具 → 彙整成排程建議與報告回給廠務人員。三個工具各自用到離線那一塊的產物。
