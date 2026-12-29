# .claude/skills/ghidra-usage/SKILL.md

判斷者：agent
commit：0ebf56284

## L1-8 6:094716f44a03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用途與適用時機 | repo .claude/skills/ghidra-usage/README.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 保留 |  |
| 共通規則在這一頁，各流程在 Pick the pass | repo .claude/skills/ghidra-usage/SKILL.md | 保留 |  |

## L12-17 5:a34b1addf7bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命名以本專案為準，Hungarian、PascalCase 不適用 | repo CLAUDE.md；repo rebuild_info/src_conventions.md；repo GLOSSARY.md | 修改 | 新增 |
| Ghidra 與 src/ 同名 | repo CLAUDE.md；run `python tools/ghidra_align/ghidra_align.py --src-only`，差異 0 | 修改 | 新增 |
| 修改後的工作與重新啟動的方法 | repo CLAUDE.md；repo tools/ghidra_snapshot/_index.md | 修改 | 新增 |
| `emulate_function` 參數格式錯會讓 Ghidra 卡死，格式照 TOOL_USAGE_GUIDE | repo CLAUDE.md；repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md:380-391 | 修改 | 新增；依本專案的規定沒有呼叫它 |

## L21-22 2:1b7111053291

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先以 `get_current_program_info` 確認 FD2.LE；失敗時照 CLAUDE.md 重新啟動 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：沒有 `check_connection`，它只是外掛的 HTTP 路徑；repo CLAUDE.md | 修改 | 原寫 `check_connection` 與 `ghidra-mcp-setup.ps1`，後者不在本 repo |
| `program` 是 query 參數，省略時用作用中的程式 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：修改程式內容的工具都有 query 參數 `program`，說明寫「omit to use the active program」 | 保留 |  |

## L26-34 9:bb5f6608cddf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改動寫進 Ghidra；檔案只有重新匯出的快照 | repo CLAUDE.md；repo tools/ghidra_snapshot/_index.md | 修改 | 原寫不寫任何檔案，與快照規定衝突 |
| script 需要 `GHIDRA_MCP_ALLOW_SCRIPTS=1`，本機已開 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：兩個工具的說明都寫受這個變數限制；run 讀取環境變數 `GHIDRA_MCP_ALLOW_SCRIPTS`，值是 1；repo tools/ghidra_snapshot/_index.md | 修改 | 補上本機已開啟、快照匯出要用它 |
| 工具名稱以載入的清單為準；6.0.0 的實際名稱 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：`set_comment` 與三個舊的註解工具都在，有 `set_local_variable_type`，沒有 `set_variable_type` | 修改 | 原來以 7.0.0 描述 |
| 先定型別再命名、前綴與型別一致、以 `get_function_variables` 看實際型別 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:49-68；run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：`get_function_variables` 列出函式的全部變數 | 保留 | 前綴的部分只在使用 Hungarian 時適用，由前面的專案說明限定 |
| 批次工具 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：`rename_variables`、`batch_set_comments`、`batch_create_labels` 收多筆，`create_label` 只收一個 address 與 name | 修改 | 原寫 `create_label` 收陣列 |
| 重做時可以覆寫註解；名稱照專案說明 | repo CLAUDE.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 修改 | 原寫名稱也直接覆寫，會讓 Ghidra 與 src/ 不同名 |
| 完整度分數只看文件的形式；以 asm 為準 | repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md:518-524；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:14 | 修改 | `falsify.py` 不在本 repo，改寫成人工檢查的項目 |

## L38-50 11:97f3deb8a618

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對照表只供閱讀流程檔，本專案不使用 | repo CLAUDE.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:16-28 | 修改 | 原寫有衝突時以此表為準 |
| 函式 PascalCase、標籤 snake_case | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md | 保留 | 由同一節第一句限定為不使用 |

## L52-52 1:74bdf76833ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 型別的對應與工具名稱 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md；run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：有 `set_local_variable_type`、`apply_data_type` | 修改 | 工具名稱改成實際載入的 |

## L56-80 17:b45eb7d7da0e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| plate 註解的格式 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:78-99；repo .claude/skills/ghidra-usage/PLATE_COMMENT_EXAMPLES.md | 保留 |  |
| `set_comment` 的種類、別名與清除方式，適用任何位址 | run 讀取執行中的 Ghidra MCP 外掛的工具清單（6.0.0，222 個工具）：`set_comment` 的說明寫 plate／pre／eol／post／repeatable，可用於資料位址；repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md:257-273 | 保留 |  |
| PRE 約 60 字元、EOL 最多 32 字元 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:101-102 | 保留 |  |

## L84-90 6:c40dd78d8731

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 無法修正的項目：`extraout_*`、只在暫存器的變數、陣列、`this` 等 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md:9,68,106-109；repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md | 保留 |  |

## L94-105 11:371e64a01711

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各流程檔與用途 | repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5.md；repo .claude/skills/ghidra-usage/FUNCTION_DOC_WORKFLOW_V5_BATCH.md；repo .claude/skills/ghidra-usage/DATA_TYPE_INVESTIGATION_QUICK.md；repo .claude/skills/ghidra-usage/DATA_SECTION_WORKFLOW.md；repo .claude/skills/ghidra-usage/GLOBAL_DATA_ANALYSIS_WORKFLOW.md；repo .claude/skills/ghidra-usage/STRING_LABELING_CONVENTION.md；repo .claude/skills/ghidra-usage/TOOL_USAGE_GUIDE.md；repo .claude/skills/ghidra-usage/CUSTOMIZING_CONVENTIONS.md | 保留 |  |
| 掃描工具經由 `run_script_inline` 執行，本機已允許 | repo .claude/skills/ghidra-usage/ORPHANED_CODE_DISCOVERY_WORKFLOW.md；run 讀取環境變數 `GHIDRA_MCP_ALLOW_SCRIPTS`，值是 1 | 修改 | 原寫要先請使用者開啟 |
| `QUICK_START_PROMPT.md` 由 V5 取代 | repo .claude/skills/ghidra-usage/QUICK_START_PROMPT.md | 保留 |  |
