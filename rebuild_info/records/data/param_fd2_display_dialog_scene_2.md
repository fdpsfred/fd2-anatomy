# param_fd2_display_dialog_scene_2
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

`fd2_display_dialog_scene`（0x15F84）的第 3 個參數（入口 +0xC）是第一個字形在目的緩衝區的輸出位址：函式把它存成行首（`render_base`），每畫一個字形把它加 0x10（0x1647F `ADD EBP,0x10`，數字輸出 0x160DF 同樣加 0x10），換行時改成行首加列距 × 行高 × 行數。本單位的 77 筆候選分兩類：

1. **呼叫端傳入的起始輸出位址（75 筆，9 個值）**。每個呼叫點緊鄰的第 4 個參數都是 `PUSH 0x140`（`SCREEN_PITCH`，例如 0x1E342、0x2C3C9、0x2CC40），文字直接畫在 VGA 畫面（`SCREEN_BASE`）上，所以每個值都是畫面上的像素位址。依 `src_conventions.md`「畫面位址」與 `base_screen_buffer` 交出的通則寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`，x、y 用十進位，與 `param_fd2_dialog_sprite_blit_normal`、`object2_00053a81` 的寫法一致。不另訂具名常數：這些位置是各呼叫點的畫面座標，同一個座標在不同函式中重複出現，但每處都是呼叫端直接選的座標，沒有共用的全域或表格。

   | 值 | 筆數 | x（欄） | y（列） | 用途 |
   | --- | --- | --- | --- | --- |
   | 0xA94CC | 26 | 12 | 119 | 商店、轉職、復活、章節選單、存讀檔等沒有肖像的下方對話框第一行 |
   | 0xA9F23 | 19 | 99 | 127 | 肖像對話框（`fd2_dialog_open_speaker_portrait` 開的框）第一行 |
   | 0xAB6E3 | 16 | 99 | 146 | 肖像對話框第二行（比 0xA9F23 低 19 列，正好是這些呼叫傳的行高 0x13） |
   | 0xA951F | 8 | 95 | 119 | 肖像在左側時下方對話框第一行（與 `fd2_display_dialog_scene` 內 0x162FD 換成的行首相同） |
   | 0xAC44C | 2 | 12 | 157 | 下方對話框第三行（比 0xA94CC 低 2 × 19 列） |
   | 0xA9514 | 1 | 84 | 119 | `fd2_show_portrait_dialog_with_input` 的文字起點 |
   | 0xA9524 | 1 | 100 | 119 | `fd2_chapter_transition_menu` 的文字起點 |
   | 0xAAC8C | 1 | 12 | 138 | 下方對話框第二行（比 0xA94CC 低 19 列） |
   | 0xAACDF | 1 | 95 | 138 | 0xA951F 那個框的第二行（比 0xA951F 多 0x17C0 = 19 × 0x140） |

   第二、三行的位址寫成算好的列號（146、157、138），不寫成「第一行列號 + 行數 × 0x13」：呼叫端傳的是一個立即數，asm 看不出它是由行號算出的。

2. **字形寬度（2 筆，值 0x10）**。0x1647F 與 0x160DF 在畫完一個字形（0x16477 呼叫 `fd2_blit_glyph_1bpp_with_outline`）或一個數字後把輸出位址加 0x10。字形繪製函式 0x4EA2A 每個字形畫 16 列（0x4EAC0 `MOV CH,0x10`）、每列 16 個像素（0x4EAC7 `MOV CL,0x10`，一列一個 word，0x4EAC2 `LODSW`），字形資料 0x20 byte（0x4EAA0 `SHL EAX,0x5`）。所以 0x10 就是一個字形的寬度，新增常數 `GLYPH_WIDTH = 0x10`，放在 `src/include/gfx.h` 新的 `enum font_glyph_geometry`（字形繪製函式宣告在 gfx.h，字形格的寬度屬於它）。只定義有人使用的寬度；字形高度同為 16，但本單位沒有使用它的紀錄，不定義。

## 型別、長度、邊界與依據

- `PIXEL_ADDR` 的引數全是常數：`SCREEN_BASE`（0xA0000）與 `SCREEN_PITCH`（0x140）是 enum 常數，運算式在編譯期摺成原本的值，呼叫點的 `PUSH imm32`（例如 0x2E483、0x1E347）不變。結果是 int 常數，傳給 `uint32 render_pos` 參數（`src/include/dialog.h` 第 66 行），或存進 `fd2_process_battle_drop_entries` 的區域變數 `swap_dialog_text`（`src/battle/btl_turn.c` 第 756、758 行，0x1AB48、0x1AB89 的值經 0x1AB8E 的 JMP 匯入 0x1AB58 的呼叫），與現在的字面值相同。
- `GLYPH_WIDTH` 是 enum 常數 0x10，加到 `uint32 render_pos`：`ADD EBP,0x10`（0x160DF、0x1647F）不變。只用在加法，沒有有號比較，不需要轉型。
- 九個座標都在畫面範圍內：x ≤ 100、y ≤ 157，最右的字形格從 x = 100 起；每行能畫多少字由呼叫端的文字決定，本單位不涉及邊界檢查（`fd2_display_dialog_scene` 不檢查邊界，0x1645F-0x1647F）。
- 本單位沒有全域，省略「全域型別」一節。

## 後續事項

本單位沒有分派的後續事項（followups.tsv 沒有內容）。已 commit 的其他設計紀錄的「交出的事項」中沒有點名本單位、本單位的 key 或這九個位址的項目；`base_screen_buffer` 交給「持有合成畫面位址紀錄的單位」的通則（以 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)` 表示）適用於本單位，照做（設計第 1 項）。`object2_00053a79`、`object2_00053a7d` 交給逐函式改寫的 `text_base` 參數型別事項與本單位的第 3 個參數無關，不處理。

