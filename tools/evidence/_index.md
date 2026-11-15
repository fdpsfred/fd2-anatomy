# evidence — 立即數與位址來源的證據

為全集（`tools/universe/`）的立即數（`I:`）與非堆疊的記憶體存取、`LEA` 位移（`M:`、`D:`）產生判斷者要讀的證據。腳本只產生證據、不做歸類：唯一由腳本記錄的類別是立即數的四種封閉事實（fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`）；其餘立即數的使用點與主體、位址的來源形式、直接位址的標籤與範圍內的符號，全部只是證據，每一筆的歸類都由判斷者依 asm 決定。分組與值的清單只用來排閱讀順序。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `EvidenceFacts.java` | Ghidra script：立即數的封閉事實與使用點、反編譯器看到的值流向、位址的線性形式、直接位址的符號與資料項目、遊戲指令內的 fixup、每個 `CALL __CHK`（輸出見下） |
| `evidence.py` | 重新列舉全集、執行上述 script、把事實對上全集的 key、做五項檢查，寫出證據檔與 `report.txt` 並印出；任一檢查失敗就以 exit 1 結束 |
| `test_evidence.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/evidence/evidence.py            # 輸出到 workspace/evidence/
python tools/evidence/evidence.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，以 `tools/universe/universe.py` 的列舉把全集重新寫到 `<輸出目錄>/universe/`，再讓 Ghidra 收集事實，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- `evidence.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、腳本沒有完成、或少了任何一個事實檔，都拋例外。執行約 20 秒（含 641 個函式的反編譯）。
- 也可以從 Ghidra MCP 直接執行 `EvidenceFacts.java`，兩個參數都必填：輸出目錄、全集的 `raw.tsv`。目前的 program 不是 FD2.LE 就在建立任何東西之前拋例外。

## 立即數

### 封閉事實（腳本記錄類別）

每筆至多一種，判定只用指令編碼與載入格式：

| 事實 | 條件 |
| --- | --- |
| `fact_fixup` | 運算元是最後一個運算元、佔指令最後 4 byte，且有一筆 LE fixup（Ghidra relocation）在那裡、存的 dword 等於運算元的值；`fixup` 欄是目標的描述（下述） |
| `fact_stack_adj` | 運算元 0 是 ESP、這是運算元 1，且指令的 p-code 以 `ESP = ESP ± 值` 寫 ESP（`ADD`／`SUB ESP,imm`） |
| `fact_chk_stack` | `PUSH imm`，且它的 fall-through 指令是 `CALL __CHK` |
| `fact_ret_n` | 返回指令（`RET n`）的運算元；遊戲程式碼中沒有 |

`PUSH imm` 後接 `JMP` 跳到另一個函式入口的 `CALL __CHK`（0x34D68 的 `PUSH 0x28; JMP 0x34BE7`）不是「緊接」，不屬於封閉事實，交給判斷者；它的使用點證據是 `param:__CHK#0`。

### 使用點（其餘每一筆）

找使用點的方法記在 `how` 欄：

| `how` | 方法 |
| --- | --- |
| `push` | `PUSH imm`：沿直線路徑（fall-through 與無條件跳躍，用指令自己的流程、不採用 flow override；路上經過條件跳躍時 `how` 記成 `push-branch`，只算 fall-through 那條）數推入的 dword，到消耗它的 `CALL`。哪個 `CALL` 消耗它，依 Ghidra 原型的堆疊參數個數；被跳過的呼叫釋放多少 dword，依指令事實（callee 可到達的 `RET n`，不用 Ghidra 存的清除量；呼叫之後的 `ADD ESP` 照路上的 `ADD ESP` 處理），`RET n` 不唯一就是 `unmatched`。`check` 欄是與反編譯器該 `CALL` 的輸入交叉比對：`same` 相同、`merged` 多條路徑在反編譯器中合成同一個輸入且常數在其中一條、`indirect` 間接呼叫、`no-call-op`／`no-slot`／`different` 不一致（全部列在報告）；`released` 欄是消耗它的呼叫依指令事實釋放的 dword 數（callee 的 `RET n` 加上緊接的 `ADD ESP`），比它上面的 dword 少時加註 `beyond`（Watcom 會把幾次呼叫的清除合併到後面，這時要回 asm 確認參數位置；全部列在報告） |
| `direct` | 反編譯器（high p-code）在同一指令位址有輸入常數等於該值的 op；常數經 COPY 等傳到別處時順著使用者走 |
| `near` | 反編譯器把 op 掛到後兩條指令上（迴圈開頭的 `CMP` 掛在 `Jcc`）；`CMP` 被改寫成 `c < x` 型式時允許 ±1 |
| `fallback` | 常數已被反編譯器摺疊：取同一指令上同類 op 的另一個輸入、或指令自己的記憶體運算元當主體；位移指令取同一位址的位移或乘除 op |
| `reg`、`reg-near`、`reg-fallback`、`reg+push` | `MOV reg,imm`：從它開始沿每一條路徑（條件跳躍兩邊都走，不進入呼叫）廣度優先找該暫存器的第一個讀取者，再以上述方法找使用點。暫存器以位元組範圍比對：讀到重疊的部分就算讀取，被整個蓋過才停止追蹤（`LODSB` 寫 AL 不會蓋掉 AH）；`MOV reg,reg` 把值複製到另一個暫存器時一起追；`CALL` 之後只保留 callee 保存的暫存器（EAX／ECX／EDX 以外）。每條路徑都沒讀到才是 `dead`，`subject` 列出各路徑的結束方式（`overwritten`、`at-call:<函式>`、`at-ret`、`path-end`） |
| `none` | 找不到（多半是被反編譯器併成乘法的位移量，例如連續的 `SHL` 組成步距 0x50），判斷者直接讀 asm |

