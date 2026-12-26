# program_info/ui_menu.md

判斷者：agent
commit：9d9a3068e

## L3-3 1:b035198d54c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件涵蓋戰場的操作與選單；城鎮的選單在 town_menu.md | src src/ui_menu/menu.c:197-344 fd2_game_main_loop；repo program_info/town_menu.md | 修改 | 原寫「每 frame 輸入分派、三層游標、field-command modal」，改用淺白的說法 |

## L5-11 7:6aa9256cbf35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個原始檔的內容 | src src/ui_menu/menu.c:197-344 fd2_game_main_loop；src src/ui_menu/cursor.c:36-55 fd2_cursor_move_up；src src/ui_menu/menufld.c:43-192 fd2_handle_tile_event_interaction；src src/ui_menu/menucfg.c:33-90 fd2_game_options_menu_loop；src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch | 修改 | 原「驗證對象」清單列出的函式與後面各節重複，改成只說明檔案內容；補上 status.c |

## L13-23 10:295f01b9944d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選單的層次 | src src/ui_menu/menu.c:33-167 fd2_field_command_menu_loop；src src/ui_menu/menufld.c:223-427 fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menu.c:380-493 fd2_player_action_menu_loop；src src/ui_menu/menu.c:538-659 fd2_player_inline_action_menu_dispatch；src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch | 修改 | 原本沒有整體的關係圖，補上 |

## L25-28 3:23cf002cfce1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| main 反覆呼叫，每次等一個按鍵、處理後返回 | ghidra 0x25DCE-0x25E76 main；ghidra 0x117F3 fd2_game_main_loop | 修改 | 原寫每 frame 呼叫一次；函式會一直等到有按鍵才返回 |
| 等待方法與掃描碼 | repo program_info/input.md | 改成連結 | 原表列出掃描碼，與 input.md 重複；改用按鍵名稱 |

## L30-37 8:1c2ec953b60c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Esc、Z、數字鍵盤 5 移到下一個還沒行動的我方單位，麻痺的也算 | ghidra 0x1180B-0x1187A fd2_game_main_loop | 修改 | 補上麻痺的單位沒有排除 |
| F1、PgUp 開俯瞰圖；F2、Home 開狀態畫面 | ghidra 0x119BE-0x11A1C fd2_game_main_loop | 修改 | 原表寫了 0x49、0x47 但只標 F1、F2；它們是 PgUp 與 Home |
| 方向鍵播放音效 0 再移動一格 | ghidra 0x11A24-0x11A9E fd2_game_main_loop | 保留 |  |
| G 鍵沒有作用 | ghidra 0x119B5-0x119B8 fd2_game_main_loop | 修改 | 原寫「保留 no-op（章節專用預留）」；程式只有比較與返回，沒有預留給章節的證據 |

## L39-40 2:8fd1dfe3b35d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 搜尋的起點存在 0x53AE9，找到後記下後一個；讀檔與我方回合開始時設回 0 | src src/ui_menu/menu.c:197-344 fd2_game_main_loop；src src/life/main.c:560；src src/battle/btl_turn.c:794 | 修改 | 原本沒有寫，補上 |

## L42-47 5:fe3d5fd883cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有單位時開指令選單，陣亡的不算 | ghidra 0x118BC-0x118D5 fd2_game_main_loop；ghidra 0x12C46-0x12C51 fd2_find_char_at_cursor_pos | 保留 |  |
| 沼澤怪物與龍沒有反應 | ghidra 0x118F8-0x1190C fd2_game_main_loop；ghidra 0x119FC-0x11A10 fd2_game_main_loop；repo assets/races.md | 修改 | 原寫 portrait_id == 0x79 與 archetype_flag == 10 的「特殊標記格」；兩個欄位現名是 form_id 與 race_id，指的是沼澤怪物與龍這兩種單位 |
| 沒行動、沒有麻痺的我方單位進入行動；其他顯示狀態畫面 | ghidra 0x1190C-0x1194D fd2_game_main_loop | 保留 |  |

