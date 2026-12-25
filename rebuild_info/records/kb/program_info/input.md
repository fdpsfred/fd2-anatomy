# program_info/input.md

判斷者：agent
commit：38252d496

## L3-6 3:617b1bede58e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `input.c` 負責等待按鍵、讀取按鍵與 tick 停頓 | src src/input/input.c:25-38 fd2_check_keyboard_buffer_nonempty；src src/input/input.c:200-215 fd2_wait_n_bios_ticks；src src/input/input.c:816-846 fd2_wait_for_input_with_idle | 修改 | 原寫「所有時間節拍都靠 BIOS tick」；動畫也有以 `delay()` 停頓的，所以只說這個檔負責的部分 |
| 先比較頭尾指標，沒有按鍵就更新畫面，有按鍵才以 INT 16h AH=10h 讀出 | ghidra 0x11AB3-0x11B0F fd2_wait_for_input_with_idle；ghidra 0x10634-0x10645 fd2_check_keyboard_buffer_nonempty | 修改 | 原本開頭與結尾各說明一次，合併成一次 |

## L10-16 6:058d1f822038

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以線性位址直接存取 | ghidra 0x1062F-0x1063F fd2_check_keyboard_buffer_nonempty；ghidra 0x4DFC3 fd2_read_bios_midnight_tick | 修改 | 原表寫成 `0x040:001A` 的形式；程式用的是線性位址 |
| 0x41A 頭指標，與尾指標不同表示有按鍵 | ghidra 0x10634-0x1064C fd2_check_keyboard_buffer_nonempty；ext IBM PC BIOS 資料區 0040:001A | 保留 | |
| 0x41C 尾指標，寫成與頭指標相同就丟掉按鍵 | ghidra 0x4E032-0x4E03A fd2_clear_keyboard_buffer；ext IBM PC BIOS 資料區 0040:001C | 保留 | |
| 0x46C tick 計數，每秒約 18.2 次，午夜歸零 | ext IBM PC BIOS 資料區 0040:006C 與 INT 08h | 修改 | 原寫「DOS midnight tick counter」；這是 BIOS 的計數，不是 DOS 的 |
| 只讀低 16 位元 | run 以 Ghidra 列出 0x46C 的全部交叉參考並對照 src/ 中 `BIOS_TICK_WORD` 的使用處，都是 16 位元讀取；ghidra 0x4DFC8 fd2_read_bios_midnight_tick；src src/include/common.h:785-800 BIOS_TICK_WORD | 修改 | 補充；原文只在一個函式提到低 16 位元 |

## L20-30 10:c5b7a202a91c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_check_keyboard_buffer_nonempty` 的回傳值，不讀走按鍵 | ghidra 0x10620-0x10651 fd2_check_keyboard_buffer_nonempty | 保留 | |
| `fd2_clear_keyboard_buffer` 丟掉所有按鍵 | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer | 保留 | |
| `fd2_read_bios_midnight_tick` 只有調色盤循環動畫使用 | ghidra 0x4DFCE, 0x4E023 fd2_update_palette_cycle_anim；run 以 Ghidra 列出 0x4DFC0 的呼叫處，只有這 2 處 | 修改 | 補充；原文沒寫誰使用，容易以為等待函式都經過它 |
| `fd2_wait_one_bios_tick` 等到 tick 與上次結束時不同 | ghidra 0x1346A-0x13482 fd2_wait_one_bios_tick | 修改 | 原寫「等到 tick 前進 1 步」；它比較的是上次呼叫結束時的值，已經不同就不等 |
| `fd2_wait_n_bios_ticks` 從呼叫時起等 n 個 tick | ghidra 0x17AB3-0x17ADD fd2_wait_n_bios_ticks | 保留 | |
| `fd2_wait_ticks_or_keypress_with_palette` 的結束條件、調色盤動畫與清空緩衝區 | ghidra 0x1E5D1-0x1E608 fd2_wait_ticks_or_keypress_with_palette | 保留 | |
| 清空的用意；游標自動移動每格清一次；城鎮選單淡入後清一次 | src src/ui_menu/cursor.c:237-266 fd2_pan_cursor_to_tile_animated；ghidra 0x12D3B, 0x12D74 fd2_pan_cursor_to_tile_animated；ghidra 0x2CDAF-0x2CDC6 fd2_chapter_transition_menu | 修改 | 原寫呼叫時機是「游標動畫之間、音效觸發後、畫格邊界、對話切換之間」；多數呼叫處與音效或畫格無關，改舉兩個確定的例子 |

