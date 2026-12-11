# 11：0x52045 的傷害數字範本改成 fd2_show_damage_number 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_battle_damage_number_format_buffer`（0x52045，`const uint8[5]`），改成 `fd2_show_damage_number` 中帶初值的區域陣列 `char digits[5] = "    ";`（四個空白加結尾 0），宣告在剩餘位數門檻 3 與數字位置 0 兩個初值之前，刪掉那條 `memcpy`。做法比照第 5 則（0x5202C）與第 10 則（0x52024）。要改的地方：

1. `src/anim/anicombt.c` 的 `fd2_show_damage_number` 改成上述區域陣列。
2. 刪除 `src/include/anim.h` 的 `extern const uint8 data_fd2_battle_damage_number_format_buffer[5];`，以及 `src/table/btltab.c` 的定義與它前面的區塊註解；同檔中指名它的註解（「Physically adjacent to data_fd2_battle_damage_number_format_buffer @ 0x52045」）跟著改。
3. 資料物件紀錄 `rebuild_info/records/data/object2_0005202c.md`：設計第 2 項、「型別、長度、邊界與依據」的 0x52045 條目、「全域型別」表的 00052045 列（移除）、「Ghidra 標籤」表 00052045 列的處置由「同名」改成「對應」，開頭的計數跟著改。
4. `rebuild_info/records/classify/fd2_show_damage_number.tsv` 的 M:0001e0f7:R 改成區域陣列的寫法。
5. Ghidra 的標籤與 `byte[5]` 型別保留；`tools/data_emit/data/data_routing.json` 與 `tools/src_refine/data/*.json` 不改。

## 理由與 asm 位址（提出者）

- 原版對 0x52045 只有函式開頭的整段複製：0x1E0E9 `SUB ESP,0x8`、0x1E0F0 `MOV EDI,ESP`、0x1E0F2 `MOV ESI,0x52045`、0x1E0F7 `MOVSD`、0x1E0F8 `MOVSB`，排在 0x1E0F9 `MOV EDI,0x3` 與 0x1E0FE `XOR ESI,ESI` 之前；之後只用框架上的副本（0x1E176 sprintf 的目的、0x1E1A5 strlen 的參數、0x1E1C1 `ADD DL,byte ptr [ESP+ESI]`）。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列帶初值的區域陣列的編法。
- 保留全域、寫成 `memcpy` 時，重建版是 `PUSH 5`／`PUSH 位址`／`LEA`／`CALL memcpy`，而且排在 `MOV EDI,3`、`XOR ESI,ESI` 之後，與原版不同（主線 ecc8db97 的建置）。
- 在 worktree 改成 `char digits[5] = "    ";` 試做建置：從 `PUSH 0x28` 探測到 0x1E1D0 `ADD [queue_idx],4` 都與原版逐條相同，唯一的例外是原版結尾跳到共用尾段 0x10B46；組語逐條比對關卡通過。
- 改完後全程式沒有任何地方引用這個全域；刪除它會讓 btltab.c 中排在它後面的資料往前移 5 byte。
- 附帶觀察：0x5204A 的 `data_fd2_battle_miss_indicator_sprite_ids` 是同一種用法。

## 相關的 key

`fd2_show_damage_number` 的 M:0001e0f7:R（以及 M:0001e0f8:R）；資料物件紀錄 `object2_0005202c.md` 的 00052045 各列。

## 提出者

