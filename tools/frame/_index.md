# frame — 堆疊運算元的框架位移

為全集的每個堆疊運算元（[`tools/universe/`](../universe/_index.md) 的 `S:` key 與堆疊 `LEA` 的 `D:` key）算出框架位移，也就是運算元的位址與函式入口 ESP 的差。位移由本工具自己沿指令推算 ESP 得到，不依賴 Ghidra 存下的 stack reference；Ghidra 的結果並列在旁邊，每一筆不同或缺值都要能以事實說明成因。

框架位移只是證據：區域變數怎麼劃分、名稱、型別，以及一段堆疊空間是不是某個結構的實體，都由判斷者決定。與 Ghidra 比對的結論寫在 [`watcom_abi.md`「Ghidra 的堆疊框架資訊」](../../rebuild_info/equivalence/watcom_abi.md#ghidra-的堆疊框架資訊)。

| 檔案 | 內容 |
| --- | --- |
| `frame.py` | 命令列：重新收集事實、逐筆比對、檢查，寫出證據與報告；`tools/worklist/worklist.py` 與 `tools/rollcall/test_rollcall.py` 也引用它 |
| `FrameFacts.java` | Ghidra script：推算 ESP，並讀出同一批運算元在 Ghidra 中的資訊；由 `frame.py` 執行，對 Ghidra 只讀 |
| [`rules.md`](rules.md) | ESP 怎麼推算、五項檢查的條件、不同或缺值的成因 |
| `test_frame.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/frame/frame.py            # 輸出到 workspace/frame/
python tools/frame/frame.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再重新列舉全集與收集事實，不沿用任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- 報告同時印出來。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後；腳本沒有在 FD2.LE 上執行完成時拋例外。
- 執行約 20 秒；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。

## 輸出（`workspace/frame/`）

全部是 UTF-8、LF。`.tsv` 以 tab 分隔，第一行是欄名；位址欄是 8 位小寫十六進位，位移、ESP 與清除量是十進位，`?` 表示未知。同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `frame.tsv` | 證據，每個堆疊運算元一列，各欄見下 |
| `report.txt` | 比對與成因的統計、清除量、間接呼叫的表與候選、片段與它的進入者、離開函式範圍的每條邊、flow override，最後是檢查結果 |
| `universe/` | 這次重新列舉的全集事實（`raw.tsv`、`operands.tsv`，見 [`tools/universe/`](../universe/_index.md)） |
| `walk.tsv` | 每個（走訪者, 走到的堆疊運算元）一列：指令執行前的 ESP、EBP，以及位移與標記 |
| `ghidra.tsv` | 每個堆疊運算元一列：Ghidra 存下的 stack reference、其他 reference、`CallDepthChangeInfo` 深度、flow override、重跑堆疊分析後的 stack reference |
| `purges.tsv` | 程式的每個函式一列：重跑前後 Ghidra 的清除量 |
| `calls.tsv` | 每個（走訪者, 走到的呼叫）一列：種類（`direct`／`indirect`／`interrupt`）、目標、推入量、採用的清除量、Ghidra 的 callee 清除量 |
| `exits.tsv` | 每個（走訪者, 離開走訪者本體的邊）一列：目標、目標所在函式、目標是不是入口、ESP、從目標走得到的清除量 |
| `funcs.tsv` | 每個遊戲函式一列：各 RET 前的 ESP、走訪遇到的問題、有沒有 `MOV EBP,ESP`、有沒有 `SUB ESP,imm` |
| `overrides.tsv` | 遊戲函式中每個帶 flow override 的指令 |
| `fixup_purge.tsv` | 每個存著指令位址的 fixup：目標、目標所在函式、清除量 |
| `tables.tsv` | 走訪走到的每個間接呼叫：表位址、候選 fixup 段、候選清除量的分布、採用的清除量 |

「走訪者」是推算時從它的入口出發的遊戲函式，走到的指令可能在別的函式裡。各事實檔的欄名與詳細意義寫在 `FrameFacts.java` 開頭。

`frame.tsv` 的欄位：

| 欄位 | 意義 |
| --- | --- |
| `host`、`instr`、`opidx`、`text` | 指令所在函式、指令位址、運算元索引、反組譯文字 |
| `rw` | `R`、`W`、`RW`，或 `LEA`（只算位址，不存取） |
| `frame` | 推算的框架位移，以 `host` 自己的入口 ESP 為 0 |
| `note` | `idx`：有未知的索引暫存器，位移是把它當成 0 的結果；`ind`：在間接呼叫之後。兩者都有時以逗號分隔 |
| `ghidra`、`rerun` | Ghidra 存下的 stack reference、重跑 Ghidra 堆疊分析後的 stack reference；空白是沒有 |
| `cd_depth`、`esp` | 指令執行前的 ESP：Ghidra 的 `CallDepthChangeInfo` 深度、本工具的推算 |
| `status` | `match` 相同；`mismatch` 不同；`ghidra-none` 只有 Ghidra 沒有；`indep-unknown` 只有推算沒有；`both-missing` 兩邊都沒有；`ghidra-multiple` Ghidra 存了不只一個 |
| `cause` | 不是 `match` 時的成因，見 [`rules.md`](rules.md#不同或缺值的成因) |
| `other_walks` | 從其他函式走到這裡時的位移（`走訪者=位移`，以走訪者的入口 ESP 為 0），出現在多個函式共用的中段程式碼。片段內的運算元從進入者看的位移也在這一欄 |

## 測試

```
python tools/frame/test_frame.py
```

除了執行 `frame.py` 需要的環境，還需要真實遊戲檔 FD2.LE。輸出寫到 `workspace/frame/test/`。Ghidra 只開著 FD2.LE 時，「拒絕在其他程式上執行」那一項會略過。
