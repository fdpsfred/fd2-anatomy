# rest_field_chend2
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/field/chend2.c`（第 20～30 章的章末處理函式）中沒有其他單位列為候選的 17 筆立即數。本單位沒有全域，也沒有 Ghidra 項目。17 筆分成五類：

**1. 兩個招募條件的回合門檻（新增兩個 enum，放在 `src/include/field.h`）。** 沿用 `consts_ch16_rule` 的 `enum ch16_mitti_recruit_rule`（`CH16_MITTI_RECRUIT_MAX_TURN`）的寫法：每個招募條件一個 enum，名稱是「章號 + 角色識別字 + RECRUIT + 門檻種類」，角色識別字取自 assets/proper_nouns.md（0x1C 達克塞 `DAKSE`、0x13 羅德曼 `RODMAN`，與 `CHAR_DAKSE`、`CHAR_RODMAN` 同一個識別字）。

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `CH20_DAKSE_RECRUIT_MAX_TURN` | 0xF（15） | fd2_chapter_20_end：0x23FFE `CMP dword ptr [0x53BEF],0xF`、0x24005 `JG 0x240C6`（有號）。`data_fd2_battle_turn_counter` 大於 15 就跳過第 0xE～0x10 段對話與招募角色 0x1C；不大於 15（含 15）才招募達克塞。是「不能超過」的上限，與 `CH16_MITTI_RECRUIT_MAX_TURN` 同義 |
| `CH23_RODMAN_RECRUIT_TURN_LIMIT` | 0xF（15） | fd2_chapter_23_end：0x248B5 `CMP dword ptr [0x53BEF],0xF`、0x248BC `JL 0x24902`（有號）。小於 15 時跳到 0x24902 顯示第 0xD 段對話、0x24929 `PUSH 0x13`／0x2492B CALL 招募羅德曼；不小於 15 時落到 0x248BE 顯示第 0xC 段、過場 0x48。是「必須小於」的界限，15 本身不成立，所以不叫 MAX_TURN |

兩個門檻的值相同但比較方向不同（第 20 章含 15、第 23 章不含 15），屬於兩個不同的劇情條件，分成兩個 enum；與 `ch16_mitti_recruit_rule` 一樣，enum 以「某章招募某人的規則」為範圍，該章其他無關的數值不會混進來。第 23 章的判斷只在蜜蒂不在名冊時到達（0x24842 JZ），這一點寫在常數的註解。

**2. 色盤加亮與減亮迴圈（沿用 `rest_gfx_palette` 已套用的 `enum vga_dac`）。**

- fd2_chapter_23_end 0x24A39、fd2_chapter_29_end 0x256FE 的 0x40：加亮迴圈的上界，亮度增量 EBX 從 0 起（0x24A18、0x256DF `XOR EBX,EBX`）、每圈加 2（0x24A36）或加 1（0x256FD），`CMP EBX,0x40`／`JL`（有號）。是 6 bit 分量的級數，寫 `VGA_DAC_LEVEL_COUNT`，與 `rest_gfx_palette` 交給本單位的要求一致。比較是有號的：fd2_chapter_23_end 的迴圈變數 `brightness` 是 `int`，src/ 寫 `(int)VGA_DAC_LEVEL_COUNT`（轉型不改變指令，標明比較是有號的）；fd2_chapter_29_end 的迴圈變數 `brightness` 是 `int`，直接寫 `VGA_DAC_LEVEL_COUNT`。
- fd2_chapter_29_end 0x25724、fd2_chapter_30_end 0x258BE 的 0x3E：減亮迴圈的起始亮度增量，`MOV EBX,0x3E` 後每圈 `DEC EBX`、`TEST EBX,EBX`／`JGE`（0x25745-0x25748、0x258DF-0x258E2），亮度增量 0x3E～0 共 63 步。第 29 章的加亮迴圈最後一步已用 0x3F（`VGA_DAC_COMPONENT_MAX`）寫過色盤（0x256FD-0x25701 的上界 0x40 不含），減亮從下一階開始，寫成 `VGA_DAC_COMPONENT_MAX - 1`，與 `rest_anim_aniui` 對 fd2_animate_palette_flash_pulse_white 同形迴圈（0x35E96）的寫法相同。第 30 章的迴圈形狀相同；它之前的色盤是否已是全白，本單位沒有讀前面呼叫的函式，是推論，但起點同樣是「分量上限的前一階」，寫法一致。兩個函式的迴圈變數 `brightness` 都是 `int`，`brightness >= 0` 是有號比較，編成與原版相同的 `TEST EBX,EBX`／`JGE`，初值不需要轉型。

**3. 第 26 章的對話頁基底 5 與 8（保留字面）。** fd2_chapter_26_end 0x24F30-0x24F3C 讀 `data_fd2_field_map_tile_event_consumed_flags_ptr` 指向的緩衝區 +0xC 的 byte、`ADD EAX,5` 後推入成為 fd2_display_dialog_scene 的頁編號；0x24FB1-0x24FBD 同樣讀 +0xC 後 `ADD EAX,8`。5 與 8 是章節文字的頁編號，`param_fd2_display_dialog_scene_1` 已決定各章頁編號保留字面，這裡的基底同樣是頁編號，保留字面 5、8。

**4. 收集道具的範圍與件數（退回 `consts_item_id`）。** fd2_chapter_21_end 的兩個迴圈都以道具編號 0xD1（黃金徽章 `GOLD_BADGE`）起（0x2418A、0x241D6 `MOV byte ptr [ESP+0x54],0xD1`），以 `CMP EAX,0xD7`／`JGE` 結束（0x2419A-0x2419F、0x241E6-0x241EB），範圍是 0xD1～0xD6（火之眼 `FIRE_EYE`）；計數 EBX 在 0x2413B 清 0、每次 fd2_find_inventory_slot_with_item 回傳不是 −1 就加 1（0x241C5-0x241CA），0x241CD `CMP EBX,0x6`／0x241D0 JNZ。6 等於這個範圍的道具數。這四筆都是道具編號或由道具編號範圍導出的數，src/include/ 還沒有道具編號的列舉；單位清單的 `consts_item_id`（道具編號的常數，收其他單位退回的同類常數）負責定義 `ITEM_GOLD_BADGE`、`ITEM_FIRE_EYE` 等名稱，所以退回給它，不在本單位另訂一套。建議寫法見「交出的事項」。

**5. 兩個搜尋函式的「找不到」回傳值 −1（退回定義回傳值的單位）。** 依 `rest_battle_btl_aisc` 把 fd2_find_equipped_item_by_kind 的哨兵退回 `rest_battle_battle` 的做法，呼叫端的比較交給定義該回傳值的函式所在的單位，由它統一命名：

- fd2_find_inventory_slot_with_item（`src/ui_menu/status.c`，回傳 −1 在 0x318A3）：本單位的 0x241C5、0x24211 `CMP EAX,-0x1`／JZ 退回 `rest_ui_menu_status`。
- fd2_any_char_has_item（`src/util/misc.c`，回傳 −1 在 0x24B45）：本單位的 0x247C6、0x2518E `CMP EAX,-0x1`／JZ 退回 `rest_util_misc`。

## 型別、長度、邊界與依據

- 兩處比較在原版都是有號跳躍（0x24005 JG、0x248BC JL），src/ 的常數都寫成 `(int)常數`；這個 `(int)` 不影響指令（src_conventions.md「enum 常數在三種用法要寫成 `(int)常數`」）。第 20 章寫成 `<= (int)CH20_DAKSE_RECRUIT_MAX_TURN`：原版比較的常數就是上限本身（0x23FFE `CMP ...,0xF`、0x24005 `JG`），寫成 `< 上限 + 1` 會編成 `CMP ...,0x10`／`JGE`（original_compiler.md「原版的指令對應的寫法」）。
- 邊界：第 20 章回合數 ≤ 15 招募（15 成立）；第 23 章回合數 < 15 招募（15 不成立）。`data_fd2_battle_turn_counter` 是 `int32`，以 dword 有號比較（0x23FFE、0x248B5 都是 `CMP dword ptr`）；第 20 章的 src/ 另寫了不影響指令的 `(int32)` 轉型，第 23 章沒有轉型。
- 加亮迴圈：0x24A3C、0x25701 是有號 JL（`CMP EBX,0x40`），迴圈變數 `brightness` 是 `int`，src/ 的上限寫成 `VGA_DAC_LEVEL_COUNT`：第 23 章是 `brightness < (int)VGA_DAC_LEVEL_COUNT`，第 29 章是 `brightness < VGA_DAC_LEVEL_COUNT`；與有號數比大小，`(int)` 加不加指令都相同。第 23 章每圈加 2，亮度增量 0、2、…、0x3E 共 32 步；第 29 章每圈加 1，0～0x3F 共 64 步。減亮迴圈：0x3E～0（含）共 63 步。
- 沒有任何儲存位置以這兩個新 enum 取值（回合數是數量），不加 `/* enum */` 註明；Ghidra 端由腳本把 `ch20_dakse_recruit_rule`、`ch23_rodman_recruit_rule` 建在 `/fd2/field`，大小取放得下的最小值。
- 本單位沒有 src/ 全域（`data_fd2_battle_turn_counter` 屬於 `object2_00053a81`），所以沒有「全域型別」一節。

## 後續事項

本單位的 followups.tsv 是空的。已 commit 與同批的設計紀錄的「## 交出的事項」中指名本單位的有三項：

1. `rest_gfx_palette`（「給 … `rest_field_chend2`（I:00024a39:1、I:000256fe:1，0x24A39、0x256FE）」）：成立。兩筆都是加亮迴圈的上界 0x40（0x24A39-0x24A3C、0x256FE-0x25701 有號 JL），寫 `VGA_DAC_LEVEL_COUNT`，src/ 加 `(int)` 轉型。依據：00024a39, 00024a3c, 000256fe, 00025701
2. `object2_000521b3`（「給 rest_field_chend1、rest_field_chend2」，位址 0x244C5-0x244F1）：屬實，例如 fd2_chapter_21_end 0x2410A-0x2413A 以三組 `MOV ECX,0x6`／`MOVSD.REP`／`MOVSB` 把 0x52228、0x52241、0x5225A 三張 25 byte 的表整段複製到堆疊，src/ 寫成逐 byte 迴圈（chend2.c 第 202-206 行）。這是逐函式改寫的寫法問題，不涉及本單位的常數，本單位不處理；該紀錄已把它交給逐函式改寫。依據：0002410a-0002413a
3. `param_memset`（「給 rest_field_chend2」，位址 0x245E8、0x25308）：fd2_chapter_22_end、fd2_chapter_27_end 函式標頭說 0xFF 閃屏是 white-screen flash，色盤第 0xFF 格的顏色沒有證據。這是函式標頭的文字，本單位依 `rest_gfx_palette` 的做法不動函式標頭（Ghidra 的 plate 因此不變），轉交逐函式改寫（見「交出的事項」）。依據：000245e8, 00025308

`object2_00053a81` 把 I:00023ffe:1、I:000248b5:1 指派給本單位（章末劇情指定的回合數），已由本單位認領（「## 設計」第 1 項）。

## 重大翻案

- `src/field/chend2.c` 的 fd2_chapter_30_end 函式標頭說結尾是「64 步」的色盤淡入，實際是 63 步：亮度增量從 0x3E 遞減到 0（含）。依據：000258be, 000258df-000258e2
- `src/field/chend2.c` 的 fd2_chapter_21_end 函式標頭說它數「隊伍持有六件收集道具中的幾件」，實際數的是「(道具, 角色) 的命中次數」：對每個道具編號 0xD1～0xD6、每個角色槽 0～15 各呼叫一次 fd2_find_inventory_slot_with_item，找得到就加 1，所以兩個角色各持有同一件道具也會算兩次；只有在每件道具全遊戲只有一件時，「等於 6」才等於「六件都持有」（這一點本單位沒有查證，是推論）。依據：000241a1-000241cb, 000241cd-000241d0

## 交出的事項

- 給 `consts_item_id`：本單位退回 I:0002418a:1、I:000241d6:1（0x2418A、0x241D6，道具編號 0xD1 黃金徽章，迴圈起點）、I:0002419a:1、I:000241e6:1（0x2419A、0x241E6，`CMP EAX,0xD7`／JGE，範圍 0xD1～0xD6 的上界、不含）與 I:000241cd:1（0x241CD `CMP EBX,0x6`，範圍內的道具數）。本單位讀過這五處的 asm，建議寫法：起點 `ITEM_GOLD_BADGE`，上界 `ITEM_FIRE_EYE + 1`，件數 `ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1`，讓三者隨同一組名稱一起表達「黃金徽章到火之眼」；src/ 的位置是 `src/field/chend2.c` fd2_chapter_21_end 的兩個 `for (item_id = 0xD1; item_id < 0xD7; item_id++)` 與 `if (collected == 6)`。`item_id` 是 `uint8`（0x24195 `MOVZX`），比較是有號 JGE（0x2419F、0x241EB）、`collected` 是 `int` 的 JNZ，換成 enum 常數時的寫法由該單位決定。
- 給 `rest_ui_menu_status`：本單位退回 I:000241c5:1、I:00024211:1（fd2_chapter_21_end 0x241C5、0x24211 `CMP EAX,-0x1`／JZ），是 fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1；該單位的候選 I:000318a3:1（0x318A3，函式內寫出 −1）是同一個值，請一起命名。src/ 的位置是 `src/field/chend2.c` 第 217、227 行的 `!= -1`。同樣的比較還在 `rest_ui_menu_promote`（I:0003181e:1、I:0003183c:1）、`rest_field_chevt2`（I:00035705:1）、`rest_util_misc`（I:00024b38:1），這些是依第 1 階段說明列出，本單位沒有讀它們的 asm。
- 給 `rest_util_misc`：本單位退回 I:000247c6:1、I:0002518e:1（fd2_chapter_23_end 0x247C6、fd2_chapter_27_end 0x2518E `CMP EAX,-0x1`／JZ），是 fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1；該單位的候選 I:00024b45:1（0x24B45）是同一個值，請一起命名。src/ 的位置是 `src/field/chend2.c` 第 406 行的 `== -1` 與第 748 行的 `!= -1`。同樣的比較還在 `rest_field_chinit`（I:00033b47:1），依第 1 階段說明列出，本單位沒有讀它的 asm。
- 給逐函式改寫：（1）fd2_chapter_30_end 的函式標頭「64-step palette fade-in」改成 63 步（0x258BE、0x258DF-0x258E2）；fd2_chapter_29_end 的標頭把加亮到全白的迴圈稱為「palette fade-out」，改寫時可改成「brighten to white」（0x256DF-0x25701，fd2_set_vga_palette_range_with_add 是加亮）。（2）fd2_chapter_21_end 的標頭改成數「(道具, 角色) 的命中次數」（0x241A1-0x241CB）。（3）`param_memset` 交出的 fd2_chapter_22_end、fd2_chapter_27_end 標頭中「white-screen flash」的說法（0x245E8、0x25308），改寫時改成只寫用途或以資料證實色盤第 0xFF 格的顏色。（4）fd2_chapter_26_end 的標頭說 +0xC 的 byte 是「打開了幾個箱子、值 0..4」，本單位只看到一個寫入者 0x357DB `MOV byte ptr [EAX+0xC],0x1`（渥德加入事件），而頁 7 是固定頁、若值可到 2 則 `+5` 會與它重疊；本單位沒有搜尋全部寫入者，改寫時查證後改正標頭（0x24F30-0x24F3C、0x24FB1-0x24FBD、0x357DB）。

## 套用

src/ 的修改只有新增兩個 enum、把字面值換成同值的常數（加轉型），不改任何運算；FD2.EXE 預期逐 byte 不變，以關卡判定。函式標頭與其他註解一律不動。本單位沒有前置單位（`VGA_DAC_LEVEL_COUNT`、`VGA_DAC_COMPONENT_MAX` 在 HEAD 的 `src/include/gfx.h` 已存在）。

1. `src/include/field.h`：在 HEAD 的這一行

```c
/* Buffer pointed to by data_fd2_field_map_tile_event_consumed_flags_ptr:
```

   之前插入下列整段（只有本單位使用；檔中已有就確認逐字相同後跳過，不同就停下回報 blocked）：

```c
/* Condition fd2_chapter_20_end checks before 達克塞 joins the party. */
enum ch20_dakse_recruit_rule {
    CH20_DAKSE_RECRUIT_MAX_TURN = 0xF /* 15: data_fd2_battle_turn_counter must not exceed this */
};