## L49-55 6:68c5a5c9ca03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 返回後的五個步驟與順序 | ghidra 0x1194F-0x119A6 fd2_game_main_loop；ghidra 0x13594-0x135D4 fd2_check_all_player_acted_or_incapacitated | 修改 | 原寫只在行動結束後執行；看完狀態畫面也走同一段。最後一步是踩格事件 |
| 回合、勝敗與踩格事件的細節 | repo program_info/field.md | 改成連結 | 細節的正本在 field.md |

## L57-58 2:0805a737372a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳 0 繼續；選離開回傳 −1，main 結束程式 | ghidra 0x118BC-0x118D5 fd2_game_main_loop；ghidra 0x25E7C-0x25EB6 main | 修改 | 原寫非 0 是離開內迴圈，沒有說明結果 |
| 勝敗由 main 檢查 0x53ECC | ghidra 0x25DD5-0x25E09 main | 修改 | 原本沒有寫，補上 |

## L62-71 8:449646cacb06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 視窗 13 欄 × 8 列 | ghidra 0x11BC1 fd2_cursor_move_down；ghidra 0x11C20 fd2_cursor_move_right | 修改 | 原本沒有寫，補上 |
| 八個座標變數與它們的關係 | ghidra 0x11B52-0x11B87 fd2_cursor_move_up；ghidra 0x11BA5-0x11BE6 fd2_cursor_move_down；ghidra 0x11C04-0x11C45 fd2_cursor_move_right | 保留 |  |

## L75-81 6:6d757f068cd8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖邊緣只重畫；視窗外側兩格內捲動；其他移動游標 | ghidra 0x11B52-0x11B97 fd2_cursor_move_up；ghidra 0x11BA5-0x11BF6 fd2_cursor_move_down；ghidra 0x11C04-0x11C55 fd2_cursor_move_right；ghidra 0x11C63-0x11CA8 fd2_cursor_move_left | 保留 |  |
| 0x51A83 是 0 時不重畫 | ghidra 0x11B87-0x11B8E fd2_cursor_move_up | 修改 | 原把 0x51A83 叫 battle_anim_phase，說成「沒有動畫進行中」；它是游標的畫法，0 表示不顯示游標。「等主迴圈下一 tick 重畫」也沒有根據 |
| 畫法的各個值 | repo program_info/gfx.md | 改成連結 | 正本是 gfx.md「游標與效果範圍」 |

## L85-91 6:6fa7629d953b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個自動移動函式的行為 | src src/ui_menu/cursor.c:236-266 fd2_pan_cursor_to_tile_animated；src src/ui_menu/cursor.c:281-286 fd2_pan_cursor_to_char；src src/ui_menu/cursor.c:308-336 fd2_pan_cursor_and_window；ghidra 0x135DD fd2_pan_cursor_and_window | 修改 | 原「鏡頭」一節只有一句；補上順序、等待與游標如何移動 |
| 不檢查目標是否在地圖內 | src src/ui_menu/cursor.c:236-266 fd2_pan_cursor_to_tile_animated；src src/ui_menu/cursor.c:308-336 fd2_pan_cursor_and_window | 修改 | 原本沒有寫，補上 |

## L95-97 3:5e8bf2b961cb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走路函式依走路的單位的位置決定捲動或減 1 | ghidra 0x13053-0x13076 fd2_walk_step_left；ghidra 0x131DE-0x13205 fd2_walk_step_up | 保留 |  |
| 游標函式以有號數比較，負數時照常移動；當成無號數就會誤捲 | ghidra 0x11B62 fd2_cursor_move_up；ghidra 0x11BBA fd2_cursor_move_down；ghidra 0x11C19 fd2_cursor_move_right；ghidra 0x11C73 fd2_cursor_move_left | 修改 | 改寫成游標函式的行為，刪去重建過程中的錯誤事例 |

