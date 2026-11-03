# data_evidence — 資料證據清單

為詞彙設計階段處置 Ghidra 資料標籤與資料定義的判斷者，列出每個資料項目被哪些指令存取、從第幾 byte 開始、讀寫幾 byte、範圍內有哪些標籤。腳本只列事實：資料的型別、長度、邊界、名稱與標籤的去留全部由判斷者依 asm 決定，證據清單沒有任何歸類欄位。Ghidra 端只讀不改。資料點名（`tools/data_rollcall/`）用同一份事實。

| 檔案 | 內容 |
| --- | --- |
| `DataFacts.java` | Ghidra script：已定義的資料項目、全部標籤、指向不是指令起點的位址的非流程引用、全部 LE fixup、記憶體區塊（見「事實檔」） |
| `data_evidence.py` | 重新收集 `tools/evidence/`（它自己重新列舉全集）並執行上述 script、把每筆存取對上所在的資料項目、做四項檢查，寫出證據檔與 `report.txt` 並印出；任一檢查失敗就以 exit 1 結束 |
| `test_data_evidence.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。執行約 25 秒。

```
python tools/data_evidence/data_evidence.py            # 輸出到 workspace/data_evidence/
python tools/data_evidence/data_evidence.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，以 `tools/evidence/evidence.py` 把全集與證據重新收集到 `<輸出目錄>/evidence/`、以 `DataFacts.java` 收集到 `<輸出目錄>/facts/`，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- `data_evidence.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、腳本沒有完成、或少了任何一個事實檔，都拋例外。也可以從 Ghidra MCP 直接執行 `DataFacts.java`，唯一的參數是輸出目錄而且必填；目前的 program 不是 FD2.LE 就在建立任何東西之前拋例外。

## 存取的來源

`access.tsv` 每列是一筆對資料的存取或取址，`via` 是來源：

| `via` | 來源 | `dir` |
| --- | --- | --- |
| `direct` | 遊戲函式指令的直接位址讀寫（`tools/evidence/` 的 `addr_raw.tsv` 中 `ABSR`／`ABSW` 列，一筆存取一列，讀改寫指令有讀、寫兩列）；`key` 是全集的 `M:` key | `R`／`W` |
| `register` | 遊戲函式指令經暫存器的讀寫，位址形式（`tools/evidence/` 的抽象解譯）只有一個係數為 1 的靜態位址項 `A:`、不含堆疊；`addr` 是該靜態位址，`form` 是整個形式（索引與常數位移在形式裡） | `R`／`W` |
| `lea` | 同上條件的 `LEA` 位移（全集的 `D:` key） | `A` |
| `imm` | 遊戲函式指令中 `fact_fixup` 的立即數（把資料的位址當值），只列目標是資料或未定義 byte 的 | `A` |
| `ref` | 遊戲函式以外的指令（AIL、CRT 等）對預設空間的 Ghidra 非流程引用 | 引用種類 |
| `ref-unsupported` | 遊戲函式指令對預設空間、沒有 LE fixup 支持的 Ghidra 非流程引用（有 fixup 支持的已是全集的 key） | 引用種類 |
| `ptr` | 資料中的 LE fixup（指令以外的 fixup site），只列存的目標是資料或未定義 byte 的；`from` 是 site | `P` |

- `addr` 是被存取的位址；`item`／`ioff` 是包含它的已定義資料項目起點與位移；不在任何已定義資料內時兩欄都空白。Ghidra 對沒有定義的 byte 顯示的 1 byte `undefined` 單元不是已定義資料（`tools/evidence/` 的 `item` 欄把它寫成 `名稱@位址+0x0/0x1:undefined`）。
- `size` 只有讀寫才有（byte 數）；取址與引用沒有大小。
- Ghidra 對指令與資料建的非流程引用中，有一大群從指令中段的 LE fixup site 指向 `.image`（LE loader 保留的原始檔案映像，overlay 空間）。這些是載入格式的產物，不是程式的運算元，不列入存取；檢查 4 確認每一筆指向 overlay 的引用都從 fixup site 出發。

`items.tsv` 每個已定義資料項目一列，接著是不在任何已定義資料內、卻有標籤或存取的每個位址一列（`len` 等欄空白）。`labels` 是範圍內每個標籤的 `名稱@+位移`，計數欄是各種 `via` 的筆數（`ref` 含 `ref-unsupported`），`funcs` 是存取它的函式。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | `tools/evidence/` 與全集通過自己的檢查 |
| 2 | 事實檔本身一致：資料項目互不重疊、每個都整個落在一個記憶體區塊內；每個標籤與每筆 fixup 的位置（`code`／`insn`／`data`／`undef`／`unmapped`、所在項目與位移）與資料項目、記憶體區塊相符 |
| 3 | 與 `tools/evidence/` 的每筆遊戲指令直接位址存取一致：包含該位址的已定義資料項目（起點、長度、型別、主要符號；不在已定義資料內時，`tools/evidence/` 列的是 1 byte 的 `undefined` 單元），以及該位址上的標籤 |
| 4 | 每筆指向 overlay 空間的引用都從 LE fixup site 出發 |

## 輸出（`workspace/data_evidence/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；預設空間的位址是 8 位小寫十六進位，overlay 空間寫成 `<空間>::<8 位十六進位>`。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `items.tsv` | `addr len type name func labels direct_r direct_w register lea imm ref ptr funcs` | 每個資料項目的存取摘要（見上） |
| `access.tsv` | `addr item ioff size dir via key func from form text` | 每筆存取，依目標位址、來源排序 |
| `report.txt` | | 資料項目與標籤的位置、各種存取的筆數、遊戲指令直接存取超出所在項目或不在已定義資料內的筆數、指向 overlay 的引用筆數，最後是檢查結果 |
| `evidence/` | | 這次重新收集的 `tools/evidence/` 輸出（含全集） |
| `facts/` | | `DataFacts.java` 的事實檔（見下） |

