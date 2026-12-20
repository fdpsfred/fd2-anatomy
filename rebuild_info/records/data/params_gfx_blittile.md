# params_gfx_blittile
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位只有 1 筆必要候選：`fd2_tile_blit_24x24_with_dialog_bg_fill`（0x4DF4C）的 RLE 命令 0xC0～0xFF 分支在 0x4DFAD `MOV AL,0x49`、0x4DFAF `REP STOSB` 把 len 個目的 byte 寫成 0x49（不讀來源 byte）。同系的 `fd2_tile_blit_24x24_passthrough` 在這個命令跳過目的（透明），本函式改為以固定色覆蓋。

**決定：0x49 沿用已審核通過的 param_memset 所定義的 `MENU_LIST_SCROLL_BG_COLOR`（`src/include/anim.h` 的 `enum menu_list_scroll_color`，HEAD 中已有），不另取名稱。** param_memset 在「交出的事項」把這個命令的填入值交給本單位，條件是「同義才沿用」。依據如下，兩者是同一塊畫面區域的同一個底色：

- 本函式的 5 個呼叫者畫的都是城鎮清單面板中的角色頭像格。`fd2_render_party_roster_grid` 的目的是 `(列 / 2 × 0x1A + 0x75) × 0x140 + 繪製面 + 0xE + (列 % 2) × 0x84`（0x2EB61-0x2EBAD），即畫面第 117 列起、每格 26 列，第 14 或 146 欄起寬 24；`fd2_render_promote_members_grid` 是 `(i × 0x1A + 0x75) × 0x140 + 繪製面 + 0xE`（0x30BB7-0x30BF8）；`src/gfx/rndmenu.c` 中另外三個呼叫者（0x2DC43、0x2ECBE、0x311AC）的目的同樣是第 0x75 列加 0x1A 的倍數、第 0xE 欄起。
- `MENU_LIST_SCROLL_BG_COLOR` 是清單捲動區的底色：`fd2_animate_scroll_up_in_shop_dialog`（0x2E19B）每次把 0xA8FCA 起（畫面第 115 列、第 10 欄）寬 0x11C 的區域上移，空出的列以 memset 填 0x49（0x2E1D9-0x2E1F0、0x2E244-0x2E25B），3 × 6 + 8 = 26 列，正好一格頭像的列距 0x1A。捲動區涵蓋第 115～195 列、第 10～293 欄，上述頭像格全部落在其中。
- 兩者在同一個選單迴圈中先後執行：`fd2_party_roster_single_select_loop` 在 0x2E7E5 呼叫捲動函式，接著 0x2E7EA `PUSH 0xa0000`、0x2E7F5 呼叫 `fd2_render_party_roster_grid`，在捲動後的同一塊面板上重畫頭像格；捲動函式的呼叫者（`fd2_party_roster_class_select_loop`、`fd2_promote_member_select_loop`、`fd2_revive_member_select_loop`、`fd2_shop_menu_input_loop`）與本函式的呼叫者屬於同一組城鎮選單。所以頭像透明處填的 0x49 就是讓頭像融入清單面板底色，和捲動空出的列填的是同一個顏色。

不新增定義，也不改 `enum menu_list_scroll_color` 的名稱：值與用途都同義，沿用既有名稱。名稱中的「scroll」描述的是 param_memset 當時看到的用途，本單位在 enum 的註解補上這個繪製函式，讓讀者知道它也是頭像格的底色（見「## 套用」）。

0x49 的實際 RGB 要看執行時的調色盤，本單位沒有核對，所以註解不寫它是什麼顏色。

## 型別、長度、邊界與依據

- 0x4DFAD `MOV AL,0x49` 是 8 位元立即數，0x4DFAF `REP STOSB` 每次寫 1 byte。預設建置的組語版逐條寫出 `mov al,49h`（組語字串只能寫字面值，常數名寫在函式標頭）；可攜 C 版寫成 `*dst_p++ = MENU_LIST_SCROLL_BG_COLOR;`：enum 常數 0x49 指定給 uint8，沒有比較、不涉及號性，不需要轉型。
- `blittile.c` 只 include `fd2.h`，`fd2.h` 已 include `anim.h`，不必加 include。
- 本單位沒有全域、沒有 struct，「## 全域型別」一節省略。

## 後續事項

