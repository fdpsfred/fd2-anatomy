# data_rollcall — 資料點名

點名 Ghidra 的資料面：每個資料標籤是否都有歸宿、沒有名稱的位址與沒有 fixup 支持的引用是否都有判斷者的紀錄、資料定義是否沒有缺陷（或缺陷有附理由的例外），以及資料定義修正後與逐筆歸類紀錄的重疊。這是詞彙設計階段資料部分的完成條件。點名只回答「每一筆都有判斷者的紀錄嗎、紀錄寫的處置 Ghidra 已經照做了嗎」，不回答判斷對不對，也不填寫或修改任何紀錄。紀錄的格式見 `rebuild_info/records/_index.md` 的 `data/` 與 `exceptions/` 兩節。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `data_rollcall.py` | 重新收集 `tools/rollcall/` 的事實（它自己重新收集 `tools/evidence/` 與全集）與 `tools/data_evidence/DataFacts.java` 的事實、做十項檢查，寫出報告、失敗清單、歸宿與缺陷清單與資料證據並印出；任一檢查失敗就以 exit 1 結束 |
| `test_data_rollcall.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。執行約 30 秒。

```
python tools/data_rollcall/data_rollcall.py                         # 點名 rebuild_info/records/，輸出到 workspace/data_rollcall/
python tools/data_rollcall/data_rollcall.py --records DIR --out DIR # 點名其他紀錄目錄、輸出到 workspace/ 底下的其他目錄
python tools/data_rollcall/data_rollcall.py --complete              # 檢查 10 另外要求詞彙類別的每筆紀錄都被認領（詞彙設計的完成條件）
```

每次執行先清空輸出目錄，把 `tools/rollcall/` 的事實重新收集到 `<輸出目錄>/rollcall/`、`DataFacts.java` 的事實收集到 `<輸出目錄>/facts/`，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。

## 點名的對象

| 對象 | 範圍 | 歸宿 |
| --- | --- | --- |
| 資料標籤 | 不在指令起點的每個標籤（`DataFacts.java` 的 `labels.tsv` 中 `where` 不是 `code` 的列），含資料內、未定義 byte、指令中段、不在記憶體區塊、overlay 空間的標籤；外部函式庫、對齊空白與 LE 檔頭的標籤也在內 | src/ 的程式碼（`.c`、`.h` 去掉註解、字串與字元常值）有同名識別字，或 `data/` 紀錄有一列：`同名`、`對應`、`外部`、`拆開`（標籤存在），或 `刪除`（標籤已不存在） |
| `fix_off32_` 封閉事實 | 名稱是 `fix_off32_` 加 8 位小寫十六進位、來源 ANALYSIS、位址恰好是一筆 LE fixup 的標籤（不論在哪裡，指令起點的也算） | 詞彙設計時由腳本刪除，不寫紀錄；還在 Ghidra 就是失敗，寫進紀錄也是失敗。不符合三個條件的 `fix_off32_` 是一般資料標籤 |
| 沒有名稱的位址 | 預設空間中，有引用指向、Ghidra 顯示成動態 `DAT_` 名稱、在記憶體區塊內的位址 | `data/` 紀錄的 `DAT_<位址>` 列：`取名`（位址上已有該名稱的標籤）或 `刪除引用`（指向它的引用都已不存在） |
| 沒有 fixup 支持的引用 | 來源是指令或已定義資料、目標在預設空間的非流程引用中，來源 code unit 內沒有 LE fixup 存著目標位址的（`refs.tsv` 的 `fixup` 是 `no`）；包含誤當位址的立即數（例如 `0x999999xx`）、指向 BIOS 資料區的存取、Ghidra 依常數推出的位址 | `data/` 紀錄的 `ref:<來源位址>` 列：`保留引用`（引用仍存在）或 `刪除引用`（已不存在） |

指向 overlay 空間（`.image`，LE loader 保留的原始檔案映像）的引用全部從 LE fixup site 出發（`tools/data_evidence/` 檢查 4），是載入格式的產物，不在點名範圍內。指令起點上的標籤是程式碼標籤，不是資料標籤。

## 資料定義缺陷

| 缺陷 | 條件 |
| --- | --- |
| `long:<key>` | 遊戲指令的直接位址存取（全集的 `M:` key）有一筆從已定義資料項目內開始、超出項目結尾 |
| `undef:<key>` | 有一筆從已定義資料以外開始、讀寫超過 1 byte（超出 Ghidra 對沒有定義的 byte 顯示的 1 byte `undefined` 單元） |
| `cross:<key>` | 有一筆存取的範圍內（位址 +1 到 +size−1）有存下的符號（`tools/evidence/` 的 `inner` 欄） |
| `mid:<位址>:<標籤>` | `fix_off32_` 封閉事實以外的標籤落在已定義資料項目的中段 |

每個缺陷都要有判斷者附 asm 理由的例外紀錄（`exceptions/` 中 `## 資料定義缺陷` 一節的一列），否則失敗；例外列出的缺陷不再存在時也失敗。Ghidra 臨時合成的動態符號（資料項目內的 `名稱+k`、`名稱[k]`）不是標籤，不算 `cross`；但它們使直接位址不符合封閉事實，該 key 要有逐筆歸類紀錄（檢查 9）。

