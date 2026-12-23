# rest_anim_anisummn
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/anim/anisummn.c` 中沒有其他單位列為候選的 57 筆必要紀錄：`fd2_tick_sprite_animation_step` 的 8 筆記憶體存取，以及八個法術演出處理函式（`data_fd2_battle_spell_cast_cinematic_phase_handler_table` 的項目）中的 49 筆立即數。本單位沒有自己的全域，也沒有 Ghidra 項目。設計分成三部分。

**1. 新增 `enum summon_anim_layout`（`src/include/anim.h`，Ghidra `/fd2/anim`）：各處理函式的槽數與精靈組的畫格數。** 這些處理函式都以「槽」為單位：每個槽有自己的畫格計數（全域 int32 陣列），每個畫格把「精靈組起點 + 畫格計數」當 `fd2_blit_indexed_sprite` 的精靈索引畫出來。迴圈上限是槽陣列的元素數，畫格計數的繪製上限是一個精靈組的張數；兩者都是「等於陣列長度的數」或同一個量在多處出現，所以具名，並把相關陣列的宣告改成同一個常數：

| 常數 | 值 | 意義與 asm 依據 |
| --- | --- | --- |
| `SUMMON_PRE_ANIM_SLOT_COUNT` | 7 | `fd2_tick_summon_spell_setup_pre_animation_8slot` 的槽數：三張每槽表（0x523E1 byte[7]、0x523E8、0x52404 各 dword[7]，0x26173-0x26198 複製）的項數；三個迴圈 0x261C4、0x26202、0x2627F 都是 `CMP EBX,0x7`。命中段開始時錯開 8 個計數（0x261E5 `CMP EBX,0x8`，第 8 個屬於 `fd2_render_summon_aura_sprite_ring`，見 0x53F42 的說明），不是本常數 |
| `SUMMON_PRE_ANIM_FRAME_COUNT` | 0x10 | 同一函式的精靈組張數：畫格計數直接當精靈索引（0x2625D、0x262B9 `PUSH dword ptr [EAX+0x53f42]`），0x26235、0x26292 `CMP …,0x10`／JGE 限制在 0～15 |
| `SUMMON_MAIN_ANIM_SLOT_COUNT` | 12 | `fd2_tick_summon_spell_main_animation_state` 的槽數：0x53F81、0x53FB1 兩個 int32[12]；初始化 0x26823 與每畫格 0x268A2 的迴圈上限 |
| `SUMMON_MAIN_ANIM_FRAME_COUNT` | 11 | 同一函式每色精靈組的張數：精靈索引 = 每色起點（0x5249C 的值只有 0、11、22，read_memory 核對）+ 畫格計數（0x268E0-0x268E5）；0x268B9 是繪製上限，0x26970 是播完一段、換色歸 0 的門檻 |
| `SUMMON_VARIANT_A_SLOT_COUNT` | 6 | `fd2_tick_summon_anim_variant_a_6slot` 的槽數：0x53FE4、0x53FFC 的 int32[6] 與 0x54014 的 uint8[6]；0x26A7B、0x26AE2 的迴圈上限 |
| `SUMMON_VARIANT_A_FRAME_COUNT` | 7 | 同一函式每個精靈組的張數：組起點是亂數奇偶 × 7（0x26A68-0x26A6B `SHL 3`、`SUB` 得 0 或 7），加畫格計數當精靈索引（0x26B1F-0x26B26）；0x26AFD 是繪製上限 |
| `SUMMON_VARIANT_B_SLOT_COUNT` | 6 | `fd2_tick_summon_anim_variant_b_6slot` 的槽數：0x5401C、0x54034、0x5404C；0x26CA1、0x26DA7 的迴圈上限 |
| `SUMMON_VARIANT_B_FRAME_COUNT` | 6 | 同一函式每個精靈組的張數：組起點是亂數奇偶 × 6（0x26C90、0x26D96 `IMUL EDX,EDX,0x6`），加畫格計數當精靈索引（0x26DE4-0x26DEB）；0x26DC2 是繪製上限 |
| `SUMMON_VARIANT_C_SLOT_COUNT` | 5 | `fd2_tick_summon_anim_variant_c_5slot_radial` 的槽數：0x54054、0x54068、0x5407C 的 int32[5] 與 0x54090 的 uint8[5]；0x26F0E、0x26F90、0x2719A、0x27224 的迴圈上限 |
| `SUMMON_VARIANT_C_FRAME_COUNT` | 5 | 同一函式每槽的畫格數（詞彙補充請求第 55 則新增）：命中段的畫格計數 0～4 當精靈索引（0x271B1-0x271B7），加 1 後等於 5 歸 0（0x271FB-0x2720A）；也是兩張以精靈索引取值的位移表（0x524F8、0x5250C）的項數（0x2716D、0x27187）。精靈 4 另外是計數為負時（0x27120）與開場段、收尾段（0x270A5）畫的圖。與槽數 `SUMMON_VARIANT_C_SLOT_COUNT` 只是同值 |
| `SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE` | 5 | 同一函式的附加效果：槽的畫格計數為 1 時把該槽的 0x54090 設成 5（0x2712E-0x27133），之後每個命中段上層畫格以它當精靈索引畫一次（0x2722D、0x27259，位置在槽座標上方 0x14 列、左方 0x3C byte，0x2723B-0x27255）再加 1 |
| `SUMMON_VARIANT_C_EXTRA_END_SPRITE` | 10 | 加到 10 時歸 0、停止附加效果（0x27266-0x27278），所以附加效果是精靈 5～9；槽本身畫的是精靈 0～4（0x2718C 以畫格計數或 4 當索引） |
| `SUMMON_VARIANT_D_SLOT_COUNT` | 4 | `fd2_tick_summon_anim_variant_d_3slot` 的槽數：0x54097、0x540A7 的 int32[4]，開場初始化 0x2732E 的迴圈上限；每畫格的迴圈只推進前 3 個（0x27426 `CMP EBX,0x3`，第 1 階段歸為 plain_value，保留字面） |
| `SUMMON_VARIANT_D_FRAME_COUNT` | 5 | 同一函式的精靈組張數：畫格計數直接當精靈索引（0x2745B），0x2743D 是繪製上限 |
| `SUMMON_VARIANT_E_SLOT_COUNT` | 16 | `fd2_tick_summon_anim_variant_e_16slot` 的槽數：0x540BA 的 int32[16] 與每槽精靈起點表 0x52539 的 byte[16]（以槽號索引，0x27557）；0x274F0、0x27530 的迴圈上限 |
| `SUMMON_VARIANT_E_FRAME_COUNT` | 8 | 同一函式每個精靈組的張數：精靈索引 = 槽的起點（0x52539 的值只有 0、8、16、24，read_memory 核對）+ 畫格計數（0x27557-0x27562）；0x27547 是繪製上限 |

常數名沿用 `enum summon_anim_table_size` 已有的 `SUMMON_MAIN_ANIM_`、`SUMMON_VARIANT_<字母>_` 前綴；`fd2_tick_summon_spell_setup_pre_animation_8slot` 沒有既有前綴，取函式名中的 `PRE_ANIM`。名稱不帶「8slot」：函式實際畫 7 個槽。

**2. 沿用 `enum summon_anim_table_size`。** 三個處理函式在開頭把位移表複製到區域陣列，敵方施法時逐項加一個位移；這些迴圈的上限 10、12 就是表的項數，沿用 object2_00053f42 已定的常數：A 0x26A25 → `SUMMON_VARIANT_A_X_OFFSET_COUNT`、B 0x26C4F → `SUMMON_VARIANT_B_X_OFFSET_COUNT`、D 0x27302 → `SUMMON_VARIANT_D_X_OFFSET_COUNT`、主動畫 0x267FC → `SUMMON_MAIN_ANIM_COLOR_COUNT`（0x267F7 `ADD dword ptr [ESP+EBX*4],0x14` 加的是框架 +0 起的每色位移表 0x52460 副本，以色彩索引取值，0x268CF）。主動畫這組（位置 iVar3、值 12）另外兩筆 0x26823、0x268A2 走的是槽陣列，是槽數不是色彩數，所以 0x267FC 列在「個別決定」。區域陣列的宣告同時改成這些常數（object2_000521b3「交出的事項」(2) 提到區域陣列長度仍是字面值）。

**3. 保留字面的值。** 下列候選是各處理函式自己的時序與畫面位移，每個值只在一處使用；同樣性質的值在其他處理函式中第 1 階段都歸為 plain_value 並以字面寫在 src/（例如主動畫的通知畫格 3 0x2693B、回傳值 0x2683C／0x2684B／0x26861、敵方位移 0x14 0x267F7；D 的通知畫格 2 0x273D0、週期 7 0x273E4、敵方位移 0x82 0x272FA）。只把本單位這幾筆具名會讓同一類值在同一個檔中一半具名一半字面，所以全部保留字面：

- 敵方施法時的水平位移：A 0x26A1A、B 0x26C44 的 0x8F，setup 0x261BB 的 0x94（`team` 為 0 時才加，0x26A07-0x26A0E、0x26C31-0x26C38、0x261AE-0x261B5）。
- 通知呼叫者的畫格（該畫格回傳 1，呼叫者在命中段上層以回傳值 1 處理傷害）：A 0x26B64 的 3、B 0x26D29 的 2、E 0x275B0 的 4、setup 0x262D2 的 9。
- 音效畫格與音效槽：E 0x2758D 的 4（遞增前的畫格計數為 4 時呼叫 0x25B45）、setup 0x2620B 的 3（計數為 3 時呼叫 0x25A96）、B 0x26D07 的槽號 3（槽 3 在畫格 0 以 0x25B45 播放，0x26E10-0x26E12 槽 0 用 0x25A96）。
- 換位週期：A 0x26B7A 的 8、B 0x26D3F 的 7（畫格計數到這個值且結束旗標為 0 時換下一個位移、歸 0、重新抽精靈組；週期比精靈組多 1 格，最後一格不繪製）。
- 階段開始的回傳值（下一段的畫格數，見 `enum spell_cast_phase` 的說明）：B 0x26CB8 的 1、0x26CC7 的 0xC、0x26CDD 的 8，setup 0x261EA 的 0x1C。
- C 0x271DF `CMP EBX,0x5`／JZ：EBX 是 0～4 的槽號（0x27224 在 5 時離開），比較永遠不成立。第 1 階段說它是槽數；這個比較在迴圈內沒有作用，看不出它代表的量（推論：原始碼可能是 `i != 5` 這類防呆，或與槽數無關的字面），保留字面 5，不寫成槽數常數。

**4. `fd2_tick_sprite_animation_step` 的兩個 byte 指標。** 第 1 個參數（0x2674B `MOV ESI,[ESP+0xc]`）與第 2 個參數（0x2674F `MOV EBX,[ESP+0x10]`）各指向一個 byte，函式只以 `[ESI]`、`[EBX]` 存取（0x2675D、0x2676D、0x26790；0x26780、0x26782、0x2678D），沒有其他位移，不是 struct。唯一的呼叫者 `fd2_tick_summon_spell_animation_state` 傳入 `&data_fd2_battle_summon_spell_anim_frame_idx`（0x53F7E）與 `&data_fd2_battle_summon_spell_sprite_anim_tick_counter`（0x53F80），兩者中間隔著 0x53F7F，也不是一個 struct。src/ 寫法是 `*p_frame_idx` 與 `*p_hold_ticks`。同一函式讀精靈表的兩筆（0x2677B、0x26785）已由 consts_figani_resource 認領為 `anim_sheet.frame_offsets`、`anim_frame.hold_count`。

## 型別、長度、邊界與依據

- enum 的值都在 0～16。與 `int` 迴圈變數、`int32` 畫格計數的比較在原版都是有號跳躍（例如 0x261C7 `JL`、0x26205 `JGE`、0x2623C `JGE`、0x26AFD 後的 0x26B04 `JGE`、0x26DC9 `JGE`、0x27444 `JGE`、0x2754E `JGE`、0x274F3 `JL`），src/ 的比較一律寫成 `(int)常數`，相等比較（0x26970、0x27273）也寫 `(int)`；這個 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）。`* SUMMON_VARIANT_B_FRAME_COUNT` 是乘法，運算元 `rng_val % 2` 已是 `uint32`，不加轉型；`= SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE` 是寫進 uint8 的指定，不加轉型。
- 陣列宣告換成常數不改變大小與排列：每個常數的值與原本的字面值相同。enum 常數值與原字面值相同，指令不變，FD2.EXE 應逐 byte 不變。
- Ghidra：`summon_anim_layout` 是新 enum，沒有任何欄位、全域或參數以 `/* enum summon_anim_layout */` 註明，`ghidra_apply.py` 以放得下的最小大小（1 byte）在 `/fd2/anim` 建立，不需要手動項目。
- 邊界：槽迴圈 `i` 從 0 到槽數 − 1；畫格計數可為負（錯開開始，0x26A3B-0x26A47 等寫入 −2×i），繪製條件是 0 ≤ 計數 < 畫格數。

## 後續事項

followups.tsv 沒有分派給本單位的後續事項。已 commit 的設計紀錄中指名本單位的交出事項：

1. 來源 consts_figani_resource「交出的事項」的 rest_anim_anisummn 一項（0x2677B、0x26785，以及第 5 個參數是 `anim_sheet` 的位址）：讀過 0x26773-0x26785，第 5 個參數（`[ESP+0x1c]`）加 `畫格索引×4+8` 取位移、再讀該位移 +6 的 byte，與 `anim_sheet.frame_offsets`、`anim_frame.hold_count` 一致。兩筆已由該單位認領，本單位不重複認領；參數 `sheet_ptr` 改成 `anim_sheet` 指標屬於第 36 張（該單位已交出）。
2. 來源 object2_000521b3「設計」第 230、238 項（0x268CB、0x2624B）與「交出的事項」(1)：處理函式第 3 個參數 `origin_y` 實際是繪製基準的線性位址，區域變數 `y_off`、`y_offsets` 是水平位移。讀過 0x2624B-0x2625A（第 3 個參數加 `y_off[i]` 再加 `row_mul[i]×列距`）、0x268CB-0x268DD、0x26B12-0x26B16、0x26DD7-0x26DDB、0x27452-0x27456，成立。這是函式參數與區域變數的改名，不在本單位的紀錄範圍，依該紀錄留給第 36 張逐函式改寫，本單位不改名。
3. 來源 object2_000521b3「交出的事項」(2)（區域陣列長度仍是字面值）：成立，已納入「設計」第 2 項與「套用」（A、B、D 的 `local_offsets`、主動畫的三個每色陣列、setup 的三個每槽陣列、E 的 `sprite_bases`）。

## 重大翻案

無

## 交出的事項

- 給第 36 張（逐函式改寫，`src/anim/anisummn.c`）：`fd2_tick_summon_anim_variant_c_5slot_radial` 第 1397 行 `else if (i != 5)`（0x271DF `CMP EBX,0x5`／0x271E2 JZ）的條件永遠成立（EBX 只有 0～4，0x27224），改寫時確認原版是否只是 `else`，保留指令一致為前提。依據：000271df, 00027224
- 給第 36 張：`fd2_tick_summon_spell_setup_pre_animation_8slot` 與三張表 `data_fd2_battle_summon_spell_8slot_*`（src/ 依第 16 則詞彙補充請求改成這個函式的區域陣列 `back_layer`、`x_off`、`row_mul` 的初值，名稱只留在 Ghidra 標籤）名稱中的「8slot」與實際不符：函式畫 7 個槽、表各 7 項（0x261C4、0x26202、0x2627F `CMP EBX,0x7`），只有命中段開始的錯開寫 8 個計數（0x261E5）。改名要同步 Ghidra，由函式改寫或編排者決定。依據：000261c4, 000261e5
- 給 object2_00052539（未 commit，0x52539 `data_fd2_animation_summon_variant_e_16slot_sprite_base_table`）：這張表以槽號索引（0x27557 `MOVZX EDX,byte ptr [ESP+EBX*1+0xc]`，EBX 是 0～15 的槽號），長度 16 就是本單位新增的 `SUMMON_VARIANT_E_SLOT_COUNT`；宣告的 `[16]`（`src/include/anim.h` 與定義處）可改成這個常數。本單位不改那兩行，以免與該單位的套用重疊。此全域已由第 19 則刪除、改成 `fd2_tick_summon_anim_variant_e_16slot` 的區域陣列 `sprite_base` 的初值。依據：00027557, 000274f0
- 給第 36 張：`fd2_tick_sprite_animation_step` 的第 2 個參數是畫格已保持的呼叫次數（0x26780 `INC byte ptr [EBX]`、0x26782 `MOVZX EDX,byte ptr [EBX]` 與 `anim_frame.hold_count` 比較、0x2678D `MOV byte ptr [EBX],0x0`），宣告成 `uint8 *p_hold_ticks`。依據：00026780, 00026782, 0002678d

## 套用

src/ 修改，只加常數與換字面，FD2.EXE 應逐 byte 不變。行號是寫紀錄時的位置，若已移動，依函式與內容找到同一處。不依賴任何未 commit 的單位。

1. `src/include/anim.h`：檔中還沒有這一段，就插在 `/* Footstep sound of fd2_tick_walk_step_footstep_sfx: played once every` 這一行之前（緊接在 `enum summon_anim_table_size` 結尾的 `};` 與空行之後；插入的段落結尾再接一個空行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Slots and sprite groups of the spell cast animations of src/anim/anisummn.c.
 * Each slot has its own frame counter; on a frame it draws sprite
 * (group start + frame counter) while 0 <= frame counter < the frame count. */