比對常數時，運算元值以無號與帶號（imm8 在 32 位元運算中是帶號延伸）兩種都比；位移量 n 也接受反編譯器改寫成的 2ⁿ。

`op` 是使用的運算種類：`arg`（呼叫引數）、`cmp`、`store`（寫入記憶體）、`ret`、`local`（區域變數初值）、`and`／`or`／`xor`、`add`／`sub`／`mul`／`div`／`shift`／`ptr`、`memaddr`（`MOV reg,imm` 後該暫存器不帶比例出現在記憶體運算元的位址裡：基底，或比例為 1 的索引；`subject` 是那個運算元）、`memindex`（只帶比例出現）、`dead`（每條路徑都在讀之前被覆寫或在呼叫時失效）、`unmatched`（找不到）。`memaddr` 只是「暫存器出現在位址運算裡」這個事實，它是不是位址、指向什麼由判斷者決定。`subject` 是使用點的身分：

| 主體 | 意思 |
| --- | --- |
| `param:<函式>#<位置>` | 函式參數（`param:?ind#n` 是間接呼叫）。位置從 0 起算：`#0` 是第 1 個參數；暫存器參數排在前面，堆疊參數的位置是暫存器參數個數加上它上方的 dword 數。走訪跳進別的函式尾段時，尾段在 `CALL` 前推入的 dword 也算在上方（例如 0x25485 的 `PUSH 7` 經 `JMP 0x231DF` 後還有尾段的 `PUSH [0x53A79]`，所以是 `#1`，第 2 個參數） |
| `m:g:<全域>[+位移]` | 固定位址的記憶體 |
| `m:f:<struct>.<欄位>[+位移]` | 經反編譯器型別為 struct 指標的變數存取的欄位（反編譯器的欄位解析，已知在欄位選擇器處會錯） |
| `m:b:<來源>+<位移>` | 沒有型別的指標加位移 |
| `ret:<函式>` | 函式的回傳值 |
| `local:<函式>:<變數>` | 找不到來源的區域變數 |
| `stack`、`expr:<op>`、`?` | 沒有身分的主體 |

多個來源以 `|` 分隔。現有的參數名、欄位名與型別可能是錯的，只是需要驗證的說法。

## 位址來源

每個非堆疊的 `M:` key 與 `D:` key 都有一列，`via` 是 `direct`（位址寫在指令裡）、`register`（經暫存器的 `LOAD`／`STORE`）、`lea`（`LEA` 的結果）或 `mixed`。

- **形式**：對每個遊戲函式在函式本體內沿指令自己的控制流（不採用 flow override、不進入呼叫）做抽象解譯，把每個一般暫存器表示成「各項 × 係數 + 常數」。項有 `G:<位址>`（直接讀出的 4 byte 全域值）、`A:<位址>`（指令內 fixup 存的靜態位址）、`O:<指令>:<x>`（沒有模型化的值，以定義位置識別）、`J:<指令>`（路徑會合時常數不同所產生的歸納項，係數為差的最大公因數）、`STK`（來自 ESP）。模型化的只有 `MOV LEA ADD SUB INC DEC SHL IMUL XOR`；其他運算、部分暫存器寫入、經暫存器讀記憶體、`POP` 都產生新的 `O` 項；`CALL` 之後全部暫存器都是新的 `O` 項；從函式外進入的指令（共用尾段等）所有暫存器都是 `TOP`。會合時相同的形式保留、只差常數的加上或合併 `J` 項，其餘為 `TOP`。`addr.tsv` 把形式拆成 `g`、`a`、`idx`、`stk`、`c` 欄，`terms` 欄是每個 `G`／`A` 項位址的描述。
- **直接位址**：`addr` 是位址；`labels` 是位址上存下的符號（主要符號在前）；`inner` 是存取範圍內（位址 +1 到 +size−1）存下的其他符號；`dynamic` 是 Ghidra 臨時合成的動態符號（`DAT_`、`LAB_`、資料項目中段的 `名稱[k]`、`名稱+k`、`名稱.欄位`），以 `@+k` 標出在第幾 byte（k = 0 是位址本身）；`item` 是包含該位址的已定義資料項目 `名稱@起點+位移/長度:型別`。
- 這些都只是證據。直接位址的封閉事實（位址上有標籤、範圍內沒有其他符號、位址不在起點不同的已定義資料項目中段）由第 1 階段的點名腳本依這幾欄即時判定；以試做的定義（動態符號也算「其他符號」）計算正好是使用者同意的 4156 筆。經暫存器的形式與由它推出的欄位都不是封閉事實。

