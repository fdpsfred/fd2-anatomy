# worklist — 判斷者的證據工作清單與處理順序

為第 1 階段的判斷者產生逐筆走過的工作清單：每個處理單位（一個函式或一組函式）一份，列出該單位在全集（`tools/universe/`）中的每個 key 與指令文字，並把 `tools/frame/` 的框架位移、`tools/evidence/` 的立即數使用點與位址來源證據接在同一列；另依呼叫圖排出由葉往根的處理順序。腳本只列舉與接上證據，不做任何歸類；單位與順序只用來排定閱讀與派工。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `worklist.py` | 重新收集 `tools/frame/` 與 `tools/evidence/` 的事實並跑它們自己的檢查、組成處理單位、排序、寫出每個單位的清單與上下文，做六項檢查並印出報告；任一檢查失敗就以 exit 1 結束 |
| `test_worklist.py` | 對執行中的 Ghidra 實跑的測試 |
| `BodyRanges.java` | Ghidra script：輸出每個遊戲函式本體的位址範圍（唯讀）；本工具的測試依這些範圍以 capstone 反組譯遊戲檔，`tools/english_check/english_check.py --only` 以它決定函式的 Ghidra 範圍 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。執行約 30 秒。

```
python tools/worklist/worklist.py                         # 全部單位，輸出到 workspace/worklist/
python tools/worklist/worklist.py --func F [--func F2]    # 只寫出含這些函式的單位的清單
python tools/worklist/worklist.py --group F1,F2,...       # 另外把這些函式併成一個單位（可重複）
python tools/worklist/worklist.py --out DIR               # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，以 `tools/frame/frame.py` 把事實重新收集到 `<輸出目錄>/frame/`、以 `tools/evidence/evidence.py` 重新收集到 `<輸出目錄>/evidence/`（兩者各自重新列舉全集），不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- `--func` 只影響寫出哪些清單；單位、順序與檢查永遠涵蓋全部遊戲函式。
- `--group` 給編排者把需要一起讀的函式併組，例如經點名確認有待判斷 key 的共用結尾與進入它的函式（實作票 08）。

## 處理單位

一個單位由下列強制併組的函式聯集而成，再把呼叫圖上仍然成環的單位合併：

| 理由（`reasons` 欄） | 併在一起的函式 |
| --- | --- |
| `fragment:<片段>` | 帶著框架被進入的片段（`tools/frame/` 檢查 3 的定義）與所有走到它入口的函式。跳進片段中段的函式（例如跳到 `fd2_noop_stub_b43` 內 0x10B46 的共用結尾）不在這裡併組：共用結尾是否併組由點名結果決定，需要時以 `--group` 併入 |
| `ani` | ANI 解碼的分派函式 `fd2_ani_decoder_decode_frame_bytes` 與它的間接呼叫的全部候選目標（spec 依規劃票 20 定的一組：分派函式把串流游標放在 ESI，每個處理函式讀、推進同一個 ESI） |
| `group:<函式,…>` | `--group` 指定的函式 |
| `cycle` | 呼叫圖上互相可達的單位（遞迴或互相呼叫的一圈）。成環的邊列在上下文的「單位內的邊」；環也可能只由 `indirect` 的保守候選構成（例如 `fd2_process_battle_drop_entries` 經 0x1AC1A 的表呼叫的章節事件處理函式又呼叫它） |
| `self-call:<函式>` | 呼叫自己的函式（只是標記，不併組） |

單位的名稱是成員中入口位址最低的函式。

## 處理順序

排序用的邊（`edges.tsv`）有五種，都是指令事實：

| `kind` | 邊 |
| --- | --- |
| `call` | 直接 `CALL` 到遊戲函式入口；caller 是本體含這條 `CALL` 的函式 |
| `indirect` | 間接 `CALL` 的每個候選目標：`tools/frame/` 為這個呼叫找出的 fixup 段（`tables.tsv` 的 `first`..`last`）中每筆 fixup 存的程式碼位址。候選是整段 fixup，同一段裡相鄰的兩張表會互為候選，所以這是排序用的保守證據，不是實際會呼叫到的目標 |
| `flow-to-entry` | 走訪從函式本體跳到或落入另一個遊戲函式的入口（`tools/frame/` `exits.tsv` 中目標是入口的邊）；caller 是走訪者 |
| `entered-call` | 走訪跳進另一個函式本體後遇到的直接 `CALL`（`tools/frame/` `calls.tsv` 中 `walker` 與 `host` 不同的列）；caller 是走訪者，例如 `fd2_show_chapter_intro_text_dialog_mode_3` 跳進 `fd2_show_chapter_dialog_with_portrait_set_1` 的尾段，由尾段 0x34C15 呼叫 `fd2_display_dialog_scene` |
| `entered-indirect` | 同上，遇到的是間接 `CALL`：caller 是走訪者，callee 是 `indirect` 的同一組候選 |

跳進另一個函式中段的邊（共用尾段與共用結尾）本身不是呼叫，不當排序的邊：若把它當成「進入者在擁有者之後」，會把 134 個互不相干的函式串成一個環。這類邊列在兩邊單位的上下文與報告裡。但走訪在那段本體中遇到的 `CALL` 是走訪者發出的呼叫，判斷者要知道 callee 的參數意義，所以以 `entered-call`／`entered-indirect` 讓走訪者等 callee（不等擁有者）。

單位的層級：沒有等待任何單位的是 0，其餘是它等待的單位中最高層級加 1。處理順序依（層級, 單位名稱的入口位址）排列並編號 1..N；同一層的單位互不等待，可以同時派工。callee 的單位全部完成後才能派 caller 的單位。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | `tools/frame/` 與 `tools/evidence/` 通過各自的檢查，而且兩者列舉的全集（`raw.tsv`）逐 byte 相同（不同代表 Ghidra 在兩次收集之間改變了） |
| 2 | 兩邊看到的遊戲函式相同，每個 key 都屬於其中一個函式，`--func` 給的名稱也是遊戲函式（不是就不寫出那個名稱的清單） |
| 3 | 證據與 key 一對一：每個 `S:` key 與堆疊 `D:` key 涵蓋的每個運算元都有 `frame.tsv` 列、每個 `frame.tsv` 列都屬於某個 key；每個 `I:` key 恰有一列 `imm.tsv`，每個 `M:` key 與非堆疊 `D:` key 恰有一列 `addr.tsv`；沒有多出來的證據列 |
| 4 | 每個間接呼叫的候選數等於 `tools/frame/` 為它數到的程式碼位址數 |
| 5 | 每個遊戲函式恰在一個單位；每個強制併組都在同一個單位；多個函式的單位不能再拆（把單位內的強制併組各自縮成一點後，限制在單位內的呼叫圖是強連通的）；每條跨單位的排序邊都從編號與層級都較大的單位指向較小的單位；編號是 1..N |
| 6 | 每個單位的清單正好是成員的全部 key，各一次，依全集順序 |

## 輸出（`workspace/worklist/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是 8 位小寫十六進位（與 `tools/universe/` 相同）。

