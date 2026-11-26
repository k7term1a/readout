# readout

幫助閱讀與整理文獻內容的一組 Claude skill。前三個從一篇論文出發，用來理解與報告；第四個用在正式文件，負責繪圖。

| 用途 | 產出 | Skill |
|---|---|---|
| **理解文獻** | 標注檔：雙欄英中對照、技術高亮、逐段導讀的網頁，給自己讀 | [`2annotate`](skills/2annotate/README.md) |
| **報告文獻** | 簡報：實驗室風格的可編輯 .pptx，給別人聽 | [`2slide`](skills/2slide/README.md) |
| **理解＋報告** | 先標注、再從同一份 paper.json 做簡報 | [`both`](skills/both/README.md) |
| **正式文件繪圖** | 計畫書、成果報告裡的流程圖、系統架構圖、模型架構圖：PNG／SVG 與可再修改的繪圖腳本 | [`research-diagram-style`](skills/research-diagram-style/README.md) |

每個 skill 只做自己的產出；明確說標注檔與簡報都要時才由 `both` 一起產。`research-diagram-style` 不需要論文當輸入，可以單獨使用。

各 skill 的產出長什麼樣子（導讀網頁截圖、簡報截圖、有無 skill 的繪圖比較），放在各自資料夾的 README，點上表的連結即可。

## 安裝

**claude.ai**：到 [Releases](../../releases) 下載 `2slide.skill`、`2annotate.skill`、`both.skill`，在「設定 → Capabilities → Skills」上傳。`research-diagram-style.skill` 會從下一個版本開始附在 Releases；在那之前可以用 `uv run scripts/package_skills.py research-diagram-style` 自己打包。

**Claude Code**：整個 repo 是一個 plugin，安裝後的 skill 是 `/readout:2slide`、`/readout:2annotate`、`/readout:both`、`/readout:research-diagram-style`。

```bash
claude plugin marketplace add k7term1a/readout
claude plugin install readout@readout
```

在 Claude Code 對話中也可以用 `/plugin marketplace add k7term1a/readout`、`/plugin install readout@readout`。

**只要簡報渲染器（命令列）**：

```bash
uv tool install git+https://github.com/k7term1a/readout
readout-slide deck.json -o talk.pptx --nav double --density visual
```

其他參數見 [`2slide` 的 README](skills/2slide/README.md)。

## 使用方式

讀文獻時，在 Claude 裡上傳論文 PDF，直接說想要什麼：

- 只丟論文，或「整理這篇我自己看」→ 只產標注檔（`2annotate`）
- 「幫我做這篇的 lab meeting 簡報，用單排、平衡型」→ 只產簡報（`2slide`）
- 「批註和簡報都要」→ 標注檔＋簡報（`both`）

建議的流程是先產標注檔，把論文讀懂，並把截圖放進 `figures/figure_N.png`，再產簡報。兩份產出共用同一套圖片命名。

寫正式文件要畫圖時不用上傳論文，直接描述內容：

- 「畫一張資料前處理的流程圖，步驟是……」「畫這個模型的 backbone 圖」「畫系統架構圖，分離線和線上」→ 圖檔＋繪圖腳本（`research-diagram-style`）

## 開發

用 [uv](https://docs.astral.sh/uv/) 管理環境：

```bash
uv sync                            # 建立 .venv，安裝套件與 pytest
uv run pytest -q                   # 所有範例 × 兩種導覽列 × 三種密度都要能建置，且沒有版面警告
uv run scripts/package_skills.py   # 輸出 dist/*.skill
```

推送 `v*` tag 時，CI 會自動把 `skills/` 底下每個 skill 打包並發佈到 Releases。

```
.claude-plugin/          plugin.json、marketplace.json（Claude Code plugin：readout）
skills/
  2slide/                SKILL.md、references/（style、narratives、spec）、scripts/build_deck.py、assets/
  2annotate/             SKILL.md、scripts/generate.py、assets/style.css、references/
  both/                  SKILL.md（分派：先 2annotate、再 2slide）
  research-diagram-style/  SKILL.md、references/（style-spec、palette）、scripts/diagram_kit.py、examples/、evals/
examples/                示範用的 deck.json 與虛構論文的 paper.json（圖片一律使用佔位框）
docs/                    功能說明與截圖（截圖皆來自範例與自製假圖，不含論文截圖）
tests/                   建置測試
```

每個 skill 資料夾有兩份說明：`SKILL.md` 是給 Claude 的指示，`README.md` 是給人看的介紹與截圖；打包成 `.skill` 時不會帶上 `README.md`。

渲染器放在 skill 資料夾裡，讓 skill 在 claude.ai 上也能獨立運作；`pyproject.toml` 直接指向同一份程式，不需要另外維護一份。

## 不要提交的東西

參考用的簡報、論文 PDF、論文截圖都不要放進 repo。需要在本機參考時，放在 `private/`（已列入 `.gitignore`）。