描述（`fixup`、`terms` 欄）：位址上的主要符號；沒有符號時是包含它的資料項目 `名稱@起點+位移`；都沒有是 `none`。

## 閱讀順序與延伸證據

- **分組**：沒有封閉事實、找到使用點的立即數，依（`op` 的類別, 主體）分組：類別是 `value`（`arg cmp store ret local`）、`mask`（`and or xor`）、`arith`（其餘運算）。組依筆數由多到少編號，`imm.tsv` 的 `group` 欄是組號。同組的筆不能假設是同一種常數，組只讓判斷者在同一個上下文裡連續讀相關的筆。
- **值的清單**：`groups.tsv` 的 `values_seen` 只是該組出現過的值與次數，不是值域判定。報告裡「值落在 0xA0000–0xAFFFF」的筆數同樣只是粗估。
- **延伸路徑**（`links.tsv`）：從立即數的主體出發，沿反編譯器看到的值流向（`edges.tsv`）有方向地走最多 4 步，到達固定位址的記憶體或 struct 欄位主體時記下最短路徑，每一步附看到它的指令位址。參數往前追（被存入、比較、再傳下去），回傳值往回追是從哪裡回傳，比較兩個方向都算；沒有身分的主體不穿越。路徑沒有以 asm 驗證，可能把同一個區域變數先後的不同值串在一起，只能當參考，判斷者要回到路徑上的指令查證。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | 全集通過 `tools/universe/` 自己的檢查 |
| 2 | 事實與全集一對一：每個 `IMM` 列恰有一筆值、大小、助記符、函式都相同的立即數事實；每個非堆疊的 `LOAD`／`STORE`／`ABSR`／`ABSW`／`DISP` 列恰有一筆種類、大小、函式相同（直接位址還要位址相同）的位址事實。這些值由 `EvidenceFacts.java` 從指令重新推出（p-code 中同一序號的存取、運算元物件、所在函式），不抄 `raw.tsv`；每個非堆疊的 `M:`／`D:` key 都有證據列 |
| 3 | 封閉事實：每筆至多一種；有事實的沒有使用點、沒有事實的有使用點（可以是 `unmatched`）；`fact_fixup` 的 fixup 確實在最後 4 byte 且存的值相同，有 fixup 目標的一定是 `fact_fixup`；每個 `CALL __CHK` 的前一條指令是標成 `fact_chk_stack` 的 `PUSH`，每個這樣的 `PUSH` 後面都是 `CALL __CHK`；沒有反編譯失敗的函式 |
| 4 | 遊戲指令內的每一筆 fixup 都有著落：不是某筆 `fact_fixup` 立即數的 fixup，就是該指令位址運算元中的常數 |
| 5 | 每個形式都能解析；直接位址的形式就是它自己的位址；每個 `G`／`A` 項在 `terms` 欄都有描述 |

## 輸出（`workspace/evidence/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是 8 位小寫十六進位（與 `tools/universe/` 相同）。

