# 13：0x52618 的每職業腳步聲節奏類別表改成 fd2_tick_walk_step_footstep_sfx 的區域陣列初值

## 提議寫法

刪除全域 `data_fd2_audio_footstep_sfx_per_job_cadence_class_table`（0x52618，`const uint8[29]`），改成 `fd2_tick_walk_step_footstep_sfx` 中帶初值的區域陣列 `uint8 cadence_class_by_job[29] = { 1, 1, 2, 1, 0, 0, 1, 1, 1, 1, 2, 1, 0, 0, 3, 1, 1, 1, 3, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1 };`。單位的 worktree commit 38a8b634 已經寫好區域陣列並刪掉 `memcpy`。要改的地方：

1. `src/anim/aniui.c`：已在 38a8b634 完成（區域陣列；標頭說明初值在 0x52618、29 byte、開頭複製到框架）。
2. 刪除 `src/include/anim.h:453` 的 extern 宣告，以及 `src/table/audtab.c` 的定義與它前面的整段區塊註解。被刪的位置留一段簡短註解，說明 0x52618～0x52634 的 29 byte 是 `fd2_tick_walk_step_footstep_sfx` 的區域陣列初值（比照第 10、12 則）。`src/include/anim.h:217` 的 `enum footstep_cadence_class` 註解中提到這個全域名的地方，改成「`fd2_tick_walk_step_footstep_sfx` 的區域陣列 `cadence_class_by_job`」。
3. 初值由編譯器放在資料段，沒有名稱；Ghidra 的 0x52618 標籤與型別照舊，比照第 12 則（標籤保留，紀錄的處置寫「對應」）。
4. 紀錄同步修改：`rebuild_info/records/data/object2_00052539.md`、`rebuild_info/records/data/rest_anim_aniui.md` 第 25 行、`rebuild_info/records/classify/fd2_tick_walk_step_footstep_sfx.tsv` 的相關列。

## 理由與 asm 位址（提出者）

- 原版在 0x2C9FB-0x2CA09 以 `MOV ECX,0x7`、`MOV EDI,ESP`、`MOV ESI,0x52618`、`REP MOVSD`、`MOVSB` 把 29 byte 內嵌複製到框架，之後只在 0x2CA5C 以 `MOVZX EAX,byte ptr [ESP+EAX-1]` 讀副本；副本的位址沒有傳給任何 callee。主線的 src/（`memcpy` 全域）編成 `PUSH 0x1D`／`PUSH 表`／`LEA`／`CALL memcpy`／`ADD ESP,0xC`，堆疊探測是 0x34，保存的暫存器是 EBX（原版是 0x3C、ESI 與 EDI）。
- 在 worktree 寫成帶初值的區域陣列後（38a8b634），重建版整個本體與原版 0x2C9EC-0x2CAD6 逐條相同。
- 這是 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本」裡「更長的是 `REP MOVSD`」的情形；`object2_00052539.md` 設計第 1 部分把它列在 27 張「區域陣列的初值」之中，「交出的事項」也把轉換交給逐函式改寫。
- get_xrefs_to 0x52618 只有 0x2CA02（DATA）與 0x2CA07（READ），都在本函式；read_memory 0x52618 起的 29 byte 與 audtab.c 的初值、提議的區域陣列逐 byte 相同。

## 相關的 key

`rebuild_info/records/classify/fd2_tick_walk_step_footstep_sfx.tsv` 的 M:0002ca07:R、M:0002ca09:R、M:0002ca07:W、M:0002ca09:W、I:0002c9fb:1、S:0002ca5c:R；資料物件紀錄 `rebuild_info/records/data/object2_00052539.md`（0x52618 各列）與 `rebuild_info/records/data/rest_anim_aniui.md`（第 25 行）；`tools/data_emit/data/data_routing.json` 中以這個名稱為 key 的項目。

## 提出者

