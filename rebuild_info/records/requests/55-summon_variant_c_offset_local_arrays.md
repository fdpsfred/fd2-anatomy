# 55：0x524F8、0x5250C 的兩張 variant C 位移表改成 fd2_tick_summon_anim_variant_c_5slot_radial 的區域陣列初值，新增 SUMMON_VARIANT_C_FRAME_COUNT

## 提議寫法

1. `src/include/anim.h` 的 `enum summon_anim_layout`，在 `SUMMON_VARIANT_C_SLOT_COUNT` 之後新增：

   ```c
       SUMMON_VARIANT_C_FRAME_COUNT        = 5,    /* its frames, sprites 0..4 (sprite 4 is also the resting sprite) */
   ```

2. 刪除全域 `data_fd2_animation_summon_variant_c_radial_5slot_offsets`（0x524F8，`const int32[5]`）與 `data_fd2_animation_summon_variant_c_radial_5slot_byte_offsets`（0x5250C，`const uint8[5]`）：anim.h 的兩個 extern，以及 src/table/anitab.c 的兩個定義與區塊註解，原位置留一段短註解。改成函式（src/anim/anisummn.c）中帶初值的區域陣列：

   ```c
       int32 x_offsets[SUMMON_VARIANT_C_FRAME_COUNT] = { 10, 8, 3, 0, 0 };
       uint8 row_offsets[SUMMON_VARIANT_C_FRAME_COUNT] = { 10, 8, 3, 0, 0 };
   ```

3. 畫格計數歸 0 的比較（0x27201）由 `sizeof(<0x5250C 的全域>)` 改成 `(int)SUMMON_VARIANT_C_FRAME_COUNT`。
4. Ghidra 0x524F8、0x5250C 的標籤與型別照舊，處置寫「對應」，比照第 18、19 則。

## 理由與 asm 位址（提出者）

- 0x26E56-0x26E62 以 `REP MOVSD`（ECX=5）把 0x524F8 的 20 byte 複製到 [ESP]；0x26E64-0x26E6E 以 `MOVSD`、`MOVSB` 把 0x5250C 的 5 byte 複製到 [ESP+0x24]。兩次複製都在讀參數與任何呼叫之前。
- 之後只讀寫框架副本：0x26EA1-0x26EA6 對前三項 x 位移 `NEG`，0x26EA9 把前三項列位移清 0，0x2716D 讀列位移，0x27187 讀 x 位移；副本位址沒有傳出。屬 `src_conventions.md`「唯讀資料的 const 與擺放」中寫成帶初值區域陣列的情形。
- 5 是命中段的畫格數：計數加 1 後等於 5 就歸 0（0x271F6-0x2720A），計數 0～4 當精靈索引（0x271B1-0x271B7）與兩張位移表的索引（0x27166-0x27187）。刪掉全域後 `sizeof(全域)` 沒有來源，需要具名長度；同一個 enum 的 variant A、B、D、E 都有 `*_FRAME_COUNT`。
- worktree 的建置：函式與原版同為 309 條指令、差 16 條（堆疊槽與兩處暫存器），改成區域陣列前也是差 16 條，指令比對不能區分兩種寫法；時序計數 104 個指紋全部相等。

## 相關的 key

- `classify/fd2_tick_summon_anim_variant_c_5slot_radial.tsv`：I:00026e56:1、M:00026e62:R、M:00026e6d:R、M:00026e6e:R、I:00027201:1。
- 資料物件紀錄：`object2_000521b3.md`、`rest_anim_anisummn.md`。

## 提出者

單位 fd2_tick_summon_anim_variant_c_5slot_radial 的改寫者（第 64 張）。worktree 分支 rewrite/fd2_tick_summon_anim_variant_c_5slot_radial，改寫 commit d0dfe1bb6。

## 狀態

