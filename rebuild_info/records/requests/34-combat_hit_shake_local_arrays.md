# 34：0x5255F、0x52577 的命中震動位移表改成 fd2_execute_combat_hit_cinematic 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_battle_combat_hit_shake_x_offset_table`（0x5255F）與 `data_fd2_battle_combat_hit_shake_y_offset_table`（0x52577），兩者都是 `const int32[6]`。內容改成 `fd2_execute_combat_hit_cinematic`（`src/anim/anicine.c`）中帶初值的區域陣列 `int32 shake_x[6] = { 0, 4, 9, 14, 18, 14 };`、`int32 shake_y[6] = { 0, 2, 4, 6, 8, 10 };`。單位 worktree 的 commit 59ef7ab1 已這樣寫，函式不再引用這兩個全域。
   - 刪除 `src/include/anim.h` 第 432-433 行的 extern 宣告。
   - 刪除 `src/table/btltab2.c` 第 91-142 行的兩段定義與註解；`tests/testglob.c` 第 1488-1491 行的歷史註解一併刪除。
   - Ghidra 0x5255F、0x52577 的標籤是否保留，由審核者決定。
2. 紀錄同步修改：`object2_00052539.md` 第 10、26、38 行的張數與列舉，第 137-138 行（全域型別表），第 251-252 行（Ghidra 標籤表的處置）；`classify/fd2_execute_combat_hit_cinematic.tsv` 的 M:000293d4:R、M:000293e4:R、I:000293c8:1、I:000293d6:1。

## 理由與 asm 位址（提出者）

- get_xrefs_to 0x5255F 只有 0x293CF（DATA）與 0x293D4（READ），0x52577 只有 0x293DF（DATA）與 0x293E4（READ），全部在本函式。
- 0x293C8-0x293E4 在入口以 `MOV ECX,6` 加 `REP MOVSD` 把兩張表整段複製到框架（[ESP]、[ESP+0x30]），之後只以 [ESP+ESI*4+8]（0x2980F、0x29AE3）與 [ESP+ESI*4+0x30]（0x29A4A）讀副本。
- 屬於 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭整段複製到框架、之後只讀副本，更長的是 REP MOVSD」的情形；`object2_00052539.md`「交出的事項」也把這兩張表交給第 36 張。
- read_memory 0x5255F 起 48 byte 是 {0,4,9,14,18,14} 與 {0,2,4,6,8,10}。
- worktree 的正式建置中，函式開頭的兩組 `MOV ECX,6`／`REP MOVSD` 與原版相同；保留全域的話資料區會比原版多 48 byte。

## 相關的 key

`rebuild_info/records/classify/fd2_execute_combat_hit_cinematic.tsv` 的 M:000293d4:R、M:000293e4:R、I:000293c8:1、I:000293d6:1（M:000293d4:W、M:000293e4:W、D:000293db:1 不變）；`rebuild_info/records/data/object2_00052539.md`。

## 提出者

