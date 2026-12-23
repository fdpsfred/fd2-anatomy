# rest_spell_spellcin
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位的 26 筆必要候選都在 `src/spell/spellcin.c` 的 9 個函式中。設計是五個新的 enum（都放在 `src/include/spell.h`，Ghidra category `/fd2/spell`），其餘候選沿用 HEAD 已有的名稱或寫成既有常數的算式，1 組保留字面。

### 1. 傳送門開啟動畫：enum `warp_portal_open_anim`（D:00022489:1、I:00022539:1）

- `fd2_animate_warp_portal_open_at`：0x22482 `XOR ESI,ESI` 起，0x22489 `LEA EAX,[ESI+0x72]`、0x2248C 讀 `data_fd2_resource_portrait_sheet_ptr`（0x53AD1）、0x22492 `MOV EDI,[EDX+EAX*4+0x6]`、0x22496 `ADD EDI,EDX`：畫格 n 用的是這張精靈表（FDOTHER.DAT 資源 6）的第 0x72 + n 個精靈；0x22538 `INC ESI`、0x22539 `CMP ESI,0xb`／0x2253C `JL`（有號）共 11 個畫格。
- 兩個值描述同一段動畫：`WARP_PORTAL_FIRST_SPRITE = 0x72`（第 0 畫格的精靈編號）、`WARP_PORTAL_FRAME_COUNT = 0xB`（畫格數，精靈 0x72～0x7C）。精靈編號先存進區域變數（`sprite_idx = frame + WARP_PORTAL_FIRST_SPRITE;`）再乘 4 加上精靈表 +6 的位移表起點：寫在索引裡時 0x72 會併進定址的位移，原版 0x22489 是獨立的 `LEA`。比較是有號的，畫格計數宣告成 `int`，寫 `frame < WARP_PORTAL_FRAME_COUNT`。

### 2. 地震法術的畫面抖動：enum `earthquake_shake_anim`（I:0002166c:1、I:00021757:1）

- `fd2_cast_earthquake_spell_with_screen_shake` 的慢速抖動：0x21667 `XOR ESI,ESI`、0x2166B `INC ESI`、0x2166C `CMP ESI,0x3`／0x2166F `JGE`（有號）；迴圈內以 ESI 為索引讀框架上三個 3 項陣列（0x2167E `PUSH dword ptr [ESP+ESI*4+0x14]` 等）與 buf_table 的第 0～2 項。3 等於三個抖動參數陣列各自的項數（object2_0005202c 已審核：原版是三個各 3 項的陣列），具名 `EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT = 3`。
- 快速抖動：0x21757 `MOV ECX,0x4`、0x2175C-0x21763 `SAR EDX,0x1F`／`IDIV ECX`（有號），0x21765 以餘數讀 `[ESP+EDX*4+0xC]` 的 4 項指標陣列（src/ 的 `buf_table[4]`：原工作區、buf_1、buf_3、buf_1）。4 是這個陣列的長度，也是輪替的週期，具名 `EARTHQUAKE_TREMOR_CYCLE = 4`，同時用在陣列宣告與 `i % (int)EARTHQUAKE_TREMOR_CYCLE`。
- 同一函式 0x21642 `LEA EAX,[ECX+0x6]`（D:00021642:1）：ECX 是 0x21632 讀的 `data_fd2_battle_scene_tile_gfx_ptr`（此時是 `fd2_convert_battle_tiles_to_24px` 產生的圖塊庫），+6 跳過 `tile_sheet_header`，寫 `sizeof(tile_sheet_header)`（object2_00053a5d 已審核的交出事項）。同一行的 0x240（0x21638-0x2163F：×9 後 SHL 6）是 `TILE_SIZE * TILE_SIZE`，0x21649 `SHL EAX,6` 的每列 0x40 項是 `SCALED_TILE_TABLE_COLS`（param_malloc 已審核的交出事項）；這兩筆是 stride_part（I:0002163a:1、I:0002163f:1、I:00021649:1），不是本單位的必要候選，但它們與 D:00021642:1 在 src/ 的同一個運算式，一併改寫（見「套用」）。

### 3. 放射散布精靈動畫：enum `aoe_scatter_anim`（I:00021ccb:1、I:00021cdb:1、I:00021d82:1、I:00021e97:1）

