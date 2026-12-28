# 城鎮選單動畫部分的逐次呼叫計數

`fd2_render_town_menu_panels(option_offs_ptr, mode)`（`src/gfx/rndmenu.c`，原版 0x2D9FE）是時序敏感的一般 C 函式：`fd2_wait_input_with_town_menu_blink` 開始等鍵時先呼叫它一次（0x2D8BB），之後面板畫格每推進一格再呼叫一次（0x2D942）。它依 `mode` 畫不同的內容：0 是游標所在的選項，1 是捲動箭頭，2 是捲動箭頭與最多 3 名隊員的角色圖示，3 是隊員名單格子與捲動箭頭。

驅動：從補拍快照 `snap/town_shop_menu_ch10.md`（CH10 武器店選單，隊員 11 人、選單圖集與角色圖示都已載入）直接呼叫。每次先以 `set` 寫入五個全域：面板畫格與角色圖示的動畫計數由計時推進，兩邊快照的值不一定相同；游標、捲動位移與清單項目數隨選單而變，快照停在買、賣、裝備、贈送的選單，還沒有清單的值。第 1 個參數直接用位移表 `data_fd2_ui_town_menu_option_x_offset_table_b`，遊戲中傳的是呼叫者複製到堆疊的一份（0x2D875-0x2D881），內容相同。

模式 2 的候選陣列指標指向測試緩衝區 0（`0x01000000`，兩邊相同），內容全為 0，所以每一列都是角色圖示快取的第 0 槽；這個函式的分支不看槽編號（0x2DC09 讀出後只用來算位址）。

下表的「畫格」是面板畫格，「計數」是角色圖示的動畫計數，都是呼叫之前寫入的值。這些呼叫讓函式的每個條件跳躍兩個方向都走到，只有 0x2DB4B 例外：它在 `mode` 不是 0～3 時跳走、什麼都不畫，而遊戲的 6 個選單只傳 0～3。模式 2 項目數為 0 的那一列是刻意取的邊界值，遊戲中不會出現：三個使用模式 2 的清單在沒有候選隊員時都不會開啟（0x2F14D、0x30DE1、0x313AA）。

