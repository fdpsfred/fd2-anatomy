# 16：0x523E1～0x5245F 的五張表改成兩個施法演出處理函式的區域陣列初值

## 提議寫法

1. 刪除全域：`src/table/btltab.c` 的 `data_fd2_battle_summon_spell_8slot_visibility_table`（0x523E1，`const uint8[7]`）、`data_fd2_battle_summon_spell_8slot_x_offset_table`（0x523E8，`const uint32[7]`）、`data_fd2_battle_summon_spell_8slot_row_multiplier_table`（0x52404，`const int32[7]`）、`data_fd2_battle_summon_aura_ring_8slot_x_offset_table`（0x52420，`const int32[8]`），以及 `src/table/btltab2.c` 的 `data_fd2_battle_summon_aura_ring_8slot_row_multiplier_table`（0x52440，`const int32[8]`）。同時刪除 `src/include/anim.h` 第 464-466 行與 `src/include/gfx.h` 第 689-690 行的 extern 宣告和整段區塊註解。被刪的位置各留一段短註解，說明這段位址是哪個函式的區域陣列初值（做法同第 12 則）。
2. `fd2_tick_summon_spell_setup_pre_animation_8slot` 改用三個帶初值的區域陣列：`uint8 back_layer[SUMMON_PRE_ANIM_SLOT_COUNT] = {0,0,1,0,1,0,0}`、`uint32 x_off[...] = {40,70,120,80,50,100,70}`、`int32 row_mul[...] = {0,-10,-20,0,-15,-5,0}`；`fd2_render_summon_aura_sprite_ring` 改用兩個：`int x_off[SUMMON_AURA_RING_SLOT_COUNT] = {-59,-39,0,39,55,39,0,-39}`、`int row_mul[...] = {-10,-24,-30,-24,-10,4,10,4}`。兩個函式的 `memcpy` 都刪掉（已放在單位 worktree 的 commit 186c8042）。
3. Ghidra 的五個標籤與型別保留，比照第 5、10、11、12 則；資料物件紀錄「Ghidra 標籤」表的處置改成「對應」，src/ 寫法填「<函式> 的區域陣列 <名稱> 的初值」。0x523E1 標籤名中的 visibility 與 8slot 不符事實（7 個槽，值是畫在哪一層），提出者建議留給第 36 張「第 74 張交接」排定的這一族整體改名；若要現在改，建議 `data_fd2_battle_summon_spell_7slot_back_layer_table` 等。

## 理由與 asm 位址（提出者）

- 原版 0x2616F-0x2617B 以 `LEA EDI,[ESP+0x38]`／`MOV ESI,0x523E1`／`MOVSD`／`MOVSW`／`MOVSB` 複製 7 byte；0x2617C-0x2618A（→ [ESP+0x1C]）與 0x2618C-0x26198（→ [ESP]）各以 `MOV ECX,7`／`REP MOVSD` 複製；render 在 0x2630C-0x26318（0x52420 → [ESP]）與 0x2631A-0x26328（0x52440 → [ESP+0x20]）各做一次 `REP MOVSD`。之後只讀框架上的副本。
- 現行 src/ 的 `memcpy` 編成 `PUSH`／`CALL memcpy`，參數暫存器也不同；worktree 改成區域陣列並依原版調整幾處寫法後，以 WPP386 9.5a 實際編譯，tick 只差共用尾段 7 條、render 只差 9 條。
- get_xrefs_to：五張表各只有兩筆引用，都在各自的函式內。
- read_memory 0x523E1 起 127 byte 與提議的初值逐值相同，五段依序緊接。
- back_layer：值 1 的槽在 `CAST_PHASE_HIT_BACK` 畫（0x26243 `CMP EDX,1`），值 0 的槽在 `CAST_PHASE_HIT_FRONT` 畫（0x262A0 `TEST EDX,EDX`）。

## 相關的 key

`classify/fd2_tick_summon_spell_setup_pre_animation_8slot.tsv`：M:00026178:R/W、M:00026179:R/W、M:0002617b:R/W、I:0002617c:1、M:0002618a:R/W、I:0002618c:1、M:00026198:R/W、D:0002616f:1、D:00026181:1、S:0002623e:R、S:0002629b:R。`classify/fd2_render_summon_aura_sprite_ring.tsv`：I:0002630c:1、M:00026318:R/W、I:0002631a:1、M:00026328:R/W、D:0002631f:1。資料物件紀錄 `object2_000521b3.md`（全域型別表、Ghidra 標籤表、套用項目、引用這些名稱的個別決定與紀錄對應）、`rest_anim_anisummn.md`、`rest_gfx_rndscene.md`。

