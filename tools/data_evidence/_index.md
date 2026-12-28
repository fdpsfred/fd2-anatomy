# data_evidence — 資料證據清單

列出 Ghidra 的每個資料項目被哪些指令存取、從第幾 byte 開始、讀寫幾 byte、範圍內有哪些標籤，供判斷者決定資料標籤與資料定義。腳本只列事實，沒有任何歸類欄位；資料的型別、長度、邊界、名稱與標籤的去留全部由判斷者依 asm 決定。Ghidra 端只讀不改。資料點名（[`tools/data_rollcall/`](../data_rollcall/_index.md)）與 `tools/data_design/` 使用同一份事實。

| 檔案 | 內容 |
| --- | --- |
| `data_evidence.py` | 命令列：重新收集事實、檢查，寫出證據檔與報告 |
| `DataFacts.java` | Ghidra script，收集資料項目、標籤、引用、LE fixup 與記憶體區塊的事實 |
| [`fields.md`](fields.md) | 輸出各欄的意義：存取的來源（`via`）、筆數的算法、所在項目的寫法、事實檔各欄，以及四項檢查 |
| `test_data_evidence.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/data_evidence/data_evidence.py            # 輸出到 workspace/data_evidence/
python tools/data_evidence/data_evidence.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再重新收集全部事實（包括 [`tools/evidence/`](../evidence/_index.md) 的證據），不沿用任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- 報告同時印出來。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後；腳本沒有在 FD2.LE 上跑完時拋例外。
- 執行不到一分鐘；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 也可以從 Ghidra MCP 直接執行 `DataFacts.java`，只得到事實檔。唯一的參數是輸出目錄，必填。目前的 program 不是 FD2.LE 時拋例外，不寫任何檔案。

## 輸出（`workspace/data_evidence/`）

全部是 UTF-8、LF；`.tsv` 以 tab 分隔，第一行是欄名。預設空間的位址是 8 位小寫十六進位，overlay 空間寫成 `<空間>::<8 位十六進位>`。同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。各欄的意義見 [`fields.md`](fields.md)。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `items.tsv` | `addr len type name func labels direct_r direct_w register lea imm ref ptr funcs` | 每個資料項目的存取摘要 |
| `access.tsv` | `addr item ioff size dir via key func from form text` | 每筆存取或取址，依目標位址、來源種類排序 |
| `report.txt` | | 資料項目、標籤與各種存取的筆數，超出所在項目或不在已定義資料內的直接存取筆數，最後是檢查結果 |
| `evidence/` | | 這次重新收集的 `tools/evidence/` 輸出（含全集） |
| `facts/` | | `DataFacts.java` 的事實檔（見下一節） |

## 事實檔

在輸出目錄的 `facts/`，格式與上一節相同。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `items.tsv` | `addr len type name func` | 每個頂層的已定義資料項目 |
| `labels.tsv` | `addr name namespace source primary where item ioff fixup` | 每個存下的標籤 |
| `refs.tsv` | `from to type source from_kind from_unit from_site from_func fixup to_where to_symbol to_dynamic` | 來源是指令或已定義資料、目標不是指令起點的每筆非流程引用 |
| `fixups.tsv` | `site stored where item ioff twhere` | 每筆 LE fixup；跨 page 而重複記錄的只列一次 |
| `blocks.tsv` | `name start end overlay initialized` | 每個記憶體區塊 |

`test_data_evidence.py` 以這兩節的表核對實際輸出的欄名，改欄位或標題時兩邊一起改。

## 測試

```
python tools/data_evidence/test_data_evidence.py
```

需要 Ghidra 開著 FD2.LE，狀態與 commit 中的 `ghidra_snapshot/` 相同，並需要真實遊戲檔與 Python 套件 `capstone`。輸出寫到 `workspace/data_evidence/test/`；以預設輸出目錄執行 `data_evidence.py` 會把它清掉，所以兩者不要同時執行。Ghidra 只開 FD2.LE 時，「拒絕其他程式」那一項略過。
