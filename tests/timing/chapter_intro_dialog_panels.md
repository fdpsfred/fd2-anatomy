# 城鎮選單動畫部分的逐次呼叫計數

`fd2_render_chapter_intro_dialog_panels(corner_offs_ptr, mode)`（`src/gfx/rndmenu.c`，原版 0x2D9FE）是時序敏感的一般 C 函式：`fd2_wait_input_with_chapter_dialog_blink` 等鍵時，每個動畫畫格呼叫它一次（0x2D942），畫選項的亮框、捲動箭頭、隊員名單格子或肖像列。

驅動：從補拍快照 `snap/town_shop_menu_ch10.md`（CH10 武器店選單，隊員 11 人、選單圖集與頭像都已載入）直接呼叫。每次先以 `set` 寫入五個全域：面板畫格與肖像動畫計數由計時推進，兩邊快照的值不會相同；游標、捲動位移、清單項目數由各個選單迴圈寫入，在快照的四向選單中沒有清單的值。第 1 個參數是呼叫者複製到堆疊的那張位移表本身。

模式 2 的候選陣列指標指向測試緩衝區 0（`0x01000000`，兩邊相同），內容全為 0，所以每一列都是 0 號頭像快取槽；這個函式的分支不看槽編號（0x2DC09 只用來算位址）。

| 模式 | 畫格 | 計數 | 游標 | 捲動位移 | 項目數 | 涵蓋的路徑 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 | 4 | 畫格偶數，計數不動；選項 0 的未亮精靈 |
| 0 | 1 | 0 | 1 | 0 | 4 | 畫格奇數，計數加 1（0x2DA19） |
| 0 | 2 | 1 | 2 | 0 | 4 | 亮的精靈（畫格 ÷ 2 為 1） |
| 0 | 3 | 3 | 3 | 0 | 4 | 計數 3 加 1 後等於 4 而歸 0（0x2DA28） |
| 1 | 0 | 0 | 0 | 0 | 4 | 不在捲動位置、沒有更多項目：兩個箭頭都是固定精靈（0x2DADA、0x2DB38） |
| 1 | 1 | 2 | 3 | 2 | 9 | 兩個箭頭都用動畫精靈（0x2DAB7、0x2DB05） |
| 1 | 2 | 3 | 3 | 2 | 8 | 位移 + 6 等於項目數，下方箭頭是固定精靈（0x2DB03 跳走） |
| 1 | 3 | 1 | 0 | 0 | 7 | 只有下方箭頭用動畫精靈 |
| 3 | 0 | 0 | 1 | 0 | 11 | 名單格子（0x2DAA6）整頁 6 格，只能往下捲 |
| 3 | 1 | 2 | 7 | 4 | 11 | 名單格子，兩個方向都能捲，計數變成 3 |
| 3 | 2 | 2 | 10 | 6 | 11 | 名單格子最後一頁 5 格，只能往上捲 |
| 2 | 0 | 0 | 0 | 0 | 0 | 沒有項目，肖像迴圈一次都不執行（0x2DC4E） |
| 2 | 1 | 0 | 1 | 0 | 2 | 兩個肖像，不截斷（0x2DBE1 跳走） |
| 2 | 2 | 3 | 3 | 1 | 4 | 位移 + 3 等於項目數（0x2DB98 跳走），截成 3 個肖像；計數 3 改用畫格 1（0x2DBF3） |
| 2 | 3 | 1 | 2 | 1 | 5 | 兩個箭頭都用動畫精靈（0x2DB5A、0x2DB9A），3 個肖像 |

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_chapter_intro_dialog_panels` | 位移表的內容（16 bytes）、`mode` 的值、入口時的面板畫格、肖像動畫計數、游標、捲動位移、項目數與隊員數 | 分支看模式（0x2DA49、0x2DA88、0x2DA8D、0x2DA96、0x2DB48）、畫格的奇偶（0x2DA10）、計數（0x2DA1F、0x2DBEE）、捲動位移與項目數（0x2DAAE、0x2DAFD、0x2DB51、0x2DB92、0x2DBDE）；畫格與游標另外決定畫哪張精靈（0x2DA4D-0x2DA60、0x2DAC5）。隊員數決定名單格子的格數（0x2EAB5） |

繪圖函式與 `fd2_render_party_roster_grid` 都照常執行並計入。名單格子畫名字的每次呼叫，原版在結尾以 0x164E3 的 `JMP` 進入別的函式本體內相同的結尾，重建版有自己的結尾，以 `epilogue`（`shared_epilogue.tsv` 的紀錄）排除這一條。

```timing
snapshot tests/timing/snap/town_shop_menu_ch10.md
epilogue fd2_display_dialog_scene
set data_fd2_ui_menu_candidate_array_ptr 0x00 0x00 0x00 0x01    # buf0
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 0
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x01 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 0
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x02 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 0
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x03 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 0
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 1
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x01 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x09 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 1
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x02 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x08 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 1
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x03 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x07 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 1
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 3
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x01 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x07 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 3
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x02 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x0A 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x06 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x0B 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 3
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x00 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 2
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x01 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x02 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 2
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x02 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x03 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x04 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 2
set data_fd2_chapter_intro_dialog_anim_frame_idx 0x03 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_cursor_idx 0x02 0x00 0x00 0x00
set data_fd2_ui_menu_scroll_offset 0x01 0x00 0x00 0x00
set data_fd2_ui_menu_list_item_count 0x05 0x00 0x00 0x00
call fd2_render_chapter_intro_dialog_panels &data_fd2_ui_chapter_intro_dialog_corner_offset_table_b 2
track fd2_render_chapter_intro_dialog_panels arg0:h16 arg1:v mem:data_fd2_chapter_intro_dialog_anim_frame_idx+0:4 mem:data_fd2_chapter_intro_dialog_subframe_anim_counter+0:4 mem:data_fd2_ui_menu_cursor_idx+0:4 mem:data_fd2_ui_menu_scroll_offset+0:4 mem:data_fd2_ui_menu_list_item_count+0:4 mem:data_fd2_shared_menu_party_member_count+0:4
```

結果：兩邊各 15 次呼叫、15 種共同指紋，計數全部相等；合計 133195 條指令、字串重複 14394 次。`epilogue` 排除的 `JMP` 在原版執行 17 次，就是模式 3 的三次呼叫畫的格數（6、6、5）。
