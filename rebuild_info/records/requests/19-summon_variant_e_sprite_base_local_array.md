# 19：0x52539 的 variant E 精靈索引基底表改成 fd2_tick_summon_anim_variant_e_16slot 的區域陣列初值

## 提議寫法

1. 刪除全域 `data_fd2_animation_summon_variant_e_16slot_sprite_base_table`（0x52539，`const uint8[SUMMON_VARIANT_E_SLOT_COUNT]`）：
   - 刪除 `src/table/anitab.c` 的定義與它的整段區塊註解，原處留一段短註解，比照第 12、13 則：`/* 0x52539-0x52548 (16 bytes) is the initial value of fd2_tick_summon_anim_variant_e_16slot's local array sprite_base. */`。
   - 刪除 `src/include/anim.h` 的 extern 宣告。
2. `fd2_tick_summon_anim_variant_e_16slot`（src/anim/anisummn.c）改用帶初值的區域陣列，並刪掉原本的 `memcpy`：

   ```c
       uint8 sprite_base[SUMMON_VARIANT_E_SLOT_COUNT] = {
           0, 8, 24, 16, 8, 0, 24, 16, 0, 8, 24, 16, 8, 0, 24, 16 };
   ```

   單位 worktree 的 commit 6ad984f4 已寫好。
3. Ghidra 0x52539 的標籤與型別保留，比照第 5、10、11、12、16 則。資料物件紀錄「Ghidra 標籤」表的處置改成「對應」，src/ 寫法填「fd2_tick_summon_anim_variant_e_16slot 的區域陣列 `sprite_base` 的初值」。

## 理由與 asm 位址（提出者）

- 原版 0x274C5-0x274D1 以 `MOV ECX,4`／`MOV EDI,ESP`／`MOV ESI,0x52539`／`REP MOVSD` 把 16 byte 整段複製到框架 [ESP]；之後只有 0x27557 `MOVZX EDX,byte ptr [ESP+EBX*1+0xC]` 讀這份副本（前面推入三次，位移 0xC 正好回到 [ESP]）。
- 屬 `src_conventions.md`「唯讀資料的 const 與擺放」中「函式開頭把它整段複製到框架，之後只讀副本：更長的是 `REP MOVSD`」，規定寫成帶初值的區域陣列。資料物件紀錄 `object2_00052539.md` 設計第 1 部分把 0x52539 列在「原版是區域陣列初值」的表中，「交出的事項」給第 36 張的一則寫明改寫函式時統一成區域陣列初值。
- 現行 `memcpy` 編成真的呼叫 memcpy；改成區域陣列後重建版產生 `REP MOVSD`，worktree 以 WPP386 9.5a 建置，整個函式 88 條對 88 條，只剩 EBP 放哪個參數的暫存器配置差別。
- get_xrefs_to 0x52539 只有 0x274CC（DATA）與 0x274D1（READ）；read_memory 0x52539 起 16 byte 與提議的初值逐值相同。

## 相關的 key

- `classify/fd2_tick_summon_anim_variant_e_16slot.tsv`：I:000274c5:1、M:000274d1:R、M:000274d1:W、S:00027557:R。
- 資料物件紀錄 `object2_00052539.md`（設計第 1 部分的表、第 5 部分 0x274C5 的複製長度、全域型別表、Ghidra 標籤表、第 127、189、215-233 行的說明、`local:` 列與 I:000274c5:1 的紀錄對應）；`rest_anim_anisummn.md`、`object2_000521b3.md` 中引用這個全域名的段落。
- `tools/data_emit/data/data_routing.json`、`tools/src_refine/data/*.json` 與 `.scratch/src-ghidra-refine-run/`：先前階段的產出紀錄，不改。

## 提出者

