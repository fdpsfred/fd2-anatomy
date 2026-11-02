# 08: 判斷者紀錄格式與點名腳本

Status: resolved
Blocked by: 04, 07

## What to build

建好判斷者紀錄的存放位置，並把點名腳本正式化，讓第 1 階段有機械可驗的完成條件（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 6 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 3～5 節）。

前置票：[04：涵蓋率檢查](04-code-coverage-check.md)、[07：證據工作清單](07-evidence-worklist.md)

## Acceptance criteria

- [x] 判斷者紀錄區依種類建好（逐筆歸類、函式層級判斷、資料物件、靜態 review 對照紀錄、例外紀錄、詞彙補充請求、知識庫核對紀錄、第 2 層輸入清單），格式寫成文件
- [x] 點名腳本每次即時算出封閉事實，紀錄中出現封閉事實的 key 就失敗
- [x] 新增檢查：`named_const` 的 `target` 中每個識別字都存在於 header；每條把堆疊位址複製到非 ESP 暫存器的指令都被某筆紀錄引用；共用結尾（0x10B46、0x1317D）是否只有封閉事實
- [x] 每個函式都要有函式層級判斷（參數意義、是否手寫組語函式、是否時序敏感、是否計算類函式、痕跡候選）
- [x] 靜態 review 對照紀錄的點名：函式本體的每條指令都落在某一段內（只檢查涵蓋，不檢查判斷內容；spec 故事 64、65）
- [x] 試做點名腳本既有的測試（19 種注入錯誤）在正式版照樣全部如預期
- [x] 拿一個葉函式由判斷者實際寫一份紀錄，點名通過
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 06（直接位址的封閉事實要用的欄位）：點名腳本即時判定直接位址的封閉事實時，讀 `tools/evidence/` 的 `addr.tsv`（`via` 為 `direct` 的列）。三個條件對應的欄位：位址上有標籤 → `labels` 不為空或 `dynamic` 有 `@+0` 的項；範圍內沒有其他符號 → `inner` 為空且 `dynamic` 沒有 `@+k`（k ≥ 1）的項；不在起點不同的資料項目中段 → `item` 的位移為 0 或沒有 `item`。這是試做的定義（試做以 `getPrimarySymbol`／`getSymbols` 判定，兩者都含 Ghidra 臨時合成的動態符號），算出正好是使用者同意的 4156 筆。若只看存下的符號（不算動態符號），會多出 3 筆（`M:00011ac9:W`、`M:00012106:R`、`M:0001215a:R`：範圍內只有別的指令存取中段而產生的 `名稱+k` 動態符號），這會改變封閉事實清單的範圍，要經使用者同意，所以照試做的定義實作。
- 來自實作票 07（工作清單與共用結尾）：工作清單由 `tools/worklist/worklist.py` 產生，處理單位與順序在 `units.tsv`。片段只與走到它入口的函式併組；跳進其他函式中段的邊（含共用結尾 0x10B46、0x1317D）不併組也不當排序邊，列在報告「jumps into the middle of another function」與兩邊單位的上下文。點名確認共用結尾有待判斷的 key 時，以 `--group <擁有者>,<進入者>,...` 併組。
- 完成。紀錄區在 `rebuild_info/records/`：八種紀錄各一個資料夾，格式與共通規則寫在 `rebuild_info/records/_index.md`（判斷者、封閉事實、點名、中性寫法加進 `GLOSSARY.md`「判斷與紀錄」）。點名工具在 `tools/rollcall/`：`rollcall.py` 每次重新收集 `tools/evidence/`（含全集）並執行只讀的 `RollcallFacts.java`（全部指令起點、遊戲函式本體與指令自己的流程、把堆疊位址寫進 ESP 以外暫存器的指令），即時算出封閉事實（堆疊調整 4220、`__CHK` 541、fixup 371、直接位址 4156，與試做相同），做十項檢查；`--complete classify,functions` 是第 1 階段的完成條件，`--complete review` 是第 3 階段的。`test_rollcall.py` 對執行中的 Ghidra 實跑 71 項全過：試做的 19 種注入錯誤全部擋下，另有新檢查的注入；以 capstone 反組譯 `fd2_game_files/FD2.LE` 交叉比對本體指令與堆疊位址複製，以 `tools/frame/` 的出口交叉比對共用尾段。`test_universe.py`、`test_evidence.py`、`test_worklist.py` 照樣全過；重新匯出的 Ghidra 快照與 HEAD 相同。
- 試做紀錄做成測試資料 `tools/rollcall/testdata/classify/`：11 個函式，只拿掉屬於封閉事實的 147 列（其中 42 列是試做時記成 `global`、正式定義下屬於直接位址封閉事實的 key），判斷內容不改。原封不動時通過；兩項試做檢查（沒有事實卻用事實類別、事實類別用在記憶體 key）在「封閉事實不寫進紀錄」之下改由類別清單擋下。
- 判斷者實際寫的葉函式紀錄：`fd2_debug_print_ans_and_length`（第 0 層，3 個非封閉事實的 key，堆疊緩衝區只以位址傳給 `sprintf`／`strlen`／`printf`），逐筆歸類與函式層級判斷都通過點名。
- 決定的寫法（寫在 `tools/rollcall/_index.md`）：`target` 中以反引號標出的部分才算 src/ 寫法、檢查識別字（中性寫法不受影響；第 2 階段要求整筆轉成 src/ 寫法的選項排進實作票 33 的驗收條件）；區塊範圍的長度 key 可以是封閉事實；`range` 空白時可以省略最後一欄；堆疊位址複製的引用要以單一位址寫出該指令，範圍不算；引用檢查的範圍是有函式層級判斷的函式（`--complete classify` 或 `functions` 時全部）；直接位址的三個條件逐筆存取判定，各筆不一致時檢查 2 失敗。
- 共用結尾 0x10B46、0x1317D 只有封閉事實，依規劃票 10 第 2 節自成一單位。點名報告列出全部 119 個被其他函式跳進中段的位置，40 個有待判斷的 key；要不要照同一規則併組，交接在實作票 28 的留言（派工前決定）。
- review（標準面與規格面各一個 agent）指出的問題都已修正：直接位址多筆存取的不一致原本只看合併後的欄位、會漏判（改為逐筆存取）；長度 key 沒有立即數證據時默默算成 0（改為失敗）；暫存器的判定改看指令內最後一次寫入；computed jump 改為標成 `?` 並讓檢查 1 失敗；報告寫出絕對路徑（改為相對 repo）；欄名錯的檔案造成連帶失敗；範圍的起訖點仍算引用、會讓一大段範圍順便引用到；紀錄區文件用了階段代稱與 `workspace/` 字樣、子資料夾重複列出檔名。`header_identifiers()` 收的是 header 程式碼中出現的全部識別字（含參數名），比「在 header 中定義」寬，判斷為可接受並在文件寫明「出現在」。
- 測試需要 Python 套件 `capstone`（`test_worklist.py` 也需要），已寫在 `tools/rollcall/_index.md`。