- `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`（沒有呼叫者）：0x21CC2 `MOVSX EBX,word [ESP+EAX+0x64]`、0x21CC7 `TEST EBX,EBX`／`JLE`、0x21CCB `CMP EBX,0x136`／0x21CD1 `JGE`；0x21CD3 `MOVSX EDX,word [ESP+EAX]`、0x21CD7 `TEST`／`JLE`、0x21CDB `CMP EDX,0xbe`／0x21CE1 `JGE`：x、y 都在開區間 (0, 0x136)、(0, 0xBE) 內才畫。繪製位址是工作區 + y × 0x1C8 + x + 0x8088（0x21CF8 `IMUL EDX,EDX,0x1c8`，src/ 寫成 `PIXEL_ADDR(data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET, WORK_AREA_PITCH, x, sprite_y[i])`），所以座標是戰場視窗內的像素座標；0x136 = `BATTLE_VIEW_WIDTH` − 2、0xBE = `BATTLE_VIEW_HEIGHT` − 2（視窗 0x138 × 0xC0，0x21D17-0x21D1C 推給 `fd2_blit_rectangle` 的寬高）。值寫成 `BATTLE_VIEW_WIDTH - 2`、`BATTLE_VIEW_HEIGHT - 2`；為什麼少 2 沒有 asm 證據，註解不解釋。
- 0x21D6C-0x21D7F：y 減掉該精靈的上升速度後 `MOVSX`，0x21D82 `CMP EAX,-0xa`／0x21D85 `JGE`（有號）：新 y 小於 −10 時呼叫 `fd2_scatter_sprite_around_origin_with_random_offset` 重新散布。具名 `AOE_SCATTER_RESCATTER_Y = -10`。
- `fd2_scatter_sprite_around_origin_with_random_offset`：0x21E90 呼叫 `fd2_advance_rng_state`，0x21E97 `MOV EBX,0x8`、0x21E9C-0x21E9F `IDIV EBX`、0x21EA1 `INC EDX`、0x21EA8 存成該精靈的上升速度 byte（呼叫者 0x21D6C 讀它減 y）。8 是上升速度的種類數（每格上升 1～8 像素），具名 `AOE_SCATTER_RISE_SPEED_COUNT = 8`。
- 四個值屬於同一段動畫，放在一個 enum。比較不必轉型（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）；src/ 的兩個上界與重新散布的門檻都直接寫常數，不轉型：比較的另一邊是 `int` 或 `int16`，條件跳躍是有號的（0x21CD1、0x21CE1、0x21D85 `JGE`）。

### 4. 必殺技：enum `special_attack_figani_slots`、`special_attack_damage_steps`（I:000277ab:1、I:00027c77:1、I:00027c81:1）

- `fd2_execute_special_attack_skill` 0x27789 起：`MOV dword ptr [ESP+EAX*4],0` 後 0x277A4 `INC`、0x277AB `CMP dword ptr [ESP+0xB0],0x1e`／0x277B3 `JL`（有號）清空 30 格目標 FIGANI 姿勢表（src/ 的 `target_sheets[SPECIAL_ATTACK_FIGANI_SLOT_COUNT]`）。0x1E 等於陣列長度。與 rest_anim_anispell 的 `SPELL_CAST_FIGANI_SLOT_COUNT` 是不同函式的不同堆疊陣列（那個 enum 的註解只說 fd2_play_spell_cast_sequence），另訂 `SPECIAL_ATTACK_FIGANI_SLOT_COUNT = 30`，用在陣列宣告與清空迴圈。
- 0x27C6D `CMP dword ptr [ESP+0xE4],0x1c`／0x27C75 `JZ`：法術 0x1C（淒煌斬）時 0x27C81 把 [ESP+0xC8] 設成 8，其他法術 0x27C77 設成 1。每個撞擊畫格 0x27D15 把命中次數加 1，0x27D1C-0x27D39 以 `MOVZX EBX,byte [ESP+0xC8]` 當除數有號除：HP = 攻擊前 HP − 命中次數 × 傷害 / 分段數。兩個值是「傷害分幾段扣」的遊戲規則數值，依 `enum special_attack_multiplier` 的命名方式訂 `SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT = 1`、`SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH = 8`。

### 5. 沿用 HEAD 已有的名稱

- 0x2774A、0x27D76 `MOV dword ptr [ESP+0xBC],0xffffffff`：[ESP+0xBC] 在 0x27DD9 推入成為 `fd2_step_figani_pose_animation` 的 `palette_op`，該函式把不是 `FIGANI_POSE_ANIM_REWIND` 的值原樣交給 `fd2_blit_indexed_sprite`（`enum figani_pose_anim_op` 的註解），0xFFFFFFFF 是 `RLE_PALETTE_OP_PASSTHROUGH`（原色），與 rest_anim_anicine 的 0x293E8、0x29A26 同義。
- 0x27D0A `MOV dword ptr [ESP+0xBC],0x21`：撞擊畫格（0x27CF9-0x27D00 畫格種類為 1）的第一個子畫格把目標畫成色盤索引 0x21 的剪影，寫 HEAD 已有的 `HIT_FLASH_SILHOUETTE_COLOR`（rest_anim_anicine 的交出事項）。
- 0x27D02 `MOV byte ptr [ESP+0xC0],0x5`：晃動位移表（`data_fd2_battle_special_attack_shake_x_offset_table`，6 項）的最後一個索引，之後每個子畫格不為 0 就減 1。與 rest_anim_anicine 0x29784 同一用法，依該紀錄保留字面 5（表的維度 [6] 也保留字面）（此全域已由請求第 33 則刪除，改成 `fd2_execute_special_attack_skill` 的區域陣列 `shake_x` 的初值）。
- 0x24745 `CMP EBX,0x40`／0x24748 `JL`（有號）：`fd2_cast_screen_wide_spell_with_fade` 的加亮量從 0 起每次加 2（0x24742），交給 `fd2_set_vga_palette_range_with_add`，寫 `VGA_DAC_LEVEL_COUNT`（rest_gfx_palette 的交出事項）。
- `fd2_execute_summon_spell_cast` 0x28404 `MOV EDX,0x28`、0x28409 `SUB EDX,EAX`（EAX = 計數 × 4）推入成為 `fd2_interpolate_palette_range_toward_color` 的混合程度；0x2854B `CMP EBX,0x28`／0x2854E `JLE`（有號）讓混合程度從 0 走到 0x28（含）。兩處都是 `PALETTE_BLEND_FULL`（rest_gfx_palette 的交出事項）：第一處寫 `PALETTE_BLEND_FULL - frame * 4`，第二處照原版的 `JLE` 寫 `frame <= PALETTE_BLEND_FULL`（`frame` 是 `int`，與有號數比大小的常數不必轉型）。
- 0x225AB `MOV EBX,0x5`：`fd2_animate_warp_out_collapse` 的畫格計數起始值，與 0x225DD 的除數是同一個量，寫 HEAD 已有的 `WARP_OUT_COLLAPSE_LAST_FRAME`（params_spell_spellcin 的交出事項）。