| 檔案 | 內容 |
| --- | --- |
| `units/<unit>.tsv` | 工作清單，每個 key 一列，依全集順序：`key kind func instr frame note ghidra cause other_walks value imm_size fact fixup op subject how check released group via acc_size form g a idx stk c terms addr labels inner dynamic item text`。`kind` 是 key 的種類（`tools/universe/`）；`frame`～`other_walks` 只在 `S:` 與堆疊 `D:` key 有值，來自 `frame.tsv`（`frame` 以所在函式自己的入口正規化，片段從進入者看的位移在 `other_walks`；一個 key 涵蓋多個運算元時以 ` \| ` 分隔）；`value`～`group` 只在 `I:` key 有值，來自 `imm.tsv`（`imm_size` 是該檔的 `size`）；`via`～`item` 只在 `M:` 與非堆疊 `D:` key 有值，來自 `addr.tsv`（`acc_size` 是該檔的 `size`）。各欄意義見 `tools/frame/_index.md` 與 `tools/evidence/_index.md` |
| `units/<unit>.txt` | 單位的上下文：編號與層級、理由、成員與各種 key 數；等待的 callee 單位與每條邊、單位內的邊、等待它的 caller 單位；成員的間接呼叫與全部候選、候選含成員的間接呼叫；片段自己的 RET 前 ESP 與每個進入者帶進來的 ESP；離開成員本體的邊、其他函式跳進成員本體的邊；成員立即數主體的延伸路徑（`links.tsv`，沒有以 asm 驗證） |
| `units.tsv` | 每個單位一列，依處理順序：`n unit level members reasons deps`（`deps` 是它等待的單位） |
| `edges.tsv` | 排序用的邊：`caller callee kind instr` |
| `report.txt` | 函式、key、單位與層級數，邊的種類，間接呼叫與候選數，單位大小與各層單位數，多個函式或有理由的單位，跳進其他函式中段的邊，最後是檢查結果 |
| `frame/`、`evidence/` | 這次重新收集的 `tools/frame/` 與 `tools/evidence/` 輸出（含各自的全集） |

