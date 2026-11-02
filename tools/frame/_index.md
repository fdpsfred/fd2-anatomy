# frame — 堆疊運算元的框架位移

為全集的每個堆疊運算元（`tools/universe/` 的 `S:` key 與堆疊 `LEA` 位移）算出框架位移，不依賴 Ghidra 存下的 stack reference。框架位移以獨立的 ESP 推算為準；Ghidra 的 stack reference、`CallDepthChangeInfo` 深度與重跑堆疊分析的結果並列在旁邊，兩者不同或缺值的每一筆都必須以事實寫出成因，否則失敗。框架位移只是事實證據：區域變數的劃分、名稱、型別，以及一段堆疊空間是不是某個結構的實體，都由判斷者決定。比對結論寫在 `rebuild_info/equivalence/watcom_abi.md`「Ghidra 的堆疊框架資訊」。

| 檔案 | 內容 |
| --- | --- |
| `FrameFacts.java` | Ghidra script：獨立的 ESP 推算，以及同一批運算元在 Ghidra 這邊的資訊（輸出見下） |
| `frame.py` | 重新列舉全集、執行上述 script、逐筆比對、做五項檢查，寫出 `frame.tsv` 與 `report.txt` 並印出；任一檢查失敗就以 exit 1 結束 |
| `test_frame.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/frame/frame.py            # 輸出到 workspace/frame/
python tools/frame/frame.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，以 `tools/universe/universe.py` 的列舉把全集重新寫到 `<輸出目錄>/universe/`，再讓 Ghidra 收集事實，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- `frame.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、腳本沒有完成、或少了任何一個事實檔，都拋例外。
- 也可以從 Ghidra MCP 直接執行 `FrameFacts.java`，兩個參數都必填：輸出目錄、全集的 `raw.tsv`。目前的 program 不是 FD2.LE 就在建立任何東西之前拋例外。

## 獨立推算的規則