## L101-110 9:fa5a79ebf358

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依移動力標出可走的格子 | repo program_info/pathfind.md；ghidra 0x188BD-0x18928 fd2_player_action_menu_loop | 改成連結 | 移動花費列、敵方阻擋與佔據格子的規則改成連結；原寫 0x146D1 把其他角色與敵人的格子標為不可通行並不對，它只處理己方單位，而且可以穿過 |
| 等第一個按鍵時顯示小型狀態面板 | ghidra 0x18B84-0x18C1C fd2_wait_input_with_status_panel_repaint；ghidra 0x18C6D-0x18D7F | 修改 | 補上名字與等級 |
| 選目的地；Esc 時游標移回，回到戰場 | ghidra 0x189A2-0x189BE fd2_player_action_menu_loop；repo program_info/input.md | 保留 |  |
| 尋路、走路；選原來的格子就不移動 | src src/ui_menu/menu.c:380-493 fd2_player_action_menu_loop | 保留 |  |
| 移動後不能施法，三人例外 | repo program_info/spell.md；ghidra 0x18A5F-0x18A72 fd2_player_action_menu_loop | 改成連結 | 規則的正本是 spell.md |
| 取消選目標、法術清單或道具選單時重新開啟行動選單 | ghidra 0x18B2B-0x18B3D fd2_player_action_menu_loop；src src/ui_menu/menu.c:538-659 fd2_player_inline_action_menu_dispatch | 保留 |  |
| 完成行動後檢查落點的踩格事件 | ghidra 0x18B01-0x18B0C fd2_player_action_menu_loop；ghidra 0x18B5B-0x18B66 fd2_player_action_menu_loop | 保留 |  |

## L112-117 4:48465c4633cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有給過道具：撤回移動，重新選目的地；給過：留在原地並算行動過 | ghidra 0x18AA1-0x18AF7 fd2_player_action_menu_loop；ghidra 0x18B50-0x18B59 fd2_player_action_menu_loop | 保留 |  |
| 只有給予會設定旗標；換裝與丟棄不會復原 | ghidra 0x1BFA7 fd2_item_command_menu_dispatch；src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch；src src/ui_menu/menu.c:380-493 fd2_player_action_menu_loop | 修改 | 原本沒有寫，補上 |

## L119-121 3:e7b8c7889543

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 找不到路徑時直接返回，沒有釋放緩衝區，是原版的缺陷 | ghidra 0x18B24-0x18B29 fd2_player_action_menu_loop；ghidra 0x18B77 fd2_player_action_menu_loop；repo program_info/known_bugs.md | 修改 | 補上單位不移動也不算行動過 |
| 正常遊玩走不到 | ghidra 0x18928 fd2_player_action_menu_loop；repo program_info/pathfind.md | 修改 | 補上原因與例外；例外的正本是 pathfind.md |

## L123-130 7:0a3dd0449a5f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個選項的位置與執行內容 | src src/ui_menu/menu.c:538-659 fd2_player_inline_action_menu_dispatch；data FDOTHER.DAT[2] | 修改 | 補上位置；圖示與位置對得上 |
| 不能選的條件 | ghidra 0x18DDE-0x18E31 fd2_player_inline_action_menu_dispatch；ghidra 0x18E70-0x18EC8 fd2_player_inline_action_menu_dispatch | 修改 | 原寫道具「無可用道具」時停用，其實只看背包是不是空的；法術只看有沒有學會，不看 MP |

## L132-136 4:b13cc8715140

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 待機的三個步驟 | ghidra 0x19077-0x19094 fd2_player_inline_action_menu_dispatch | 修改 | 原把 tile-event 互動也寫成只有尚未移動時才做；它不論有沒有移動都做 |
| 休息的規則 | repo program_info/battle.md；ghidra 0x13FD4 fd2_ai_pass_turn_with_heal | 改成連結 | 正本是 battle.md |

## L138-139 2:73692d65ae6f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 道具與法術在展開之後才變灰 | ghidra 0x18E5C-0x18EC8 fd2_player_inline_action_menu_dispatch；repo program_info/known_bugs.md | 修改 | 原本沒有寫，補上；完整敘述歸 known_bugs.md |