- 134：src/table/anitab.c 的註解說 tmp_copy 的 byte 是 `fd2_tile_blit_24x24_solid_color` 的「palette-index argument」。結論：與 asm 不符的說法屬實，但已由已 commit 的 object2_00051ee5 改正，HEAD 的 src/table/anitab.c（第 80～91 行）已寫明「The value has no effect」，原文「palette-index argument」在 src/ 已不存在。asm 核對：`fd2_tile_blit_24x24_solid_color` 只讀 [EBP+8]、[EBP+0xC]、[EBP+0x10]（0x4DDDD、0x4DDE0、0x4DDE3、0x4DDEB），填色取第 3 個參數低 byte（0x4DDEB `MOV EAX,[EBP+0x10]`、0x4DDEE `MOV AH,AL`），從不讀第 4 個參數；第 4 個參數由 0x1C34B 讀出、0x1C34F 推入。本單位不需再改。
- param_memset「交出的事項」給 rest_gfx_blittile（或持有 src/gfx/blittile.c RLE「填 0x49」命令的單位）的那一則（命令位於 0x4DFAD）：填入值是否與 `MENU_LIST_SCROLL_BG_COLOR` 同一個面板底色。結論：同義，沿用該名稱（「## 設計」；0x4DFAD、0x2EB61-0x2EBAD、0x30BB7-0x30BF8、0x2E1D9-0x2E25B、0x2E7E5-0x2E7F5）。
- 已 commit 的其他設計紀錄的「## 交出的事項」中，沒有其他項目指名本單位、本單位候選 key（I:0004dfad:1）或位址 0x4DFAD。base_work_area_geometry 退回給 rest_gfx_blittile 的 0x4DE6C（灰階色帶起點 0x18）不是本單位的候選，不處理。

## 重大翻案

- `fd2_tile_blit_24x24_with_dialog_bg_fill` 填的 0x49 不是對話框底色，而是城鎮清單面板（捲動區）的底色（src/gfx/blittile.c 的函式標頭照此寫明）：呼叫者畫的都是清單面板中的頭像格，捲動函式以同一個 0x49 清除同一塊區域空出的列（0x4DFAD、0x2EB61-0x2EBAD、0x2E1D9-0x2E25B）。

## 交出的事項

- 給第 36 張（逐函式改寫）：src/gfx/blittile.c `fd2_tile_blit_24x24_with_dialog_bg_fill` 的函式標頭（第 818～858 行，與 Ghidra plate 同文）把 0x49 說成「the dark-gray dialog-bg palette index」「flat dialog background」，並說用途是「erase a portrait/sprite over a dialog panel during dialog transitions (e.g. portrait removal in the typewriter dialog)」；實際上 5 個呼叫者都在城鎮清單面板畫頭像格，0x49 是 `MENU_LIST_SCROLL_BG_COLOR`，頭像的透明處填成面板底色。函式名稱中的「dialog_bg」也可一併考慮改名。依據 0x4DFAD、0x2EB61-0x2EBAD、0x30BB7-0x30BF8、0x2E1D9-0x2E25B、0x2E7E5-0x2E7F5。

## 套用

不依賴任何未 commit 的單位：`MENU_LIST_SCROLL_BG_COLOR` 在 HEAD 的 `src/include/anim.h` 已有。

1. `src/gfx/blittile.c` `fd2_tile_blit_24x24_with_dialog_bg_fill`：
   - 第 917 行 `                    /* DIALOG-BG FILL: write constant 0x49 (no source) */` → `                    /* PANEL-BG FILL: write MENU_LIST_SCROLL_BG_COLOR (no source) */`。
   - 第 921 行 `                        *(uint8 *)dst_p = 0x49;` → `                        *(uint8 *)dst_p = MENU_LIST_SCROLL_BG_COLOR;`。
   - 函式標頭（第 818～858 行）不動，交第 36 張。
2. `src/include/anim.h` `enum menu_list_scroll_color` 上方的註解：
   - 換前（兩行）：
     ```
     /* Background of the town menu list scroll area: fd2_animate_scroll_up_in_shop_dialog
      * and fd2_animate_scroll_down_in_shop_dialog clear the rows they uncover to it. */
     ```
   - 換後（三行）：
     ```
     /* Background of the town menu list scroll area: fd2_animate_scroll_up_in_shop_dialog
      * and fd2_animate_scroll_down_in_shop_dialog clear the rows they uncover to it, and
      * fd2_tile_blit_24x24_with_dialog_bg_fill paints the portrait cells' transparent runs with it. */
     ```
   - enum 本身與成員不變。
3. 關卡：只把字面值換成同值的 enum 常數、改註解，預期 identical；FD2.EXE 不變。

### 手動

無

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:b:expr:INT_ADD\|param:fd2_tile_blit_24x24_with_dialog_bg_fill#1\|local:fd2_tile_blit_24x24_with_dialog_bg_fill:dst_iter+0x0 | 0x49 | 1 | MENU_LIST_SCROLL_BG_COLOR | 0004dfad, 0004dfaf, 0002eb61-0002ebad, 00030bb7-00030bf8, 0002e1d9-0002e25b, 0002e7e5-0002e7f5 | RLE 命令 0xC0～0xFF 把頭像格的透明處填成城鎮清單面板底色，與捲動函式清除同一區域所用的 0x49 同義，沿用 param_memset 的名稱 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0004dfad:1 | MENU_LIST_SCROLL_BG_COLOR | RLE 命令 0xC0～0xFF 把頭像格的透明處填成城鎮清單面板底色，與捲動函式清除同一區域所用的 0x49 同義，沿用 param_memset 的名稱 |