- **走訪**：從每個遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`）的入口沿控制流走，包括跳躍與落入離開函式範圍的路徑，不進入呼叫。以每條指令的 raw p-code（`getPcode(false)`）追蹤暫存器的「入口 ESP + k」或常數值：`COPY`、`INT_ADD`、`INT_SUB`、`INT_MULT` 的已知值會傳遞，其他運算的結果一律未知，記憶體不追蹤。流程型態用指令本身的（`getPrototype().getFlowType(...)`），不採用 Ghidra 的 flow override。
- **`CALL`**：指令的 p-code 執行後，ESP 加回指令自己推入的量（`CALL` 為 4、`INT n` 為 0）再加 callee 的清除量；之後只保留 ESP 與 EBP 的值。
- **清除量**：從 callee 位址起不進入呼叫、可到達的所有 `RET n` 的 n，必須只有一個值；沒有可到達的 RET 代表不返回，呼叫之後不再走。
- **間接呼叫**（`CALL dword ptr [索引暫存器(*比例) + 表]`）：是不是間接呼叫依指令本身的流程型態（computed）判定，不看 Ghidra 存在指令上的流程參考（Ghidra 在部分間接呼叫上存了一個目標，見 `rebuild_info/equivalence/watcom_abi.md`）。可重定位的 LE 映像中，表位址與表中每個程式碼位址都有 fixup。呼叫指令內恰好一筆 fixup，它存的 dword 是表位址；候選目標是含表位址、間距 4、連續存著指令位址的 fixup 段。不返回的候選不計，其餘候選的清除量都必須已知且相同，就是這個呼叫的清除量。之後走到的位置都標 `ind`。
- **合流**：ESP 必須相同，不同就是問題、該路徑停在那裡；其他暫存器（含 EBP）只保留相同的值。
- **運算元位址**：以指令執行前的狀態計算運算元自己的位址 p-code；有未知的索引暫存器時，把它當 0 再算一次並標 `idx`（結果是「基底 + 位移」）。位移以走訪者的入口 ESP 為 0（返回位址在 0）。
- **`stale` 這個成因的地位**：在目前的指令與 Ghidra 狀態上，Ghidra 自己的堆疊分析就產生與獨立推算相同的位移，所以缺值不是任何指令事實造成的，而是存下的分析結果過時；這是可驗證的 Ghidra 事實，當成封閉的成因。修正方式（對該函式重跑堆疊分析）排在逐函式改寫時處理。
- **Ghidra 堆疊分析重跑**：為了區分「存下的 stack reference 只是過時」與「Ghidra 的分析本來就不產生」，script 在讀完所有存下的資訊之後，在一個不 commit 的 transaction 裡對程式的每個函式依入口順序重跑兩輪 `NewFunctionStackAnalysisCmd`（第二輪看得到第一輪設定的 callee 清除量），讀出結果後結束 transaction，不留下任何改動。測試以兩次執行的輸出逐 byte 相同確認（第一次若留下改動，第二次讀到的存下資訊會不同），工作結束時重新匯出 Ghidra 快照應與 HEAD 相同。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | 全集通過 `tools/universe/` 自己的檢查，且 Ghidra 這邊列出的運算元正好是全集的堆疊運算元 |
| 2 | 沒有任何走訪有問題（合流時 ESP 不同、清除量未知、未解的計算跳躍、RET 前 ESP 未知、走到沒有指令的位址），且每個堆疊運算元都被所在函式自己的走訪走到恰好一次 |
| 3 | 每個走訪走到的 RET 前 ESP 都是 0，例外是**片段**：沒有任何遊戲函式走訪到的 `CALL` 指向它、也沒有 fixup 存著它的入口（間接呼叫的可能目標）、自己的走訪走到的 RET 只有一個非 0 的 ESP r、被其他走訪進入時 ESP 都是 −r。函式中段的跳入目標若從真正的進入者看（片段的走訪減去 r）以不同 ESP 進入，則該目標不能到達任何 RET |
| 4 | 獨立推算與 Ghidra 存下的 stack reference 不同或缺值的每一筆，都符合下表某個成因的事實條件 |
| 5 | `CallDepthChangeInfo` 深度與獨立推算的 ESP 都已知時兩者相同 |

成因（第 4 項；條件全部成立才算）：

| 成因 | 狀態 | 事實條件 |
| --- | --- | --- |
| `indexed-guess` | 兩邊不同 | 推算標 `idx`，Ghidra 的值減推算值是比例的整數倍，重跑的值與存下的相同 |
| `lea` | Ghidra 沒有 | 運算元是 `LEA` 的位址，重跑也沒有 |
| `indexed` | Ghidra 沒有 | 推算標 `idx`，重跑也沒有 |
| `after-indirect-call` | Ghidra 沒有 | 推算標 `ind`，`CallDepthChangeInfo` 在該處未知，重跑也沒有 |
| `stale` | Ghidra 沒有 | 一般運算元（不是 `LEA`、沒有標記），重跑產生的位移正好等於推算值 |
| `ebp-not-stack` | 兩邊都沒有 | 運算元以 EBP 為基底（不含 ESP），該處 EBP 不是堆疊位址、ESP 已知，重跑也沒有 |

## 輸出（`workspace/frame/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是 8 位小寫十六進位（與 `tools/universe/` 相同），`?` 表示未知。各事實檔欄位的詳細意義寫在 `FrameFacts.java` 開頭。