單位 fd2_tick_summon_anim_variant_e_16slot 的改寫者（第 36 張）。worktree 分支 rewrite/fd2_tick_summon_anim_variant_e_16slot，改寫 commit 6ad984f4。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_anim_variant_e_16slot`（0x274B0-0x275D5）的全部指令、0x52539 的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x274B0、0x274BA-0x274BE | 探測量 `PUSH 0x38`；四次 PUSH 後 `SUB ESP,0x10`，框架 0x10 byte 正好是這份副本 |
| 0x274C5-0x274D1 | `MOV ECX,0x4`／`MOV EDI,ESP`／`MOV ESI,0x52539`／`REP MOVSD`：4 dword（16 byte）從 0x52539 複製到 [ESP]～[ESP+0xF]，每個階段都在比對階段（0x274D5）之前執行 |
| 0x2752B-0x27533 | EBX 從 0 跑到 15（`CMP EBX,0x10`） |
| 0x27550-0x27557 | `PUSH -1`／`PUSH EBP`／`PUSH [ESP+0x34]` 三次推入共 12 byte 後 `MOVZX EDX,byte ptr [ESP+EBX*1+0xC]`，即副本的第 EBX 項；加上 0x540BA 的畫格計數後當精靈索引推給 0x2935B |
| 全函式 | 框架 [ESP]～[ESP+0xF] 沒有其他讀寫；`MOV EDI,ESP` 只是 REP MOVSD 的目的指標；三個呼叫的參數都是值或全域，副本位址沒有傳出 |

- get_xrefs_to 0x52539：只有 0x274CC（DATA）與 0x274D1（READ），都在本函式內。
- read_memory 0x52539 起 20 byte：`00 08 18 10 08 00 18 10 00 08 18 10 08 00 18 10`，與提議的初值逐值相同；0x52549 起是 `00 04 09 0E`（下一個物件）。
- `SUMMON_VARIANT_E_SLOT_COUNT` 在 src/include/anim.h 為 16，等於副本的 byte 數與 EBX 迴圈上限。

判斷：

- 函式對這張表只有開頭的一次整段複製，之後只以索引讀框架上的副本；資料區的表沒有被直接索引，副本沒有被寫入，位址也沒有傳出。依 `src_conventions.md`「唯讀資料的 const 與擺放」寫成帶初值的區域陣列。副本只讀，提議的 `uint8` 沒有加 const 也可以（第 17、18 則的區域陣列同樣沒有 const，副本是否 const 不影響產生的碼）；寫法維持提出者的版本。
- 型別：0x27557 `MOVZX` byte，值 0、8、16、24，維持 `uint8`。
- 表的意義（每槽的精靈組基底）沒有變，只是宣告的位置由全域改成區域陣列。
- 不改名、不改 Ghidra：0x52539 在原版是資料區的獨立項目，標籤與 `uint8[16]` 型別保留（處置同第 12、13、16、17、18 則），審核者沒有執行 `rename.py`，快照不變。
- 逐筆歸類的寫法（審核者決定）：
  - I:000274c5:1：ECX=4 是 REP MOVSD 的 dword 次數，由編譯器依區域陣列的大小（16 個 uint8 = 16 byte）除以 4 產生；src/ 中這個數唯一的來源是陣列維度 `SUMMON_VARIANT_E_SLOT_COUNT`。認領的寫法改成 `SUMMON_VARIANT_E_SLOT_COUNT`，理由寫「REP MOVSD 的 dword 次數 4：區域陣列 `sprite_base`（`SUMMON_VARIANT_E_SLOT_COUNT` 個 uint8，16 byte）的 byte 數除以 4」。與第 17、18 則不同之處是元素為 byte，數值不等於元素數，所以理由要寫出除以 4。不採 `sizeof(sprite_base)`：區域變數名不在 header，點名檢查 4 會失敗；也不寫成 `SUMMON_VARIANT_E_SLOT_COUNT / 4`：src/ 沒有這個運算式。
  - M:000274d1:R：block_range 本來不必被認領。區域陣列的初值沒有 src/ 名稱可寫，`target` 改成中性寫法「0x52539（Ghidra 標籤 `data_fd2_animation_summon_variant_e_16slot_sprite_base_table`）起 16 個 uint8，區域陣列 `sprite_base` 的初值，整段複製來源」，`note` 的「對應 src/ 的 memcpy」改成「對應區域陣列 `sprite_base` 的初值」；`range` 照舊 `len=I:000274c5:1*4`。若資料物件紀錄的「紀錄對應」有這一列，移除。
  - M:000274d1:W 與 S:00027557:R 描述的是框架副本，不必改。
- 提出者的建置結果（88 條逐條相同，只差 EBP 的配置）是 worktree 的結果，審核者沒有重做；暫存器配置差別與刪除後資料區的位置變化由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

改到 code 與 data（刪除 `_DATA` 的一個全域、改變函式的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的函式還以 `memcpy` 讀這個全域，先在主線刪除會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、Ghidra 或資料物件紀錄，沒有識別字改名（同第 17、18 則）。

由單位的改寫者在 worktree 放進同一個 commit 的：

1. src/：依「提議寫法」第 1 項刪除 `anim.h` 的 extern 與 `anitab.c` 的定義和區塊註解，原位置留短註解（commit 6ad984f4 已做）。原區塊註解中仍成立的內容若函式標頭還沒有，移過去。
2. `rebuild_info/records/data/object2_00052539.md`：
   - 開頭「28 張是 src/ 的全域，16 張在 src/ 是區域陣列的初值」改成 27 與 17，區域陣列的清單加上 `fd2_tick_summon_anim_variant_e_16slot` 的精靈索引基底表（0x52539）。
   - 設計第 1 部分的表與第 127 行說明 src/ 全域宣告維度的句子，改成描述區域陣列 `sprite_base` 的維度（仍是 `SUMMON_VARIANT_E_SLOT_COUNT`，理由不變），註明由第 19 則改成區域陣列初值。
   - 「全域型別」表移除 00052539 一列（第 136 行）。
   - 「Ghidra 標籤」表 0x52539 一列處置改「對應」，src/ 寫法填「fd2_tick_summon_anim_variant_e_16slot 的區域陣列 `sprite_base` 的初值」；`ref:` 列（第 347 行）不動。
   - 第 425 行 `local:` 列與第 443 行 I:000274c5:1 的寫法改成 `SUMMON_VARIANT_E_SLOT_COUNT`，理由依上面的判斷；M:000274d1:R 若有紀錄對應，依上面的判斷移除認領。
   - 第 189、215-233 行是當時的核對與已執行的套用步驟：說明當時處置的不改，句尾補一句「此全域已由第 19 則刪除、改成區域陣列 `sprite_base` 的初值」。
3. `rest_anim_anisummn.md`、`object2_000521b3.md` 中引用這個全域名的段落：屬已執行的設計與套用紀錄，句尾註明該全域已由第 19 則刪除；仍描述 src/ 現況的句子改成區域陣列。
4. `classify/fd2_tick_summon_anim_variant_e_16slot.tsv`：M:000274d1:R 依上面的中性寫法改；改完資料物件紀錄後執行 `python tools/data_design/transcribe.py --write`，讓 I:000274c5:1 的 `target` 轉錄成 `` `SUMMON_VARIANT_E_SLOT_COUNT` ``（【中性寫法】中「src/ 寫成 memcpy 的長度 16」改成區域陣列的 byte 數除以 4）。確認 `rollcall.py --overlap --transcribed` 與 `renames.py` 通過；若點名因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄，同第 11、12、16、17、18 則。

## 意義被推翻而受影響的函式

無。表的內容、長度與意義都沒有變，唯一的使用者是提出者單位。