## L141-141 1:6c9f9df25fdf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 施法的經驗值除以等級；使用道具得不到經驗值 | ghidra 0x19029-0x19045 fd2_player_inline_action_menu_dispatch；ghidra 0x1906B fd2_player_inline_action_menu_dispatch；repo program_info/spell.md | 改成連結 | 算法的正本是 spell.md |

## L143-150 7:d531026c58e2

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用：選有使用效果的道具，再選目標；取消時回到選道具 | src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch；src src/ui_menu/status.c:840-913 fd2_inventory_grid_input_step | 修改 | 原本沒有寫道具選單，補上 |
| 給予：相鄰的我方單位；背包滿時交換 | ghidra 0x1BC28-0x1BC58 fd2_item_command_menu_dispatch；ghidra 0x1BEBC-0x1BFA7 fd2_item_command_menu_dispatch | 修改 | 補上 |
| 裝備：職業能裝備才換，可以連續更換 | src src/ui_menu/status.c:936-987 fd2_equip_unequip_inventory_menu | 修改 | 補上 |
| 丟棄 | ghidra 0x1BFCD-0x1BFEC fd2_item_command_menu_dispatch | 修改 | 補上 |

## L152-152 1:62db4037f9f3

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 給予、裝備、丟棄後回到道具選單；背包空了回到行動選單 | ghidra 0x1BFF4 fd2_item_command_menu_dispatch；src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch；ghidra 0x1905B-0x19065 fd2_player_inline_action_menu_dispatch | 修改 | 補上 |

## L154-155 2:d4b75ffad2b1

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 背包中的移動規則 | src src/ui_menu/status.c:840-913 fd2_inventory_grid_input_step | 修改 | 補上 |
| 背包格式與使用效果 | repo program_info/town_menu.md；repo program_info/spell.md | 改成連結 | 正本在這兩份文件 |

## L157-158 2:b79e2a5f17c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 傳送法杖限希爾法、MP 上限至少 20，選完對象才檢查 | ghidra 0x1BDAD-0x1BDDE fd2_item_command_menu_dispatch；ghidra 0x1BE82-0x1BE85 fd2_item_command_menu_dispatch | 修改 | 補上；檢查的是 mp_max（+0x46），不是目前的 MP |

## L160-163 3:3d27356e509b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| MP 不足時使用傳送法杖，MP 變成極大的值 | ghidra 0x1BDD5-0x1BDDC fd2_item_command_menu_dispatch；repo assets/tables/item_effect.md；repo program_info/known_bugs.md | 修改 | 補一句話與連結 |
| 交換後沒有重算對方的能力值 | ghidra 0x1BF7E-0x1BFB2 fd2_item_command_menu_dispatch；repo program_info/known_bugs.md | 修改 | 補一句話與連結 |

## L165-172 6:697e65a71e01

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有寶箱或埋藏寶物且還沒取走時詢問 | src src/ui_menu/menufld.c:43-192 fd2_handle_tile_event_interaction；repo resource_info/fdshap.md；repo resource_info/fdfield.md | 修改 | 原只寫「tile-event 互動」，補上內容 |
| 道具、交換、金錢、其他三種結果 | src src/ui_menu/menufld.c:43-192 fd2_handle_tile_event_interaction；ghidra 0x19357 fd2_handle_tile_event_interaction；ghidra 0x194E3-0x194F3 fd2_handle_tile_event_interaction；ghidra 0x19509-0x19511 fd2_handle_tile_event_interaction；repo program_info/field.md | 修改 | 補上；事件函式的細節連到 field.md |

## L174-174 1:9378e74c419a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 換下裝備中的道具後沒有重算能力值 | ghidra 0x19332-0x1933C fd2_handle_tile_event_interaction；repo program_info/known_bugs.md | 修改 | 補一句話與連結 |

## L176-183 7:345415142dc4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個選項與執行內容 | src src/ui_menu/menu.c:33-167 fd2_field_command_menu_loop；ghidra 0x16FED fd2_field_command_menu_loop；ghidra 0x171B9 fd2_field_command_menu_loop；data FDOTHER.DAT[2]；repo assets/text/global_text.md | 修改 | 原表 idx 0 寫成 Save/Load/New Game、idx 1 寫成 End my turn、idx 3 寫成 Suspend，都不對：依序是系統、行軍、結束回合 |

