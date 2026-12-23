# 53：0x52460、0x52490、0x5249C 的三張每色表改成 fd2_tick_summon_spell_main_animation_state 的區域陣列初值

## 提議寫法

1. 刪除三個全域：`data_fd2_battle_summon_main_anim_12color_x_offset_table`（0x52460，`const int32[SUMMON_MAIN_ANIM_COLOR_COUNT]`）、`data_fd2_battle_summon_main_anim_12color_v_offset_table`（0x52490，`const uint8[SUMMON_MAIN_ANIM_COLOR_COUNT]`）、`data_fd2_battle_summon_main_anim_12color_sprite_offset_table`（0x5249C，同型別）：`src/include/anim.h` 第 471-473 行的 extern，以及 `src/table/btltab2.c` 的定義與區塊註解；btltab2.c 原處留一段短註解，說明 0x52460-0x524A7 是本函式三個區域陣列的初值（做法同第 16、17 則）。
2. 本函式（src/anim/anisummn.c）在 worktree 的 commit e2ab96f80 已改成帶初值的區域陣列：

   ```c
   int32 x_offset[SUMMON_MAIN_ANIM_COLOR_COUNT] =
       { 30, 0, 70, 40, 130, 70, -30, 30, 110, 80, -10, 30 };
   uint8 rows_up[SUMMON_MAIN_ANIM_COLOR_COUNT] =
       { 0, 10, 0, 20, 5, 20, 0, 10, 0, 18, 0, 10 };
   uint8 first_sprite[SUMMON_MAIN_ANIM_COLOR_COUNT] =
       { 22, 0, 0, 0, 0, 0, 11, 0, 22, 0, 0, 0 };
   ```

3. Ghidra 三個位址的標籤與型別保留，資料物件紀錄的處置改成「對應」。刪除與紀錄修改由本單位在 worktree 做：主線的函式仍以 `memcpy` 讀這三個全域，先在主線刪除會讓建置不過。
4. 逐筆歸類的寫法建議比照第 17 則：I:000267b2:1 改成 `SUMMON_MAIN_ANIM_COLOR_COUNT`；M:000267be:R 不再認領，與 M:000267c9:R～M:000267cb:R、M:000267d5:R～M:000267d7:R 一樣改成初值的中性寫法。

## 理由與 asm 位址（提出者）

- 0x267B2-0x267BE：`MOV ECX,0xC`／`MOV EDI,ESP`／`MOV ESI,0x52460`／`REP MOVSD`，48 byte 複製到 [ESP]。
- 0x267C0-0x267CB：0x52490 起三條 `MOVSD`，12 byte 複製到 [ESP+0x3C]。
- 0x267CC-0x267D7：0x5249C 起三條 `MOVSD`，12 byte 複製到 [ESP+0x30]。
- 三次複製都排在第一個呼叫之前。之後只讀寫框架副本：0x267F7（敵方每項加 0x14）、0x268CF、0x268D5、0x268E0、0x26917、0x2694A；副本位址沒有傳出。這是 `src_conventions.md`「唯讀資料的 const 與擺放」規定寫成帶初值的區域陣列的情形。x_offset 副本在 0x267F7 被寫入，所以不帶 const。
- get_xrefs_to：0x52460 只有 0x267B9（DATA）、0x267BE（READ）；0x52490 只有 0x267C4、0x267C9；0x5249C 只有 0x267D0、0x267D5，都在本函式內。
- read_memory 0x52460 起 72 byte 與三組初值逐值相同。
- 改寫前以 memcpy 複製時 fndiff 是原版 160 條、重建版 161 條、differing 81；改成區域陣列並調整其他寫法後是 160 對 160、differing 0，逐次呼叫計數 138 次全部相等。

## 相關的 key

- `classify/fd2_tick_summon_spell_main_animation_state.tsv`：I:000267b2:1、M:000267be:R、M:000267c9:R、M:000267ca:R、M:000267cb:R、M:000267d5:R、M:000267d6:R、M:000267d7:R。
- 資料物件紀錄：`object2_000521b3.md`、`object2_00053f42.md`（第 89 行與第 275-277 行）。

## 提出者

單位 fd2_tick_summon_spell_main_animation_state 的改寫者（第 64 張）。worktree 分支 rewrite/fd2_tick_summon_spell_main_animation_state，HEAD e2ab96f80。

## 狀態

通過（四項全部）。審核者：詞彙補充請求審核 agent（Ghidra 對齊佇列）。

## 審核結果

審核者獨立讀了 `fd2_tick_summon_spell_main_animation_state`（0x26795-0x269D2）的全部指令、三張表的引用與內容。

