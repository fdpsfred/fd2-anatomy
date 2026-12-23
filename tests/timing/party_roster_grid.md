# 隊員名單格子的逐次呼叫計數

`fd2_render_party_roster_grid(highlight_idx, surface_offset)`（`src/gfx/rndmenu.c`，原版 0x2EA90）是時序敏感的一般 C 函式：`fd2_party_roster_single_select_loop` 等鍵時，`fd2_render_chapter_intro_dialog_panels` 的模式 3 每個動畫畫格呼叫它一次（0x2DAA6），重畫最多 6 格的頭像與名字。

驅動：從補拍快照 `snap/town_shop_menu_ch10.md`（CH10 武器店選單，隊員 11 人、頭像都在快取中）直接呼叫，目的是測試緩衝區。每次先以 `set` 寫入動畫計數（`data_fd2_chapter_intro_dialog_subframe_anim_counter`，由計時推進，兩邊快照的值不會相同）、捲動位移與隊員數。捲動位移在遊戲中都是偶數（0x2E7DE、0x2E839 每次加減 2），隊員數只取不大於 11 的值，讀到的都是快照中真實的隊員。

| 隊員數 | 捲動位移 | 游標 | 動畫計數 | 涵蓋的路徑 |
| --- | --- | --- | --- | --- |
| 11 | 0 | 0 | 0 | 多於 6 人，整頁 6 格（0x2EAC3），選取第 1 格 |
| 11 | 4 | 7 | 1 | 位移 + 6 小於人數，選取右欄的格子 |
| 11 | 6 | 10 | 2 | 位移 + 6 大於人數（0x2EAD9 不跳），畫 5 格（0x2EADB），選取最後一格 |
| 10 | 4 | 9 | 3 | 位移 + 6 等於人數，仍畫 6 格；計數 3 改用畫格 1（0x2EAAE） |
| 6 | 0 | 5 | 0 | 等於 6 人，不截斷（0x2EAC1 跳走） |
| 3 | 0 | 2 | 1 | 少於 6 人，最後一列只有一格 |
| 0 | 0 | 0 | 0 | 沒有隊員，迴圈一次都不執行（0x2EB29） |

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_party_roster_grid` | `highlight_idx` 的值、入口時的動畫計數、隊員數與捲動位移 | 所有分支只看這四個值（0x2EAA9、0x2EABE、0x2EAD3、0x2EB25、0x2EBC4）；頭像與名字由捲動位移與快照中相同的隊員、頭像快取、文字決定。`surface_offset` 只加進目的位址（0x2EB06、0x2EBA4） |

畫頭像的 `fd2_tile_blit_24x24_with_dialog_bg_fill` 與畫名字的 `fd2_display_dialog_scene` 照常執行並計入。畫名字的每次呼叫，原版在結尾以 0x164E3 的 `JMP` 進入別的函式本體內相同的結尾，重建版有自己的結尾，以 `epilogue`（`shared_epilogue.tsv` 的紀錄）排除這一條。

```timing
snapshot tests/timing/snap/town_shop_menu_ch10.md
epilogue fd2_display_dialog_scene
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 0 buf0
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x01 0x00 0x00 0x00
call fd2_render_party_roster_grid 7 buf0
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x06 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x02 0x00 0x00 0x00
call fd2_render_party_roster_grid 10 buf0
set data_fd2_shared_menu_party_member_count 0x0A 0x00 0x00 0x00    # 10
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x03 0x00 0x00 0x00
call fd2_render_party_roster_grid 9 buf0
set data_fd2_shared_menu_party_member_count 0x06 0x00 0x00 0x00    # 6
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 5 buf0
set data_fd2_shared_menu_party_member_count 0x03 0x00 0x00 0x00    # 3
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x01 0x00 0x00 0x00
call fd2_render_party_roster_grid 2 buf0
set data_fd2_shared_menu_party_member_count 0x00 0x00 0x00 0x00    # 0
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_chapter_intro_dialog_subframe_anim_counter 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 0 buf0
track fd2_render_party_roster_grid arg0:v arg1:x mem:data_fd2_chapter_intro_dialog_subframe_anim_counter+0:4 mem:data_fd2_shared_menu_party_member_count+0:4 mem:data_fd2_ui_menu_scroll_offset+0:4
```

結果：兩邊各 7 次呼叫、7 種共同指紋，計數全部相等；七次呼叫合計 179442 條指令、字串重複 18420 次。`epilogue` 排除的 `JMP` 在原版執行 32 次，就是七次呼叫畫的格數。