## L34-60 23:ebfc88c4b1d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x11AA8 用在戰場主迴圈，tick 改變時重畫 | ghidra 0x117F3 fd2_game_main_loop；ghidra 0x11ABC-0x11AF5 fd2_wait_for_input_with_idle；run 以 Ghidra 列出呼叫處，只有 0x117F3 | 保留 | |
| 0x12DAC 用在選擇目標格，tick 改變時重畫 | ghidra 0x117A9 fd2_wait_for_action_target_input；ghidra 0x12DC1-0x12DE4 fd2_wait_for_input_v2；run 以 Ghidra 列出呼叫處，只有 0x117A9 | 修改 | 補上用在哪裡 |
| 0x18B84 在剛顯示移動範圍時，重畫戰場與該單位的小型狀態面板 | src src/ui_menu/menu.c:411-423 fd2_player_action_menu_loop；ghidra 0x18BB4-0x18C68 fd2_wait_input_with_status_panel_repaint | 保留 | |
| 0x17898 是戰場的十字選單，每一圈都重畫，圖示每 4 個 tick 換圖 | ghidra 0x178AD-0x1797D fd2_wait_input_with_dialog_repaint；ghidra 0x17810 fd2_settings_menu_input_step；src src/input/input.c:536-565 fd2_wait_input_with_dialog_repaint | 修改 | 原寫「設定／選項對話：重繪十字選單邊框」；實際重畫整個戰場與選單圖示，所有戰場十字選單都用它 |
| 0x16C57 用在對話、狀態畫面、法術選單，每 2 個 tick 推進一步 | ghidra 0x16D00-0x16DA6 fd2_wait_for_input_dialog_with_blink；src src/ui_menu/status.c:860；src src/spell/spellsel.c:225 fd2_spell_select_input_loop；repo program_info/dialog.md | 改成連結 | 眨眼與箭頭的細節在 dialog.md；補上對話以外的使用處 |
| 0x2D85F 用在設施選單、商店與隊員名單，每 2 個 tick 推進 | ghidra 0x2D901-0x2D9A1 fd2_wait_input_with_town_menu_blink；src src/ui_menu/chintro.c:38,618,760；src src/ui_menu/promote.c:125,244；src src/ui_menu/shop.c:93 | 保留 | |
| 0x32004 用在選擇出戰隊員，tick 改變時重畫整個畫面 | ghidra 0x3202B-0x3206C fd2_wait_input_with_recruitment_repaint；ghidra 0x31A29 fd2_run_recruitment_or_branch_screen | 修改 | 原寫「招募畫面」；這裡是選出戰隊員 |
| 前五個每圈呼叫調色盤循環動畫，後兩個不會 | ghidra 0x11ABC fd2_wait_for_input_with_idle；ghidra 0x12DC1 fd2_wait_for_input_v2；ghidra 0x18BB4 fd2_wait_input_with_status_panel_repaint；ghidra 0x178BA fd2_wait_input_with_dialog_repaint；ghidra 0x16D00 fd2_wait_for_input_dialog_with_blink；ghidra 0x2D901-0x2D9A1 fd2_wait_input_with_town_menu_blink；ghidra 0x32022-0x3206C fd2_wait_input_with_recruitment_repaint | 修改 | 原文讓人以為每個等待迴圈都有調色盤動畫 |
| 0x18B84 不讀走按鍵，由接下來的函式讀到 | ghidra 0x18BAB-0x18BB2 fd2_wait_input_with_status_panel_repaint；ghidra 0x18973, 0x18981 fd2_player_action_menu_loop | 修改 | 補上不讀走的後果 |
| 面板畫在游標的另一側 | ghidra 0x18B96-0x18BA6 fd2_wait_input_with_status_panel_repaint | 修改 | 補充 |
| 上次重畫的 tick 存在全域或暫存器 | ghidra 0x11AD2, 0x11AEF fd2_wait_for_input_with_idle；ghidra 0x12DCE-0x12DE1 fd2_wait_for_input_v2；ghidra 0x18BC1, 0x18C65 fd2_wait_input_with_status_panel_repaint | 修改 | 原文只寫了 0x12DAC |
| 重畫後才記下 tick；0x32004 先記再重畫 | ghidra 0x11ADF-0x11AEF fd2_wait_for_input_with_idle；ghidra 0x12DD4-0x12DE1 fd2_wait_for_input_v2；ghidra 0x18C58-0x18C65 fd2_wait_input_with_status_panel_repaint；ghidra 0x32040-0x3204C fd2_wait_input_with_recruitment_repaint | 修改 | 原文只寫了 0x11AA8 |
| 0x18B84 以外都讀鍵並換碼 | ghidra 0x11AF7-0x11B3F fd2_wait_for_input_with_idle；ghidra 0x12DE6-0x12E2E fd2_wait_for_input_v2；ghidra 0x16DD0-0x16E18 fd2_wait_for_input_dialog_with_blink；ghidra 0x17982-0x179CA fd2_wait_input_with_dialog_repaint；ghidra 0x2D9A7-0x2D9EF fd2_wait_input_with_town_menu_blink；ghidra 0x3206E-0x320C2 fd2_wait_input_with_recruitment_repaint | 修改 | 原寫「所有等待迴圈共用同一套收尾」；0x18B84 不讀鍵，0x32004 多換一個空白鍵 |
| 自己讀鍵的只有這五個函式 | run 以 Ghidra 列出 `int386`（0x36D98）的全部呼叫處，扣掉 INT 10h、DPMI 與上表的函式後剩這五處 | 修改 | 新增；原文讓人以為讀鍵都經過等待函式 |
| 標題選單直接等待 | ghidra 0x1FE48-0x1FE5B fd2_title_attract_and_main_menu；src src/anim/aniend.c:271-305 fd2_title_attract_and_main_menu | 修改 | 新增 |
| 存檔欄位選單沒有頭像時直接等待，否則用 0x16C57 | src src/save/save.c:668-688 fd2_save_slot_selector_ui；ghidra 0x3064E-0x30661 fd2_save_slot_selector_ui | 修改 | 新增 |
| 城鎮選單每 4 個 tick 推進一次 | ghidra 0x2CDC6-0x2CE25 fd2_chapter_transition_menu | 修改 | 新增 |
| 是／否確認框 | ghidra 0x19B07-0x19D74 fd2_dialog_yes_no_prompt_loop；repo program_info/dialog.md | 改成連結 | 新增；細節在 dialog.md |
| 戰術俯瞰圖按任何鍵返回，值不使用 | src src/ui_menu/menufld.c:529-580 fd2_open_tactical_overview_zoom；ghidra 0x202E7-0x202FA fd2_open_tactical_overview_zoom | 修改 | 新增 |