| 位址 | 內容 |
| --- | --- |
| 0x26795、0x2679F-0x267A3 | 探測量 `PUSH 0x74`；四次 PUSH 後 `SUB ESP,0x4C` |
| 0x267AA | [ESP+0x48] 的完成旗標清 0，排在複製之前 |
| 0x267B2-0x267BE | `MOV ECX,0xC`／`MOV EDI,ESP`／`MOV ESI,0x52460`／`REP MOVSD`：12 dword 到 [ESP]～[ESP+0x2F] |
| 0x267C0-0x267CB | 0x52490 起三條 `MOVSD`：12 byte 到 [ESP+0x3C]～[ESP+0x47] |
| 0x267CC-0x267D7 | 0x5249C 起三條 `MOVSD`：12 byte 到 [ESP+0x30]～[ESP+0x3B] |
| 0x267F3-0x267FF | 敵方時 EBX 跑 0..11，`ADD [ESP+EBX*4],0x14`：寫的是框架副本 |
| 0x268CF | 兩次 PUSH 後 `ADD ESI,[ESP+EDX*4+0x8]`：第一份副本，直接加到目的位址，水平位移 |
| 0x268D5-0x268DD | 兩次 PUSH 後 `MOVZX EDX,[ESP+EDX+0x44]` 即 [ESP+0x3C] 的副本，乘列距後減去：往上的列數 |
| 0x268E0-0x268E5 | 三次 PUSH 後 `MOVZX EDX,[ESP+ECX+0x3C]` 即 [ESP+0x30] 的副本，加畫格計數：精靈起點 |
| 0x26917、0x2694A | `CMP byte ptr [ESP+EAX+0x30],0`：精靈起點是否為 0，選音效 |
| 0x268F0、0x26928、0x2695B | 三個呼叫的參數都是值或全域，沒有推入框架副本的位址 |

- 引用：0x52460～0x524A7 逐 dword 查過，只有 0x267B9、0x267BE、0x267C4、0x267C9-0x267CB、0x267D0、0x267D5-0x267D7，都在本函式的複製段。
- read_memory 0x52460 起 76 byte：72 byte 與三組初值逐值相同（226,255,255,255 是 −30，246,255,255,255 是 −10）；0x524A8 起的 30 是 variant A 的初值。
- 索引來自 0x53FB1，只寫入槽號 0..11（0x2681B）或 mod 12 的輪替值（0x26999-0x269AE），不會超出 12 項。

判斷：

- 三張表都只有開頭一次整段複製，排在任何呼叫之前，之後只讀寫副本，副本位址沒有傳出：符合 `src_conventions.md`「唯讀資料的 const 與擺放」寫成帶初值的區域陣列的情形。做法同第 16、17、18 則。
- 型別維持：x_offset 有負值、只做 ADD，`int32`；另兩張以 MOVZX 讀，`uint8`。x_offset 副本被寫入，不能帶 const。其餘兩份副本沒有被寫入，規定的寫法沒有要求 const，照提議不帶。
- 長度用現有的 `SUMMON_MAIN_ANIM_COLOR_COUNT`（12，anim.h），不必新增常數；`MOV ECX,0xC`、兩次 12 byte 複製與 mod 12 都與它相符。
- 表的內容、長度與意義沒有變，只是宣告的位置由全域改成區域陣列。沒有識別字改名，`rename.py` 沒有執行。
- Ghidra 的標籤與型別（`int[12]`、`byte[12]`、`byte[12]`）保留。
- 逐筆歸類的寫法（審核者決定）：
  - I:000267b2:1：`SUMMON_MAIN_ANIM_COLOR_COUNT`。ECX 是 dword 次數 12，等於區域陣列的元素數；區域陣列名不在 header，不能寫 `sizeof(<區域陣列>)`。
  - M:000267be:R：不再認領，target 改成「0x52460（Ghidra 標籤）起 12 個 int32，區域陣列 x_offset 的初值，整段複製來源」。
  - M:000267c9:R、M:000267ca:R、M:000267cb:R：「0x52490（Ghidra 標籤）起 12 個 uint8，區域陣列 rows_up 的初值，+0x0 起 4 byte」，後兩筆依序是 +0x4、+0x8。
  - M:000267d5:R、M:000267d6:R、M:000267d7:R：「0x5249C（Ghidra 標籤）起 12 個 uint8，區域陣列 first_sprite 的初值，+0x0 起 4 byte」，後兩筆依序是 +0x4、+0x8。
  - 以上中性寫法不用反引號；`range` 全部照舊。寫入端（`:W`）與 `D:` 描述的是框架副本，不必改。
- 提出者的 fndiff 與計數結果是 worktree 的結果，審核者沒有重做，由單位的完整路徑關卡把關。

**通過。**

## 套用的分工

審核者在主線做的：Ghidra 0x52490 的資料註解。它寫著 `origin_y + slot_y_offset`，把第一張表說成垂直位移，並猜測 12 項是「3 colors × 4 positions」，都沒有 asm 依據；改成依 0x268C5-0x268DD 的說法，由 PRE 移到 plate。標籤與型別不變，已存檔並匯出快照。src/ 在主線沒有改。