| 模式 | 畫格 | 計數 | 游標 | 捲動位移 | 項目數 | 涵蓋的路徑 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 4 | 畫格偶數，計數不動；選項 0 的一般精靈 |
| 0 | 1 | 0 | 1 | 0 | 4 | 畫格奇數，計數加 1（0x2DA19） |
| 0 | 2 | 1 | 2 | 0 | 4 | 亮的精靈（畫格 ÷ 2 為 1） |
| 0 | 3 | 3 | 3 | 0 | 4 | 計數 3 加 1 後等於 4 而歸 0（0x2DA28）；亮的精靈 |
| 1 | 0 | 0 | 0 | 0 | 4 | 不在捲動位置、沒有更多項目：兩個箭頭都是固定精靈（0x2DADA、0x2DB38） |
| 1 | 1 | 2 | 3 | 2 | 9 | 兩個箭頭都用動畫精靈（0x2DAB7、0x2DB05），計數變成 3 |
| 1 | 2 | 3 | 3 | 2 | 8 | 位移 + 6 等於項目數，下方箭頭是固定精靈（0x2DB03 跳走） |
| 1 | 3 | 1 | 0 | 0 | 7 | 只有下方箭頭用動畫精靈 |
| 3 | 0 | 0 | 1 | 0 | 11 | 名單格子（0x2DAA6）整頁 6 格，只能往下捲 |
| 3 | 1 | 2 | 7 | 4 | 11 | 名單格子，兩個方向都能捲，計數變成 3 |
| 3 | 2 | 2 | 10 | 6 | 11 | 名單格子最後一頁 5 格，只能往上捲 |
| 2 | 0 | 0 | 0 | 0 | 0 | 沒有項目，畫角色圖示的迴圈一次都不執行（0x2DC4E） |
| 2 | 1 | 0 | 1 | 0 | 2 | 兩個角色圖示，不截斷（0x2DBE1 跳走） |
| 2 | 2 | 3 | 3 | 1 | 4 | 位移 + 3 等於項目數（0x2DB98 跳走），截成 3 個角色圖示；計數 3 改用編號 1 的圖像（0x2DBF3） |
| 2 | 3 | 1 | 2 | 1 | 5 | 兩個箭頭都用動畫精靈（0x2DB5A、0x2DB9A），3 個角色圖示 |

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_town_menu_panels` | 位移表的內容（16 bytes）、`mode` 的值、入口時的面板畫格、角色圖示的動畫計數、游標、捲動位移、項目數與隊員數 | 分支看模式（0x2DA49、0x2DA88、0x2DA8D、0x2DA96、0x2DB48）、畫格的奇偶（0x2DA10）、計數（0x2DA1F、0x2DBEE）、捲動位移與項目數（0x2DAAE、0x2DAFD、0x2DB51、0x2DB92、0x2DBDE）；畫格與游標另外決定畫哪張精靈（0x2DA4D-0x2DA60、0x2DAC5、0x2DB13、0x2DB5A、0x2DBA8）。模式 3 的 `fd2_render_party_roster_grid` 也看計數（0x2EAA9），以隊員數與捲動位移決定格數（0x2EAB5-0x2EADB），以游標決定哪一格的名字換顏色（0x2EBC4-0x2EBCE）。位移表只加進目的位址（0x2DA72-0x2DA7B），不影響路徑 |

繪圖函式與 `fd2_render_party_roster_grid` 都照常執行並計入。名單格子畫名字的每次呼叫，原版在結尾以 0x164E3 的 `JMP` 進入別的函式本體內相同的結尾，重建版有自己的結尾，以 `epilogue`（`shared_epilogue.tsv` 的紀錄）排除這一條。

```timing
snapshot tests/timing/snap/town_shop_menu_ch10.md
epilogue fd2_display_dialog_scene
set data_fd2_ui_menu_candidate_array_ptr 0x00 0x00 0x00 0x01    # buf0
set data_fd2_ui_town_menu_anim_step 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 0
set data_fd2_ui_town_menu_anim_step 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 0
set data_fd2_ui_town_menu_anim_step 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 0
set data_fd2_ui_town_menu_anim_step 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 0
set data_fd2_ui_town_menu_anim_step 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 1
set data_fd2_ui_town_menu_anim_step 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x09 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 1
set data_fd2_ui_town_menu_anim_step 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x08 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 1
set data_fd2_ui_town_menu_anim_step 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x07 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 1
set data_fd2_ui_town_menu_anim_step 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 3
set data_fd2_ui_town_menu_anim_step 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x07 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 3
set data_fd2_ui_town_menu_anim_step 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x0A 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x06 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 3
set data_fd2_ui_town_menu_anim_step 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x00 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 2
set data_fd2_ui_town_menu_anim_step 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x02 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 2
set data_fd2_ui_town_menu_anim_step 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 2
set data_fd2_ui_town_menu_anim_step 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x05 0x00 0x00 0x00
call fd2_render_town_menu_panels &data_fd2_ui_town_menu_option_x_offset_table_b 2
track fd2_render_town_menu_panels arg0:h16 arg1:v mem:data_fd2_ui_town_menu_anim_step+0:4 mem:data_fd2_ui_menu_char_sprite_anim_phase+0:4 mem:data_fd2_ui_menu_cursor_idx+0:4 mem:data_fd2_ui_menu_scroll_offset+0:4 mem:data_fd2_ui_menu_list_item_count+0:4 mem:data_fd2_shared_menu_party_member_count+0:4
```

15 次呼叫的指紋各不相同。`epilogue` 排除的 `JMP` 在原版每畫一格名字執行一次，模式 3 的三次呼叫畫 6、6、5 格，共 17 次。
