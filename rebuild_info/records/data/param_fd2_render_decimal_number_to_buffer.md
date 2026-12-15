# param_fd2_render_decimal_number_to_buffer
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_render_decimal_number_to_buffer(uint32 dst, uint32 dst_pitch, int32 value, uint32 digit_set, int32 digit_count)`（0x187D6）把 `value` 以 `digit_count` 位十進位數字畫到 `dst`：每一位畫 UI 精靈表 `data_fd2_ui_anim_sprite_sheet_ptr`（[0x53A81]）中 `digit_set` 加該位數字的精靈（0x1885E-0x18879），3 位數溢位畫 `digit_set + 10`（0x1880F-0x18822），2 位數溢位畫固定的 0x5D（0x18838）。`value` 與 `digit_count` 是有號的：0x187FB-0x187FD `TEST EAX,EAX`／`JGE` 把負的 `value` 歸 0，0x18808-0x1880D、0x18833-0x18836 以 `JLE` 比較 `value`，0x18882-0x18886 `CMP EBX,[ESP+0x40]`／`JL` 以 `digit_count` 為迴圈上限。本單位的候選分成四類：

1. **第 4 個參數：數字精靈的基底索引 0x2A、0x1F、0x77（42 筆）與函式內的 +10（1 筆）**。這些都是 UI 精靈表 [0x53A81] 的精靈索引：0x18862 `ADD EAX,[ESP+0x3C]` 把第 4 個參數加到 ASCII 數字上，0x18866 減 0x30，0x1886A 推入 [0x53A81] 當精靈表，結果以精靈索引傳給 `fd2_blit_indexed_sprite_rle`（0x18879）。三組基底各佔 11 張精靈（'0'～'9' 與 3 位數溢位圖），+10 就是這個版面中溢位圖相對基底的位置。全部 43 筆成員的第 1 階段說明都是「數字 0 圖示在 UI 精靈表中的基底索引」（或其 +10 的版面距離），逐筆讀過推入位置（見「## 決定」的依據），沒有不同義的成員。精靈表索引已由 `consts_ui_sprite_index` 為每張精靈表統一命名（`param_fd2_blit_indexed_sprite_rle`、`param_fd2_blit_sheet_sprite_at_offset`、`object2_00053a81` 都把同一張表的索引退回那裡），所以這 43 筆整組退回 `consts_ui_sprite_index`，本單位不另取名。
2. **第 1 個參數：VGA 畫面上的起點（4 筆）**。0xA726B = 0xA0000 + 91 × 0x140 + 171，是回合數字在畫面上的位置（0x104E9／0x1A668 推入回合數 [0x53BEF]，0x104F4／0x1A673 推入位址，0x104EF／0x1A66E 推入列距 0x140）；0xA7BD0 = 0xA0000 + 99 × 0x140 + 16，是金錢數字在畫面上的位置（0x2E409／0x307C8 推入金錢 [0x53BF3]，0x2E40F／0x307CE 推入列距 0x140）。依「畫面位址」規則寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，與 `param_fd2_dialog_sprite_blit_normal` 的 0xA76C5（金錢面板）、`object2_00053a81` 的快照位移 `PIXEL_ADDR(0, SCREEN_PITCH, 16, 99)` 一致；座標只在這兩個位置使用，不另取名。
3. **第 5 個參數：金錢的顯示位數 8（5 筆）**。金錢 [0x53BF3] 每次都以 8 位數顯示：`fd2_run_chapter_intro_menu_main`（0x2E405、0x2E43A）、`fd2_run_chapter_intro_menu_typeC`（0x307C4、0x307F9）、`fd2_run_revive_menu_main`（0x30FCA），以及不在候選中、`fd2_render_party_status_overview_content` 的 0x1B4F0（0x1B4F4 推入 [0x53BF3]）。`fd2_animate_money_increment`／`fd2_animate_money_decrement` 也以 8 位數處理同一個金錢數字（0x2D548、0x2D578、0x2D58C、0x2D5D9 等）。這是「金錢在畫面上顯示幾位數」這一條遊戲規則，新增 enum 常數 `GOLD_DISPLAY_DIGITS = 8`，放在宣告 `data_fd2_shared_party_total_gold` 的 `src/include/ui_menu.h`。
4. **0x18840 的 0x30（1 筆）**：`ADD BL,0x30` 把位數變成字元 '0' + 位數，寫進格式範本 "%0.5d" 的第 3 byte（0x18843），是字元碼。src/ 已寫成字元字面 `'0' + digit_count`，保留。

## 型別、長度、邊界與依據

- `GOLD_DISPLAY_DIGITS`：enum 常數，值 8，屬於新的 `enum gold_display`。以 `PUSH 8`（0x2E405 等）傳給 `int32 digit_count`；函式內 0x18801、0x1882C 以 `CMP [ESP+0x40],3`／`2` 比較相等，0x18882 以 `CMP EBX,[ESP+0x40]`、`JL` 比較迴圈，常數本身不出現在有號比較中，呼叫端不需轉型。
- `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91)` 與 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99)` 的引數全是常數，編譯期摺成 0xA726B、0xA7BD0，`PUSH imm32`（0x104F4、0x1A673、0x2E414、0x307D3）不變。
- 本單位沒有全域，也沒有 struct。