刪除全域會改到 code 與 data，而主線的函式還以 `memcpy` 讀它們，所以以下由單位的改寫者在 worktree 做，走完整路徑的關卡：

1. `src/include/anim.h`：刪除三行 extern（第 471-473 行）。
2. `src/table/btltab2.c`：刪除三個定義與各自的區塊註解，原處留一段短註解，說明 0x52460-0x524A7（72 byte）是 `fd2_tick_summon_spell_main_animation_state` 的區域陣列 x_offset、rows_up、first_sprite 的初值（0x267B2-0x267D7）。原註解中仍成立的內容已在 worktree 的函式標頭中，不必再移。
3. `rebuild_info/records/data/object2_000521b3.md`：
   - 第 8 行：src/ 不是全域的位移表補上 0x52460、0x52490、0x5249C（本則）與漏列的 0x524A8（第 17 則），張數由六張改成十張。「src/ 的全域是 39 個」改成 34 個：45 個扣掉這十張與 0x52326（「Ghidra 標籤」表已是「對應」），等於「全域型別」表移除三列後的列數。
   - 第 33 行（改名表 0x52460 列）與第 40-42 行：註明新名只留在 Ghidra 標籤，I:000267b2:1 認領成 `SUMMON_MAIN_ANIM_COLOR_COUNT`、M:000267be:R 不認領（本則）。
   - 第 45 行：0x267B2（12）由「`memcpy` 長度寫成 `sizeof(表)`」移到「帶初值的區域陣列」那一句，常數加上 `SUMMON_MAIN_ANIM_COLOR_COUNT`。同一句的 0x269E6 依第 17 則也已是區域陣列（`SUMMON_VARIANT_A_X_OFFSET_COUNT`），一併移過去；留在 `sizeof` 的是 0x26C10 與 0x26E56。
   - 第 53 行：註明兩張表在 src/ 是區域陣列 rows_up、first_sprite 的初值。
   - 第 66 行：以「對應」列在「Ghidra 標籤」表的改名表是 0x523E8、0x52460、0x524A8、0x52511 四個；沒有列的只剩 0x524D0。
   - 第 86、89、91 行：註明 0x52460、0x52490、0x5249C 是區域陣列的初值，x_offset 副本在 0x267F7 被寫入，三個陣列都不帶 const。
   - 「全域型別」表移除 00052460、00052490、0005249c 三列。
   - 「Ghidra 標籤」表：新增 00052460 一列，00052490、0005249c 兩列改寫，處置都是「對應」，src/ 寫法依序是「`fd2_tick_summon_spell_main_animation_state` 的區域陣列 `x_offset`／`rows_up`／`first_sprite` 的初值」，依據沿用「全域型別」表原來三列的位址。`ref:` 列不動。
   - 「決定」的 `local:fd2_tick_summon_spell_main_animation_state:iVar2` 列與「紀錄對應」的 I:000267b2:1：寫法改成 `SUMMON_MAIN_ANIM_COLOR_COUNT`，說明改成「REP MOVSD 的 dword 次數 12，區域陣列 `x_offset` 的元素數（第 53 則）」。
   - 「個別決定」與「紀錄對應」的 M:000267be:R 兩列移除。
   - 第 311 行（`memcpy` 長度）與第 413、460 行起兩段 btltab2.c 註解的套用步驟：各補一句已由第 53 則改成區域陣列初值。第 137、154、155、187、492 行是核對、交接與已執行的步驟，不改。
4. `rebuild_info/records/data/object2_00053f42.md`：第 42、89 行補註三張表在 src/ 已改成區域陣列的初值，長度仍用 `SUMMON_MAIN_ANIM_COLOR_COUNT`；第 275-277 行各補一句該全域已由第 53 則刪除。第 292 行不改。
5. `rebuild_info/records/classify/fd2_tick_summon_spell_main_animation_state.tsv`：七筆 block_range 的 `target` 依上面的中性寫法改，M:000267be:R 的 `note` 拿掉【中性寫法】後以全域名寫的一段；I:000267b2:1 的 `target` 以 `python tools/data_design/transcribe.py --write` 轉錄，`note` 中「src/ 寫成 memcpy 的長度字面值 48，沒有具名常數」改成區域陣列的元素數。
6. 改完後跑 `rollcall.py --overlap --transcribed` 與 `renames.py`，再走關卡。點名若因「Ghidra 標籤保留、src/ 刪除全域」失敗，回報問題帳本，不以刪紀錄繞過。

不改的：`tools/data_emit/data/data_routing.json`、`tools/src_refine/data/` 下的 json、`.scratch/src-ghidra-refine-run/` 下的清單，是先前階段的產出紀錄。`program_info/table.md` 第 29 行以 0x52460 的舊名當 btltab2.c 的代表全域，已以 scope kb 回報，留給第 4 階段。

## 意義被推翻而受影響的函式

無。三張表的內容、長度與意義都沒有變，唯一的使用者是提出者單位。