單位 fd2_tick_walk_step_footstep_sfx 的改寫者（第 36 張，順序 186/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_walk_step_footstep_sfx`（0x2C9EC-0x2CAD6）的全部指令，以及 0x52618 的引用與內容。

- get_xrefs_to 0x52618 只有兩筆：0x2CA02（DATA，取位址）與 0x2CA07（READ），都在本函式。
- read_memory 0x52618 起 32 byte 是 `01 01 02 01 00 00 01 01 01 01 02 01 00 00 03 01 01 01 03 01 00 00 01 01 01 01 01 01 01`，之後 0x52635 起是 `1d 29 3b`（下一項的開頭）。前 29 byte 與提議的初值逐 byte 相同。

| 位址 | 內容 |
| --- | --- |
| 0x2C9EC-0x2C9F1 | 堆疊探測 `PUSH 0x3C`／`CALL 0x36CD7` |
| 0x2C9F6-0x2C9F8 | 保存 ESI、EDI，`SUB ESP,0x24` |
| 0x2C9FB-0x2CA09 | `MOV ECX,0x7`、`MOV EDI,ESP`、`MOV ESI,0x52618`、`REP MOVSD`、`MOVSB`：29 byte 複製到框架 [ESP+0]～[ESP+0x1C]；在第一個函式呼叫（0x2CA0E）之前 |
| 0x2CA21、0x2CA6C、0x2CA93、0x2CAA4 | 框架 [ESP+0x20] 是除數的暫存；[ESP+0x1D]～[ESP+0x1F] 沒有讀寫 |
| 0x2CA43-0x2CA5C | 取 `runtime_char[walking_char_idx].job_id`（+0x20），`MOVZX EAX,byte ptr [ESP+EAX-1]` 讀框架副本第 `job_id − 1` 項 |
| 0x2CA61、0x2CA87 | 讀出的類別以 `TEST`／`CMP EAX,1` 分支 |
| 0x2CAD1-0x2CAD6 | `ADD ESP,0x24`、還原暫存器、`RET` |

判斷：

- 函式對 0x52618 只有開頭的一次整段複製，之後只以索引讀框架上的副本（0x2CA5C）；資料區的表沒有被直接以索引讀取，副本的位址也沒有傳給別的函式。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」中「更長的是 `REP MOVSD`」的情形，規定寫成那個函式中帶初值的區域陣列。複製排在第一個呼叫之前，與「宣告時帶初值」相符。
- 陣列長度 29：複製是 28 + 1 byte，框架 [ESP+0x1D]～[ESP+0x1F] 沒有讀寫，[ESP+0x20] 是另一個區域變數（除數），32 byte 是 29 對齊到 4 的結果；寫成 `[29]` 與 asm 相符。元素型別 `uint8`：0x2CA5C 是 MOVZX 零擴充讀 byte。不帶 `const`，與第 5、10、11、12 則的區域陣列一致。
- 與第 5、9、10、11、12 則是同一種做法。全域是重建時為了放資料而造的，改寫後沒有引用，依同一條規定不保留。表的內容、長度、元素型別與意義（每個職業一個節奏類別，0～3，2 與 3 在本函式走同一條路徑）都不變。
- Ghidra 的標籤 `data_fd2_audio_footstep_sfx_per_job_cadence_class_table` 與型別 `byte[29]` 照舊：這 29 byte 在原版確實是資料區的一個獨立項目。0x52618 的 PRE／PLATE 註解只描述位址上的資料（`byte[29] @ 0x52618`），沒有說它是 src/ 的全域，不必改。審核者因此沒有改 Ghidra，快照不變。本函式的 Ghidra 函式註解（`ghidra_snapshot/comments.txt` 中「into stack-local job_modifier_tbl ... covering jobs 0..0x1C」）由單位自己的 Ghidra 對齊處理，不在本請求裁決。
- 區域陣列的名稱 `cadence_class_by_job` 是區域變數，由單位的靜態 review 把關，本請求不裁決；它與上表讀到的用法沒有矛盾。
- 提出者所說的建置結果（本體與原版 0x2C9EC-0x2CAD6 逐條相同）是 worktree 的建置結果，審核者沒有重做；刪除全域後資料區的位置與後面資料的移動，由單位自己的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 或 data（刪除 `_DATA` 的 29 byte 全域並改變本函式的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」必須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的本函式還以 `memcpy` 讀這個全域，先在主線刪除會讓主線建置不過。所以審核者在主線只寫這份請求紀錄，沒有改 src/、沒有改 Ghidra、沒有識別字改名（`rename.py` 沒有執行），與第 12 則相同。

由單位 fd2_tick_walk_step_footstep_sfx 的改寫者在 worktree 放進改寫的 commit：

1. `src/anim/aniui.c`：維持 38a8b634 的寫法。
2. 刪除 `src/include/anim.h` 的 extern 宣告一行；刪除 `src/table/audtab.c` 的定義與它前面的區塊註解，在原位置留一段簡短註解，說明 0x52618～0x52634 的 29 byte 是 `fd2_tick_walk_step_footstep_sfx` 的區域陣列初值。`anim.h` 的 `enum footstep_cadence_class` 註解中「data_fd2_audio_footstep_sfx_per_job_cadence_class_table (indexed by job id - 1)」改成「`fd2_tick_walk_step_footstep_sfx` 的區域陣列 `cadence_class_by_job`（以 job id − 1 為索引）」。
3. `rebuild_info/records/data/object2_00052539.md`：
   - 設計第 1 部分的表 0x52618 列的「表」欄改成「`fd2_tick_walk_step_footstep_sfx` 的區域陣列 `cadence_class_by_job` 的初值（請求第 13 則）」。
   - 「宣告方式」一項與「交出的事項」中的「12 張寫成全域表、15 張寫成區域陣列初值」依主線當時的實況把 0x52618 從全域移到區域陣列初值（若其他單位已先改過計數，就在當時的數字上再移一張）。
   - 「全域型別」表移除 00052618 一列。
   - 「Ghidra 標籤」表 00052618 標籤列：處置改「對應」，src/ 寫法欄寫「`fd2_tick_walk_step_footstep_sfx` 的區域陣列 `cadence_class_by_job` 的初值」；`ref:0002ca07` 列不動。
4. `rebuild_info/records/data/rest_anim_aniui.md` 第 25 行：「節奏類別表 `data_fd2_audio_footstep_sfx_per_job_cadence_class_table` 不加 `/* enum footstep_cadence_class */` 註明……維持 object2_00052539 定的 `const uint8[29]`」改成區域陣列 `cadence_class_by_job`（`uint8[29]`，初值在 0x52618，請求第 13 則）不加 enum 註明，理由照舊。第 103 行引用的舊註解原文是當時的轉錄，若該行是在記錄 anim.h 註解的改寫內容，同步成新說法。
5. `rebuild_info/records/classify/fd2_tick_walk_step_footstep_sfx.tsv`：
   - M:0002ca07:R 的 `target` 改成「資料區 0x52618 的 29 byte 節奏類別表（區域陣列 `cadence_class_by_job` 的初值）的前 28 byte（REP MOVSD；0x2CA09 讀最後 1 byte）」；M:0002ca09:R 改成「同一個 29 byte 初值的 +0x1C（最後 1 byte）」。`range` 的 `len=0x1d` 照舊。
   - I:0002c9fb:1 的 note 中「等於 `data_fd2_audio_footstep_sfx_per_job_cadence_class_table` 的長度」改成「區域陣列 `cadence_class_by_job` 的長度 29；src/ 以陣列的大小表示」。
   - M:0002ca07:W、M:0002ca09:W、S:0002ca5c:R 描述的是框架副本，仍然成立；可補一句「區域陣列 `cadence_class_by_job`（29 byte，對齊成 32）」，不強制。
6. 改完後跑資料物件與靜態 review 的點名，再走完整路徑的關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」而失敗，回報給問題帳本，不要以刪掉紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單與議題是先前階段的產出紀錄，與第 11、12 則相同不改。知識庫沒有引用這個全域名。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，只是宣告的位置由全域改成區域陣列；`fd2_tick_walk_step_footstep_sfx` 是唯一的使用者，就是提出者的單位。