### 6. 傳送後的「彈出」複製：既有常數的算式（D:000223cc:1、D:000223dc:1、I:000223f5:1、I:000223fa:1、I:00022400:1）

- `fd2_animate_warp_teleport_char` 0x223B9-0x223CA 算出工作區中目的格的左上角（src/ 的 `src_base`），0x223CC `LEA EBX,[EAX-0xAB0]` 從它往上 6 列（6 × `WORK_AREA_PITCH`）；0x223DC `LEA ESI,[EDI+0x9FD84]` 是畫面上戰場視窗左上角 0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`）往上 6 列（6 × `SCREEN_PITCH` = 0x780）加上格的欄位移；0x223E4 列數 0x18（`TILE_SIZE`）。所以預設是從格頂端上方 6 列起複製 `TILE_SIZE` 列，與其他單位畫角色時的 `WORK_AREA_VIEW_OFFSET - 6 * WORK_AREA_PITCH`（src/anim/anicombt.c 第 85 行等）同一個 6 列。
- 0x223E9-0x223F3：目的格在視窗第 0 列（`dst_tile_y` 等於 `data_fd2_battle_view_window_origin_y`）時，0x223F5 列數改成 0x12、0x223FA `ADD EBX,0xab0`、0x22400 `ADD ESI,0x780`：從格的頂端開始，少複製視窗上方的 6 列。0x12 = `TILE_SIZE - 6`。
- 寫法：0xAB0 → `6 * WORK_AREA_PITCH`、0x780 → `6 * SCREEN_PITCH`、0x9FD84 → `(SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH)`、0x12 → `TILE_SIZE - 6`。6 列保留字面，與既有寫法一致。0x223FA 的加法在 src/ 是 `src_row = src_base;`（第 700 行，沒有字面值），紀錄對應寫成它加回的量 `6 * WORK_AREA_PITCH`，src/ 不改。

### 7. 保留字面

- 0x283AA `AND EAX,0x1`：EAX 是閃爍計數（0x283A8 `MOV EAX,EBX`），結果 0 或 1 加到召喚精靈表的精靈數 − 2 上（0x283A5-0x283B2），在最後兩張精靈之間交替。這是取奇偶，src/ 寫成 `(frame & 1)`，與同一迴圈 `frame % 2 == 0` 的寫法一樣保留字面，不具名。

## 型別、長度、邊界與依據

- 五個 enum 都是新的，各成員值與原本的字面值相同；Ghidra 中沒有同名型別（`search_data_types` 查 warp、special_attack 只有 `warp_circle_geometry`、`warp_out_collapse_anim`、`special_attack_multiplier`），由 ghidra_apply.py 依 header 建在 `/fd2/spell`。沒有任何參數、欄位或全域以 `/* enum */` 註明它們。
- 有號的比較與取餘數在 src/ 的寫法；常數的 `(int)` 不影響指令（`src_conventions.md`「enum 常數在三種用法要寫成 `(int)常數`」）：
  - `frame < WARP_PORTAL_FRAME_COUNT`（0x2253C `JL`；`frame` 是 int）。
  - `j < (int)EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT`（0x2166C `CMP ESI,0x3`／0x2166F `JGE`）；`i % (int)EARTHQUAKE_TREMOR_CYCLE`（0x21763 `IDIV`，有號取餘）。
  - `i < (int)SPECIAL_ATTACK_FIGANI_SLOT_COUNT`（0x277B3 `JL`）。
  - `(int)brightness < (int)VGA_DAC_LEVEL_COUNT`（0x24748 `JL`）。
  - `frame <= PALETTE_BLEND_FULL`（0x2854E `JLE`；`frame` 是 int）。
  - `enum aoe_scatter_anim` 有負值成員 −10；`sprite_x < (int)AOE_SCATTER_SPRITE_X_END`、`sprite_y < (int)AOE_SCATTER_SPRITE_Y_END`（0x21CD1、0x21CE1 `JGE`）與 `new_y < AOE_SCATTER_RESCATTER_Y`（0x21D85 `JGE`）都是有號比較。
- `(rise_speed_roll % AOE_SCATTER_RISE_SPEED_COUNT) + 1`：`rise_speed_roll` 是 `int`，有號取餘（0x21E97 `MOV EBX,0x8`、0x21E9C `SAR EDX,0x1f`、0x21E9F `IDIV EBX`）；與有號數取餘數的常數不必轉型。
- 指派與加法不涉及號性：`WARP_OUT_COLLAPSE_LAST_FRAME` 指派給 int、`SPECIAL_ATTACK_DAMAGE_STEPS_*` 指派給 uint8 `damage_steps`（0x27C77、0x27C81 `MOV byte ptr`）、`RLE_PALETTE_OP_PASSTHROUGH`（−1）與 `HIT_FLASH_SILHOUETTE_COLOR` 指派給 uint32 `palette_op`（0xFFFFFFFF、0x21 的 `MOV dword ptr`）、`PALETTE_BLEND_FULL - frame * 4`（0x28404 `MOV EDX,0x28`、0x28409 `SUB EDX,EAX`）、`6 * WORK_AREA_PITCH` 等加減在 uint32 位址上、`sizeof(tile_sheet_header)` 加在 uint32 上。
- `tile.tile_id * (TILE_SIZE * TILE_SIZE)` 的括號必須保留：常數摺成 0x240（`tile_id` 是 uint16，0x2162D `MOVZX` 後 0x21638-0x2163F 以移位與加法乘 0x240）。表的項寫成 `tile_table[i * SCALED_TILE_TABLE_COLS + j]`（0x21647-0x2164E：列 × 0x40 + 欄，以 ×4 定址）；`i`、`j` 是 int，乘法與加法不涉及號性。
- 本單位沒有全域，所以沒有「全域型別」一節。

## 後續事項

followups.tsv 沒有內容。其他設計紀錄「交出的事項」中點名本單位或本單位候選的各項：

1. `rebuild_info/records/data/rest_anim_anicine.md`（I:00027d0a:1，0x27D0A；0x27D02）：成立。0x27D0A 寫 `HIT_FLASH_SILHOUETTE_COLOR`，定義已在 `src/include/anim.h`（`enum hit_flash_silhouette`），本單位不再插入定義段；0x27D02 的 5 保留字面（設計第 5 項）。
2. `rebuild_info/records/data/rest_gfx_palette.md`（I:00028404:1、I:0002854b:1、I:00024745:1）：成立。0x28404、0x2854B 寫 `PALETTE_BLEND_FULL`，0x24745 寫 `VGA_DAC_LEVEL_COUNT`（設計第 5 項）。
3. `rebuild_info/records/data/params_spell_spellcin.md`（I:000225ab:1，0x225AB）：成立，寫 `WARP_OUT_COLLAPSE_LAST_FRAME`；0x22635 `TEST EBX,EBX`／`JGE` 是與 0 比較，不受 enum 號性影響。
4. `rebuild_info/records/data/base_work_area_geometry.md`（D:000223cc:1、I:000223fa:1、I:00022400:1）：成立。0xAB0 = `6 * WORK_AREA_PITCH`、0x780 = `6 * SCREEN_PITCH`（設計第 6 項）；該紀錄說第 696 行的 `0xab0` 不動，指的是它自己的套用範圍，本單位改寫。
5. `rebuild_info/records/data/object2_00053a5d.md`（`src/spell/spellcin.c` 第 96 行的 `* 0x240 + 6`，0x21638-0x21642）：成立。6 寫 `sizeof(tile_sheet_header)`（D:00021642:1），0x240 寫 `(TILE_SIZE * TILE_SIZE)`。
6. `rebuild_info/records/data/param_malloc.md`（0x21649 `SHL EAX,6`）：成立。第 95 行的 `y * 0x40 + x` 寫 `y * SCALED_TILE_TABLE_COLS + x`。
7. `rebuild_info/records/data/consts_figani_resource.md`（M:000282d0:R、M:000283a5:R）：這兩筆已由 consts_figani_resource 在「個別決定」認領成 `anim_sheet.frame_count`，不在本單位候選中，不重複認領。同節對 fd2_blit_indexed_sprite 呼叫者的提醒：本單位的候選沒有直接讀精靈表檔頭的指令，沒有要沿用的欄位。
8. `rebuild_info/records/data/base_screen_dimensions.md`、`object2_00053a49.md`、`base_composite_area.md` 等提到 `src/spell/spellcin.c` 的其他項目，都是那些單位自己的候選或交給第 36 張，不在本單位候選中，本單位沒有要做的事。

## 重大翻案

無

## 交出的事項

- 給第 36 張（逐函式改寫）：`src/spell/spellcin.c` `fd2_animate_warp_teleport_char` 第 668 行 `*(uint32 *)(data_fd2_resource_portrait_sheet_ptr + 0x1f6)` 讀的是精靈表第 0x7C 個精靈（(0x1F6 − 6) / 4），即傳送門動畫最後一個畫格的精靈 `WARP_PORTAL_FIRST_SPRITE + WARP_PORTAL_FRAME_COUNT - 1`；這筆（M:000222de:R）是 array_elem，不是本單位的必要候選，改寫時可改成以這兩個常數表達。依據：000222d9-000222e6, 00022489-00022496, 00022539。

## 套用

src/ 修改：新增五個 enum 與一行 include，字面值換成名稱。FD2.EXE 應逐 byte 不變（`apply.py gate` 應為 identical）。沒有前置單位。每一項都以寫出的原文定位，行號只供參考（以 HEAD 為準）。

1. `src/include/spell.h`：檔中還沒有 `#include "gfx.h"` 這一行，就在 `#include "common.h"` 下一行插入 `#include "gfx.h"`（BATTLE_VIEW_WIDTH、BATTLE_VIEW_HEIGHT 定義在 gfx.h；src_conventions「header 組織」要求自己 include）；已有就跳過。
2. `src/include/spell.h`：檔中還沒有下面這一段，就插在 `/* ---- globals ---- */` 這一行之前（段前段後各空一行）；已有就確認逐字相同後跳過，不同就停下回報 blocked：