## 與逐筆歸類紀錄的重疊

資料定義修正後與直接位址封閉事實重疊的逐筆歸類紀錄，以 `tools/rollcall/` 的 `--overlap` 規則點名（規則見 `tools/rollcall/_index.md`「與資料定義修正的重疊」）；原本的封閉事實在修正後不再符合條件、又沒有逐筆歸類紀錄時，檢查 9 失敗。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | `tools/data_evidence/`、`tools/evidence/` 與全集通過自己的檢查；`tools/rollcall/` 的檢查 1、2 通過 |
| 2 | `data/` 紀錄格式正確：第一行 `# <資料物件>`、第二行 `判斷者：`（不是 `script`）、第三、四行 `審核者：`（不是判斷者、不是 `script`）與 `審核結果：通過`（以 `reviewed=False` 呼叫時不檢查這兩行，供設計中的紀錄使用）、`## Ghidra 標籤` 一節的表格欄名完全相同、位址格式、處置在清單內且適用於該列（標籤、`DAT_`、`ref:`）、`DAT_` 列的名稱就是位址、`ref:` 列的位址在預設空間、處置要求的 `src/ 寫法` 不為空、依據的每個位址在記憶體區塊內（overlay 空間的位址寫成 `.image::<位址>`）且不在指令中段、範圍遞增、同一個（位址, 標籤）只出現一次 |
| 3 | 每個資料標籤都有歸宿；`fix_off32_` 封閉事實沒有寫進紀錄；每列標籤處置在 Ghidra 成立：`刪除` 的標籤已不存在，其他處置的標籤存在，`同名` 的名稱在 src/ 的程式碼，`拆開` 的標籤不在已定義資料的中段 |
| 4 | 每個沒有名稱的位址都有 `DAT_` 列；`取名` 的位址上有該名稱的標籤，`刪除引用` 的位址已沒有引用 |
| 5 | 每筆沒有 fixup 支持的引用都有 `ref:` 列；`保留引用` 的引用仍存在、仍沒有 fixup 支持，`刪除引用` 的引用已不存在 |
| 6 | 沒有 `fix_off32_` 封閉事實留在 Ghidra |
| 7 | 每個資料定義缺陷都有例外紀錄；例外的格式正確（`- 判斷者：` 行、表格欄名、缺陷寫法、依據、同一缺陷只出現一次），列出的缺陷都存在。沒有 `## 資料定義缺陷` 一節的例外紀錄屬於其他工具，不檢查 |
| 8 | 逐筆歸類紀錄與直接位址封閉事實重疊時，`target` 寫出封閉事實的對象（`tools/rollcall/` 以 `--overlap` 執行的檢查 3） |
| 9 | 每個不是封閉事實的直接位址 key 都有逐筆歸類紀錄 |
| 10 | `data/` 紀錄的 `## 紀錄對應` 表：欄名完全相同；每列的 key 是某筆逐筆歸類紀錄、同一檔不重複；`src/ 寫法` 不為空、不含反引號，其中的識別字（C 關鍵字與 `offsetof` 除外）都在 src/ 的 header；`-`（不屬於本物件）要在說明寫出應屬的物件；一筆紀錄最多被一個資料物件認領。加 `--complete` 時，類別是 `named_const`、`struct_field`、`field_selector`、`field_offset`、`global` 的每筆紀錄都要被認領 |

## 輸出（`workspace/data_rollcall/`）

全部是 UTF-8、LF；`.tsv` 是 tab 分隔，第一行是欄名。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `report.txt` | | `fix_off32_` 封閉事實的個數（資料標籤與指令起點上的各幾個）、各種對象的歸宿筆數、缺陷筆數與有例外的筆數、重疊的逐筆歸類紀錄數、被認領的紀錄數與詞彙類別紀錄的認領數，最後是各檢查的失敗筆數與每項檢查的前 10 筆 |
| `failures.txt` | | 每筆失敗一行 |
| `destinations.tsv` | `kind addr label place destination record` | 每個資料標籤（`label`）、沒有名稱的位址（`dat`）、沒有 fixup 支持的引用（`ref`）一列：位置、歸宿（`src/ same name`、`closed fact fix_off32_`、紀錄的處置或 `none`）與紀錄的位置 |
| `defects.tsv` | `defect func detail exception` | 每個資料定義缺陷與它的例外紀錄 |
| `data_evidence/` | | `tools/data_evidence/` 的證據檔（`items.tsv`、`access.tsv`、`report.txt`） |
| `rollcall/` | | `tools/rollcall/` 以 `--overlap` 點名的輸出與它的事實（含 `evidence/`） |
| `facts/` | | `DataFacts.java` 的事實檔 |