/* Condition fd2_chapter_23_end checks before 羅德曼 joins the party (reached
 * only when 蜜蒂 is not in the roster). */
enum ch23_rodman_recruit_rule {
    CH23_RODMAN_RECRUIT_TURN_LIMIT = 0xF /* 15: data_fd2_battle_turn_counter must be below this */
};

```

2. `src/field/chend2.c`（只改下列程式碼行；每一項以寫出的原文定位，原文找不到或出現次數與寫明的不同就停下回報 blocked）：
   - fd2_chapter_20_end（出現 1 次）：`    if ((int32)data_fd2_battle_turn_counter < 0x10) {` 改成 `    if ((int32)data_fd2_battle_turn_counter < (int)CH20_DAKSE_RECRUIT_MAX_TURN + 1) {`。
   - fd2_chapter_23_end（出現 1 次）：`    } else if ((int32)data_fd2_battle_turn_counter < 0xF) {` 改成 `    } else if ((int32)data_fd2_battle_turn_counter < (int)CH23_RODMAN_RECRUIT_TURN_LIMIT) {`。
   - fd2_chapter_23_end（出現 1 次）：`    for (v = 0; (int32)v < 0x40; v += 2) {` 改成 `    for (v = 0; (int32)v < (int)VGA_DAC_LEVEL_COUNT; v += 2) {`。
   - fd2_chapter_29_end（出現 1 次）：`    for (v = 0; (int32)v < 0x40; v++) {` 改成 `    for (v = 0; (int32)v < (int)VGA_DAC_LEVEL_COUNT; v++) {`。
   - fd2_chapter_29_end 與 fd2_chapter_30_end（共出現 2 次，兩處都改）：`    for (v = 0x3E; -1 < (int32)v; v--) {` 改成 `    for (v = VGA_DAC_COMPONENT_MAX - 1; -1 < (int32)v; v--) {`。
   - 不動：fd2_chapter_21_end 的 `0xD1`、`0xD7`、`== 6`、`!= -1`（退回 `consts_item_id`、`rest_ui_menu_status`），fd2_chapter_23_end 第 406 行與 fd2_chapter_27_end 第 748 行的 `-1`（退回 `rest_util_misc`），fd2_chapter_26_end 的 `+ 5`、`+ 8`（保留字面）。
3. tests/ 與其他 .c 沒有要改的地方（新增的常數只用在上列各行；沒有改名）。

### 手動

- 無（兩個新 enum 由腳本依 header 建立在 `/fd2/field`；沒有全域、標籤、參數或欄位的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| local:fd2_chapter_21_end:var_14 | 0xd1 | 2 | - | 0002418a, 000241b6-000241bd, 000241d6, 00024202-00024209 | → consts_item_id：道具編號 0xD1 黃金徽章（GOLD_BADGE），收集道具範圍的起點；道具編號的列舉由該單位定義 |
| local:fd2_chapter_21_end:var_14 | 0xd7 | 2 | - | 0002419a-0002419f, 000241e6-000241eb | → consts_item_id：收集道具範圍 0xD1～0xD6（火之眼 FIRE_EYE）的上界（不含），由道具編號導出；建議 ITEM_FIRE_EYE + 1 |
| m:g:data_fd2_battle_turn_counter | 0xf | 2 | CH20_DAKSE_RECRUIT_MAX_TURN | 00023ffe, 00024005 | 第 20 章招募達克塞的回合上限（含 15），有號比較，src/ 寫 <= (int)CH20_DAKSE_RECRUIT_MAX_TURN，與原版 0x23FFE 比較的常數 0xF、0x24005 的 JG 相同；I:000248b5:1 見個別決定 |
| ret:fd2_any_char_has_item | 0xffffffff | 2 | - | 000247c6-000247c9, 0002518e-00025191 | → rest_util_misc：fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，由定義這個回傳值（0x24B45）的函式所在單位命名 |
| ret:fd2_find_inventory_slot_with_item | 0xffffffff | 2 | - | 000241c5-000241c8, 00024211-00024214 | → rest_ui_menu_status：fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1，由定義這個回傳值（0x318A3）的函式所在單位命名 |
| local:fd2_chapter_21_end:iVar2 | 0x6 | 1 | - | 0002413b, 000241ca, 000241cd-000241d0 | → consts_item_id：收集道具範圍 0xD1～0xD6 的道具數，由道具編號範圍導出；建議 ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1 |
| local:fd2_chapter_23_end:brightness_add | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 00024a18-00024a1c, 00024a36-00024a3c | 加亮迴圈的上界：分量級數；有號比較，src/ 寫 (int)VGA_DAC_LEVEL_COUNT |
| local:fd2_chapter_29_end:uVar2 | 0x3e | 1 | VGA_DAC_COMPONENT_MAX - 1 | 00025724, 00025745-00025748 | 減亮起點：加亮最後一步已寫過分量上限，從前一階開始 |
| local:fd2_chapter_29_end:uVar2 | 0x40 | 1 | VGA_DAC_LEVEL_COUNT | 000256df, 000256fd-00025701 | 加亮迴圈的上界：分量級數；有號比較，迴圈變數 brightness 是 int |
| local:fd2_chapter_30_end:brightness_add | 0x3e | 1 | VGA_DAC_COMPONENT_MAX - 1 | 000258be, 000258df-000258e2 | 減亮起點：分量上限的前一階，與第 29 章同形 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x5 | 1 | 5 | 00024f35-00024f3c | 章節文字的頁編號基底，頁編號保留字面 |
| m:b:m:g:data_fd2_field_map_tile_event_consumed_flags_ptr+0x0[] | 0x8 | 1 | 8 | 00024fb6-00024fbd | 章節文字的頁編號基底，頁編號保留字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000248b5:1 | CH23_RODMAN_RECRUIT_TURN_LIMIT | 第 23 章招募羅德曼的回合界限（小於 15 才成立，0x248BC JL 0x24902），與第 20 章的含 15 上限方向不同；有號比較，src/ 寫 (int)CH23_RODMAN_RECRUIT_TURN_LIMIT |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00023ffe:1 | CH20_DAKSE_RECRUIT_MAX_TURN | 第 20 章招募達克塞的回合上限（含 15），有號比較，src/ 寫 <= (int)CH20_DAKSE_RECRUIT_MAX_TURN，與原版 0x23FFE 比較的常數 0xF、0x24005 的 JG 相同；I:000248b5:1 見個別決定 |
| I:0002418a:1 | - | → consts_item_id：道具編號 0xD1 黃金徽章（GOLD_BADGE），收集道具範圍的起點；道具編號的列舉由該單位定義 |
| I:0002419a:1 | - | → consts_item_id：收集道具範圍 0xD1～0xD6（火之眼 FIRE_EYE）的上界（不含），由道具編號導出；建議 ITEM_FIRE_EYE + 1 |
| I:000241c5:1 | - | → rest_ui_menu_status：fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1，由定義這個回傳值（0x318A3）的函式所在單位命名 |
| I:000241cd:1 | - | → consts_item_id：收集道具範圍 0xD1～0xD6 的道具數，由道具編號範圍導出；建議 ITEM_FIRE_EYE - ITEM_GOLD_BADGE + 1 |
| I:000241d6:1 | - | → consts_item_id：道具編號 0xD1 黃金徽章（GOLD_BADGE），收集道具範圍的起點；道具編號的列舉由該單位定義 |
| I:000241e6:1 | - | → consts_item_id：收集道具範圍 0xD1～0xD6（火之眼 FIRE_EYE）的上界（不含），由道具編號導出；建議 ITEM_FIRE_EYE + 1 |
| I:00024211:1 | - | → rest_ui_menu_status：fd2_find_inventory_slot_with_item「背包中找不到該道具」的回傳值 −1，由定義這個回傳值（0x318A3）的函式所在單位命名 |
| I:000247c6:1 | - | → rest_util_misc：fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，由定義這個回傳值（0x24B45）的函式所在單位命名 |
| I:000248b5:1 | CH23_RODMAN_RECRUIT_TURN_LIMIT | 第 23 章招募羅德曼的回合界限（小於 15 才成立，0x248BC JL 0x24902），與第 20 章的含 15 上限方向不同；有號比較，src/ 寫 (int)CH23_RODMAN_RECRUIT_TURN_LIMIT |
| I:00024a39:1 | VGA_DAC_LEVEL_COUNT | 加亮迴圈的上界：分量級數；有號比較，src/ 寫 (int)VGA_DAC_LEVEL_COUNT |
| I:00024f39:1 | 5 | 章節文字的頁編號基底，頁編號保留字面 |
| I:00024fba:1 | 8 | 章節文字的頁編號基底，頁編號保留字面 |
| I:0002518e:1 | - | → rest_util_misc：fd2_any_char_has_item「沒有角色持有該道具」的回傳值 −1，由定義這個回傳值（0x24B45）的函式所在單位命名 |
| I:000256fe:1 | VGA_DAC_LEVEL_COUNT | 加亮迴圈的上界：分量級數；有號比較，迴圈變數 brightness 是 int |
| I:00025724:1 | VGA_DAC_COMPONENT_MAX - 1 | 減亮起點：加亮最後一步已寫過分量上限，從前一階開始 |
| I:000258be:1 | VGA_DAC_COMPONENT_MAX - 1 | 減亮起點：分量上限的前一階，與第 29 章同形 |
