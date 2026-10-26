# 全集補上 LEA 位移與其他漏收的指令常數

Type: task
Status: resolved
Blocked by: (none)

## Question

[runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節實測發現，指令層全集（`tools/src_ghidra_refine/proto_enum_raw.java`）漏收了帶語意的常數：

- `LEA` 的位移：`LEA` 不存取記憶體，所以不算記憶體存取；它的位移又屬於記憶體運算元型態，被排除在立即數之外，兩邊都不收。實例：
  - `LEA EAX,[ESI+0x37]` 把 runtime_char 欄位位址傳給 callee（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3）。
  - `LEA EAX,[ESI+0x37]` 當 sprite 編號 0x37+i（0x18288）。
  - `LEA EDX,[EAX+0x1B9]` 是文字編號（0x1E389）。
  - `LEA ESI,[EAX+0x83]` 是紀錄基底（0x10D79）。
  - `LEA EAX,[EDI+0x2A06]` 等是畫面位置（`fd2_render_full_char_stat_panel`）。
- 經 CRT 代寫的欄位：`memset(slot+0x22,0,6)`、`memmove(slot+0x1A,...,4)` 對 runtime_char 欄位的寫入發生在 CRT 內，本函式只看得到 `ADD EAX,0x22` 這類立即數（0x10F73、0x10F89）。

要做的事（task：只補全集與量測，不做語意決定）：

1. **找出全部漏收的形式。** 對全部遊戲函式的每條指令、每個運算元，依 Ghidra 的運算元型態列出「含常數、但既不在記憶體 key、也不在立即數 key」的情況；`LEA` 位移是已知的一種，其他形式也要列出，例如沒有實際存取記憶體的位址運算元。逐種說明它為什麼漏收、要不要收進全集。
2. **修改列舉腳本**：新增一種 key，例如 `D:<指令位址>:<運算元索引>`，收「不存取記憶體的位址運算元位移」（至少包含 `LEA`），並重跑全集，記錄新增的筆數與函式分布。
3. **說明「欄位引用」怎麼在全集中完整出現**：直接存取（記憶體 key）、取位址（`LEA` 位移 key）、以立即數加到結構指標（`field_offset` 類立即數，含交給 CRT 代寫的情況）。三種是否涵蓋所有引用某欄位的方式；有漏的形式要列出實例。
4. **補齊第 02 張的 8 個函式**：用 `proto_worklist.py` 重產工作清單，判斷者只對新增的 key 逐筆歸類，追加到 `workspace/src_ghidra_refine/judge/judge_<func>.tsv`，並量測新增部分的成本。`proto_worklist.py`、`proto_rollcall.py` 要認得新 key。

完成後回到第 02 張的重做第 2–4 項：第 2 項的位址來源規則要把 `LEA` 位移一起考慮；第 4 項的 +0x3C／+0x4E 裁決，要以補齊後的全集找出所有引用。

## Answer

**非堆疊的漏收形式只有一種：不存取記憶體的位址運算元（在本程式中全部是 `LEA`）。** 新增 key `D:<指令位址>:<運算元索引>` 後，帶常數的運算元除了依定義排除的堆疊位移外全部有 key。全集現在是記憶體 6905、立即數 17489、`LEA` 位移 326，共 24720 筆。第 02 張的 8 個函式新增 34 筆，已逐筆歸類。欄位引用除了三種 key 之外還有兩種形式：區塊範圍引用（在全集內，但要展開）與堆疊實體；堆疊存取依 [堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md) 全部收進全集（`S:` key），由 [全集加入堆疊存取 key 與框架位移證據](16-universe-stack-keys-and-frame-offsets.md) 落實。

試做腳本（一次性）：`tools/src_ghidra_refine/proto_operand_survey.java`（運算元普查）、`proto_operand_gaps.py`（普查與全集對照）；`proto_enum_raw.java` 新增 `DISP` 列，`proto_worklist.py`、`proto_rollcall.py` 認得 `D:` key。輸出在 `workspace/src_ghidra_refine/`（`operands.tsv`、`operand_gaps.tsv`、`enum_raw.tsv`）。Ghidra 端只讀不改。

### 1. 漏收的形式（運算元普查）

對 641 個遊戲函式、46581 條指令的每個運算元，依 Ghidra 的運算元型態與運算元物件（暫存器、scalar、位址）列出，再與全集的 key 對照。帶 scalar 或資料位址的運算元：

| 涵蓋方式 | 筆數 | 說明 |
|---|---|---|
| 立即數 key | 17489 | `SCAL` 17106 + `ADDR\|SCAL` 383；後者含 17 筆 `LEA reg,[絕對位址]`，以立即數收入（被 fixup 蓋住的位址） |
| 記憶體 key | 5706 | 非堆疊記憶體運算元的位移與直接位址都在該指令的 `M:` key 內 |
| 流程目標 | 9255 | `ADDR\|CODE`（CALL／JMP 目標），是程式碼位址，不收 |
| **漏收：`LEA` 位址運算元** | 521 | `LEA` 不存取記憶體（不產生 `M:`），位址運算元又是 dynamic 型態（不算立即數）。非堆疊 326 筆收進新 key；取堆疊位址的 195 筆（全部以 ESP 為基底）依第 15 張收成堆疊 `D:` key |
| **漏收：堆疊記憶體運算元** | 3975 | `MOV`、`PUSH`、`CMP`、`MOVZX`…`[ESP+x]`；依第 15 張收成 `S:` key |

- 除了上面兩種，沒有其他「帶常數卻不在任何 key」的運算元型態。普查證明本程式中不存取記憶體的位址運算元只出現在 `LEA`。
- 運算元物件中的比例因子也是 scalar（`[EAX+EAX*0x1]` 的 1、`*0x4` 的 4）。`D:` key 以運算元為單位，涵蓋位移與比例：326 筆中只有位移 232、只有比例 92（例如 `LEA EDI,[EAX+EAX*1]` = 乘 2，或 `LEA EDI,[ESI+EBP*1]` = 單純相加）、兩者都有 2。比例 1 是否代表一個常數由判斷者逐筆決定，腳本不排除。
- 沒有顯式運算元的隱含常數（`INC`／`DEC` 的 1、字串指令的步進）不是運算元，不在普查範圍。字串指令本身的記憶體存取有 `M:` key。

### 2. 列舉腳本的修改與新全集

- 規則：運算元型態為 dynamic、整條指令的 raw p-code 沒有任何 LOAD／STORE 或非流程目標的 ram varnode、運算元物件含 scalar，就輸出一列 `DISP`（`ord` = 運算元索引、`consts` = 該運算元的全部 scalar、`regs` = 暫存器）。堆疊判定沿用 LOAD／STORE 的規則（含 ESP，或函式有 `MOV EBP,ESP` 時含 EBP），堆疊的列標 `is_stack=1`、不產生 key。規則用指令層事實，不比對助記符。
- 重跑結果：`DISP` 非堆疊 326 筆（144 個函式）、堆疊 195 筆（61 個函式），合計 521，與普查的 `LEA` 缺口逐筆一致。其餘各列與修改前的全集逐 byte 相同。
- 函式分布：80 個函式各 1 筆、27 個各 2 筆，最多的是 `fd2_render_full_char_stat_panel` 20 筆、`fd2_render_party_roster_with_item_stat_preview` 13 筆、`fd2_render_party_status_overview_content` 10 筆、`fd2_render_shop_item_grid` 9 筆（畫面位置類集中在繪圖函式）。
- 點名腳本：`universe: memory 6905  immediate 17489  lea-displacement 326`。

### 3. 欄位引用在全集中的出現方式

| 形式 | 全集中的位置 | 實例 |
|---|---|---|
| 直接存取 | `M:` key；位移與大小在指令內 | 一般欄位讀寫；寬存取跨欄位時，後面的欄位只由存取大小帶到（0x210D8 的 word 加法從 +0x3B 碰到 +0x3C）；`REP MOVS`／`STOS` 的範圍由 ECX 決定 |
| 取位址 | `D:` key（`LEA` 位移）；全域的位址以立即數出現（fixup） | 0x1E45B–0x1E4C3 把 +0x37／+0x39／+0x3E／+0x42／+0x46 的位址傳給 `fd2_roll_stat_gain_and_show_message`，callee 對該 word 做加法 |
| 以立即數加到結構指標 | `I:` key | `ADD EAX,0x22` 後交給 `memset`（0x10F73）；欄位選擇器的位移參數 |
| **區塊範圍** | 起點是 `I:`／`D:` key，或在物件開頭時沒有任何常數；長度是 `I:` key 或計算值；範圍內其他欄位沒有自己的 key | 見下 |
| **堆疊實體** | `S:` key 與堆疊 `D:` key（第 15 張） | 見下 |

- **欄位選擇器的位移全部來自呼叫端的立即數。** 已知的 4 個選擇器（`fd2_tally_chars_with_zero_at_field`、`fd2_apply_item_stat_modifier_with_anim`、`fd2_cast_status_cure_spell`、`fd2_cast_status_inflict_spell`）與轉傳參數的 2 個 wrapper，逐一查了所有呼叫點：Ghidra 參考全是直接呼叫，LE fixup 表 7944 筆中沒有任何一筆指向這 6 個入口（排除函式指標表的間接呼叫）；位移參數全是 `PUSH imm`。沒有看到位移存在資料表裡的情況；其他選擇器要在判斷者歸類動態位移的 `M:` key 時才會被認出，那時依據要追到位移的來源。
- **區塊範圍引用**：遊戲碼呼叫 `memmove` 156 次、`memset` 71 次、`fread` 17 次、`fwrite` 4 次，另有內嵌字串指令。實例：
  - 整個 runtime_char（0x50 bytes）：0x10A7B、0x10B0B（`fd2_load_chapter_battle_data`）、0x11576（`fd2_save_runtime_char_to_template`）、0x32170、0x321B7（`fd2_reorder_party_by_selection`）、0x32257、0x3229D（`fd2_pin_required_char_to_party_slot1`）。
  - 陣列或存檔緩衝區：0x1A035、0x10311 以暫存器中的長度（未查其值）在存檔緩衝區與 `[0x53A45]` 指向的 runtime_char 陣列之間複製；0x59CB bytes 的存檔 `fread`／`fwrite`。
  - 部分範圍：0x1B6AC `memmove(紀錄 + 3i, char + 0x31, 3)`，目的地是 3-byte 紀錄的位移 0（沒有任何常數），來源 +0x32、+0x33 只靠「起點 +0x31、長度 3」被引用；0x1B924 道具欄整段平移；0x10F77 清除 +0x22 起 6 bytes、0x10F8D 從紀錄 +0x0D 複製 4 bytes 到 +0x1A。
  - 所以「找出所有引用某欄位的指令」必須把區塊操作的（起點, 長度）展開。這些 key 都在全集內，缺的是歸類紀錄要能表達「這筆引用一段範圍」。
- **堆疊實體**：擁有者函式以 ESP 位移存取堆疊上的結構欄位。實例：0x294B5 `LEA EAX,[ESP+0x18]` 把 6 個 dword 的結構位址傳給 `fd2_calculate_combat_hit_outcome`，呼叫端以 `[ESP+0x28]`（結構 +0x10）讀欄位。取堆疊位址的 195 筆 `LEA` 中 130 筆把位址傳給 callee（目標清單、法術清單、掉落物紀錄、設定對話框、`int386` 暫存器結構、`sprintf` 緩衝區等）。沒有堆疊位址被傳給 `memmove`，也沒有 0x50 bytes 複製到堆疊，目前沒看到 runtime_char 的堆疊實體，但這不是窮盡的檢查。

### 4. 第 02 張 8 個函式的補齊

- `proto_worklist.py` 重產工作清單：6 個函式新增 34 個 `D:` key，`fd2_tally_chars_with_zero_at_field`、`fd2_apply_item_stat_modifier_with_anim`、`fd2_set_runtime_char_evade` 沒有新增。既有的 `M:`／`I:` key 與既有紀錄逐字未變。
- 判斷者（agent）逐筆讀 asm 歸類，必要時讀 callee（`fd2_roll_stat_gain_and_show_message`），手寫原稿在 `judge/rows/lea_*.txt`，與既有紀錄合併後以 `proto_put_records.py` 寫回 `judge/judge_<func>.tsv`，6 個函式的 key 都與新工作清單完全相同。8 個函式合計 638 筆。
- 34 筆的決定：畫面位置 19（`plain_value`，狀態面板的 overlay 位移 = y × 320 + x，座標整齊排成欄列）、欄位位移 7（`field_offset`：+0x37／+0x39／+0x3E／+0x42／+0x46 的位址、0x53A55 資料塊內單位紀錄陣列從 +0x83 起、紀錄 +0x0D 是 `memmove` 來源）、步距算式的一部分 3（`LEA i+i` = `inventory_slot` 大小 2）、編譯器慣用法 3（比例 1，單純的基底 + 索引）、具名常數候選 2（文字編號基底 0x1B9、狀態圖示 sprite 編號基底 0x37）。這些決定尚未經使用者檢查。
- 成本：約 2.4 萬 token（約 700 token／筆），其中大部分是重讀先前已為 `M:`／`I:` key 讀過的 asm，寫紀錄約 4 千 token。和 `M:`／`I:` key 一起歸類時，`LEA` 那一行就在同一段 asm 裡，邊際成本接近只剩寫紀錄。全集 326 筆以本次單價外推約 23 萬 token，相對於全集總成本（第 02 張估約 600 萬）很小。