同一個 Ghidra 狀態、同一份紀錄重複執行，全部輸出逐 byte 相同。

## 測試

```
python tools/data_rollcall/test_data_rollcall.py
```

需要 Ghidra 開著 FD2.LE，狀態與 commit 中的 `ghidra_snapshot/` 相同。測試的輸出寫到 `workspace/data_rollcall/test/`，每次先清空，只讀自己剛寫入的資料。測試不改 Ghidra：詞彙設計對 Ghidra 的修改（刪除 `fix_off32_` 封閉事實、替 `DAT_` 取名、刪除標籤、拆開陣列、刪除引用、資料定義改變使封閉事實不再成立）都在事實的複本上模擬。

- 真實紀錄、真實狀態：兩次執行輸出逐 byte 相同、以 exit 1 結束；檔案是 UTF-8、只有 LF、結尾有換行；`failures.txt` 與失敗清單相同；欄名與本文件相同；檢查 1、2、8 不失敗。
- 與工具不使用的資料交叉比對：每個不在指令起點的標籤恰好有一列歸宿；`fix_off32_` 封閉事實以 `tools/coverage/test_coverage.py` 的獨立 LE 解析器讀 `fd2_game_files/FD2.LE` 的 fixup 重新判定後相同，個數等於快照 `program.txt` 記的 loader 標籤數；`src/ same name` 的歸宿以另外寫的掃描器（跳過註解與常值）讀 src/ 原文重新判定相同；四種缺陷以快照的 `data.txt`、`labels.txt`、`functions.txt` 與 LE fixup 重新算出相同；`DAT_` 位址與沒有 fixup 支持的引用與事實檔一致，每筆指令引用的 `fixup` 欄與指令範圍內的 LE fixup 一致；檢查 9 列出的正好是不是封閉事實、也沒有逐筆歸類紀錄的直接位址 key。
- 依真實狀態的失敗產生一組完整的測試紀錄（每個標籤、`DAT_`、引用一列，每個缺陷一筆例外，檢查 9 的 key 各一列逐筆歸類，判斷者 `test`、審核者 `test-review`）：在模擬的狀態上零失敗；在真實狀態上只剩 Ghidra 尚未照做的失敗（檢查 3 的新名稱、4，以及 `fix_off32_` 封閉事實還沒刪除時的 6）。
- 在完整紀錄的複本上注入錯誤，每種只被對應的檢查擋下：沒有標題、`script` 判斷者、沒有標籤表、欄名錯、位址格式錯、未知處置、處置不適用、`DAT_` 名稱與位址不同、缺 `src/ 寫法`、依據空白／不在記憶體區塊／在指令中段／範圍遞減、overlay 空間的依據在區塊內時通過而在區塊外時失敗、重複列（檢查 2）；標籤沒有歸宿、`fix_off32_` 封閉事實寫進紀錄、紀錄的標籤不存在、`刪除` 尚未照做（照做後通過）、`同名` 不在 src/、`拆開` 尚未照做（照做後缺陷消失、例外變成過時）（檢查 3）；`DAT_` 沒有紀錄、名稱不同、`刪除引用` 尚未照做（檢查 4）；引用沒有紀錄、`刪除引用` 尚未照做（照做後通過）、`保留引用` 的引用已不存在（檢查 5）；缺陷沒有例外、過時的例外（含 overlay 位址的 `mid`）、缺陷寫法錯、重複的例外、例外沒有判斷者（檢查 7，沒有該節的例外紀錄不檢查）；重疊的紀錄寫出對象時通過、寫別的對象時失敗（檢查 8）；拿掉一筆不是封閉事實的直接位址 key 的逐筆歸類紀錄、封閉事實因範圍內多了標籤而不再成立（檢查 9，連同新的 `cross` 缺陷）。
- 審核兩行：缺少、`script` 審核者、審核者就是判斷者、結果不是「通過」、兩行順序顛倒都被檢查 2 擋下，以 `reviewed=False` 點名時都通過。
- 紀錄對應（檢查 10）：認領 `sizeof`／`offsetof` 寫法、保留的字面值與一筆 `-` 時通過，只計入認領的列；不存在的 key、空白寫法、`-` 沒有說明、含反引號、識別字不在 header、同檔重複列、欄名錯都被擋下；兩份紀錄認領同一筆時失敗，其中一份改成 `-` 後通過；`--complete` 列出的正好是詞彙類別中沒被認領的每一筆。
- 輸出目錄不在 `workspace/` 底下時拋例外。