```c
/* Warp portal of fd2_animate_warp_portal_open_at: WARP_PORTAL_FRAME_COUNT
 * frames; frame n draws sprite WARP_PORTAL_FIRST_SPRITE + n of the sheet at
 * data_fd2_resource_portrait_sheet_ptr (FDOTHER_PORTRAIT_SPRITES). */
enum warp_portal_open_anim {
    WARP_PORTAL_FIRST_SPRITE = 0x72, /* sprite of frame 0 */
    WARP_PORTAL_FRAME_COUNT  = 0xB   /* 11 frames: sprites 0x72..0x7C */
};

/* Screen shake of fd2_cast_earthquake_spell_with_screen_shake. The slow shake
 * draws EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT frames, one per entry of each of the
 * three 3-entry parts of data_fd2_animation_earthquake_screen_shake_params_table;
 * the fast tremor then cycles through the EARTHQUAKE_TREMOR_CYCLE entries of
 * its table of frame buffers. */
enum earthquake_shake_anim {
    EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT = 3,
    EARTHQUAKE_TREMOR_CYCLE           = 4
};

/* Radial sprite scatter of fd2_execute_aoe_spell_with_caster_portrait_radial_scatter
 * and fd2_scatter_sprite_around_origin_with_random_offset, in battle view
 * pixel coordinates. A sprite is drawn only when 0 < x < AOE_SCATTER_SPRITE_X_END
 * and 0 < y < AOE_SCATTER_SPRITE_Y_END. It rises 1..AOE_SCATTER_RISE_SPEED_COUNT
 * pixels per frame (picked at random when it is scattered) and is scattered
 * again once its y is below AOE_SCATTER_RESCATTER_Y. */
enum aoe_scatter_anim {
    AOE_SCATTER_SPRITE_X_END     = BATTLE_VIEW_WIDTH - 2,  /* 0x136 */
    AOE_SCATTER_SPRITE_Y_END     = BATTLE_VIEW_HEIGHT - 2, /* 0xBE */
    AOE_SCATTER_RISE_SPEED_COUNT = 8,
    AOE_SCATTER_RESCATTER_Y      = -10
};

/* Stack slots fd2_execute_special_attack_skill holds the targets' FIGANI pose
 * sheets in; all are cleared before the sheets of n_targets targets are
 * loaded (n_targets is not checked against it). */
enum special_attack_figani_slots {
    SPECIAL_ATTACK_FIGANI_SLOT_COUNT = 30
};

/* Parts fd2_execute_special_attack_skill takes a target's HP down in: after
 * the k-th impact frame of the cast animation the target's HP is its HP
 * before the attack minus k * damage / steps (signed division). */
enum special_attack_damage_steps {
    SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT              = 1, /* any spell id but 0x1C */
    SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH = 8  /* spell 0x1C 淒煌斬 */
};
```