| 檔案 | 內容 |
| --- | --- |
| `imm.tsv` | 證據，每個 `I:` key 一列，依全集順序：`key func instr mnem value size fact fixup op subject how check released group text` |
| `addr.tsv` | 證據，每個非堆疊 `M:` 與 `D:` key 一列，依全集順序：`key func instr via size form g a idx stk c terms addr labels inner dynamic item text`；同一個 key 有多筆 p-code 存取時（讀改寫指令），不同的形式以 ` \| ` 分隔，拆解欄留空 |
| `groups.tsv` | 閱讀順序的分組：`group family subject count funcs values_seen` |
| `links.tsv` | 延伸路徑：`subject reaches depth path` |
| `report.txt` | 封閉事實、使用點方法與運算種類、反編譯器交叉比對不一致與 `beyond` 的 PUSH、找不到使用點的指令種類、`memaddr`／`memindex`／`dead` 的筆數、分組涵蓋率、延伸路徑、位址形式的組成、直接位址三項事實的筆數、從函式外進入的指令、fixup 的著落，最後是檢查結果 |
| `universe/` | 這次重新列舉的全集（`tools/universe/` 的輸出，含 `universe.tsv`） |
| `imm_raw.tsv` | 每個 `IMM` 列的事實：`func instr opidx mnem value size fixup fact op subject how check text` |
| `addr_raw.tsv` | 每個非堆疊位址事實列：`kind func instr ord size form terms addr labels inner dynamic item text` |
| `edges.tsv` | 反編譯器看到的值流向：`func instr kind from to`（`kind` 為 `store`／`arg`／`ret`／`cmp`） |
| `funcs.tsv` | 每個遊戲函式：`func entry instrs reached ext_entries iterations`（指令數、抽象解譯走到的指令數、從函式外進入的指令數、迭代次數） |
| `chk.tsv` | 每個 `CALL __CHK`：`func instr prev_instr prev_text` |
| `fixups.tsv` | 遊戲指令內的每筆 fixup：`func instr pos stored length text`（在指令內的位置、存的 dword、指令長度） |

同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。

讀 scalar 運算元時先取 `getOpObjects` 再取 `getScalar`：在運算元物件還沒建好的指令物件上先呼叫 `getScalar`，對 imm8／imm16 運算元有時回傳 32 位元的 scalar（本程式實測 5645 個運算元中 253 個），會讓帶號比對與 `size` 欄隨呼叫順序改變；`tools/universe/EnumerateUniverse.java` 也照這個順序讀。

## 測試

```
python tools/evidence/test_evidence.py
```

需要 Ghidra 開著 FD2.LE，狀態與 commit 中的 `ghidra_snapshot/` 相同。測試的輸出寫到 `workspace/evidence/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態執行兩次全部輸出逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行；真實的收集通過全部檢查。
- 每個輸出檔的欄名與本文件「輸出」一節寫的完全相同，而且沒有任何歸類用的欄名。
- 證據列正好是全集的 `I:` key 與非堆疊 `M:`／`D:` key，順序相同；涵蓋的函式與 Ghidra 的函式清單中 `fd2_` 函式與 `main` 完全相同，每個函式的每條指令都被抽象解譯走到。
- 與 script 不使用的資料交叉比對：堆疊調整與反組譯文字的 `ADD`／`SUB ESP,` 一致；`CALL __CHK` 與 Ghidra 函式清單的 `__CHK` 入口、反組譯文字一致；`RET n` 與助記符一致；遊戲指令內的 fixup 與 `fd2_game_files/FD2.LE`（以 `tools/coverage/test_coverage.py` 的獨立 LE 解析器讀）逐筆相同、沒有多也沒有少，`fact_fixup` 立即數的最後 4 byte 在遊戲檔中有存著該值的 fixup；直接位址出現在反組譯文字裡；標籤、範圍內的符號與資料項目與快照的 `labels.txt`、`functions.txt`、`data.txt` 一致（快照只少了 loader 的 `fix_off32_` 標籤）；形式中的 `G` 項是同一函式中 4 byte 直接讀過的位址、`A` 項是同一函式中 fixup 存的值、`O`／`J` 項定義在同一函式的指令上。
- 分組筆數與 `imm.tsv` 一致；延伸路徑的每一步都是 `edges.tsv` 中的邊，步數不超過 4，終點是記憶體主體；與反編譯器不一致的 PUSH 都列在報告。
- 在真實收集的複本上注入 24 種錯誤，每種都被對應的檢查擋下：全集檢查失敗；少了立即數、多了全集以外的立即數、值不同、大小不同、助記符不同、少了位址事實、多了全集以外的位址事實、位址事實的種類不同、大小不同；兩種事實、未知的事實、有事實又有使用點、兩者都沒有、函式沒有反編譯、報告反編譯失敗、`fact_fixup` 沒有 fixup、有 fixup 目標卻沒有事實、`CALL __CHK` 前的 `PUSH` 沒有事實、`fact_chk_stack` 後面沒有 `CALL __CHK`；fixup 沒有著落；形式無法解析、直接位址的形式不是自己的位址、項沒有描述。
- 輸出目錄不在 `workspace/` 底下時拋例外；少給參數時 script 拋例外；Ghidra 另外開著其他程式時，對該程式執行會拋例外且不建立輸出目錄（只開 FD2.LE 時略過）。