## 後續事項

無（followups.tsv 沒有線索；其他紀錄「## 交出的事項」中提到本單位的只有 `param_fd2_dialog_sprite_blit_normal` 說明 0xA7BD0（0x2E414）由本單位持有，已在本設計決定為 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99)`；`param_fd2_blit_sheet_sprite_at_offset` 提到數字精靈基底 0x2A、0x77（0x185E0、0x180FD、0x18101、0x2DEDA、0x30B54）是 UI 精靈表的索引，與本設計整組退回 `consts_ui_sprite_index` 的結論一致）。

## 重大翻案

- src/ 有幾處註解把第 4 個參數 0x1F／0x2A／0x77 當成「顏色」（`fd2_render_number_white_when_full` 的 "digit color"、`fd2_render_signed_modifier_with_icon` 的 "color 0x1F"、`fd2_render_promote_members_grid` 的 "orange colour 0x77"），參數也叫 `color`；其實它是 UI 精靈表中一組數字精靈的起始索引，函式把它加上數字後當精靈索引畫出（0x18862-0x18879），不是色盤索引。

## 交出的事項

- 給 `consts_ui_sprite_index`：本單位退回的 43 筆 UI 精靈表 [0x53A81] 索引——數字精靈組的基底 0x2A（27 筆）、0x1F（10 筆）、0x77（5 筆），以及 `fd2_render_decimal_number_to_buffer` 0x18813 的 +10（3 位數溢位圖相對基底的位置；三組各佔 11 張：0x1F～0x29、0x2A～0x34、0x77～0x81）。命名時一併把上一節所列 src/ 註解與參數名 `color` 改成精靈索引的說法（0x18767／0x18776 `fd2_render_number_white_when_full`、0x1AF02 `fd2_render_signed_modifier_with_icon`、0x30B54 `fd2_render_promote_members_grid`、0x180FD-0x18178 `fd2_render_full_char_stat_panel` 的 `color`／`dx_color`）。同函式 0x18838 的 0x5D（2 位數溢位圖）已由 `param_fd2_blit_indexed_sprite_rle` 退回同一單位。
- 給 `rest_anim_aniui`：`fd2_animate_money_increment`／`fd2_animate_money_decrement` 處理金錢位數的迴圈上限 8（例如 0x2D548、0x2D578、0x2D58C、0x2D5D9，以及 increment 中對應的位置）與本單位的 `GOLD_DISPLAY_DIGITS` 同義，請沿用；迴圈變數是 `int32`、原版是有號跳躍（`JL`／`JGE`）時要寫成 `(int)GOLD_DISPLAY_DIGITS`。

## 套用

1. `src/include/ui_menu.h`：在第 6 行的說明註解之後、`/* ---- globals ---- */` 之前加入：

   ```c
   /* Party gold is always shown as GOLD_DISPLAY_DIGITS zero-padded decimal
    * digits: the digit-count argument of fd2_render_decimal_number_to_buffer
    * wherever data_fd2_shared_party_total_gold is drawn, and the digit count
    * of the rolling gold counter animation. */
   enum gold_display {
       GOLD_DISPLAY_DIGITS = 8    /* digits of the gold display */
   };
   ```

2. `src/ui_menu/chintro.c`：
   - `fd2_run_chapter_intro_menu_main`（第 148 行）與 `fd2_run_chapter_intro_menu_typeC`（第 458 行）的 `fd2_render_decimal_number_to_buffer(0xa7bd0, SCREEN_PITCH,` 中 `0xa7bd0` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99)`。
   - 第 149、155、459、465 行 `data_fd2_shared_party_total_gold, 0x1f, 8);` 的 `8` 改成 `GOLD_DISPLAY_DIGITS`（`0x1f` 不改，由 `consts_ui_sprite_index` 處理）。
3. `src/ui_menu/promote.c`：`fd2_run_revive_menu_main` 第 1041 行 `data_fd2_shared_party_total_gold, 0x1f, 8);` 的 `8` 改成 `GOLD_DISPLAY_DIGITS`。
4. `src/gfx/rndstat.c`：`fd2_render_party_status_overview_content` 第 977 行 `data_fd2_shared_party_total_gold, 0x1f, 8);` 的 `8` 改成 `GOLD_DISPLAY_DIGITS`。
5. `src/battle/btl_turn.c` 第 584 行與 `src/life/main.c` 第 480 行 `0xA726B, SCREEN_PITCH, data_fd2_battle_turn_counter, 0x2A, 3);` 的 `0xA726B` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91)`（`0x2A` 不改）。
6. 0x18840 的 `'0' + digit_count`（`src/gfx/rndstat.c` 第 665 行）維持原樣。
7. tests/ 沒有引用這些字面值，不必改。預期 FD2.EXE 不變（關卡 identical）。