3. `src/spell/spellcin.c`，`fd2_cast_earthquake_spell_with_screen_shake`：
   - 第 61 行 `    uint32 buf_table[4];` 改成 `    uint32 buf_table[EARTHQUAKE_TREMOR_CYCLE];`。
   - 第 95 行 `            *(uint32 *)((char *)tile_table + (y * 0x40 + x) * 4) =` 改成 `            *(uint32 *)((char *)tile_table + (y * SCALED_TILE_TABLE_COLS + x) * 4) =`。
   - 第 96 行 `                (uint32)data_fd2_battle_scene_tile_gfx_ptr + (uint32)tile_attr_buf[0] * 0x240 + 6;` 改成 `                (uint32)data_fd2_battle_scene_tile_gfx_ptr + (uint32)tile_attr_buf[0] * (TILE_SIZE * TILE_SIZE) + sizeof(tile_sheet_header);`。
   - 第 101 行 `    for (i = 0; i < 3; i++) {` 改成 `    for (i = 0; i < (int)EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT; i++) {`。
   - 第 127 行中的 `buf_table[i % 4]` 改成 `buf_table[i % (int)EARTHQUAKE_TREMOR_CYCLE]`，該行其他文字不動。
4. `src/spell/spellcin.c`，`fd2_scatter_sprite_around_origin_with_random_offset`：第 351 行 `    *(uint8 *)(sprite_type_array_addr + index) = (uint8)((rng3 % 8) + 1);` 改成 `    *(uint8 *)(sprite_type_array_addr + index) = (uint8)((rng3 % AOE_SCATTER_RISE_SPEED_COUNT) + 1);`。第 298 行註解中的 `(rng3 % 8) + 1` 不動。
5. `src/spell/spellcin.c`，`fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`：
   - 第 440 行 `            if (0 < sprite_x && sprite_x < 0x136 &&` 改成 `            if (0 < sprite_x && sprite_x < (int)AOE_SCATTER_SPRITE_X_END &&`。
   - 第 442 行 `                sprite_y < 0xbe) {` 改成 `                sprite_y < (int)AOE_SCATTER_SPRITE_Y_END) {`。
   - 第 462 行 `            if (new_y < -10) {` 改成 `            if (new_y < AOE_SCATTER_RESCATTER_Y) {`。
