# 33：0x52549 的必殺技晃動位移表改成 fd2_execute_special_attack_skill 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_battle_special_attack_shake_x_offset_table`（0x52549，`const uint8[6]`），改成 `fd2_execute_special_attack_skill`（`src/spell/spellcin.c`）中帶初值的區域陣列 `uint8 shake_x[6] = { 0, 4, 9, 14, 18, 14 };`。單位 worktree 的 commit a69fd867 已寫好區域陣列並改為只讀它，全域暫時保留、沒有任何引用。
   - 刪除 `src/include/spell.h` 第 134 行的 extern 宣告。
   - 刪除 `src/table/btltab2.c` 的定義（第 88-89 行）與它前面的區塊註解（第 78-87 行），原位置留一段短註解（比照第 12、13、19、25 則）：`/* 0x52549-0x5254E (6 bytes) is the initial value of fd2_execute_special_attack_skill's local array shake_x. */`
   - Ghidra 0x52549 的標籤與型別照舊（比照第 12、13、19、24、25 則），資料物件紀錄的處置改成「對應」。
2. 紀錄同步修改：`object2_00052539.md` 的 0x52549 各列與張數；`rest_spell_spellcin.md` 第 37 行、`rest_anim_anicine.md` 第 20 行；`classify/fd2_execute_special_attack_skill.tsv` 的 D:00027733:1、M:0002773f:R／W、M:00027740:R／W、S:00027dcc:R。
   - 不改：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/src_info*.json`（先前階段的產出紀錄）。

## 理由與 asm 位址（提出者）

- 原版 0x27733 `LEA EDI,[ESP+0x80]`、0x2773A `MOV ESI,0x52549`、0x2773F `MOVSD`、0x27740 `MOVSW`，把 6 byte 整段複製到框架 +0x80（入口 −0x5C）；之後只在 0x27DCC `MOVZX EAX,byte ptr [ESP+ESI+0x84]`（推入一次後）以晃動階段當索引讀這份副本；副本的位址沒有傳給任何 callee，也沒有寫入。
- get_xrefs_to 0x52549 只有 0x2773A（DATA）與 0x2773F（READ）；0x52549～0x5254E 是 `00 04 09 0E 12 0E`。
- 屬於 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」的情形。
- worktree 改成區域陣列後以正式建置旗標建置：0x27733-0x27740 與原版逐條相同，框架回到 0xCC、堆疊探測回到 0x100；0x27DC4-0x27DD6 的副本讀取也相同。
- 元素型別 `uint8`（0x27DCC MOVZX byte），不帶 const。

## 相關的 key

`rebuild_info/records/classify/fd2_execute_special_attack_skill.tsv` 的 D:00027733:1、M:0002773f:R、M:0002773f:W、M:00027740:R、M:00027740:W、S:00027dcc:R；`rebuild_info/records/data/object2_00052539.md`（0x52549 各列與張數說法）；`rest_spell_spellcin.md` 第 37 行；`rest_anim_anicine.md` 第 20 行。

## 提出者

單位 fd2_execute_special_attack_skill 的改寫者（第 36 張，順序 450/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_execute_special_attack_skill`（0x276EC-0x27FC8）的全部指令，以及 0x52549 的引用與內容。

- get_xrefs_to 0x52549 只有兩筆：0x2773A（DATA）與 0x2773F（READ），都在本函式。
- read_memory 0x52545 起 16 byte 是 `08 00 18 10 00 04 09 0e 12 0e 3f 33 35 35 3f 39`：0x52549～0x5254E 是 `00 04 09 0E 12 0E`（0、4、9、14、18、14），與提議的初值相同；前 4 byte 是 0x52539 表的尾端，0x5254F 起是召喚表的初值。

| 位址 | 內容 |
| --- | --- |
| 0x276EC-0x27700 | 堆疊探測 `PUSH 0x100`；保存 EBX、ESI、EDI、EBP；`SUB ESP,0xCC` |
| 0x27707-0x27728 | 四個區域變數清 0（框架 +0x90、+0x98、+0xB4、+0x8C） |
| 0x27733-0x27740 | `LEA EDI,[ESP+0x80]`、`MOV ESI,0x52549`、`MOVSD`、`MOVSW`：6 byte 整段複製到框架 +0x80～+0x85；排在第一個呼叫（0x2775B）之前 |
| 0x27742 | `MOV byte ptr [ESP+0xC0],0`：晃動階段先設 0 |
| 0x2783D-0x27859 | `LEA EAX,[ESP+0x78]` 傳給 0x12E38；該函式只寫 `[EDX]`～`[EDX+7]`，即框架 +0x78～+0x7F，不碰副本 |
| 0x27D02 | `MOV byte ptr [ESP+0xC0],5`：命中時晃動階段設成 5 |
| 0x27DBF-0x27DD6 | `PUSH 0x280` 之後 `MOVZX ESI,byte [ESP+0xC4]`（晃動階段）、`MOVZX EAX,byte [ESP+ESI+0x84]`（框架 +0x80 + 階段）、`SUB EDX,EAX`：以副本的值從工作區起點減去 |
| 0x27E3D-0x27E45 | 階段不為 0 就 `DEC byte [ESP+0xC0]` |

其餘對框架的存取，依當時推入的深度換算後落在 +0x88、+0x8C、+0x90 以上或 +0x78～+0x7F，沒有一筆讀寫 +0x80～+0x87；副本的位址（+0x80）只在 0x27733 被取用一次，當作 MOVSD 的目的，沒有傳給任何 callee。