## 重大翻案

無。

## 交出的事項

- rest_dialog_dialog：`fd2_display_dialog_scene` 內換成肖像對話框時的行首 0xA0B4F（I:00016218:1、I:00016220:1）與 0xA951F（I:000162fd:1、I:00016305:1），以及 `fd2_scroll_portrait_dialog_text_up_one_line` 的 I:00016e59:1、I:00016e60:1，是同一種畫面位址；為了與本單位一致，建議寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)`（0xA951F 是 95, 119；0xA0B4F 是 15, 9）。依據：000162fd, 00016305, 00016218, 00016220。
- rest_battle_btl_turn、rest_ui_menu_promote：`src/battle/btl_turn.c` 第 877、973 行與 `src/ui_menu/promote.c` 第 393 行的 `row * 0x17C0 + 0xA951F` 是 0xA951F 那個框的第 row 行（0x17C0 = 19 × `SCREEN_PITCH`），持有這些紀錄的單位（例如 I:0001e3c3:1、I:00031736:1）可寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119 + row * 19)` 或保留現狀；引數不是常數，改寫後要以關卡確認 FD2.EXE 不變。依據：0001e3c3, 00031736。
- rest_input_input：`src/input/input.c` 第 359 行的 `pos_offset = 0xA951F`（I:00016cb9:1、I:00016cc2:1 附近）是同一個畫面位址，建議同樣寫成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`。依據：00016cb9, 00016cc2。
- 以字形寬度前進輸出位址的其他 0x10（例如字形繪製函式本身，或其他自行畫字的函式）可沿用本單位新增的 `GLYPH_WIDTH`；持有那些紀錄的單位自行判斷。依據：0004eac0, 0004eac7。

## 套用

1. `src/include/gfx.h`：在第 186 行 `#pragma pack(1)` 之前（`enum tile_anim_frame` 之後，空一行）加入：

   ```c
   /* Font glyph geometry. fd2_blit_glyph_1bpp_with_outline draws one glyph of
    * the 1bpp font sheet into a cell GLYPH_WIDTH pixels wide (16 rows of one
    * 16-bit word each, 0x20 bytes per glyph); text renderers advance the output
    * address by GLYPH_WIDTH after each glyph. */
   enum font_glyph_geometry {
       GLYPH_WIDTH = 0x10   /* 16 pixels: width of a font glyph cell */
   };
   ```

