# 24: 專有名詞錯誤寫法的出現位置腳本

Status: resolved
Blocked by: (none)

## What to build

為判斷者逐處修正專有名詞準備證據（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

## Acceptance criteria

- [x] 以專有名詞對照表「src／知識庫既有寫法」欄為起點，列出每種錯誤寫法在 src/、Ghidra、知識庫的每一處
- [x] 輸出只當證據，標明 src/ 與 Ghidra 的交第 3 階段、知識庫的交第 4 階段
- [x] 以現況跑一次，列出全部出現位置
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成：`tools/proper_noun_occurrences/`。解析 `assets/proper_nouns.md`「src／知識庫既有寫法」欄（格式寫進對照表開頭說明，由 `render_table.py` 產生；來源只能是 `src`、`KB` 或檔案路徑，格式不符就拋例外，不猜），每種寫法在 src/ 每個檔案（`.c`、`.h` 標出 C 區域，沿用 `english_check` 的 lexer）、Ghidra 每一筆使用者可編輯的文字（沿用 `english_check/TextFacts.java`）、規劃票 25 第 1 節範圍內每個知識庫 `.md`（對照表的「既有寫法」欄本身不算；ADR 另標 kind `adr`）全部搜尋。除了逐字相同的寫法，英數字寫法另以不分大小寫、空白／底線／連字號可互換或省略找出變體，詞的兩端要在詞或駝峰邊界；同一處只列一次，`match` 標成 `exact`（寫法本身）、`ident`（該列的對照表識別字，即正確寫法）或 `variant`。輸出 `occurrences.tsv`（每處一列，`stage` 欄 src/ 與 Ghidra 為 3、知識庫為 4）與 `forms.tsv`（每種寫法各邊、各類別的處數）；只當證據，不改任何東西，讀不了的檔案才 exit 1。測試 20 項全過：解析以真實對照表還原原文，比對以另一套 lookaround 正規式對整份檔案搜尋逐筆相同，src/ 的 C 區域對 `english_check` 測試中的獨立 lexer，Ghidra 另對 `ghidra_snapshot/` 的註解與函式名稱；兩軸 code review 意見已處理（變體與識別字類別、ADR kind、沒有位置的附註、來源限制、依路徑字串排序、獨立 lexer 交叉比對）。Ghidra 與 src/ 未改動；`assets/proper_nouns.md` 只多了格式與工具指引一句，產生流程重跑確認其餘逐 byte 相同。
- 基準（現況執行一次，`python tools/proper_noun_occurrences/proper_noun_occurrences.py`）：對照表 66 列、76 種寫法，每種至少出現一處。

  | 邊 | 交給 | 處數 | exact | ident | variant | 位置 |
  | --- | --- | ---: | ---: | ---: | ---: | --- |
  | src/ | 第 3 階段 | 445 | 411 | 2 | 32 | 34 個檔案（註解 304、程式碼 141） |
  | Ghidra | 第 3 階段 | 336 | 318 | 2 | 16 | 115 處（註解 299、符號 27、區域變數 7、參數 3） |
  | 知識庫 | 第 4 階段 | 431 | 358 | 46 | 27 | 57 個檔案 |

  處數最多的是一般英文字也會用到的寫法（src/ 與 Ghidra 的 heal、teleport、earthquake、captain，知識庫的「魔神」125 處，多半是「水魔神」等正確名稱的一部分），以及互換的名稱（「機甲射手」「男村民」等同時是另一列的正確中文名）。這正是要逐處判斷、不能整批取代的原因。
- 交接寫進第 35、36 張（第 3 階段逐函式處理時依函式篩選 src/ 與 Ghidra 的出現位置）與第 39、48 張（第 4 階段逐文件篩選；刪除「既有寫法」欄之前以本工具確認零殘留的判斷紀錄）。