## 提出者

單位 fd2_tick_summon_spell_setup_pre_animation_8slot 的改寫者（第 36 張，順序 229/496）。

## 狀態

通過。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_spell_setup_pre_animation_8slot`（0x26152-0x262EE）與 `fd2_render_summon_aura_sprite_ring`（0x262EF-0x26528）的全部指令、五張表的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x26160、0x262FD | 兩個函式都是 `SUB ESP,0x44`，框架 0x44 byte |
| 0x26167、0x26304 | 完成旗標 [ESP+0x40] 清 0，排在複製之前 |
| 0x2616F-0x2617B | 7 byte（MOVSD+MOVSW+MOVSB）從 0x523E1 複製到 [ESP+0x38]～[ESP+0x3E] |
| 0x2617C-0x2618A | 7 dword 從 0x523E8 複製到 [ESP+0x1C]～[ESP+0x37] |
| 0x2618C-0x26198 | 7 dword 從 0x52404 複製到 [ESP]～[ESP+0x1B] |
| 0x261BB | 敵方時 `ADD [ESP+EBX*4+0x1C],0x94`：寫的是框架副本（x_off），不是資料區 |
| 0x2623E-0x26246、0x2629B-0x262A2 | `MOVZX EDX,byte [ESP+EBX+0x38]`；階段 4 只畫值為 1 的槽、階段 5 只畫值為 0 的槽 |
| 0x2624B-0x2625A（0x262A7-0x262B6 同） | 兩次 PUSH 之後 `[ESP+EAX+0x24]` 即 x_off、`[ESP+EAX+0x8]` 即 row_mul，`IMUL` 乘列距 |
| 0x2630C-0x26328 | 8 dword 從 0x52420 複製到 [ESP]，8 dword 從 0x52440 複製到 [ESP+0x20] |
| 0x2634B | 敵方時 `ADD [ESP+EBX*4],0x94`：改的是框架副本 |
| 0x263AD-0x263B4、0x26407-0x2640E、0x26470-0x26477、0x264BA-0x264C1 | 只讀框架副本 [ESP+..+0x20]（列數）與 [ESP+..]（位移） |

- get_xrefs_to：0x523E1 只有 0x26173（DATA）、0x26178（READ）；0x523E8 只有 0x26185、0x2618A；0x52404 只有 0x26193、0x26198；0x52420 只有 0x26313、0x26318；0x52440 只有 0x26323、0x26328。全程式沒有別的引用。
- read_memory 0x523E1 起：`00 00 01 00 01 00 00`、dword 40,70,120,80,50,100,70、0,−10,−20,0,−15,−5,0、−59,−39,0,39,55,39,0,−39、−10,−24,−30,−24,−10,4,10,4，與提議的初值逐值相同；之後 0x52460 起是下一張表。

判斷：

- 兩個函式對這五張表都只有開頭的一次整段複製，之後只以索引讀寫框架上的副本；資料區的表沒有被直接索引，副本位址也沒有傳出。這是 `src_conventions.md`「唯讀資料的 const 與擺放」所列「函式開頭把它整段複製到框架，之後只讀副本」的情形，規定寫成帶初值的區域陣列。兩個 x_off 副本被 `+0x94` 寫入（0x261BB、0x2634B），區域陣列不能帶 const，提議的寫法沒有 const，相符。
- 長度與型別：back_layer 7 byte（複製恰為 4+2+1，[ESP+0x3F] 沒有讀寫，是對齊到 [ESP+0x40] 的填充），以 `MOVZX` 讀 byte，`uint8[7]` 相符；tick 的兩張 7 dword、render 的兩張 8 dword 由 `MOV ECX,7`／`MOV ECX,8` 決定。row_mul 有負值且以 `IMUL` 使用，有號；render 的 x_off 有負值，有號；tick 的 x_off 只有 ADD、值全正，維持 `uint32`，與資料物件紀錄「型別、長度、邊界與依據」的結論一致。
- back_layer 的意義成立：0x26243 `CMP EDX,1` 與 0x262A0 `TEST EDX,EDX` 把 7 個槽分在兩個階段畫，每個槽都會畫，只是畫在施法者精靈的後面或前面，不是「可見與否」。資料物件紀錄第 48 行已寫「把 7 個精靈分成下層與上層」，與此一致；visibility 只是名稱不準，表的意義沒有被推翻。
- 不改名：五個 Ghidra 標籤保留（這 127 byte 在原版確實是資料區的獨立項目，處置同第 5、10、11、12 則）。0x523E1 標籤名的 visibility、8slot 與兩個函式名的 summon／8slot 都不準，但第 36 張「第 74 張交接」已把這十個處理函式、13 張表與 0x53F42～0x540FB 全域的命名排成一次整體改名；現在只改一個標籤，之後整族改名還要再改一次，且 src/ 已沒有這個全域、只剩 Ghidra 標籤，延後不影響本單位的改寫。審核者因此沒有執行 `rename.py`、沒有改 Ghidra，快照不變；整體改名時依本則的判斷把 0x523E1 的意義寫成「層」（back layer），槽數寫 7。
- Ghidra 這幾個位址的 PLATE／PRE 註解（`ghidra_snapshot/comments.txt` 中提到 `const`、`.rodata` 的幾則）描述的是位址上的資料，資料註解的整理在第 76 張，本則不改。
- 區域陣列名稱（`back_layer`、`x_off`、`row_mul`）是區域變數，由單位的靜態 review 把關；與上表的用法沒有矛盾。
- 提出者的建置結果（兩個函式只差共用尾段）是 worktree 的結果，審核者沒有重做；刪除後資料區的位置變化由單位的完整路徑關卡把關。
- 附帶說明（階段參數改成 uint8、不帶 enum 註明）不在本請求裁決；其餘八個處理函式改寫時與這一族整體改名時一併決定。

**通過。**

## 套用的分工

改到 code 與 data（刪除 `_DATA` 的五個全域、改變兩個函式的機器碼），依 `rebuild_info/verification.md`「改到 code 或 data」須在單位的 worktree 走關卡、由合併佇列寫 baseline。主線的兩個函式還以 `memcpy` 讀這些全域，先在主線刪除會讓建置不過，所以審核者在主線只寫這份請求紀錄，沒有改 src/、Ghidra 或紀錄，沒有識別字改名。

由單位的改寫者在 worktree 放進同一個改寫 commit 的：

1. src/：依「提議寫法」第 1、2 項刪除五個全域的定義、extern 與區塊註解，被刪處各留短註解（0x523E1～0x5241F 是 `fd2_tick_summon_spell_setup_pre_animation_8slot` 三個區域陣列的初值，0x52420～0x5245F 是 `fd2_render_summon_aura_sprite_ring` 兩個區域陣列的初值）；原區塊註解中仍成立的內容（值的意義、+0x94、繪製位址算式、back_layer 是畫在哪一層）移到函式標頭。
2. `rebuild_info/records/data/object2_000521b3.md`：
   - 開頭與設計中說這五張是 src/ 全域的地方，改成區域陣列初值（註明本請求第 16 則）；第 48 行 visibility 一條補上「src/ 是 `back_layer`，Ghidra 標籤名保留」。
   - 「全域型別」表移除 000523e1～00052440 五列。
   - 「Ghidra 標籤」表五個標籤列（含 0x523E8 那一列）處置改「對應」，src/ 寫法填「<函式> 的區域陣列 <名稱> 的初值」；`ref:` 列不動。
   - 以 `sizeof(<被刪的全域>)` 認領的寫法（`local:` 列、I:0002617c:1、I:0002618c:1、I:0002630c:1、I:0002631a:1 的個別決定與紀錄對應）改成以區域陣列表示（例如 `sizeof(x_off)`，或判斷者依 asm 認定的其他寫法）；M:0002618a:R 的「非必要候選」改成中性寫法。
   - 第 317、322 行等 src/ 套用步驟是當時已執行的處置，不改。
3. `rest_anim_anisummn.md`、`rest_gfx_rndscene.md` 中引用這些全域名的段落依區域陣列改寫。
4. 兩份 classify：以反引號引用被刪全域的 `target`／`note` 改成區域陣列的寫法或中性寫法，改完資料物件紀錄後執行 `python tools/data_design/transcribe.py --write`，使 `rollcall.py --overlap --transcribed`、`renames.py` 通過；做法同第 5、12 則。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄，同第 11、12 則。知識庫沒有引用這些全域名。

## 意義被推翻而受影響的函式

無。五張表的內容、長度與意義都沒有變（back_layer 的「分兩層畫」在紀錄中本來就是這個結論，只是舊名稱寫 visibility），唯一的使用者是提出者單位的兩個成員。