6. `src/spell/spellcin.c`，`fd2_animate_warp_teleport_char`：
   - 第 693 行 `    fb_dst_row = row_off + 0x9fd84 +` 改成 `    fb_dst_row = row_off + (SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH) +`。
   - 第 696 行 `    src_row = src_base - 0xab0;` 改成 `    src_row = src_base - 6 * WORK_AREA_PITCH;`。
   - 第 698 行 `        row_count = 0x12;` 改成 `        row_count = TILE_SIZE - 6;`。
   - 第 699 行 `        fb_dst_row = fb_dst_row + 0x780;` 改成 `        fb_dst_row = fb_dst_row + 6 * SCREEN_PITCH;`。
   - 第 700 行 `        src_row = src_base;` 與標頭註解第 621-626 行不動。
7. `src/spell/spellcin.c`，`fd2_animate_warp_portal_open_at`：
   - 第 753 行 `    for (frame_iter = 0; (int)frame_iter < 0xb; frame_iter++) {` 改成 `    for (frame_iter = 0; (int)frame_iter < (int)WARP_PORTAL_FRAME_COUNT; frame_iter++) {`。
   - 第 756 行 `                        (frame_iter + 0x72) * 4) +` 改成 `                        (frame_iter + WARP_PORTAL_FIRST_SPRITE) * 4) +`。
8. `src/spell/spellcin.c`，`fd2_animate_warp_out_collapse`：第 822 行 `    for (frame_iter = 5; frame_iter >= 0; frame_iter--) {` 改成 `    for (frame_iter = WARP_OUT_COLLAPSE_LAST_FRAME; frame_iter >= 0; frame_iter--) {`。
9. `src/spell/spellcin.c`，`fd2_cast_screen_wide_spell_with_fade`：第 1000 行 `    for (brightness = 0; (int)brightness < 0x40; brightness += 2) {` 改成 `    for (brightness = 0; (int)brightness < (int)VGA_DAC_LEVEL_COUNT; brightness += 2) {`。第 938 行註解不動。
10. `src/spell/spellcin.c`，`fd2_execute_special_attack_skill`：
    - 第 1055 行 `    uint32 target_figani_arr[30];` 改成 `    uint32 target_figani_arr[SPECIAL_ATTACK_FIGANI_SLOT_COUNT];`。
    - 第 1090 行與第 1250 行（兩行的內容都是 `palette_color_or_neg1 = 0xffffffff;`，縮排不同）的 `0xffffffff` 都換成 `RLE_PALETTE_OP_PASSTHROUGH`；換前 `grep -c "palette_color_or_neg1 = 0xffffffff;" src/spell/spellcin.c` 應得 2，換後 0。
    - 第 1097 行 `    for (i = 0; i < 0x1e; i++) {` 改成 `    for (i = 0; i < (int)SPECIAL_ATTACK_FIGANI_SLOT_COUNT; i++) {`。
    - 第 1207 行 `            max_hits = 8;` 改成 `            max_hits = SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH;`；第 1209 行 `            max_hits = 1;` 改成 `            max_hits = SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT;`。
    - 第 1224 行 `                palette_color_or_neg1 = 0x21;` 改成 `                palette_color_or_neg1 = HIT_FLASH_SILHOUETTE_COLOR;`。
    - 第 1223 行 `                fade_steps = 5;` 不動（保留字面）。第 1206 行的 `spell_id == 0x1c` 等法術編號不屬於本單位，不動。
11. `src/spell/spellcin.c`，`fd2_execute_summon_spell_cast`：
    - 第 1507 行 `                strobe_iter * -4 + 0x28,` 改成 `                strobe_iter * -4 + PALETTE_BLEND_FULL,`。
    - 第 1537 行 `    for (uVar3 = 0; (int32)uVar3 < 0x29; uVar3++) {` 改成 `    for (uVar3 = 0; (int32)uVar3 < (int)PALETTE_BLEND_FULL + 1; uVar3++) {`。
    - 第 1500 行的 `(strobe_iter & 1)` 不動（保留字面）。
12. tests/ 沒有引用這些字面值或新名稱，不用改（套用時以 `grep -rn "warp_portal_open_anim\|WARP_PORTAL_\|earthquake_shake_anim\|EARTHQUAKE_SLOW_SHAKE\|EARTHQUAKE_TREMOR\|aoe_scatter_anim\|AOE_SCATTER_\|special_attack_figani_slots\|SPECIAL_ATTACK_FIGANI\|special_attack_damage_steps\|SPECIAL_ATTACK_DAMAGE_STEPS" src tests` 確認只出現在上述位置、沒有撞名）。
13. 改完 build，依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」確認 FD2.EXE 不變；跳躍號性若有改變（例如 JL 變 JB），停下回報，不要自行改寫。