| 檔案 | 內容 |
| --- | --- |
| `frame.tsv` | 證據，每個堆疊運算元一列：`host instr opidx rw frame note ghidra rerun cd_depth esp status cause other_walks text`。`frame` 是獨立推算的框架位移（以所在函式自己的入口正規化），`note` 是 `idx`／`ind` 標記，`ghidra` 是存下的 stack reference，`rerun` 是重跑後的值，`status` 為 `match`／`mismatch`／`ghidra-none`／`indep-unknown`／`both-missing`／`ghidra-multiple`，`cause` 是成因，`other_walks` 是其他函式的走訪走到這裡時的位移（`走訪者=位移`）。片段內若有堆疊運算元，從進入者看的位移就在這一欄；目前 13 個片段內都沒有堆疊運算元，這一欄只出現在多個函式共用的中段程式碼，片段的進入者與其 ESP 見 `report.txt` 與 `exits.tsv` |
| `report.txt` | 比對統計、成因、被多個函式進入的中段目標（共用尾段與結尾）、非 0 清除量的 callee、Ghidra 存的清除量未知的遊戲函式、間接呼叫的表與候選、EBP 框架／沒有 `SUB ESP,imm`／呼叫 `__CHK` 各情況、片段與其進入者、離開函式範圍的每條邊、flow override，最後是檢查結果 |
| `universe/` | 這次重新列舉的全集（`tools/universe/` 的輸出） |
| `walk.tsv` | 每個（走訪者, 走到的堆疊運算元）一列：ESP、EBP、位移、標記 |
| `ghidra.tsv` | 每個堆疊運算元一列：存下的 stack reference、其他 reference、`CallDepthChangeInfo` 深度、flow override、重跑後的 stack reference |
| `purges.tsv` | 程式每個函式一列：重跑前後的 Ghidra 清除量 |
| `calls.tsv` | 每個（走訪者, 走到的呼叫）一列：種類（direct／indirect／interrupt）、目標、推入量、採用的清除量、Ghidra 的 callee 清除量 |
| `exits.tsv` | 每個（走訪者, 離開其本體的邊）一列：目標、目標所在函式、是否為入口、ESP、目標可到達的清除量 |
| `funcs.tsv` | 每個遊戲函式一列：各 RET 前的 ESP、問題、有沒有 `MOV EBP,ESP`、有沒有 `SUB ESP,imm` |
| `overrides.tsv` | 遊戲函式中每個帶 flow override 的指令 |
| `fixup_purge.tsv` | 每個存著指令位址的 fixup：目標、目標所在函式、清除量 |
| `tables.tsv` | 每個間接呼叫：表位址、候選 fixup 段、候選清除量分布、採用的清除量 |

同一個 Ghidra 狀態重複執行，事實檔逐 byte 相同。

## 測試

```
python tools/frame/test_frame.py
```

需要 Ghidra 開著 FD2.LE。測試的輸出寫到 `workspace/frame/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態收集兩次逐 byte 相同（也證明重跑分析沒有留下改動），且存下的 stack reference 與重跑結果確實有不同之處（否則前一項沒有鑑別力，改為略過）；檔案是 UTF-8、只有 LF、結尾有換行。
- 走訪的函式正好是 Ghidra 的全部遊戲函式，`purges.tsv` 正好是全部函式。
- 與推算不使用的資料交叉比對：呼叫的種類與反組譯文字一致（運算元是程式碼位址的是 `direct`、記憶體運算元的是 `indirect`、`INT n` 是 `interrupt`）；不帶索引的 `[ESP + d]`／`[EBP + d]` 運算元，位移等於反組譯文字的 d 加上指令前的 ESP／EBP；Ghidra 有 callee 清除量的直接呼叫，兩邊清除量相同；`fixup_purge.tsv` 與間接呼叫的表、候選段，以 `tools/coverage/test_coverage.py` 的獨立 LE 解析器讀 `fd2_game_files/FD2.LE` 的 fixup 逐筆核對。
- `frame.tsv` 的列正好是全集的堆疊運算元；真實的收集通過全部檢查，只有 `match` 沒有成因。
- 在真實收集的複本上注入 20 種錯誤，每種都被對應的檢查擋下：全集檢查失敗、少了堆疊運算元、多了全集以外的運算元；走訪有問題、運算元沒被所在函式走到；非片段的 RET 前 ESP 不為 0、片段被以不同 ESP 進入、片段被 `CALL`、片段的入口被 fixup 存著、會返回的中段目標被以不同 ESP 進入；索引差不是比例的倍數、不同但沒有索引、過時的 reference 重跑沒有產生或位移不同、間接呼叫之後深度已知、`LEA` 重跑有 reference、EBP 已知卻兩邊都沒有、存了兩個 reference、一般運算元重跑也沒有；`CallDepthChangeInfo` 深度不同。
- 輸出目錄不在 `workspace/` 底下時拋例外；少給參數時 script 拋例外；Ghidra 另外開著其他程式時，對該程式執行會拋例外且不建立輸出目錄（只開 FD2.LE 時略過）。