通過（四項全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_anim_variant_c_5slot_radial`（0x26E39-0x272B3）的全部指令、兩張表的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x26E39、0x26E43-0x26E47 | 探測量 `PUSH 0x6C`；四次 PUSH 後 `SUB ESP,0x44` |
| 0x26E56-0x26E62 | `MOV ECX,5`／`MOV EDI,ESP`／`MOV ESI,0x524F8`／`REP MOVSD`：5 dword 到 [ESP]～[ESP+0x13] |
| 0x26E64-0x26E6E | `LEA EDI,[ESP+0x24]`／`MOV ESI,0x5250C`／`MOVSD`／`MOVSB`：5 byte 到 [ESP+0x24]～[ESP+0x28] |
| 0x26EA1-0x26EB2 | 敵方時 EBX 跑 0..2：[ESP+EBX*4] 取負寫回、[ESP+EBX+0x24] 清 0，寫的都是框架副本 |
| 0x271A4-0x271B7、0x27120 | 畫格計數為負時精靈索引是 4，否則是計數的低 byte；存進 0x54095 |
| 0x27166-0x27179 | 兩次 PUSH 後 `MOVZX EDX,[ESP+ESI+0x2C]` 即 [ESP+0x24] 的副本，ESI 是精靈索引；加該槽的 y 再乘列距：往下的列數 |
| 0x27187 | `ADD EDX,[ESP+ESI*4+0x8]` 即 [ESP] 的副本，直接加到目的位址：水平位移 |
| 0x271FB-0x2720A | 計數加 1，`CMP dword ptr [EAX+0x5407C],5` 相等就歸 0 |
| 0x2708A-0x270AB、0x270CB-0x270E4 | 開場段與收尾段固定畫精靈 4 |
| 全部呼叫 | 參數都是值或全域，沒有推入兩份副本的位址；[ESP+0x1C]～[ESP+0x23] 的 double 暫存與副本不重疊 |

- 引用：0x524F8～0x52510 只有 0x26E5D、0x26E62、0x26E68、0x26E6D、0x26E6E，都在本函式的複製段。
- read_memory 0x524F8 起 32 byte：dword 10、8、3、0、0，接著 byte 10、8、3、0、0，與兩組初值逐值相同；0x52511 起的 30 是 variant D 的初值。
- 索引範圍：HIT_BEGIN 把計數設成 0～−4（0x26EFB-0x26EFF），之後只遞增、到 5 歸 0，負值改用 4，所以索引只會是 0～4，不超出 5 項。

判斷：

- 兩張表都只有開頭一次整段複製，之後只讀寫副本，位址沒有傳出：符合 `src_conventions.md` 寫成帶初值區域陣列的情形。兩份副本都會被改寫，不能帶 const，提議的寫法沒有 const，相符；副本被改寫不影響這條規則的適用（第 18 則的 0x272FA、第 53 則的 0x267F7 相同）。
- 型別維持：x 位移有 `NEG`、只做 ADD，`int32`；列位移以 MOVZX 讀，`uint8`。
- 新常數成立：它是每槽動畫的畫格數，也是以精靈索引取值的兩張表的項數，與槽數 `SUMMON_VARIANT_C_SLOT_COUNT`、附加效果起點 `SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE` 都只是同值。名稱與同一個 enum 的其他 `*_FRAME_COUNT` 一致。註解中「sprite 4 is also the resting sprite」有 0x27120、0x270A5 為據。
- 同函式其他的 5 不用這個常數：迴圈上限（0x26F0E、0x26F90、0x2719A、0x27224）是槽數，0x271DF 是槽號比較，0x27133 是附加效果的起點。
- 表的內容、長度與意義沒有變，只是宣告的位置改變。沒有識別字改名，`rename.py` 沒有執行。
- 逐筆歸類的寫法（審核者決定）：
  - I:00026e56:1：`SUMMON_VARIANT_C_FRAME_COUNT`。ECX 是 dword 次數 5，等於 int32 區域陣列的元素數。
  - I:00027201:1：`(int)SUMMON_VARIANT_C_FRAME_COUNT`，與 src/ 的寫法相同，也與 variant A、B、D、E 的比較（例如 I:0002743d:1）一致。
  - M:00026e62:R：target 改成「0x524F8（Ghidra 標籤）起 5 個 int32，區域陣列 x_offsets 的初值，整段複製來源」。
  - M:00026e6d:R：「0x5250C（Ghidra 標籤）起 5 個 uint8，區域陣列 row_offsets 的初值，+0x0 起 4 byte」；M:00026e6e:R 是同一段的「+0x4 的最後 1 byte」。
  - 以上中性寫法不用反引號；`range` 照舊。寫入端（`:W`）、`S:` 與 `D:` 描述的是框架副本，不必改。
- 提出者的指令比對與計數結果是 worktree 的結果，審核者沒有重做，由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

審核者在主線做的：

- `src/include/anim.h` 新增 `SUMMON_VARIANT_C_FRAME_COUNT`，文字與 worktree 的那一行相同。單獨成立：建置通過，`eqcheck.py` 為 STRICT，`hash_check.py` 與 baseline 相同，點名 0 失敗。
- Ghidra `/fd2/anim/summon_anim_layout` 加上同一個成員，對齊報告沒有這個型別的列。
- Ghidra 0x524F8、0x5250C 的資料註解：舊文說兩張表是「每槽」的位移、加在 sin／cos 算位置的時候；asm 是以精靈索引取值，而且只用在命中段（0x27166-0x27187）。改成一段 plate，刪除 PRE。標籤與型別不變。已存檔並匯出快照。
- `rebuild_info/records/data/rest_anim_anisummn.md` 的常數表與 enum 全文補上新常數。

刪除全域會改到 code 與 data，而主線的函式還以 `memcpy` 讀它們，所以以下由單位的改寫者在 worktree 接上主線後做，走完整路徑的關卡：

1. src/：刪除 anim.h 的兩個 extern、anitab.c 的兩個定義與區塊註解（留短註解），函式改用區域陣列，0x27201 的比較用新常數。commit d0dfe1bb6 已做；接上主線後確認 enum 只有一行 `SUMMON_VARIANT_C_FRAME_COUNT`。
2. `rebuild_info/records/data/object2_000521b3.md`（行號以主線現在的內容為準；第 53 則的單位也會改同一份檔，後合併的一方以當時的內容重算張數）：
   - 第 8 行：不是 src/ 全域的位移表補上 0x524F8、0x5250C（本則）。全域數等於「全域型別」表的列數：主線現在是 37 列（內文的 39 漏扣 0x524A8 與 0x52326），本則移除兩列後 35；第 53 則先合併時是 32。
   - 第 40 行末句：註明這兩個名稱只留在 Ghidra 標籤（本則）。
   - 第 45 行：0x26E56（5）由「`memcpy` 長度寫成 `sizeof(表)`」移到「帶初值的區域陣列」那一句，常數加上 `SUMMON_VARIANT_C_FRAME_COUNT`。
   - 第 47 行：寫法改成 `(int)SUMMON_VARIANT_C_FRAME_COUNT`，理由是每槽的畫格數，也是兩個區域陣列的元素數。
   - 第 54 行：註明兩張表在 src/ 是區域陣列 x_offsets、row_offsets 的初值；意義的說明不變。
   - 第 86、90、91 行：註明 0x524F8、0x5250C 是區域陣列的初值，兩份副本在 0x26EA6、0x26EA9 被寫入，不帶 const。
   - 「全域型別」表移除 000524f8、0005250c 兩列（第 132、133 行）。
   - 「Ghidra 標籤」表同兩個位址的列（第 576、577 行）：處置改「對應」，src/ 寫法依序是「`fd2_tick_summon_anim_variant_c_5slot_radial` 的區域陣列 `x_offsets`／`row_offsets` 的初值」。`ref:` 列不動。
   - 「決定」的兩列（第 713、716 行）與「紀錄對應」的 I:00026e56:1、I:00027201:1（第 747、748 行）：寫法依上面的判斷。說明依序改成「REP MOVSD 的 dword 次數 5，區域陣列 `x_offsets` 的元素數（第 55 則）」與「畫格計數的循環長度 5：計數值 0～4 是精靈索引，也是兩個區域陣列的索引；相等比較（第 55 則）」。
   - 第 313、480 行是已執行的套用步驟：各補一句兩個全域已由第 55 則刪除、改成區域陣列初值。
3. `rebuild_info/records/data/rest_anim_anisummn.md`：套用步驟中「第 379、380 行的 `data_fd2_animation_summon_variant_c_radial_5slot_*[5]` 以畫格索引，不動」後面補「（這兩個全域已由第 55 則刪除，改成區域陣列的初值）」。
4. `rebuild_info/records/classify/fd2_tick_summon_anim_variant_c_5slot_radial.tsv`：三筆 block_range 的 `target` 依上面的中性寫法改，M:00026e6d:R 的 `note` 中「內嵌 memcpy」改成對應區域陣列的初值；兩筆 named_const 以 `python tools/data_design/transcribe.py --write` 轉錄，`note` 中「src/ 寫成 memcpy 長度字面值 20，沒有具名常數」「src/ 寫成字面值 5，沒有具名常數」改掉。
5. 改完後跑 `rollcall.py --overlap --transcribed` 與 `renames.py`，再走關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄。函式的 Ghidra plate 由單位合併後的對齊依 src/ 標頭更新。

## 意義被推翻而受影響的函式

無。兩張表的內容、長度與意義都與資料物件紀錄相同，唯一的使用者是提出者單位；「每槽」的舊說法在資料物件設計時已改正，只剩上述兩段 Ghidra 資料註解沿用。
