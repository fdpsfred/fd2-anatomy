# .claude/skills/ghidra-usage/README.md

判斷者：agent
commit：0ebf56284

## L3-5 2:feacbe46db81

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra MCP 附的提示詞 | repo .claude/skills/ghidra-usage/CUSTOMIZING_CONVENTIONS.md | 修改 | 刪掉「千錘百鍊、用過數千個函式」這類無法查證的說法 |
| 命名以本專案的規則為準 | repo CLAUDE.md；repo rebuild_info/src_conventions.md；repo .claude/skills/ghidra-usage/SKILL.md | 修改 | 新增 |

## L9-13 5:d595d6168534

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| V5 是主要流程，五個步驟 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 修改 | 原寫七步；檔案中是 Step 1～Step 5 |
| 找未標記的程式碼、調查型別 | repo .claude/skills/ghidra-usage/ORPHANED_CODE_DISCOVERY_WORKFLOW.md；repo .claude/skills/ghidra-usage/DATA_TYPE_INVESTIGATION_QUICK.md | 保留 |  |

## L17-23 6:0bab44c4c315

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| V5 是現行流程，`QUICK_START_PROMPT.md` 是較早的版本 | repo .claude/skills/ghidra-usage/QUICK_START_PROMPT.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 修改 | V1～V4 不在資料夾中，刪掉與它們比較的說法 |
| 主要特點 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:5-14 | 保留 |  |

## L27-33 7:5ed33204d7b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參考檔與用途 | repo .claude/skills/ghidra-usage/STRING_LABELING_CONVENTION.md；repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md；repo .claude/skills/ghidra-usage/PLATE_COMMENT_EXAMPLES.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5_BATCH.md；repo .claude/skills/ghidra-usage/CUSTOMIZING_CONVENTIONS.md | 修改 | 補上原來沒有列出的三個檔 |

## L37-41 5:2ce75625939e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料分析的三個檔 | repo .claude/skills/ghidra-usage/DATA_TYPE_INVESTIGATION_QUICK.md；repo .claude/skills/ghidra-usage/DATA_SECTION_WORKFLOW.md；repo .claude/skills/ghidra-usage/GLOBAL_DATA_ANALYSIS_WORKFLOW.md | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四份流程移到 `d2-game-exe` | run `ls .claude/skills/ghidra-usage`，沒有這四份 | 刪除 | 別的專案的搬移紀錄，與本 repo 無關 |
| 舊版流程放在 `archive/` | run `ls .claude/skills/ghidra-usage`，沒有這個資料夾 | 刪除 | 連到不存在的資料夾 |
| 內建 Hungarian 對照 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 刪除 | 本專案不使用 Hungarian |
