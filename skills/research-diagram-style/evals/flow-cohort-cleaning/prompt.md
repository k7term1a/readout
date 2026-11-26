---
tags: [skill-creator]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

幫我畫一張資料清洗流程圖，要放進期中進度報告（Word）。流程是：醫院電子病歷 2003–2021（約 120,000 人）→ 篩選第二型糖尿病（ICD-10 E11，58,400 人）→ 排除 index date 前已 ESKD 或 eGFR < 15（剩 51,200 人）→ 排除追蹤不足 90 天（剩 43,270 人）→ 檢驗值缺漏插補 → landmark 切分（觀察窗 3 年、gap 90 天）→ 訓練 70% / 驗證 15% / 測試 15%。另外，插補用的 MICE 模型是事先離線用 2003–2015 的資料訓練好的，清洗時只是拿來用，圖上要看得出這件事。