## L185-187 3:fdfc2256a973

commit：8bf4054c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行軍時每個單位依序走向游標、執行踩格事件、標記已行動 | ghidra 0x170C8-0x1716A fd2_field_command_menu_loop；ghidra 0x14B78 fd2_ai_walk_to_target_tile | 修改 | 原寫在「End my turn」之下，並說執行 post-action consequence；實際執行的是踩格事件 |
| 行軍時麻痺的單位也會跟著走 | ghidra 0x170E4；ghidra 0x14B78 fd2_ai_walk_to_target_tile；run 以未修改的原版在第 28 章行軍，麻痺剩 3 回合的索爾從 (32,21) 走到 (33,23) | 修改 | 原來標為推論 |
| 要完成行動才觸發的事件，行軍不會觸發 | ghidra 0x13167-0x13175；repo program_info/field.md | 修改 | 原文沒有寫，補上 |

## L189-189 1:c74c287f421a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 說話者與拒絕時的文字 | src src/ui_menu/menu.c:33-167 fd2_field_command_menu_loop；ghidra 0x1716F fd2_field_command_menu_loop；repo assets/text/global_text.md | 修改 | 原寫顯示「Aborted」；文字是「是嗎？那麼就不要了」 |

## L191-198 7:533387f99c42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個選項與停用條件 | ghidra 0x19E25-0x19EAC fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x19EFA-0x19F1A fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:223-427 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原只列函式名稱，補上內容 |

## L200-201 2:559dddd5d700

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Esc 回到指令選單 | ghidra 0x19EEE-0x19EF5 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 補上 |
| 存讀檔流程 | repo program_info/save.md | 改成連結 | 正本是 save.md |
| 沒有戰場存檔時讀檔會結束遊戲 | ghidra 0x19E25-0x19E71 fd2_field_menu_status_save_load_quit_dispatch；repo program_info/save.md；repo program_info/known_bugs.md | 修改 | 補一句話與連結 |

## L203-204 2:12d49c91c4ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 總覽的內容與關閉方式 | src src/gfx/rndstat.c:870-925 fd2_render_party_status_overview_content；src src/ui_menu/status.c:444-511 fd2_open_party_status_overview_screen | 修改 | 原本沒有寫，補上 |
| 面板的滑動 | repo program_info/anim.md | 改成連結 | 正本是 anim.md |

## L206-213 7:59afd1968698

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個設定的位置、變數與初值 | src src/ui_menu/menucfg.c:33-90 fd2_game_options_menu_loop；src src/life/main.c:614；src src/life/main.c:759-787；ghidra 0x173A5 fd2_game_options_menu_loop；ghidra 0x173BA fd2_game_options_menu_loop | 修改 | 原只寫「偏好設定子選單」，補上內容 |

## L215-215 1:ae431397d4cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 切換後重新展開；音樂以 1 秒改變音量 | ghidra 0x17364-0x1739A fd2_game_options_menu_loop；src src/ui_menu/menucfg.c:33-90 fd2_game_options_menu_loop | 修改 | 補上 |

## L217-219 3:d225e3ccdc09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音樂音效與另兩項的切換方式不同；值不是 0 或 1 時關不掉 | ghidra 0x173A5-0x173C6 fd2_game_options_menu_loop；repo program_info/save.md；repo program_info/known_bugs.md | 修改 | 補一句話與連結 |

## L223-224 2:34e0053a517f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個選單共用；編號順序；游標變數 | src src/ui_menu/menucfg.c:125-192 fd2_open_cross_menu_with_slide；src src/include/ui_menu.h:44-50 menu_slot；ghidra 0x177FC fd2_settings_menu_input_step；repo program_info/dialog.md | 修改 | 原只說「多個 modal 共用」這個變數，補上編號的意義 |

