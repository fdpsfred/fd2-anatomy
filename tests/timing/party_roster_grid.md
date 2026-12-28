# 隊員名單格子的逐次呼叫計數

`fd2_render_party_roster_grid(highlight_idx, surface_offset)`（`src/gfx/rndmenu.c`，原版 0x2EA90）是時序敏感的一般 C 函式，畫隊員名單的一頁：每格是一名隊員的角色圖示與名字，最多 6 格。`fd2_party_roster_single_select_loop` 打開名單時呼叫它一次，畫進滑入用的緩衝區（0x2E766），游標每移動一次再在螢幕上重畫一次（0x2E7F5）。等鍵的期間由 `fd2_render_town_menu_panels` 的模式 3 呼叫（0x2DAA6）：開始等鍵時一次，之後面板畫格每推進一格一次。

驅動：從補拍快照 `snap/town_shop_menu_ch10.md`（CH10 武器店選單，隊員 11 人、角色圖示都在快取中）直接呼叫，目的位址是測試緩衝區。每次先以 `set` 寫入三個全域：動畫計數（`data_fd2_ui_menu_char_sprite_anim_phase`）由計時推進，兩邊快照的值不一定相同；捲動位移與隊員數換成走得到各條路徑的值。捲動位移在這份名單中都是偶數（0x2E72D 設為 0，0x2E7DE、0x2E839 每次加減 2），所以最後一頁不滿時恰好少一格。隊員數只取不大於 11 的值，讀到的都是快照中真實的隊員。

下表的呼叫讓函式的 5 個條件跳躍（0x2EAAC、0x2EAC1、0x2EAD9、0x2EB29、0x2EBC8）兩個方向都走到。隊員數 3 與 0 是刻意取的邊界值，遊戲中不會出現：新遊戲在第 1 章開始時就加入 4 名隊員（0x327F7、0x32801、0x3280B、0x32815），之後只增加不減少。

| 隊員數 | 捲動位移 | 游標 | 動畫計數 | 涵蓋的路徑 |
| --- | --- | --- | --- | --- |
| 11 | 0 | 0 | 0 | 多於 6 人，整頁 6 格（0x2EAC3），選取第 1 格 |
| 11 | 4 | 7 | 1 | 位移 + 6 小於人數（0x2EAD9 跳走），選取右欄的格子 |
| 11 | 6 | 10 | 2 | 位移 + 6 大於人數（0x2EAD9 不跳），畫 5 格（0x2EADB），選取最後一格 |
| 10 | 4 | 9 | 3 | 位移 + 6 等於人數，仍畫 6 格；計數 3 改用編號 1 的圖像（0x2EAAE） |
| 6 | 0 | 5 | 0 | 等於 6 人，不截斷（0x2EAC1 跳走） |
| 3 | 0 | 2 | 1 | 少於 6 人，最後一列只有一格 |
| 0 | 0 | 0 | 0 | 沒有隊員，迴圈一次都不執行（0x2EB29 跳走） |

指紋：

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_render_party_roster_grid` | `highlight_idx` 的值、入口時的動畫計數、隊員數與捲動位移 | 所有分支只看這四個值（0x2EAA9、0x2EABE、0x2EAD3、0x2EB25、0x2EBC4）；畫哪些角色圖示與名字，由捲動位移、動畫計數與快照中的隊員、角色圖示快取、文字決定，後三者兩邊相同。`surface_offset` 只加進目的位址（0x2EB06、0x2EBA4） |

畫角色圖示的 `fd2_tile_blit_24x24_with_dialog_bg_fill` 與畫名字的 `fd2_display_dialog_scene` 照常執行並計入。畫名字的每次呼叫，原版在結尾以 0x164E3 的 `JMP` 進入別的函式本體內相同的結尾，重建版有自己的結尾，以 `epilogue`（`shared_epilogue.tsv` 的紀錄）排除這一條。

```timing
snapshot tests/timing/snap/town_shop_menu_ch10.md
epilogue fd2_display_dialog_scene
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 0 buf0
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x01 0x00 0x00 0x00
call fd2_render_party_roster_grid 7 buf0
set data_fd2_shared_menu_party_member_count 0x0B 0x00 0x00 0x00    # 11
set data_fd2_ui_menu_scroll_offset 0x06 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x02 0x00 0x00 0x00
call fd2_render_party_roster_grid 10 buf0
set data_fd2_shared_menu_party_member_count 0x0A 0x00 0x00 0x00    # 10
set data_fd2_ui_menu_scroll_offset 0x04 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x03 0x00 0x00 0x00
call fd2_render_party_roster_grid 9 buf0
set data_fd2_shared_menu_party_member_count 0x06 0x00 0x00 0x00    # 6
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 5 buf0
set data_fd2_shared_menu_party_member_count 0x03 0x00 0x00 0x00    # 3
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x01 0x00 0x00 0x00
call fd2_render_party_roster_grid 2 buf0
set data_fd2_shared_menu_party_member_count 0x00 0x00 0x00 0x00    # 0
set data_fd2_ui_menu_scroll_offset 0x00 0x00 0x00 0x00
set data_fd2_ui_menu_char_sprite_anim_phase 0x00 0x00 0x00 0x00
call fd2_render_party_roster_grid 0 buf0
track fd2_render_party_roster_grid arg0:v arg1:x mem:data_fd2_ui_menu_char_sprite_anim_phase+0:4 mem:data_fd2_shared_menu_party_member_count+0:4 mem:data_fd2_ui_menu_scroll_offset+0:4
```

7 次呼叫的指紋各不相同。`epilogue` 排除的 `JMP` 在原版每畫一格名字執行一次，七次呼叫依序畫 6、6、5、6、6、3、0 格，共 32 次。