判斷：

- **刪除全域、改成區域陣列初值：通過。** 函式對 0x52549 只有開頭的一次整段複製，之後只以晃動階段（0～5）當索引讀框架上的副本，資料區的表沒有被直接以索引讀取。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，規定寫成帶初值的區域陣列。長度 6：複製是 4 + 2 byte，框架 +0x86、+0x87 沒有讀寫，8 byte 是 6 對齊到 4 的結果。元素型別 `uint8`：0x27DCC 是 MOVZX 零擴充讀 byte。不帶 `const`，與第 19、25 則等區域陣列一致。全域是重建時為了放資料而造的，改寫後沒有引用，不保留。
- **Ghidra 標籤保留。** 這 6 byte 在原版是資料區的一個獨立項目，標籤 `data_fd2_battle_special_attack_shake_x_offset_table` 與型別照舊，資料物件紀錄的處置改寫「對應」，比照第 12、13、19、24、25 則。0x52549 的 Ghidra 註解描述原版的整段複製，對原版仍然成立。
- 區域陣列名稱 `shake_x` 是區域變數，由單位的靜態 review 把關，本請求不裁決。
- 提出者所說的建置結果是 worktree 的結果，審核者沒有重做；由單位自己的完整路徑關卡把關。
- 知識庫（chapters/、resource_info/、program_info/、assets/）沒有引用這個全域名或 0x52549，不需改。

**通過。**

## 套用的分工

改到 data（刪除 `_DATA` 的一個全域）與函式的機器碼，依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還以索引直接讀這個全域，先在主線刪除 extern 會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、header、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17、18、19 則）。

由單位 fd2_execute_special_attack_skill 的改寫者在 worktree 接上主線後、放進同一個改寫 commit 的：

1. src/：
   - `src/spell/spellcin.c`：維持 a69fd867 的區域陣列 `uint8 shake_x[6] = { 0, 4, 9, 14, 18, 14 };`；函式標頭說明初值在 0x52549、6 byte、開頭整段複製到框架（框架佔 8 byte）、以晃動階段 0～5 當索引。`btltab2.c` 區塊註解中仍成立而標頭還沒有的內容移到標頭。
   - 刪除 `src/include/spell.h` 第 134 行的 extern 宣告。
   - 刪除 `src/table/btltab2.c` 第 88-89 行的定義與第 78-87 行的區塊註解，原位置留 `/* 0x52549-0x5254E (6 bytes) is the initial value of fd2_execute_special_attack_skill's local array shake_x. */`。
2. `rebuild_info/records/data/object2_00052539.md`：
   - 設計第 1 部分表中 0x52549 一列的「表」欄改成「`fd2_execute_special_attack_skill` 的區域陣列 `shake_x` 的初值（請求第 33 則）」。
   - 開頭「25 張是 src/ 的全域，19 張在 src/ 是區域陣列的初值」、「宣告方式」一項的「8 張寫成全域表……19 張寫成區域陣列初值」，以及「交出的事項」給第 36 張那一則的全域張數與已改成區域陣列的列舉，依主線當時的數字把 0x52549 從全域移到區域陣列初值（審核時是 24／20、7／20），並在列舉處加上這一張（請求第 33 則）。
   - 「全域型別」表移除 00052549 一列（審核時第 136 行）。
   - 「Ghidra 標籤」表 00052549 一列（審核時第 246 行）：處置改「對應」，src/ 寫法欄寫「`fd2_execute_special_attack_skill` 的區域陣列 `shake_x` 的初值」；`ref:0002773f`、`ref:00027740` 兩列（第 346、347 行）不動。
3. `rebuild_info/records/data/rest_spell_spellcin.md` 第 37 行、`rest_anim_anicine.md` 第 20 行：屬已執行的設計紀錄，內容（保留字面 5、維度 [6]）對區域陣列仍然成立；句中的全域名不改，在該括號或句尾註明「此全域已由請求第 33 則刪除，改成 `fd2_execute_special_attack_skill` 的區域陣列 `shake_x` 的初值」（比照第 19 則）。
4. `rebuild_info/records/classify/fd2_execute_special_attack_skill.tsv`：
   - M:0002773f:R 的 `target` 改成「0x52549（Ghidra 標籤 `data_fd2_battle_special_attack_shake_x_offset_table`）起 6 個 uint8，區域陣列 `shake_x` 的初值，整段複製來源」；M:00027740:R 改成同一段初值的 +4～+5 byte；`range` 照舊。
   - D:00027733:1 的 note 中「ESI 是 `data_fd2_...`（0x52549）」改成「ESI 是區域陣列 `shake_x` 的初值 0x52549」。
   - M:0002773f:W、M:00027740:W、S:00027dcc:R 描述框架副本，補「區域陣列 `shake_x`（6 byte，框架佔 8 byte）」。
5. 單位自己的 `rebuild_info/records/review/fd2_execute_special_attack_skill.md` 第 9 行（「src 直接讀 const 全域表」）依改寫後的 src/ 重寫。
6. 改完後跑資料物件與靜態 review 的點名、`transcribe.py --complete --settled`、`renames.py`，再走完整路徑的關卡。若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題，是先前階段的產出紀錄，同第 4、12、13、19、25 則。

## 意義被推翻而受影響的函式

無。表的內容、長度、索引（晃動階段 0～5）與元素的意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_execute_special_attack_skill` 是唯一的使用者，就是提出者的單位。