## L62-63 2:fb82432833b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 隊伍狀態總覽等到按鍵後清空緩衝區，不讀鍵 | src src/ui_menu/status.c:476-494 fd2_open_party_status_overview_screen；ghidra 0x1B2EE, 0x1B389 fd2_open_party_status_overview_screen | 修改 | 新增 |

## L67-93 25:ce8f27e1bd25

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描碼在 AH、字元在 AL；數字鍵盤與編輯鍵共用掃描碼 | ext INT 16h AH=10h 的規格；src src/include/input.h:23-42 bios_scancode；ghidra 0x32089-0x3209C fd2_wait_input_with_recruitment_repaint | 修改 | 原本只有部分列寫出數字鍵盤的鍵 |
| 各掃描碼對應的按鍵 | src src/include/input.h:23-42 bios_scancode；ext PC 鍵盤 scan code set 1 | 修改 | 原表把每個鍵在戰場主迴圈的動作也寫在這裡，與 ui_menu.md 重複，改成連結 |
| 空白鍵只有 0x32004 換成 Enter，比較字元 0x20 | ghidra 0x3209C-0x320A8 fd2_wait_input_with_recruitment_repaint | 保留 | |
| 0x52 是 Insert，換成 Enter；0x53 是 Delete，換成 Esc | ghidra 0x11B20-0x11B38 fd2_wait_for_input_with_idle；src src/include/input.h:23-42 bios_scancode | 修改 | 原寫 0x53 是「Numpad .」，漏了 Delete |
| 哪些畫面照「換成」一欄換碼 | ghidra 0x30669-0x3071D fd2_save_slot_selector_ui；ghidra 0x19D7C-0x19DF2 fd2_dialog_yes_no_prompt_loop；ghidra 0x2CE34-0x2CE41 fd2_chapter_transition_menu；src src/anim/aniend.c:276-305 fd2_title_attract_and_main_menu；src src/field/chtrans.c:457-496 fd2_chapter_transition_menu | 修改 | 新增；原本分散寫在 dialog.md、save.md 與 town_menu.md，收到這裡 |
| 0xE0 是數字鍵盤的 Enter 與「/」，換成 Enter | ghidra 0x11B19-0x11B25 fd2_wait_for_input_with_idle；ext INT 16h AH=10h 對數字鍵盤 Enter 回傳 E00Dh、對「/」回傳 E02Fh | 修改 | 原寫「擴展鍵前綴」；INT 16h 的方向鍵等在 AH 仍是自己的掃描碼，只有這兩個鍵的 AH 是 0xE0 |
| 戰場主迴圈各鍵的動作 | repo program_info/ui_menu.md；src src/ui_menu/menu.c:197-345 fd2_game_main_loop | 改成連結 | 原表重複 ui_menu.md 的內容 |
| G 鍵在戰場沒有作用 | ghidra 0x119B5-0x119B8 fd2_game_main_loop；ghidra 0x11AA3 fd2_game_main_loop | 修改 | 原寫「保留 no-op（章節特定用途）」；沒有任何章節用途的證據 |
| G 鍵在城鎮選單換樂曲 | ghidra 0x2CE4D-0x2CE6D fd2_chapter_transition_menu；repo resource_info/fdmus.md | 改成連結 | 新增 |
| 城鎮選單比對各章的隱藏熱鍵 | ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu；repo assets/tables/chapter_town_metadata.md | 改成連結 | 新增 |