2. `src/dialog/dialog.c`（`fd2_display_dialog_scene`）：第 163 行與第 309 行的 `render_pos += 0x10;` 改成 `render_pos += GLYPH_WIDTH;`；第 33 行標頭註解 `(advancing 0x10 px per glyph)` 改成 `(advancing GLYPH_WIDTH px per glyph)`。同檔第 1236 行（`fd2_show_portrait_dialog_with_input`）傳給 `fd2_display_dialog_scene` 的 `0xa9514` 改成 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 84, 119)`。同檔第 198、199、231、232、264、265、296、297、741 行的 0xa0b4f／0xa951f 不在本單位改。

3. 以下每一處把 `fd2_display_dialog_scene` 第 3 個參數（或 `swap_dialog_text` 的指定值）的字面值換成右邊的寫法；大小寫不同的同一個值一樣換。每處只換該行的那個字面值，其餘不動：

   - 0xA94CC／0xa94cc → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119)`：`src/save/save.c` 第 341、454 行；`src/ui_menu/chintro.c` 第 163、199、303、328、343、467、493 行；`src/ui_menu/promote.c` 第 561、571、593、988、998、1022 行；`src/ui_menu/shop.c` 第 329、345、392、406、529、561、715、748、771、791 行。
   - 0xA9F23／0xa9f23 → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127)`：`src/battle/btl_turn.c` 第 58、87、721、733、756、778 行；`src/field/chevt2.c` 第 552、564 行；`src/life/main.c` 第 346 行；`src/ui_menu/menu.c` 第 87、138 行；`src/ui_menu/menufld.c` 第 67、110、133、144、297、357、377 行。
   - 0xAB6E3／0xab6e3 → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146)`：`src/battle/btl_turn.c` 第 758 行；`src/ui_menu/menu.c` 第 94、145、156 行；`src/ui_menu/menufld.c` 第 76、99、147、185、364、384、394、401 行。
   - 0xA951F／0xa951f → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)`：`src/battle/btl_turn.c` 第 939 行；`src/field/chevt2.c` 第 667、676、1239 行；`src/field/chtrans.c` 第 501 行；`src/ui_menu/promote.c` 第 369、955 行；`src/util/misc.c` 第 209 行。（`src/battle/btl_turn.c` 第 877、973 行、`src/ui_menu/promote.c` 第 393 行的 `row * 0x17C0 + 0xA951F` 與 `src/input/input.c` 第 359 行不改。）
   - 0xac44c → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157)`：`src/ui_menu/promote.c` 第 1049 行；`src/ui_menu/shop.c` 第 358 行。
   - 0xa9524 → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 100, 119)`：`src/field/chtrans.c` 第 422 行。
   - 0xaac8c → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 138)`：`src/ui_menu/chintro.c` 第 334 行。
   - 0xAACDF → `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 138)`：`src/battle/btl_turn.c` 第 948 行。

   這些檔案都經 `fd2.h` include 了 `gfx.h`，`PIXEL_ADDR`、`SCREEN_BASE`、`SCREEN_PITCH` 已可用。換完後同一行若超出原本的排版寬度，照該檔既有的續行縮排斷行。函式標頭與其他註解中提到這些位址的文字（例如 `src/field/chevt2.c` 第 521、648、1209 行，`src/battle/btl_turn.c` 第 842 行）不改。tests/ 沒有引用這些值。

4. 套用後 FD2.EXE 應完全不變（全部是常數摺疊）；依 `rebuild_info/verification.md` 的關卡確認。

### 手動