單位 fd2_show_damage_number 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_show_damage_number，HEAD 341f3ecb。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_show_damage_number`（0x1E0DB-0x1E1D7）的全部指令，以及 0x52045 的引用與內容。

- get_xrefs_to 0x52045 只有兩筆：0x1E0F2（DATA，取位址）與 0x1E0F7（READ），都在本函式；全程式沒有別的指令引用這 5 byte。
- read_memory 0x52045 起 9 byte 是 `20 20 20 20 00 74 75 76 76`：前 5 byte 是四個空白加 0，與提議的初值 `"    "` 逐 byte 相同；0x5204A 起是未命中標示的精靈編號表。

| 位址 | 內容 |
| --- | --- |
| 0x1E0DB-0x1E0E0 | 堆疊探測 `PUSH 0x28`／`CALL 0x36CD7` |
| 0x1E0E5-0x1E0E9 | 保存 EBX、ESI、EDI、EBP，`SUB ESP,0x8`：ESP 為入口 −0x18，框架只有這 8 byte |
| 0x1E0EC | `MOV EBP,[ESP+0x1c]`：第 1 個參數（要顯示的數值） |
| 0x1E0F0-0x1E0F8 | `MOV EDI,ESP`、`MOV ESI,0x52045`、`MOVSD`、`MOVSB`：5 byte 複製到框架 [ESP+0]～[ESP+4] |
| 0x1E0F9-0x1E0FE | `MOV EDI,0x3`、`XOR ESI,ESI`：另外兩個區域變數的初值，排在複製之後 |
| 0x1E100-0x1E158 | 取目標角色的座標並做視窗裁切，被裁掉就跳到共用尾段 0x10B46 |
| 0x1E170-0x1E17B | `PUSH EBP`、`PUSH 0x501b6`（"%d"）、`LEA EAX,[ESP+0x8]`、`PUSH EAX`、`CALL 0x377D9`：以框架副本為目的格式化數值 |
| 0x1E1A5-0x1E1A8 | `MOV EAX,ESP`、`PUSH EAX`、`CALL 0x37805`：取框架副本的字串長度 |
| 0x1E1C1 | `ADD DL,byte ptr [ESP+ESI]`：讀框架副本的第 ESI 個字元 |
| 0x1E1D0-0x1E1D7 | `ADD dword ptr [0x53ec4],4`、`JMP 0x10B46` |

判斷：

- 函式對 0x52045 只有開頭的一次整段複製（`MOV EDI,ESP`／`MOV ESI,<表>`／`MOVSD`／`MOVSB`），之後只以框架上的副本當 sprintf 的目的、strlen 的參數與逐字元讀取；資料區的範本沒有被直接以索引讀取。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，應寫成那個函式中帶初值的區域陣列；`original_compiler.md` 也把不帶 `REP` 的 `MOVSD`／`MOVSB` 列為帶初值的區域陣列的編法。複製排在另外兩個區域變數的初值（0x1E0F9、0x1E0FE）之前，與「宣告時帶初值」、宣告順序在前相符。
- 陣列長度 5：複製只有 5 byte（MOVSD 加 MOVSB），框架的 8 byte 是 5 byte 對齊到 4 的結果，函式沒有讀寫 [ESP+5]～[ESP+7] 的指令。若寫成 `char digits[8] = "    ";`，編譯器還要把其餘 3 byte 補 0，指令不會只有 MOVSD 加 MOVSB；寫成 `[5]` 與 asm 相符。元素型別用 `char`：副本當 sprintf 的目的與 strlen 的參數，0x1E1C1 只把字元加到基底精靈編號上再減 `'0'`，沒有號性擴展，`char` 與 `uint8` 編出的指令相同，選與字串函式相符的 `char`。
- 這與第 5 則（0x5202C）、第 9 則（0x5204A）、第 10 則（0x52024）是同一種做法。全域是重建時為了放資料而造的，改寫後沒有引用，依同一條規定不保留。資料物件紀錄的設計第 2 項（「0x52045 只有 5 byte」）仍然成立，只是 src/ 的寫法由全域改成區域陣列初值；內容、長度、Ghidra 的資料定義與「唯讀」的認定都不變。
- Ghidra 的標籤 `data_fd2_battle_damage_number_format_buffer` 與型別 `byte[5]` 照舊：這 5 byte 在原版確實是資料區的一個獨立項目，不需要改 Ghidra；紀錄的處置寫成「對應」。
- 區域陣列的名稱 `digits` 是區域變數，由單位的靜態 review 把關，本請求不裁決；它與上表讀到的用法（格式化後的數字字串）沒有矛盾。
- 提出者所說的建置結果（本體與原版逐條相同、組語比對通過）是 worktree 的建置結果，審核者沒有重做；刪除後資料區的位置與後面資料的移動，由單位自己的完整路徑關卡把關。
- 附帶觀察的 0x5204A 已由第 9 則通過，由單位 fd2_show_miss_indicator 在它的 worktree 處理，本請求不重複。

**通過。**

## 套用的分工

改到 code 或 data（刪除 `_DATA` 的 5 byte，並改變 `fd2_show_damage_number` 的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的 `fd2_show_damage_number` 還以 `memcpy` 讀這個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行）。

由單位 fd2_show_damage_number 的改寫者在 worktree 放進同一個改寫 commit 的（資料物件紀錄的「全域型別」與「Ghidra 標籤」兩列描述的是 src/ 的全域，必須與刪除同一個 commit 才與 src/ 相符）：

1. `src/anim/anicombt.c`：`fd2_show_damage_number` 改成 `char digits[5] = "    ";`，刪掉 `memcpy`；函式標頭註解中「The 8-byte work buffer is primed from the "    \0" template @ 0x52045 (only 5 bytes are copied...)」改成說明區域陣列 `digits` 帶初值（初值在 0x52045），框架的 8 byte 是 5 byte 對齊的結果。
2. 刪除 `src/include/anim.h` 的 `extern const uint8 data_fd2_battle_damage_number_format_buffer[5];` 一行；刪除 `src/table/btltab.c` 的定義與它前面的區塊註解。被刪的位置留一段簡短的註解，說明 0x52045～0x52049 的 5 byte 是 `fd2_show_damage_number` 的區域陣列 `digits` 的初值（與第 10 則在 `anitab.c` 留下的說明同一種做法），讓讀 btltab.c 的人知道位址為什麼跳過這段。
   - 第 9 則（fd2_show_miss_indicator）還沒合併時：`data_fd2_battle_miss_indicator_sprite_ids` 區塊註解中「Physically adjacent to data_fd2_battle_damage_number_format_buffer @ 0x52045 (which ends at 0x5204A) but a separate symbol with its own sole reader.」改成指向 `fd2_show_damage_number` 的區域陣列 `digits` 的初值。
   - 第 9 則已先合併時：那個區塊與它的那句註解已經不在，第 9 則寫進 `data_fd2_battle_damage_number_format_buffer` 區塊註解中的「0x5204A 起的 4 byte 是 `fd2_show_miss_indicator` 的區域陣列 `sprite_ids` 的初值」那句要搬進上述留下的註解，不能隨區塊一起刪掉。
   - 兩個單位改的是 btltab.c 同一段與 `object2_0005202c.md` 同幾行，後合併的那個在接上主線時處理衝突。
3. `rebuild_info/records/data/object2_0005202c.md`：
   - 開頭的計數：依合併時的狀態減一個全域、加一張區域陣列初值（0x52045，註明本請求第 11 則）。第 9 則還沒套用時是「26 個 src/ 的全域，加上 0x5202C 與 0x52045 兩張區域陣列初值」與「26 個全域中…其餘 25 個維持現名」；已套用時是「25 個 src/ 的全域，加上 0x5202C、0x52045、0x5204A 三張」與「25 個全域中…其餘 24 個維持現名」。
   - 設計第 2 項中「0x52045 的 `data_fd2_battle_damage_number_format_buffer` 只有 5 byte」改成「0x52045 起的 5 byte（Ghidra 標籤 `data_fd2_battle_damage_number_format_buffer`，src/ 是 `fd2_show_damage_number` 的區域陣列 `digits` 的初值，請求第 11 則）只有 5 byte」之類的說法，依據不變。
   - 「型別、長度、邊界與依據」的 0x52045 條目改寫成「`fd2_show_damage_number` 的區域陣列 `digits` 的初值（0x52045，`char[5]`，src/ 沒有對應的全域）」，依據照舊；「沒有號性證據，維持 `uint8`」改成元素型別用 `char` 的理由（副本是 sprintf／strlen 的字串，沒有號性擴展）。
   - 「全域型別」表移除 00052045 一列。
   - 「Ghidra 標籤」表 00052045 標籤列：處置改「對應」，src/ 寫法欄寫「`fd2_show_damage_number` 的區域陣列 `digits` 的初值」；兩筆 `ref:` 列（00052045 ref:0001e0f7、00052049 ref:0001e0f8）不動。
   - 「後續事項」152 與「重大翻案」是當時的結論與處置，不改。
4. `rebuild_info/records/classify/fd2_show_damage_number.tsv`：
   - M:0001e0f7:R 的 `target` 改成「資料區 0x52045 的 5 byte 範本 "    "（區域陣列 `digits` 的初值）的第 0～3 byte（MOVSD；0x1E0F8 讀第 5 byte）」。與第 5 則對 0x5202C 的 M:0001df75:R、第 10 則對 0x52024 的寫法一致：MOVSD 不是直接位址的存取，不必寫 Ghidra 標籤；`range` 的 `len=0x5` 照舊。
   - M:0001e0f7:W、M:0001e0f8:W、D:0001e176:1、S:0001e1c1:R 中「框架 −0x18 起 8 byte 字元緩衝區」描述的是框架，仍然成立；可補一句「區域陣列 `digits`（5 byte，對齊成 8）」，不強制。
5. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。若點名有檢查因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json 與 `baseline_hash.txt` 的歷史註解、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。範本的內容、長度與用途（數字格式化的工作緩衝區的初值）都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_show_damage_number` 是唯一的使用者，就是提出者的單位。