## L95-119 19:43fd26036d9e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 確認回傳 1，Esc 回傳 −1；結果是游標所在的格子 | ghidra 0x1170F, 0x117B0-0x117B9 fd2_wait_for_action_target_input；src src/spell/spellsel.c:399-411,424-438 | 保留 | |
| 方向鍵移動一格並播放音效 | ghidra 0x1178D-0x117E5 fd2_wait_for_action_target_input | 修改 | 新增；原文只有一句話介紹這個函式 |
| Enter、空白鍵確認，不符合條件沒有反應 | ghidra 0x11629-0x11769 fd2_wait_for_action_target_input | 修改 | 新增 |
| Z、數字鍵盤 5 依序移到候選，最後回到第一個 | ghidra 0x1176B-0x11788 fd2_wait_for_action_target_input | 修改 | 新增 |
| 一開始移到第一個候選；沼澤怪物不移 | ghidra 0x115EE-0x1161C fd2_wait_for_action_target_input；src src/include/common.h:508 | 修改 | 新增 |
| 0～3 的條件與陣營 | ghidra 0x115DC-0x115EA, 0x11722-0x11769 fd2_wait_for_action_target_input；ghidra 0x147B0-0x147F9 fd2_scan_chars_within_manhattan_range；src src/include/common.h:92-97 team_filter | 修改 | 新增 |
| 0～3 用在攻擊、法術、使用與交付道具 | src src/ui_menu/menu.c:609；src src/spell/spellsel.c:399,432；src src/ui_menu/status.c:704,761 | 修改 | 新增 |
| 4 只要在標出的範圍內；用在移動與以施法者為中心的法術 | ghidra 0x1173F-0x1174A fd2_wait_for_action_target_input；src src/ui_menu/menu.c:423 fd2_player_action_menu_loop；src src/spell/spellsel.c:458-462 | 修改 | 新增 |
| 5 只能取消；用在範圍內沒有敵軍時 | ghidra 0x11719-0x1171C fd2_wait_for_action_target_input；src src/spell/spellsel.c:455-462 | 修改 | 新增 |
| 6 是傳送的目的地；沒有其他活著的單位，地形走得進 | ghidra 0x11640-0x11709 fd2_wait_for_action_target_input；src src/spell/spellsel.c:409；src src/ui_menu/status.c:724 | 修改 | 新增 |
| 值是 6 時第二個參數是單位編號，不檢查標出的範圍 | ghidra 0x115D1-0x115DA, 0x11637-0x1163A fd2_wait_for_action_target_input | 修改 | 新增 |
| 地形的查法 | repo program_info/pathfind.md；ghidra 0x116B6-0x116DC fd2_wait_for_action_target_input | 改成連結 | 新增；換列的規則在 pathfind.md |