### 手動

- Ghidra：在 `/fd2/ui_menu` 建立 enum `gold_display`（大小 4，成員 `GOLD_DISPLAY_DIGITS` = 8）；若 ghidra_apply.py 已依 header 建立則略過。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_render_decimal_number_to_buffer#3 | 0x2a | 27 | - | 00018862, 00018866, 0001886a, 00018879, 000104e7, 0001cf89, 000180fd, 00018767 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| param:fd2_render_decimal_number_to_buffer#3 | 0x1f | 10 | - | 00018862, 00018879, 00018776, 00018d04, 0001af02, 0001b4f2, 0002e407, 00031eab | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| param:fd2_render_decimal_number_to_buffer#3 | 0x77 | 5 | - | 00018862, 00018879, 00018101, 0002deda, 00030b54 | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| param:fd2_render_decimal_number_to_buffer#4 | 0x8 | 5 | GOLD_DISPLAY_DIGITS | 0002e405, 0002e409, 0002e43a, 000307c4, 000307f9, 00030fca, 00030fce | 金錢 [0x53BF3] 的顯示位數 |
| param:fd2_render_decimal_number_to_buffer#0 | 0xa726b | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91) | 000104e9, 000104f4, 0001a668, 0001a673 | 回合數字在 VGA 畫面第 91 列第 171 欄 |
| param:fd2_render_decimal_number_to_buffer#0 | 0xa7bd0 | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99) | 0002e409, 0002e414, 000307c8, 000307d3 | 金錢數字在 VGA 畫面第 99 列第 16 欄 |
| param:fd2_render_decimal_number_to_buffer#3 | 0xa | 1 | - | 0001880f, 00018813, 00018822 | → consts_ui_sprite_index：數字精靈組中 3 位數溢位圖相對基底的位置（精靈表版面） |
| param:fd2_render_decimal_number_to_buffer#4 | 0x30 | 1 | '0' | 0001883c, 00018840, 00018843 | 字元 '0'，src/ 已寫成字元字面 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001b4f0:0 | GOLD_DISPLAY_DIGITS | 不在候選中：`fd2_render_party_status_overview_content` 畫金錢 [0x53BF3]（0x1B4F4）的位數 8，與金錢的其他顯示同義 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000104e7:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:000104f4:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91) | 回合數字在 VGA 畫面第 91 列第 171 欄 |
| I:00010558:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:000180a0:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:000180bd:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:000180da:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:000180fd:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018101:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| I:0001812a:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001812e:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| I:00018151:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018174:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018178:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| I:000185e0:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001861a:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018645:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018694:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018767:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:00018776:1 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:00018813:1 | - | → consts_ui_sprite_index：數字精靈組中 3 位數溢位圖相對基底的位置（精靈表版面） |
| I:00018840:1 | '0' | 字元 '0'，src/ 已寫成字元字面 |
| I:00018d04:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:0001a666:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001a673:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 171, 91) | 回合數字在 VGA 畫面第 91 列第 171 欄 |
| I:0001a6d7:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001af02:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b4b6:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b4d6:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b4f0:0 | GOLD_DISPLAY_DIGITS | 不在候選中：`fd2_render_party_status_overview_content` 畫金錢 [0x53BF3]（0x1B4F4）的位數 8，與金錢的其他顯示同義 |
| I:0001b4f2:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b514:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b538:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001b559:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0001cf89:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0002dd82:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0002ddbc:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0002dde7:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0002de3e:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
| I:0002deda:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| I:0002e405:0 | GOLD_DISPLAY_DIGITS | 金錢 [0x53BF3] 的顯示位數 |
| I:0002e407:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:0002e414:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99) | 金錢數字在 VGA 畫面第 99 列第 16 欄 |
| I:0002e43a:0 | GOLD_DISPLAY_DIGITS | 金錢 [0x53BF3] 的顯示位數 |
| I:0002e43c:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:000307c4:0 | GOLD_DISPLAY_DIGITS | 金錢 [0x53BF3] 的顯示位數 |
| I:000307c6:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:000307d3:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 99) | 金錢數字在 VGA 畫面第 99 列第 16 欄 |
| I:000307f9:0 | GOLD_DISPLAY_DIGITS | 金錢 [0x53BF3] 的顯示位數 |
| I:000307fb:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:00030b54:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中第三組數字精靈（0x77～0x81）的基底索引；精靈表索引由該單位統一命名 |
| I:00030fca:0 | GOLD_DISPLAY_DIGITS | 金錢 [0x53BF3] 的顯示位數 |
| I:00030fcc:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:00031eab:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中另一組數字精靈（0x1F～0x29）的基底索引；精靈表索引由該單位統一命名 |
| I:00031ee3:0 | - | → consts_ui_sprite_index：UI 精靈表 [0x53A81] 中一般數字精靈組（0x2A～0x34）的基底索引；精靈表索引由該單位統一命名 |