同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

清單沒有任何歸類欄位。`fact` 欄是 `tools/evidence/` 的立即數封閉事實；直接位址的封閉事實與「哪些 key 不需要紀錄」由第 1 階段的點名腳本即時判定，不寫在清單裡。

## 測試

```
python tools/worklist/test_worklist.py
```

需要 Ghidra 開著 FD2.LE。測試的輸出寫到 `workspace/worklist/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態執行兩次全部輸出逐 byte 相同；本工具的檔案是 UTF-8、只有 LF、結尾有換行；真實的收集通過全部檢查。
- 每個輸出檔的欄名與本文件「輸出」一節寫的完全相同，而且沒有任何歸類用的欄名。
- 從寫出的檔案讀回：全部單位的清單合起來正好是 `universe.tsv` 的每個 key 各一次，每份依全集順序、只含成員的 key，函式、種類與指令文字與全集相同；立即數與位址欄與 `imm.tsv`、`addr.tsv` 相同，堆疊欄與 `frame.tsv` 中同一指令同方向的運算元相同。
- 與工具不使用的資料交叉比對：以 capstone 直接反組譯 `fd2_game_files/FD2.LE` 中每個遊戲函式的本體（本體的位址範圍由 `BodyRanges.java` 從 Ghidra 讀出；本體可以分成幾段、入口不一定是最低位址，每一段都正好解碼成整段指令，全集的每條指令都在其中）：`call` 邊正好是直接 `CALL` 到遊戲函式入口的指令，間接呼叫正好是以記憶體運算元 `CALL` 的指令，函式本體內的 `flow-to-entry` 邊正好是跳到其他遊戲函式入口的跳躍與從本體某一段的結尾落入另一個函式入口的指令，其餘 `flow-to-entry` 邊所在的本體確實被該走訪者跳進過；每條 `entered-call` 邊的 `CALL` 依遊戲檔確實在另一個函式的本體裡、該本體在走訪者跳進的本體的傳遞閉包中，而且 `calls.tsv` 中每個走訪在別人本體遇到的直接 `CALL` 都成為 `entered-call` 邊（`fd2_show_chapter_intro_text_dialog_mode_3` 經 0x34C15 呼叫 `fd2_display_dialog_scene` 是其中一條），`entered-indirect` 邊正好是這類間接 `CALL` 的候選；間接呼叫的候選與以 `tools/coverage/test_coverage.py` 的獨立 LE 解析器讀出的 fixup 逐筆相同，目標都是遊戲函式入口，`indirect` 邊正好是這些目標。
- 只從 `units.tsv` 與 `edges.tsv` 重新推算：編號是 1..N 且依（層級, 入口）排列，每條跨單位的邊都從編號較大者指向較小者，`deps` 與邊一致，層級等於最高的 `deps` 層級加 1；從 `tools/frame/` 的 `funcs.tsv`、`exits.tsv` 重新找出片段，每個片段與所有走到它入口的函式在同一單位；ANI 分派函式的單位正好是它與全部 `fd2_ani_decoder_chunk_*`。
- 與片段反向列出成員的 `--group`、共用一個函式的兩個 `--group` 都正確併成一個單位且通過全部檢查；`--group` 把兩個函式併成一個單位、`--func` 只寫出該單位的清單，清單正好是兩個函式的 key；片段單位的上下文列出每個進入者與 ESP，跳進其他單位函式中段的邊列在擁有者單位的上下文。
- 在真實輸入、單位與清單的複本上注入 26 種錯誤，每種都被對應的檢查擋下：兩次收集的全集不同、`tools/frame/` 檢查失敗；兩邊函式不同、key 屬於未知函式、`--func` 不是遊戲函式（也不寫出任何清單）；少了 `frame.tsv` 列、多了不屬於 key 的 `frame.tsv` 列、少了 `imm.tsv` 列、多了全集以外的 `imm.tsv` 列、`addr.tsv` 列重複、多了全集以外的 `addr.tsv` 列；間接呼叫少了候選；`--group` 含未知函式、ANI 分派函式不存在、函式在兩個單位、函式不在任何單位、強制併組被拆開、可以再拆的單位、caller 的編號較小、caller 的層級不高於 callee、編號有缺；清單少了 key、key 重複、含其他單位的 key、順序錯、key 掛在不存在的單位下。
- 輸出目錄不在 `workspace/` 底下時拋例外。
