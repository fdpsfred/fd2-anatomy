# coverage — 涵蓋率檢查

證明 Ghidra 的函式涵蓋全部遊戲程式碼，取代對本程式無效的 `find_code_gaps`（Ghidra 的 LE loader 沒有把任何記憶體區塊標成可執行，那個工具只掃可執行區塊）。遊戲函式是名稱以 `fd2_` 開頭的函式與 `main`，與 `tools/universe/` 相同。腳本只列事實與做封閉事實檢查；不屬於任何函式的範圍是不是遊戲程式碼，由判斷者逐段決定，結論寫在 `rebuild_info/link/code_coverage.md`。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `CoverageFacts.java` | Ghidra script：由 LE object table 判定程式碼物件，列出涵蓋率所需的事實（輸出見下） |
| `coverage.py` | 執行上述 script、做七項檢查、產生報告 `report.txt` 並印出；任一檢查失敗就以 exit 1 結束 |
| `test_coverage.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/coverage/coverage.py            # 輸出到 workspace/coverage/
python tools/coverage/coverage.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再讓 Ghidra 重新列出事實，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- `coverage.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、腳本沒有完成、或少了任何一個事實檔，都拋例外。
- 也可以從 Ghidra MCP 直接執行 `CoverageFacts.java`，唯一的參數是輸出目錄而且必填；目前的 program 不是 FD2.LE 就在建立任何東西之前拋例外。

## 規則

- **程式碼物件**：LE object table 中旗標帶可執行位元 0x0004 的 object。表從 `.image` 區塊（LE loader 保留的原始檔案映像）讀出，不靠區塊名稱或 Ghidra 的區塊屬性。
- **fixup**：Ghidra relocation 表的每一筆都必須是 LE 的 32 位元位移型（type 7），否則腳本拋例外。跨 page 的 fixup 在同一位址記兩筆，以位址去重；目標是該位址存的 dword。
- **參考是否有 fixup 支持**：來源 code unit 內有某個 fixup 位址存的值正好等於參考目標。

## 檢查（封閉事實，失敗代表可能有遊戲程式碼不在函式內）

| 編號 | 檢查 |
| --- | --- |
| 1 | LE object table 至少有一個可執行 object，且每個可執行 object 恰好是一個 Ghidra 區塊（起點、大小相同） |
| 2 | 程式碼物件以外沒有指令，每個函式本體都在程式碼物件內 |
| 3 | 遊戲函式本體只有指令，沒有已定義資料或未定義 byte |
| 4 | 跳出遊戲函式的流程、以及從別處進入遊戲函式的流程，都落在某個函式內的指令起點 |
| 5 | 遊戲函式中的計算跳躍都有已知目標 |
| 6 | 遊戲函式的參考與 fixup 不指向任何函式以外的指令或未定義 byte；從函式以外來的流程參考只能進入遊戲函式的指令起點 |
| 7 | 指向遊戲函式內的 fixup 都指向指令起點 |

## 報告（`report.txt`）

除檢查結果外，列出要由判斷者看的事實，不做判斷：不屬於任何函式的每一段範圍（含其中每個 code unit 與指向它的流程、參考、fixup）、非遊戲函式本體內的資料與未定義 byte、遊戲函式中沒有已知目標的計算呼叫、指向函式以外指令或未定義 byte 的 fixup、進入遊戲函式中段的非流程參考、遊戲函式中沒有 fixup 支持的參考、遊戲函式跳進非遊戲程式碼（呼叫入口以外）的流程、指向遊戲函式中段的 fixup，以及流程與 fixup 的分類計數。

## 輸出（`workspace/coverage/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是不帶 `0x` 的小寫十六進位。各欄意義寫在 `CoverageFacts.java` 開頭。

| 檔案 | 內容 |
| --- | --- |
| `objects.tsv` | LE object table 每個 object 與對應的 Ghidra 區塊 |
| `functions.tsv` | 每個函式的入口、本體範圍、大小、指令數、是否在程式碼物件內 |
| `runs.tsv` | 程式碼物件中不屬於任何函式本體的最大連續範圍，與前後的函式 |
| `units.tsv` | 程式碼物件中不是「整個落在函式本體內的指令」的每個 code unit |
| `flows.tsv` | 每個函式的指令跳出自身本體的流程（跳躍、呼叫、落入），與沒有已知目標的計算流程 |
| `refs.tsv` | 指向程式碼物件、且 `flows.tsv` 沒列的參考：全部非流程參考，以及來源不在函式內的流程參考；附是否有 fixup 支持 |
| `fixups.tsv` | 目標在程式碼物件內的每個 fixup 位址 |
| `elsewhere.tsv` | 程式碼物件以外的指令 |
| `report.txt` | `coverage.py` 的報告 |

同一個 Ghidra 狀態重複執行，事實檔逐 byte 相同。

## 測試

```
python tools/coverage/test_coverage.py
```

需要 Ghidra 開著 FD2.LE。測試的輸出寫到 `workspace/coverage/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態列舉兩次逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行。
- 以 Python 獨立解析真實遊戲檔 `fd2_game_files/FD2.LE` 的 LE 標頭、object table、page map 與 fixup 紀錄：object 逐欄相同，指向程式碼物件的 fixup（位址, 目標）集合與 `fixups.tsv` 完全相同。
- 函式清單與 Ghidra 的 `list_functions` 相同；函式本體大小加上不屬於函式的範圍長度等於程式碼物件大小；每段範圍恰好由其中的 code unit 無縫填滿。
- 參考的 fixup 欄與 `fixups.tsv` 一致：標為有 fixup 支持的都找得到對應 fixup，標為沒有的都找不到。
- 真實的事實通過全部檢查，`main()` 寫出的報告以 `all checks passed` 結尾。
- 在真實事實的複本上注入 16 種錯誤，每種只被對應的檢查擋下：沒有可執行 object、區塊起點或大小不符、程式碼物件以外有指令、函式本體在外、資料在遊戲函式內（起點或終點）、遊戲函式跳到指令中段、呼叫到函式以外、落入資料、非遊戲函式跳進遊戲函式指令中段、計算跳躍沒有目標、參考指向函式以外的未定義 byte、從函式以外進入遊戲函式中段的流程參考、遊戲函式的 fixup 指向函式以外的指令、fixup 指向遊戲函式中段。另有 3 種必須接受的變化：非遊戲函式的計算跳躍沒有目標、非流程參考指向遊戲函式中段、非遊戲 fixup 指向函式以外的指令。
- 輸出目錄不在 `workspace/` 底下時拋例外；沒給輸出目錄時 script 拋例外；Ghidra 另外開著其他程式時，對該程式執行會拋例外且不建立輸出目錄（只開 FD2.LE 時略過）。