- 無。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#2 | 0xa94cc | 26 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0002e483, 0002f17a, 000301ac, 000313ce, 00030e05 | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| param:fd2_display_dialog_scene#2 | 0xa9f23 | 19 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 000100d9, 00017025, 0001913e, 0001aa98, 00035562 | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| param:fd2_display_dialog_scene#2 | 0xab6e3 | 16 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0001707a, 00019201, 0001a14b, 0001ab89 | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| param:fd2_display_dialog_scene#2 | 0xa951f | 8 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0001e347, 0002d0ed, 00031666, 0003571c | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| param:fd2_display_dialog_scene#2 | 0xac44c | 2 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157) | 0002f2e5, 00030f58 | 0xC44C = 157 × 0x140 + 12；列距參數 0x140 |
| expr:INT_ADD\|expr:INT_ADD\|local:fd2_display_dialog_scene:pRender_pos\|local:fd2_display_dialog_scene:pRender_pos\|param:fd2_display_dialog_scene#2\|ret:fd2_display_dialog_scene | 0x10 | 1 | GLYPH_WIDTH | 0001647f, 00016477, 0004eac0, 0004eac7 | 畫完一個字形後輸出位址前進一個字形寬 |
| expr:INT_ADD\|local:fd2_display_dialog_scene:pRender_pos\|param:fd2_display_dialog_scene#2\|ret:fd2_display_dialog_scene | 0x10 | 1 | GLYPH_WIDTH | 000160df, 0004eac0, 0004eac7 | 畫完一個數字字形後輸出位址前進一個字形寬 |
| param:fd2_display_dialog_scene#2 | 0xa9514 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 84, 119) | 0002c3c9, 0002c3ce | 0x9514 = 119 × 0x140 + 84 |
| param:fd2_display_dialog_scene#2 | 0xa9524 | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 100, 119) | 0002cc40, 0002cc45 | 0x9524 = 119 × 0x140 + 100 |
| param:fd2_display_dialog_scene#2 | 0xaac8c | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 138) | 0002fe23 | 0xAC8C = 138 × 0x140 + 12 |
| param:fd2_display_dialog_scene#2 | 0xaacdf | 1 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 138) | 0001e431, 0001e436 | 0xACDF = 138 × 0x140 + 95 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000100d9:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:000160df:1 | GLYPH_WIDTH | 畫完一個數字字形後輸出位址前進一個字形寬 |
| I:0001647f:1 | GLYPH_WIDTH | 畫完一個字形後輸出位址前進一個字形寬 |
| I:00017025:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001707a:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:00017181:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:000171ec:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:00017241:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001913e:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001915c:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:00019201:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001921f:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:000192b4:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:00019392:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:000193e9:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:00019422:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001944e:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001946b:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:00019495:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:000194b2:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001953f:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:00019f36:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001a14b:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001a169:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001a1c6:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001a21b:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001a277:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001a2cc:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001a910:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001a9e1:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001aa98:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001ab48:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001ab89:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 146) | 0xB6E3 = 146 × 0x140 + 99；列距參數 0x140 |
| I:0001abc7:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001acb2:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0001e347:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:0001e436:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 138) | 0xACDF = 138 × 0x140 + 95 |
| I:0002c3ce:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 84, 119) | 0x9514 = 119 × 0x140 + 84 |
| I:0002cc45:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 100, 119) | 0x9524 = 119 × 0x140 + 100 |
| I:0002d0ed:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:0002e483:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002e584:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f17a:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f278:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f2e5:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157) | 0xC44C = 157 × 0x140 + 12；列距參數 0x140 |
| I:0002f3b7:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f437:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f6d4:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f802:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f964:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002f9bb:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002faa3:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002fb44:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002fd0f:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002fdd5:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0002fe23:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 138) | 0xAC8C = 138 × 0x140 + 12 |
| I:0002fe7e:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:000301ac:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:000302ea:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:000303f0:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:0003082d:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:000308f4:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00030e05:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00030e5b:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00030f07:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00030f58:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 157) | 0xC44C = 157 × 0x140 + 12；列距參數 0x140 |
| I:000313ce:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00031424:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:000314cb:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119) | 0x94CC = 119 × 0x140 + 12；列距參數 0x140 |
| I:00031666:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:00031d58:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:00031e32:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:00035562:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:000355d7:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 99, 127) | 0x9F23 = 127 × 0x140 + 99；列距參數 0x140 |
| I:0003571c:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:0003576c:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
| I:00035cda:0 | PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119) | 0x951F = 119 × 0x140 + 95；列距參數 0x140 |