## L226-232 7:c7aeaa9533f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個函式的用途 | src src/ui_menu/menucfg.c:305-315 fd2_select_first_enabled_menu_slot；src src/ui_menu/menucfg.c:125-192 fd2_open_cross_menu_with_slide；src src/ui_menu/menucfg.c:346-378 fd2_settings_menu_input_step；src src/ui_menu/menucfg.c:406-447 fd2_repaint_cross_menu_icons；src src/ui_menu/menucfg.c:226-284 fd2_close_cross_menu_with_slide | 修改 | 原本沒有寫，補上 |

## L234-234 1:b49751293b53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格之間沒有等待 | src src/ui_menu/menucfg.c:125-192 fd2_open_cross_menu_with_slide；src src/ui_menu/menucfg.c:226-284 fd2_close_cross_menu_with_slide | 修改 | 補上 |

## L236-237 2:ca9831c60954

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖示的來源與編號算法 | src src/ui_menu/menucfg.c:406-447 fd2_repaint_cross_menu_icons；data FDOTHER.DAT[2] | 修改 | 補上；逐張看過圖示 |

## L239-245 7:ee98593c95b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各選單的組號 | src src/ui_menu/menu.c:538-659 fd2_player_inline_action_menu_dispatch；src src/ui_menu/menu.c:33-167 fd2_field_command_menu_loop；src src/ui_menu/status.c:641-809 fd2_item_command_menu_dispatch；src src/ui_menu/menufld.c:223-427 fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menucfg.c:33-90 fd2_game_options_menu_loop；data FDOTHER.DAT[2] | 修改 | 補上；圖示內容與選項相符 |

## L247-247 1:a58fbc43cd34

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 底圖的保存與貼回 | repo program_info/dialog.md | 改成連結 | 正本是 dialog.md |

## L249-251 2:490fb6be7561

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每格 4×4，地圖高度超過 40 列時 3×3 | src src/ui_menu/menufld.c:468-584 fd2_open_tactical_overview_zoom；src src/include/ui_menu.h:286-308 | 修改 | 原只有函式名稱，補上 |

## L253-255 3:fca40e566131

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 縮小 7 格、畫方塊、放大 6 格 | src src/ui_menu/menufld.c:468-584 fd2_open_tactical_overview_zoom；ghidra 0x20246 fd2_open_tactical_overview_zoom | 修改 | 補上 |

## L257-257 1:530bcbb4ecbc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 畫格之間沒有等待 | src src/ui_menu/menufld.c:468-584 fd2_open_tactical_overview_zoom | 修改 | 補上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」的函式與資源檔清單 | src src/ui_menu/menu.c:197-344 fd2_game_main_loop | 刪除 | 只重複後面各節的名稱；有用的檔案說明已移到開頭的表 |
| 走位時座標錯誤是第一章開場「畫面捲到地圖底部」的成因 | ghidra 0x11BBA fd2_cursor_move_down | 刪除 | 描述的是重建過程中出現過的錯誤，不是原版的行為 |
| `fd2_wait_for_input_with_idle` 的步驟、換掉的掃描碼與回傳值 | repo program_info/input.md | 刪除 | 與 input.md「等待按鍵的函式」重複，主迴圈一節已連過去 |
| `fd2_play_sfx_with_handle` 是通用播放器，有 3 個 gate flag | repo program_info/audio.md | 刪除 | 與 audio.md 重複 |
| slot_disabled 的初值從 0x53F12 以 REP MOVSD 複製、選單樣板在 0x51E9F 與 0x53EF2 | ghidra 0x188A5-0x188B1 fd2_player_action_menu_loop | 刪除 | 編譯器放置區域陣列初值的方式，對了解行為沒有幫助 |
| 移動花費列的選法與 flood-fill、尋路函式 | repo program_info/pathfind.md | 刪除 | 與 pathfind.md 重複，改以連結說明 |
| 角色狀態畫面含 spell list overlay 與 3-buffer slide-in 動畫 | repo program_info/town_menu.md | 刪除 | 細節的正本是 town_menu.md |