enum summon_anim_layout {
    SUMMON_PRE_ANIM_SLOT_COUNT          = 7,    /* slots of fd2_tick_summon_spell_setup_pre_animation_8slot: entries of its three slot tables */
    SUMMON_PRE_ANIM_FRAME_COUNT         = 0x10, /* its frames; the frame counter is the sprite index */
    SUMMON_MAIN_ANIM_SLOT_COUNT         = 12,   /* slots of the main animation */
    SUMMON_MAIN_ANIM_FRAME_COUNT        = 11,   /* frames of one colour's sprite group (groups start at 0, 11, 22) */
    SUMMON_VARIANT_A_SLOT_COUNT         = 6,
    SUMMON_VARIANT_A_FRAME_COUNT        = 7,    /* frames of each of its two sprite groups (sprites 0..6, 7..13) */
    SUMMON_VARIANT_B_SLOT_COUNT         = 6,
    SUMMON_VARIANT_B_FRAME_COUNT        = 6,    /* frames of each of its two sprite groups (sprites 0..5, 6..11) */
    SUMMON_VARIANT_C_SLOT_COUNT         = 5,
    SUMMON_VARIANT_C_FRAME_COUNT        = 5,    /* its frames, sprites 0..4 (sprite 4 is also the resting sprite) */
    SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE = 5,    /* extra effect a slot plays once from its frame 1: sprites 5..9 */
    SUMMON_VARIANT_C_EXTRA_END_SPRITE   = 10,   /* one past the last sprite of the extra effect */
    SUMMON_VARIANT_D_SLOT_COUNT         = 4,    /* slots seeded at the start; the frames advance only the first 3 */
    SUMMON_VARIANT_D_FRAME_COUNT        = 5,    /* its frames; the frame counter is the sprite index */
    SUMMON_VARIANT_E_SLOT_COUNT         = 16,
    SUMMON_VARIANT_E_FRAME_COUNT        = 8     /* frames of each sprite group (groups start at 0, 8, 16, 24) */
};
```

2. `src/include/anim.h` 的 `/* ---- globals ---- */` 一段，下列 extern 宣告只換陣列長度（名稱、型別與行尾註解不動）：
   - `data_fd2_battle_summon_spell_8slot_visibility_table[7]`、`data_fd2_battle_summon_spell_8slot_x_offset_table[7]`、`data_fd2_battle_summon_spell_8slot_row_multiplier_table[7]`（第 339-341 行）：`[7]` → `[SUMMON_PRE_ANIM_SLOT_COUNT]`。
   - `data_fd2_battle_summon_main_anim_12slot_frame_counter_array[12]`、`data_fd2_battle_summon_main_anim_12slot_color_idx_array[12]`（第 342、343 行）：`[12]` → `[SUMMON_MAIN_ANIM_SLOT_COUNT]`。
   - `data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[6]`、`..._a_6slot_x_offset_idx_array[6]`、`..._a_6slot_sprite_base_array[6]`（第 353-355 行）：`[6]` → `[SUMMON_VARIANT_A_SLOT_COUNT]`。
   - `data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[6]`、`..._b_6slot_x_offset_idx_array[6]`、`..._b_6slot_sprite_base_array[6]`（第 359-361 行）：`[6]` → `[SUMMON_VARIANT_B_SLOT_COUNT]`。
   - `data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[4]`、`..._d_4slot_x_offset_idx_array[4]`（第 365、366 行）：`[4]` → `[SUMMON_VARIANT_D_SLOT_COUNT]`。
   - `data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[16]`（第 372 行）：`[16]` → `[SUMMON_VARIANT_E_SLOT_COUNT]`。第 371 行 `data_fd2_animation_summon_variant_e_16slot_sprite_base_table[16]` 不動（此全域已由第 19 則刪除、改成區域陣列 `sprite_base` 的初值）。
   - `data_fd2_battle_summon_anim_variant_c_5slot_x_coord_array[5]`、`..._c_5slot_y_coord_array[5]`、`..._c_5slot_frame_counter_array[5]`、`..._c_5slot_blit_counter_array[5]`（第 373-376 行）：`[5]` → `[SUMMON_VARIANT_C_SLOT_COUNT]`。第 379、380 行的 `data_fd2_animation_summon_variant_c_radial_5slot_*[5]` 以畫格索引，不動（這兩個全域已由第 55 則刪除，改成區域陣列的初值）。
3. 同一批全域的定義行同樣只換陣列長度（常數同第 2 項）：
   - `src/table/btltab.c` 第 554、572、610 行（三張 `data_fd2_battle_summon_spell_8slot_*` 表）：`[7]` → `[SUMMON_PRE_ANIM_SLOT_COUNT]`，初值不動。
   - `src/table/btltab2.c` 第 362 行（`data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array`）、`src/table/btltab3.c` 第 22、36 行（A 的另兩個）：`[6]` → `[SUMMON_VARIANT_A_SLOT_COUNT]`；`src/table/btltab3.c` 第 52、68、84 行（B 的三個）：`[6]` → `[SUMMON_VARIANT_B_SLOT_COUNT]`。
   - `src/anim/anisummn.c` 第 150、170 行（D）：`[4]` → `[SUMMON_VARIANT_D_SLOT_COUNT]`；第 344 行（E）：`[16]` → `[SUMMON_VARIANT_E_SLOT_COUNT]`；第 853、867 行（主動畫）：`[12]` → `[SUMMON_MAIN_ANIM_SLOT_COUNT]`；第 1176、1192、1210、1430 行（C）：`[5]` → `[SUMMON_VARIANT_C_SLOT_COUNT]`。第 1075 行 `data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[15]` 不動。
4. `src/anim/anisummn.c` 函式本體，逐行只換下列字面（行的其他部分不動）：
   - `fd2_tick_summon_anim_variant_d_3slot`：第 234 行 `uint32 local_offsets[10];` → `uint32 local_offsets[SUMMON_VARIANT_D_X_OFFSET_COUNT];`；第 249 行 `i < 10` → `i < (int)SUMMON_VARIANT_D_X_OFFSET_COUNT`；第 254 行 `i < 4` → `i < (int)SUMMON_VARIANT_D_SLOT_COUNT`；第 284 行 `frame < 5` → `frame < (int)SUMMON_VARIANT_D_FRAME_COUNT`。
   - `fd2_tick_summon_anim_variant_e_16slot`：第 358 行 `uint8 sprite_bases[16];` → `uint8 sprite_bases[SUMMON_VARIANT_E_SLOT_COUNT];`；第 370、379 行 `i < 16` → `i < (int)SUMMON_VARIANT_E_SLOT_COUNT`；第 382 行 `frame < 8` → `frame < (int)SUMMON_VARIANT_E_FRAME_COUNT`。第 392、398 行的 `4` 不動。
   - `fd2_tick_summon_anim_variant_a_6slot`：第 444 行 `int32 local_offsets[10];` → `int32 local_offsets[SUMMON_VARIANT_A_X_OFFSET_COUNT];`；第 461 行 `i < 10` → `i < (int)SUMMON_VARIANT_A_X_OFFSET_COUNT`；第 466、488 行 `i < 6` → `i < (int)SUMMON_VARIANT_A_SLOT_COUNT`；第 494 行 `frame < 7` → `frame < (int)SUMMON_VARIANT_A_FRAME_COUNT`。第 462 行 `0x8F`、第 509 行 `3`、第 513 行 `8` 不動。
   - `fd2_tick_summon_anim_variant_b_6slot`：第 581 行 `int32 local_offsets[10];` → `int32 local_offsets[SUMMON_VARIANT_B_X_OFFSET_COUNT];`；第 597 行 `i < 10` → `i < (int)SUMMON_VARIANT_B_X_OFFSET_COUNT`；第 602、623 行 `i < 6` → `i < (int)SUMMON_VARIANT_B_SLOT_COUNT`；第 609、667 行 `(rng_val % 2) * 6)` → `(rng_val % 2) * SUMMON_VARIANT_B_FRAME_COUNT)`；第 629 行 `frame < 6` → `frame < (int)SUMMON_VARIANT_B_FRAME_COUNT`。第 598 行 `0x8F`、第 614 行 `1`、第 616 行 `0xC`、第 619 行 `8`、第 642 行 `3`、第 650 行 `2`、第 654 行 `7` 不動。
   - `fd2_tick_summon_spell_main_animation_state`：第 944-946 行 `y_offsets[12]`、`v_offsets[12]`、`spr_offsets[12]` → `[SUMMON_MAIN_ANIM_COLOR_COUNT]`；第 967 行 `i < 12` → `i < (int)SUMMON_MAIN_ANIM_COLOR_COUNT`；第 972、994 行 `i < 12` → `i < (int)SUMMON_MAIN_ANIM_SLOT_COUNT`；第 997 行 `frame < 0xB` → `frame < (int)SUMMON_MAIN_ANIM_FRAME_COUNT`；第 1032 行 `== 0xB &&` → `== (int)SUMMON_MAIN_ANIM_FRAME_COUNT &&`。
   - `fd2_tick_summon_spell_setup_pre_animation_8slot`：第 1087-1089 行 `vis[7]`、`y_off[7]`、`row_mul[7]` → `[SUMMON_PRE_ANIM_SLOT_COUNT]`；第 1105、1117、1140 行 `i < 7` → `i < (int)SUMMON_PRE_ANIM_SLOT_COUNT`；第 1126、1144 行 `< 0x10 &&` → `< (int)SUMMON_PRE_ANIM_FRAME_COUNT &&`。第 1106 行 `0x94`、第 1110 行 `i < 8`、第 1113 行 `0x1C`、第 1119 行 `3`、第 1155 行 `9` 不動。
   - `fd2_tick_summon_anim_variant_c_5slot_radial`：第 1274、1301、1342、1374 行 `i < 5` → `i < (int)SUMMON_VARIANT_C_SLOT_COUNT`；第 1352 行 `= 5;` → `= SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE;`；第 1386 行 `== 10)` → `== (int)SUMMON_VARIANT_C_EXTRA_END_SPRITE)`。第 1256 行 `i < 3`、第 1397 行 `i != 5` 不動。
5. `fd2_tick_sprite_animation_step`：紀錄的寫法是 `*p_frame_idx`、`*p_hold_ticks`。
6. 這些 .c 都已 `#include "fd2.h"`（含 anim.h），不需新增 include。tests/ 沒有引用這些字面，不需改動。改完過關卡（應為 identical）。