## 事實檔

`<輸出目錄>/facts/`，同樣是 UTF-8、LF、tab 分隔。各欄意義也寫在 `DataFacts.java` 開頭。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `items.tsv` | `addr len type name func` | 每個頂層的已定義資料項目；`name` 是起點的主要符號，`func` 是本體包含它的函式 |
| `labels.tsv` | `addr name namespace source primary where item ioff fixup` | 每個標籤（含 `fix_off32_`）；`where` 是 `code`（指令起點）、`insn`（指令中段）、`data`（已定義資料內，`item`／`ioff` 是所在項目與位移）、`undef`（沒有定義的 byte）、`unmapped`（不在任何記憶體區塊）；`fixup` 是位址上恰好有一筆 LE fixup |
| `refs.tsv` | `from to type source from_kind from_unit from_site from_func fixup to_where to_symbol to_dynamic` | 來源是指令或已定義資料、目標不是指令起點的每筆非流程引用；`from_unit` 是來源所在 code unit 的起點、`from_site` 是來源位址恰好是 fixup site、`fixup` 是來源 code unit 內有 fixup site 存的值等於目標（`tools/coverage/` 的規則）、`to_symbol` 是 Ghidra 在目標顯示的主要符號（可能是 `DAT_` 這類動態名稱） |
| `fixups.tsv` | `site stored where item ioff twhere` | 每筆 LE fixup（跨 page 重複記兩筆的只列一次）；`twhere` 是存的值當成預設空間位址時的位置 |
| `blocks.tsv` | `name start end overlay initialized` | 每個記憶體區塊 |

同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

## 測試

```
python tools/data_evidence/test_data_evidence.py
```

需要 Ghidra 開著 FD2.LE，狀態與 commit 中的 `ghidra_snapshot/` 相同，以及 Python 套件 `capstone`。測試的輸出寫到 `workspace/data_evidence/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態執行兩次全部輸出逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行；真實的收集通過全部檢查；每個輸出檔與事實檔的欄名與本文件相同，沒有任何歸類用的欄名。
- 與工具不使用的資料交叉比對：資料項目與快照的 `data.txt` 逐筆相同；標籤（`fix_off32_` 以外）與快照的 `labels.txt` 相同，`fix_off32_` 的個數等於快照 `program.txt` 記的 loader 標籤數；標籤的 `fixup` 欄、每筆 fixup 的 site 與存的值、引用的 `from_site` 欄，與以 `tools/coverage/test_coverage.py` 的獨立 LE 解析器讀 `fd2_game_files/FD2.LE` 的 fixup 完全相同；記憶體區塊與快照及 LE object table 一致；以 capstone 反組譯每個遊戲函式本體，標籤的 `code`／`insn` 位置與指令起點、指令中段一致，遊戲函式指令引用的 `fixup` 欄與指令範圍內的 fixup 一致；每筆存取的所在項目與位移以快照的 `data.txt` 重新算出相同；`direct` 列與 `tools/evidence/` 的直接存取一對一；`register`／`lea` 列的形式只有一個係數為 1 的靜態位址項；`imm`／`ptr` 列的目標是某筆 fixup 的目標，每個 `fact_fixup` 立即數不是 `imm` 列就是值落在快照 `functions.txt` 的函式本體內；`items.tsv` 涵蓋每個資料項目與標籤，計數與 `access.tsv` 相符。
- 在真實收集的複本上注入 12 種錯誤，每種只被對應的檢查擋下：上游檢查失敗；資料項目重疊、項目不在記憶體區塊內；標籤的位移與項目不符、在項目內卻標成 `undef`、在區塊內卻標成 `unmapped`、未知的位置；fixup 的所在項目不符；`tools/evidence/` 的資料項目不同、把已定義資料寫成 `undefined` 單元、少了標籤；指向 overlay 的引用不從 fixup site 出發。
- 輸出目錄不在 `workspace/` 底下時拋例外；沒給輸出目錄時 script 拋例外；Ghidra 另外開著其他程式時，對該程式執行會拋例外且不建立輸出目錄（只開 FD2.LE 時略過）。