## L123-141 15:41ac30a24886

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個 tick 約 55 毫秒 | ext BIOS tick 每秒約 18.2 次，1/18.2 秒約 55 毫秒 | 保留 | |
| `fd2_wait_n_bios_ticks` 有 96 處呼叫，55 處等 1 個 tick，寫死的最長 0x50 | run 掃描 FD2.EXE 程式碼中目標為 0x17AA9 的 CALL 與它前面的 PUSH：共 96 處，`PUSH 1` 有 55 處，最大的立即值是 0x50；src src/anim/aniend.c:638 fd2_play_game_ending_cinematic | 修改 | 原寫三個「常用值」並說 6 是施法後的停頓；改成實際統計的結果 |
| `fd2_wait_one_bios_tick` 只有四個走路動畫使用 | src src/anim/aniwalk.c:135 fd2_walk_step_down；src src/anim/aniwalk.c:220 fd2_walk_step_left；src src/anim/aniwalk.c:326 fd2_walk_step_up；src src/anim/aniwalk.c:417 fd2_walk_step_right；run 以 Ghidra 列出 0x13460 的呼叫處，只有 4 處 | 修改 | 新增 |
| 畫格已經超過一個 tick 就不再等 | ghidra 0x1346A-0x13482 fd2_wait_one_bios_tick | 修改 | 新增 |
| 中毒與異常狀態解除 10 個 tick，獲得經驗值 11 個 tick | src src/battle/btl_turn.c:67-74,101-109 fd2_tick_status_effects_and_show_messages；src src/battle/btl_turn.c:1209 fd2_process_xp_and_level_up_for_char；ghidra 0x1A92F, 0x1AA02 fd2_tick_status_effects_and_show_messages；ghidra 0x1E506 fd2_process_xp_and_level_up_for_char | 修改 | 新增；原文只說明函式本身 |
| tick 當成有號數，由正轉負的時機 | ghidra 0x17ABC, 0x17AC9 fd2_wait_n_bios_ticks；ghidra 0x1E5D6, 0x1E5EA, 0x1E5F8 fd2_wait_ticks_or_keypress_with_palette；ghidra 0x16D0A-0x16D0E fd2_wait_for_input_dialog_with_blink；ext 65536 個 tick 約 1 小時；ext BIOS 在計數到 0x1800B0 時歸零，低 16 位元的最後一個值是 0x00AF | 修改 | 原寫「低字為 0xFFFF 會存成 0xFFFFFFFF」，沒有說明影響；真正的界線是 0x7FFF 到 0x8000 |
| `fd2_wait_n_bios_ticks` 差值是負數就加 0x10000，跨過午夜時提早結束 | ghidra 0x17ACC-0x17ADD fd2_wait_n_bios_ticks | 修改 | 原寫兩個函式都處理了換日的迴繞；`fd2_wait_one_bios_tick` 只比較是否相同，而加 0x10000 只對由正轉負正確，跨過午夜時算出的值不對 |
| `fd2_wait_ticks_or_keypress_with_palette` 提早結束 | ghidra 0x1E5F3-0x1E5FF fd2_wait_ticks_or_keypress_with_palette | 修改 | 新增 |
| 城鎮選單與十字選單立刻推進一步 | ghidra 0x2D911-0x2D91A fd2_wait_input_with_town_menu_blink；ghidra 0x178C8-0x178D5 fd2_wait_input_with_dialog_repaint | 修改 | 新增 |
| `fd2_wait_for_input_dialog_with_blink` 會停住 | ghidra 0x16D13-0x16D18 fd2_wait_for_input_dialog_with_blink；repo program_info/dialog.md | 改成連結 | 新增；完整說明在 dialog.md |
| 只比較是否改變的函式沒有影響 | ghidra 0x11AD9 fd2_wait_for_input_with_idle；ghidra 0x12DCE fd2_wait_for_input_v2；ghidra 0x18BC1 fd2_wait_input_with_status_panel_repaint；ghidra 0x32033 fd2_wait_input_with_recruitment_repaint；ghidra 0x13472 fd2_wait_one_bios_tick | 修改 | 新增 |
| 未能以 runtime 確認 | infer 上面各列都由 asm 的比較與加減得出，沒有實際跑過這兩個時刻 | 修改 | 新增；註明依據 |