Ghidra 的五個 enum 由 `ghidra_apply.py` 依 header 建在 `/fd2/spell`；都沒有以 `/* enum X */` 註明的參數、欄位或全域，以放得下的最小大小建立即可。

### 手動

- 無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_execute_special_attack_skill:palette_color_or_neg1 | 0xffffffff | 2 | RLE_PALETTE_OP_PASSTHROUGH | 0002774a, 00027d76, 00027dd9 | fd2_step_figani_pose_animation 的 palette_op 初值與每個子畫格後的恢復值：原色 |
| expr:INT_ADD | 0x780 | 1 | 6 * SCREEN_PITCH | 000223dc, 000223e9-000223f3, 00022400 | 目的格在視窗第 0 列時把畫面起點少掉的 6 列加回 |
| expr:INT_SUB | 0xfffffff6 | 1 | AOE_SCATTER_RESCATTER_Y | 00021d6c-00021d85 | 散布精靈的 y 低於 −10 時重新散布 |
| expr:TRUNC | 0x8 | 1 | AOE_SCATTER_RISE_SPEED_COUNT | 00021e90-00021ea8, 00021d6c-00021d79 | 亂數 % 8 + 1 得每格上升 1～8 像素 |
| local:fd2_animate_warp_out_collapse:frame_iter | 0x5 | 1 | WARP_OUT_COLLAPSE_LAST_FRAME | 000225ab, 000225dd-000225eb, 00022634-00022637 | 畫格計數的起始值，與 0x225DD 的除數同一個量 |
| local:fd2_animate_warp_portal_open_at:frame_iter | 0xb | 1 | WARP_PORTAL_FRAME_COUNT | 00022482, 00022538-0002253c | 傳送門開啟動畫的畫格數；有號比較，計數是 int |
| local:fd2_animate_warp_teleport_char:iVar1 | 0x12 | 1 | TILE_SIZE - 6 | 000223e4, 000223e9-000223f5, 0002242d | 目的格在視窗第 0 列時從格頂端起複製的列數 |
| local:fd2_cast_earthquake_spell_with_screen_shake:iVar3 | 0x3 | 1 | EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT | 00021667-0002166f, 0002167e | 慢速抖動的畫格數，等於三個抖動參數陣列各自的項數；有號比較，寫 (int) 轉型 |
| local:fd2_cast_earthquake_spell_with_screen_shake:iVar3 | 0x4 | 1 | EARTHQUAKE_TREMOR_CYCLE | 00021757-00021765 | 快速抖動輪替的緩衝區指標陣列長度；有號取餘，寫 (int) 轉型 |
| local:fd2_cast_screen_wide_spell_with_fade:brightness_add | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 00024724, 00024742-00024748 | 加亮量的上限（不含）；有號比較，寫 (int) 轉型 |
| local:fd2_execute_special_attack_skill:fade_steps | 0x5 | 1 | 5 | 00027d02, 00027dcc, 00027e45 | 晃動位移表 6 項的最後一個索引，與 rest_anim_anicine 0x29784 同樣保留字面 |
| local:fd2_execute_special_attack_skill:loop_iter_or_mult | 0x1e | 1 | SPECIAL_ATTACK_FIGANI_SLOT_COUNT | 00027789-000277b3 | 目標 FIGANI 姿勢表堆疊陣列的項數；有號比較，寫 (int) 轉型 |
| local:fd2_execute_special_attack_skill:max_hits | 0x1 | 1 | SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT | 00027c6d-00027c77, 00027d2c-00027d39 | 淒煌斬以外的必殺技傷害一次扣完 |
| local:fd2_execute_special_attack_skill:max_hits | 0x8 | 1 | SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH | 00027c6d-00027c75, 00027c81, 00027d2c-00027d39 | 法術 0x1C 淒煌斬的傷害分 8 段扣 |
| local:fd2_execute_special_attack_skill:palette_color_or_neg1 | 0x21 | 1 | HIT_FLASH_SILHOUETTE_COLOR | 00027cf9-00027d0a, 00027dd9 | 撞擊畫格把目標畫成色盤索引 0x21 的剪影，沿用 rest_anim_anicine 的常數 |
| local:fd2_execute_summon_spell_cast:strobe_iter | 0x1 | 1 | 0x1 | 000283a5-000283b2 | 取閃爍計數的奇偶，在最後兩張精靈之間交替，保留字面 |
| local:fd2_execute_summon_spell_cast:strobe_iter | 0x28 | 1 | PALETTE_BLEND_FULL | 00028404-00028413 | 混合程度 = PALETTE_BLEND_FULL − 計數 × 4 |
| local:fd2_execute_summon_spell_cast:uVar3 | 0x28 | 1 | PALETTE_BLEND_FULL | 00028515, 0002854a-0002854e | 混合程度從 0 走到 PALETTE_BLEND_FULL（含）；src/ 照原版的 CMP 0x28／JLE 寫成 <= PALETTE_BLEND_FULL |
| m:stack[] | 0xbe | 1 | AOE_SCATTER_SPRITE_Y_END | 00021cd3-00021ce1 | 散布精靈 y 的繪製上界（不含）；有號比較，寫 (int) 轉型 |
| m:stack[] | 0x136 | 1 | AOE_SCATTER_SPRITE_X_END | 00021cc2-00021cd1 | 散布精靈 x 的繪製上界（不含）；有號比較，寫 (int) 轉型 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00021642:1 | sizeof(tile_sheet_header) | 圖塊庫的 6 byte 檔頭之後是第 0 個圖塊的像素 |
| D:000223cc:1 | 6 * WORK_AREA_PITCH | 從工作區中目的格頂端往上 6 列開始複製 |
| D:000223dc:1 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH | 畫面上戰場視窗左上角往上 6 列 |
| I:000223fa:1 | 6 * WORK_AREA_PITCH | 目的格在視窗第 0 列時把 0x223CC 減掉的 6 列加回；src/ 寫成 src_row = src_base，沒有字面值 |
| D:00022489:1 | WARP_PORTAL_FIRST_SPRITE | 傳送門開啟動畫第 0 畫格的精靈編號 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| D:00021642:1 | sizeof(tile_sheet_header) | 圖塊庫的 6 byte 檔頭之後是第 0 個圖塊的像素 |
| I:0002166c:1 | EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT | 慢速抖動的畫格數，等於三個抖動參數陣列各自的項數；有號比較，寫 (int) 轉型 |
| I:00021757:1 | EARTHQUAKE_TREMOR_CYCLE | 快速抖動輪替的緩衝區指標陣列長度；有號取餘，寫 (int) 轉型 |
| I:00021ccb:1 | AOE_SCATTER_SPRITE_X_END | 散布精靈 x 的繪製上界（不含）；有號比較，寫 (int) 轉型 |
| I:00021cdb:1 | AOE_SCATTER_SPRITE_Y_END | 散布精靈 y 的繪製上界（不含）；有號比較，寫 (int) 轉型 |
| I:00021d82:1 | AOE_SCATTER_RESCATTER_Y | 散布精靈的 y 低於 −10 時重新散布 |
| I:00021e97:1 | AOE_SCATTER_RISE_SPEED_COUNT | 亂數 % 8 + 1 得每格上升 1～8 像素 |
| D:000223cc:1 | 6 * WORK_AREA_PITCH | 從工作區中目的格頂端往上 6 列開始複製 |
| D:000223dc:1 | SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET - 6 * SCREEN_PITCH | 畫面上戰場視窗左上角往上 6 列 |
| I:000223f5:1 | TILE_SIZE - 6 | 目的格在視窗第 0 列時從格頂端起複製的列數 |
| I:000223fa:1 | 6 * WORK_AREA_PITCH | 目的格在視窗第 0 列時把 0x223CC 減掉的 6 列加回；src/ 寫成 src_row = src_base，沒有字面值 |
| I:00022400:1 | 6 * SCREEN_PITCH | 目的格在視窗第 0 列時把畫面起點少掉的 6 列加回 |
| D:00022489:1 | WARP_PORTAL_FIRST_SPRITE | 傳送門開啟動畫第 0 畫格的精靈編號 |
| I:00022539:1 | WARP_PORTAL_FRAME_COUNT | 傳送門開啟動畫的畫格數；有號比較，計數是 int |
| I:000225ab:1 | WARP_OUT_COLLAPSE_LAST_FRAME | 畫格計數的起始值，與 0x225DD 的除數同一個量 |
| I:00024745:1 | VGA_DAC_LEVEL_COUNT | 加亮量的上限（不含）；有號比較，寫 (int) 轉型 |
| I:0002774a:1 | RLE_PALETTE_OP_PASSTHROUGH | fd2_step_figani_pose_animation 的 palette_op 初值與每個子畫格後的恢復值：原色 |
| I:000277ab:1 | SPECIAL_ATTACK_FIGANI_SLOT_COUNT | 目標 FIGANI 姿勢表堆疊陣列的項數；有號比較，寫 (int) 轉型 |
| I:00027c77:1 | SPECIAL_ATTACK_DAMAGE_STEPS_DEFAULT | 淒煌斬以外的必殺技傷害一次扣完 |
| I:00027c81:1 | SPECIAL_ATTACK_DAMAGE_STEPS_BLEAK_RADIANCE_SLASH | 法術 0x1C 淒煌斬的傷害分 8 段扣 |
| I:00027d02:1 | 5 | 晃動位移表 6 項的最後一個索引，與 rest_anim_anicine 0x29784 同樣保留字面 |
| I:00027d0a:1 | HIT_FLASH_SILHOUETTE_COLOR | 撞擊畫格把目標畫成色盤索引 0x21 的剪影，沿用 rest_anim_anicine 的常數 |
| I:00027d76:1 | RLE_PALETTE_OP_PASSTHROUGH | fd2_step_figani_pose_animation 的 palette_op 初值與每個子畫格後的恢復值：原色 |
| I:000283aa:1 | 0x1 | 取閃爍計數的奇偶，在最後兩張精靈之間交替，保留字面 |
| I:00028404:1 | PALETTE_BLEND_FULL | 混合程度 = PALETTE_BLEND_FULL − 計數 × 4 |
| I:0002854b:1 | PALETTE_BLEND_FULL | 混合程度從 0 走到 PALETTE_BLEND_FULL（含）；src/ 照原版的 CMP 0x28／JLE 寫成 <= PALETTE_BLEND_FULL |