單位 fd2_execute_combat_hit_cinematic 的改寫者。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_execute_combat_hit_cinematic`（0x2939D-0x29C8F）的全部指令，以及兩張表的引用與內容。

- get_xrefs_to 0x5255F：0x293CF（DATA）、0x293D4（READ）；0x52577：0x293DF（DATA）、0x293E4（READ）。都在本函式，沒有其他引用。
- read_memory 0x5255F 起 48 byte：`00000000 04000000 09000000 0e000000 12000000 0e000000 00000000 02000000 04000000 06000000 08000000 0a000000`，即 {0,4,9,14,18,14} 與 {0,2,4,6,8,10}，與提議的初值相同。

| 位址 | 內容 |
| --- | --- |
| 0x2939D-0x293AB | 堆疊探測 `PUSH 0xB8`；保存 EBX、ESI、EDI、EBP；`SUB ESP,0x8C` |
| 0x293C8-0x293D4 | `MOV ECX,6`、`MOV EDI,ESP`、`MOV ESI,0x5255F`、`REP MOVSD`：24 byte 複製到框架 +0x00～+0x17；在第一個呼叫（0x2946A）之前 |
| 0x293D6-0x293E4 | `MOV ECX,6`、`LEA EDI,[ESP+0x30]`、`MOV ESI,0x52577`、`REP MOVSD`：24 byte 複製到框架 +0x30～+0x47 |
| 0x293E6、0x29784、0x29A21-0x29A25 | 索引 ESI 先設 0；命中時設 5；每個子畫格結束時不為 0 就減 1，所以只取 0～5 |
| 0x2980F | 推入兩個參數（0x297F3、0x297F7）之後 `ADD EAX,[ESP+ESI*4+0x8]`：框架 +0x00 + ESI*4，讀橫向副本 |
| 0x29AE3 | 推入兩個參數（0x29AC7、0x29ACB）之後 `SUB EAX,[ESP+ESI*4+0x8]`：同一份橫向副本 |
| 0x29A4A | 沒有推入時 `MOV EAX,[ESP+ESI*4+0x30]`：框架 +0x30 + ESI*4，讀縱向副本，存到 +0x78 |

其餘對框架的存取，依當時推入的深度換算後落在 +0x18～+0x2F（0x294B5 取其位址傳給 0x29F72 的 6 dword 結果，0x294F8-0x2950C 逐個清 0）或 +0x4C 以上，沒有一筆讀寫 +0x00～+0x17 或 +0x30～+0x47；兩份副本的位址只在 0x293CD、0x293DB 被取用，當作 REP MOVSD 的目的，沒有傳給任何 callee，也沒有寫入。

判斷：

- **刪除兩個全域、改成區域陣列初值：通過。** 函式對兩張表只有開頭的整段複製，之後只以 0～5 的索引讀框架上的副本。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭整段複製到框架、之後只讀副本」的情形，規定寫成帶初值的區域陣列。長度 6：`MOV ECX,6` 的 REP MOVSD dword 數，框架各佔 24 byte。元素型別 `int32`：副本以 dword 讀，0x29AE3 以 SUB 當帶號位移使用。不帶 `const`，與第 19、25、33 則等區域陣列一致。全域是重建時為了放資料而造的，改寫後沒有引用，不保留。
- **Ghidra 標籤保留。** 這兩段在原版是資料區的獨立項目，標籤與型別照舊，資料物件紀錄的處置改「對應」，比照第 12、13、19、24、25、33 則。
- 區域陣列名稱 `shake_x`、`shake_y` 是區域變數，由單位的靜態 review 把關，本請求不裁決。
- 提出者所說的建置結果是 worktree 的結果，審核者沒有重做；由單位自己的完整路徑關卡把關。
- 知識庫（chapters/、resource_info/、program_info/、assets/）沒有引用這兩個全域名或 0x5255F、0x52577，不需改。`rest_anim_anicine.md` 第 20 行以位址描述兩張表（「從 0x5255F、0x52577 複製」），對區域陣列仍然成立，不改。

**通過。**

## 套用的分工

改到 data（刪除 `_DATA` 的兩個全域）與函式的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還以迴圈直接讀這兩個全域，先在主線刪除 extern 會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、header、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17、18、19、33 則）。

由單位 fd2_execute_combat_hit_cinematic 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的：

1. src/ 與 tests/：
   - `src/anim/anicine.c`：維持 59ef7ab1 的區域陣列 `int32 shake_x[6] = { 0, 4, 9, 14, 18, 14 };`、`int32 shake_y[6] = { 0, 2, 4, 6, 8, 10 };`；函式標頭的 Globals 一段刪去 `data_fd2_battle_combat_hit_shake_x/y_offset_table [0x5255F/0x52577]`，改在標頭說明兩個區域陣列的初值在 0x5255F、0x52577（各 6 個 int32），開頭整段複製到框架、以 0～5 的震動索引讀。`btltab2.c` 兩段區塊註解中仍成立而標頭還沒有的內容移到標頭。
   - 刪除 `src/include/anim.h` 第 432-433 行的 extern 宣告。
   - 刪除 `src/table/btltab2.c` 第 91-142 行的兩段定義與區塊註解，原位置留一段短註解（比照第 33 則）：`/* 0x5255F-0x5258E (48 bytes) is the initial value of fd2_execute_combat_hit_cinematic's local arrays shake_x and shake_y. */`
   - 刪除 `tests/testglob.c` 第 1488-1491 行的歷史註解。
2. `rebuild_info/records/data/object2_00052539.md`：
   - 設計第 1 部分表中 0x5255F、0x52577 一列（審核時第 26 行）的「表」欄改成「`fd2_execute_combat_hit_cinematic` 的區域陣列 `shake_x`、`shake_y` 的初值（請求第 34 則）」。
   - 開頭「25 張是 src/ 的全域，19 張在 src/ 是區域陣列的初值」（第 10 行）、「宣告方式」一項的「8 張寫成全域表……19 張寫成區域陣列初值」（第 38 行），以及「交出的事項」給第 36 張那一則（第 203 行）的全域張數與已改成區域陣列的列舉，依主線當時的數字把這兩張從全域移到區域陣列初值（審核時是 25／19 改成 23／21、8／19 改成 6／21；第 33 則若已先套用，就在它的結果上再減 2／加 2），並在列舉處加上這兩張（請求第 34 則）。
   - 「全域型別」表移除 0005255f、00052577 兩列（審核時第 137-138 行）。
   - 「Ghidra 標籤」表 0005255f、00052577 兩列（審核時第 251-252 行）：處置改「對應」，src/ 寫法欄分別寫「`fd2_execute_combat_hit_cinematic` 的區域陣列 `shake_x` 的初值」「`fd2_execute_combat_hit_cinematic` 的區域陣列 `shake_y` 的初值」。
3. `rebuild_info/records/classify/fd2_execute_combat_hit_cinematic.tsv`：
   - M:000293d4:R 的 `target` 改成「資料區 0x5255F（Ghidra 標籤 `data_fd2_battle_combat_hit_shake_x_offset_table`）起的 6 個 int32（區域陣列 `shake_x` 的初值）」；M:000293e4:R 改成 0x52577 起、區域陣列 `shake_y` 的初值；`range` 照舊。
   - I:000293c8:1、I:000293d6:1 的中性寫法說明改成「區域陣列 `shake_x`（`shake_y`）的元素數 6（REP MOVSD 的 dword 數）；src/ 寫成陣列維度字面值 6，沒有具名常數」。
   - M:000293d4:W、M:000293e4:W、D:000293db:1 不變。
4. 單位自己的 `rebuild_info/records/review/fd2_execute_combat_hit_cinematic.md` 若有「src 讀全域表」一類的說法，依改寫後的 src/ 重寫。
5. 改完後跑資料物件與靜態 review 的點名、`transcribe.py --complete --settled`、`renames.py`，再走完整路徑的關卡。若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`rest_anim_anicine.md`（以位址描述，仍成立）、`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題，是先前階段的產出紀錄，同第 4、12、13、19、25、33 則。

## 意義被推翻而受影響的函式

無。表的內容、長度、索引（震動索引 0～5）與元素的意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_execute_combat_hit_cinematic` 是唯一的使用者，就是提出者的單位。