## L145-156 11:9239580e1a4b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `data_fd2_input_int16_regs` 由 INT 10h 與 INT 16h 共用 | ghidra 0x25D66-0x25D7B main；ghidra 0x11AFE-0x11B0A fd2_wait_for_input_with_idle；ghidra 0x53A8D data_fd2_input_int16_regs | 保留 | |
| AL 是字元、AH 是功能號與掃描碼，換碼直接改 AH | src src/include/input.h:66-68；ghidra 0x11AF7, 0x11B12-0x11B3F fd2_wait_for_input_with_idle | 保留 | |
| 0x539F0 只寫入，遊戲沒有讀取 | ghidra 0x11AC9 fd2_wait_for_input_with_idle；run 以 Ghidra 列出 0x539F0 的交叉參考：0x11AC9 寫入，另一處 0x3CB65 是啟動時清空資料區，沒有讀取 | 保留 | |
| 0x539F2 是上次重畫後的 tick | ghidra 0x11AD2, 0x11AEF fd2_wait_for_input_with_idle | 保留 | |
| 0x53A0C 是 `fd2_wait_one_bios_tick` 上次結束時的 tick | ghidra 0x13472, 0x13482 fd2_wait_one_bios_tick | 保留 | |
| 0x53A2C 是 `fd2_wait_n_bios_ticks` 開始等待時的 tick | ghidra 0x17ABF, 0x17ACC, 0x17AE7 fd2_wait_n_bios_ticks | 保留 | |
| 0x54127 是上次重畫時的 tick | ghidra 0x32033, 0x32043 fd2_wait_input_with_recruitment_repaint | 保留 | |
| 0x53C13、0x53C17 與確認框共用 | ghidra 0x178C8-0x178F8 fd2_wait_input_with_dialog_repaint；ghidra 0x19B21-0x19B51 fd2_dialog_yes_no_prompt_loop；repo program_info/dialog.md | 改成連結 | 新增；原表漏了這兩個變數，內容在 dialog.md |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」的函式清單 | src src/input/input.c:816-846 fd2_wait_for_input_with_idle | 刪除 | 與後面的函式表重複 |
| 0x11AA8 的虛擬碼流程 | ghidra 0x11AA8-0x11B47 fd2_wait_for_input_with_idle | 刪除 | 內容正確，但只是把程式再寫一次；重點已併入函式表與說明 |
| 等待期間重畫的是「游標閃爍動畫」，調色盤動畫是「水／火炬等」 | ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame | 刪除 | 重畫的是整個戰場，不只是游標；調色盤動畫的用途屬於 gfx.md |
| Esc 與數字鍵盤 5「切換下一個可行動角色」等動作說明 | src src/ui_menu/menu.c:212-239 fd2_game_main_loop | 刪除 | 內容正確，與 ui_menu.md 的表重複 |
| `data_fd2_ui_play_active_flag` 的說明 | ghidra 0x1AD1B fd2_render_terrain_info_hud_panel | 刪除 | 與鍵盤輸入無關；它控制地形資訊面板，應寫在 gfx.md |
| 直接讀緩衝區可以避免每輪呼叫 INT 的負擔、與讀 tick 同步較佳 | src src/input/input.c:25-38 fd2_check_keyboard_buffer_nonempty | 刪除 | 猜測原作者的用意，沒有證據 |
| 這種寫法在 90 年代初的 DOS 保護模式遊戲很常見 | src src/input/input.c:25-38 fd2_check_keyboard_buffer_nonempty | 刪除 | 與本作無關，也沒有證據 |