Ghidra：只有新 enum `summon_anim_layout`，由 `ghidra_apply.py` 依 header 在 `/fd2/anim` 建立；陣列宣告的長度值不變，對應的全域型別不變。沒有手動項目。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_tick_summon_anim_variant_c_5slot_radial:iVar6 | 0x5 | 5 | (int)SUMMON_VARIANT_C_SLOT_COUNT | 00026f0e, 00026f90, 0002719a, 00027224 | 5 槽陣列的迴圈上限；0x271DF 另列個別決定 |
| local:fd2_tick_summon_spell_main_animation_state:iVar3 | 0xc | 3 | (int)SUMMON_MAIN_ANIM_SLOT_COUNT | 00026823, 000268a2 | 兩個 int32[12] 槽陣列的迴圈上限；0x267FC 是色彩數，另列個別決定 |
| local:fd2_tick_summon_spell_setup_pre_animation_8slot:iVar2 | 0x7 | 3 | (int)SUMMON_PRE_ANIM_SLOT_COUNT | 000261c4, 00026202, 0002627f | 三張 7 項每槽表的迴圈上限 |
| expr:INT_SREM | 0x6 | 2 | SUMMON_VARIANT_B_FRAME_COUNT | 00026c90, 00026d96, 00026de4-00026deb | 亂數奇偶 × 精靈組張數 6 得組起點 0 或 6 |
| local:fd2_tick_summon_anim_variant_a_6slot:var_14 | 0x6 | 2 | (int)SUMMON_VARIANT_A_SLOT_COUNT | 00026a7b, 00026ae2 | 三個 6 項槽陣列的迴圈上限 |
| local:fd2_tick_summon_anim_variant_b_6slot:var_14 | 0x6 | 2 | (int)SUMMON_VARIANT_B_SLOT_COUNT | 00026ca1, 00026da7 | 三個 6 項槽陣列的迴圈上限 |
| m:g:data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[] | 0x4 | 2 | 4 | 0002758d, 000275b0 | 音效畫格與通知畫格，處理函式自己的時序，保留字面 |
| m:g:data_fd2_battle_summon_main_anim_12slot_frame_counter_array[] | 0xb | 2 | (int)SUMMON_MAIN_ANIM_FRAME_COUNT | 000268b9, 00026970, 000268e0-000268e5 | 每色精靈組 11 張：繪製上限與換色門檻 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0x10 | 2 | (int)SUMMON_PRE_ANIM_FRAME_COUNT | 00026235, 00026292, 0002625d | 畫格計數即精靈索引，0～15 才繪製 |
| m:stack[] | 0x8f | 2 | 0x8F | 00026a1a, 00026c44 | 敵方施法時的水平位移，保留字面 |
| local:fd2_tick_summon_anim_variant_a_6slot:var_14 | 0xa | 1 | (int)SUMMON_VARIANT_A_X_OFFSET_COUNT | 00026a25, 000269e6 | 位移表副本的項數 |
| local:fd2_tick_summon_anim_variant_b_6slot:var_14 | 0x3 | 1 | 3 | 00026d07, 00026e10 | 在畫格 0 播第二種音效的槽號，保留字面 |
| local:fd2_tick_summon_anim_variant_b_6slot:var_14 | 0xa | 1 | (int)SUMMON_VARIANT_B_X_OFFSET_COUNT | 00026c4f, 00026c10 | 位移表副本的項數 |
| local:fd2_tick_summon_anim_variant_d_3slot:iVar2 | 0xa | 1 | (int)SUMMON_VARIANT_D_X_OFFSET_COUNT | 00027302, 000272cb | 位移表副本的項數 |
| local:fd2_tick_summon_anim_variant_d_3slot:iVar4 | 0x4 | 1 | (int)SUMMON_VARIANT_D_SLOT_COUNT | 0002732e, 0002731f, 00027326 | 兩個 int32[4] 槽陣列的初始化迴圈上限 |
| local:fd2_tick_summon_anim_variant_e_16slot:iVar2 | 0x10 | 1 | (int)SUMMON_VARIANT_E_SLOT_COUNT | 000274f0, 000274e8 | 16 槽畫格計數陣列的初始化迴圈上限 |
| local:fd2_tick_summon_anim_variant_e_16slot:iVar3 | 0x10 | 1 | (int)SUMMON_VARIANT_E_SLOT_COUNT | 00027530, 00027557 | 每畫格迴圈上限，槽號同時索引每槽精靈起點表 |
| m:g:data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[] | 0x3 | 1 | 3 | 00026b64, 00026b6e | 通知呼叫者的畫格，保留字面 |
| m:g:data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[] | 0x7 | 1 | (int)SUMMON_VARIANT_A_FRAME_COUNT | 00026afd, 00026a68, 00026b1f-00026b26 | 精靈組 7 張的繪製上限 |
| m:g:data_fd2_battle_summon_anim_variant_a_6slot_frame_counter_array[] | 0x8 | 1 | 8 | 00026b7a, 00026bbe | 換位週期，保留字面 |
| m:g:data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[] | 0x2 | 1 | 2 | 00026d29, 00026d33 | 通知呼叫者的畫格，保留字面 |
| m:g:data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[] | 0x6 | 1 | (int)SUMMON_VARIANT_B_FRAME_COUNT | 00026dc2, 00026de4-00026deb | 精靈組 6 張的繪製上限 |
| m:g:data_fd2_battle_summon_anim_variant_b_6slot_frame_counter_array[] | 0x7 | 1 | 7 | 00026d3f, 00026d7b | 換位週期，保留字面 |
| m:g:data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[] | 0x5 | 1 | SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE | 0002712e, 00027133, 00027259 | 附加效果的第一個精靈 |
| m:g:data_fd2_battle_summon_anim_variant_c_5slot_blit_counter_array[] | 0xa | 1 | (int)SUMMON_VARIANT_C_EXTRA_END_SPRITE | 00027273, 00027278 | 附加效果最後一個精靈之後的索引 |
| m:g:data_fd2_battle_summon_anim_variant_d_4slot_frame_counter_array[] | 0x5 | 1 | (int)SUMMON_VARIANT_D_FRAME_COUNT | 0002743d, 0002745b | 畫格計數即精靈索引，0～4 才繪製 |
| m:g:data_fd2_battle_summon_anim_variant_e_16slot_frame_counter_array[] | 0x8 | 1 | (int)SUMMON_VARIANT_E_FRAME_COUNT | 00027547, 00027557-00027562 | 精靈組 8 張的繪製上限 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0x3 | 1 | 3 | 0002620b, 0002621f | 音效畫格，保留字面 |
| m:g:data_fd2_battle_summon_spell_shared_15slot_frame_counter_array[] | 0x9 | 1 | 9 | 000262d2, 000262dc | 通知呼叫者的畫格，保留字面 |
| m:stack[] | 0x94 | 1 | 0x94 | 000261bb, 000261b3 | 敵方施法時的水平位移，保留字面 |
| ret:fd2_tick_summon_anim_variant_b_6slot | 0x1 | 1 | 1 | 00026cb8, 00026e32 | 開場段的畫格數，保留字面 |
| ret:fd2_tick_summon_anim_variant_b_6slot | 0x8 | 1 | 8 | 00026cdd, 00026e32 | 收尾段的畫格數，保留字面 |
| ret:fd2_tick_summon_anim_variant_b_6slot | 0xc | 1 | 0xC | 00026cc7, 00026e32 | 命中段的畫格數，保留字面 |
| ret:fd2_tick_summon_spell_setup_pre_animation_8slot | 0x1c | 1 | 0x1C | 000261ea, 000270f9 | 命中段的畫格數，保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0002675d:R | *p_frame_idx | 第 1 個參數指向的 byte：目前畫格，當精靈索引傳給 fd2_blit_indexed_sprite |
| M:0002676d:R | *p_frame_idx | 重讀目前畫格，索引 `anim_sheet.frame_offsets` |
| M:00026780:R | *p_hold_ticks | 第 2 個參數指向的 byte：畫格已保持的呼叫次數，INC 的讀取 |
| M:00026780:W | *p_hold_ticks | INC 的寫回 |
| M:00026782:R | *p_hold_ticks | 讀回遞增後的次數，與 `anim_frame.hold_count` 比較 |
| M:0002678d:W | *p_hold_ticks | 次數到了清 0 |
| M:00026790:R | *p_frame_idx | 換下一畫格，INC 的讀取 |
| M:00026790:W | *p_frame_idx | INC 的寫回 |
| I:000267fc:1 | (int)SUMMON_MAIN_ANIM_COLOR_COUNT | 敵方位移迴圈走的是每色位移表副本（0x267F7，以色彩索引取值 0x268CF），是色彩數 |
| I:000271df:1 | 5 | 0x271DF 的比較在槽號 0～4 的迴圈內永遠不成立，看不出代表的量，保留字面 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000261bb:1 | 0x94 | 敵方施法時的水平位移，保留字面 |
| I:000261c4:1 | (int)SUMMON_PRE_ANIM_SLOT_COUNT | 三張 7 項每槽表的迴圈上限 |
| I:000261ea:1 | 0x1C | 命中段的畫格數，保留字面 |
| I:00026202:1 | (int)SUMMON_PRE_ANIM_SLOT_COUNT | 三張 7 項每槽表的迴圈上限 |
| I:0002620b:1 | 3 | 音效畫格，保留字面 |
| I:00026235:1 | (int)SUMMON_PRE_ANIM_FRAME_COUNT | 畫格計數即精靈索引，0～15 才繪製 |
| I:0002627f:1 | (int)SUMMON_PRE_ANIM_SLOT_COUNT | 三張 7 項每槽表的迴圈上限 |
| I:00026292:1 | (int)SUMMON_PRE_ANIM_FRAME_COUNT | 畫格計數即精靈索引，0～15 才繪製 |
| I:000262d2:1 | 9 | 通知呼叫者的畫格，保留字面 |
| M:0002675d:R | *p_frame_idx | 第 1 個參數指向的 byte：目前畫格，當精靈索引傳給 fd2_blit_indexed_sprite |
| M:0002676d:R | *p_frame_idx | 重讀目前畫格，索引 `anim_sheet.frame_offsets` |
| M:00026780:R | *p_hold_ticks | 第 2 個參數指向的 byte：畫格已保持的呼叫次數，INC 的讀取 |
| M:00026780:W | *p_hold_ticks | INC 的寫回 |
| M:00026782:R | *p_hold_ticks | 讀回遞增後的次數，與 `anim_frame.hold_count` 比較 |
| M:0002678d:W | *p_hold_ticks | 次數到了清 0 |
| M:00026790:R | *p_frame_idx | 換下一畫格，INC 的讀取 |
| M:00026790:W | *p_frame_idx | INC 的寫回 |
| I:000267fc:1 | (int)SUMMON_MAIN_ANIM_COLOR_COUNT | 敵方位移迴圈走的是每色位移表副本（0x267F7，以色彩索引取值 0x268CF），是色彩數 |
| I:00026823:1 | (int)SUMMON_MAIN_ANIM_SLOT_COUNT | 兩個 int32[12] 槽陣列的迴圈上限；0x267FC 是色彩數，另列個別決定 |
| I:000268a2:1 | (int)SUMMON_MAIN_ANIM_SLOT_COUNT | 兩個 int32[12] 槽陣列的迴圈上限；0x267FC 是色彩數，另列個別決定 |
| I:000268b9:1 | (int)SUMMON_MAIN_ANIM_FRAME_COUNT | 每色精靈組 11 張：繪製上限與換色門檻 |
| I:00026970:1 | (int)SUMMON_MAIN_ANIM_FRAME_COUNT | 每色精靈組 11 張：繪製上限與換色門檻 |
| I:00026a1a:1 | 0x8F | 敵方施法時的水平位移，保留字面 |
| I:00026a25:1 | (int)SUMMON_VARIANT_A_X_OFFSET_COUNT | 位移表副本的項數 |
| I:00026a7b:1 | (int)SUMMON_VARIANT_A_SLOT_COUNT | 三個 6 項槽陣列的迴圈上限 |
| I:00026ae2:1 | (int)SUMMON_VARIANT_A_SLOT_COUNT | 三個 6 項槽陣列的迴圈上限 |
| I:00026afd:1 | (int)SUMMON_VARIANT_A_FRAME_COUNT | 精靈組 7 張的繪製上限 |
| I:00026b64:1 | 3 | 通知呼叫者的畫格，保留字面 |
| I:00026b7a:1 | 8 | 換位週期，保留字面 |
| I:00026c44:1 | 0x8F | 敵方施法時的水平位移，保留字面 |
| I:00026c4f:1 | (int)SUMMON_VARIANT_B_X_OFFSET_COUNT | 位移表副本的項數 |
| I:00026c90:2 | SUMMON_VARIANT_B_FRAME_COUNT | 亂數奇偶 × 精靈組張數 6 得組起點 0 或 6 |
| I:00026ca1:1 | (int)SUMMON_VARIANT_B_SLOT_COUNT | 三個 6 項槽陣列的迴圈上限 |
| I:00026cb8:1 | 1 | 開場段的畫格數，保留字面 |
| I:00026cc7:1 | 0xC | 命中段的畫格數，保留字面 |
| I:00026cdd:1 | 8 | 收尾段的畫格數，保留字面 |
| I:00026d07:1 | 3 | 在畫格 0 播第二種音效的槽號，保留字面 |
| I:00026d29:1 | 2 | 通知呼叫者的畫格，保留字面 |
| I:00026d3f:1 | 7 | 換位週期，保留字面 |
| I:00026d96:2 | SUMMON_VARIANT_B_FRAME_COUNT | 亂數奇偶 × 精靈組張數 6 得組起點 0 或 6 |
| I:00026da7:1 | (int)SUMMON_VARIANT_B_SLOT_COUNT | 三個 6 項槽陣列的迴圈上限 |
| I:00026dc2:1 | (int)SUMMON_VARIANT_B_FRAME_COUNT | 精靈組 6 張的繪製上限 |
| I:00026f0e:1 | (int)SUMMON_VARIANT_C_SLOT_COUNT | 5 槽陣列的迴圈上限；0x271DF 另列個別決定 |
| I:00026f90:1 | (int)SUMMON_VARIANT_C_SLOT_COUNT | 5 槽陣列的迴圈上限；0x271DF 另列個別決定 |
| I:00027133:1 | SUMMON_VARIANT_C_EXTRA_FIRST_SPRITE | 附加效果的第一個精靈 |
| I:0002719a:1 | (int)SUMMON_VARIANT_C_SLOT_COUNT | 5 槽陣列的迴圈上限；0x271DF 另列個別決定 |
| I:000271df:1 | 5 | 0x271DF 的比較在槽號 0～4 的迴圈內永遠不成立，看不出代表的量，保留字面 |
| I:00027224:1 | (int)SUMMON_VARIANT_C_SLOT_COUNT | 5 槽陣列的迴圈上限；0x271DF 另列個別決定 |
| I:00027273:1 | (int)SUMMON_VARIANT_C_EXTRA_END_SPRITE | 附加效果最後一個精靈之後的索引 |
| I:00027302:1 | (int)SUMMON_VARIANT_D_X_OFFSET_COUNT | 位移表副本的項數 |
| I:0002732e:1 | (int)SUMMON_VARIANT_D_SLOT_COUNT | 兩個 int32[4] 槽陣列的初始化迴圈上限 |
| I:0002743d:1 | (int)SUMMON_VARIANT_D_FRAME_COUNT | 畫格計數即精靈索引，0～4 才繪製 |
| I:000274f0:1 | (int)SUMMON_VARIANT_E_SLOT_COUNT | 16 槽畫格計數陣列的初始化迴圈上限 |
| I:00027530:1 | (int)SUMMON_VARIANT_E_SLOT_COUNT | 每畫格迴圈上限，槽號同時索引每槽精靈起點表 |
| I:00027547:1 | (int)SUMMON_VARIANT_E_FRAME_COUNT | 精靈組 8 張的繪製上限 |
| I:0002758d:1 | 4 | 音效畫格與通知畫格，處理函式自己的時序，保留字面 |
| I:000275b0:1 | 4 | 音效畫格與通知畫格，處理函式自己的時序，保留字面 |
