# program_info/dialog.md

判斷者：agent
commit：b60f6d36d

## L3-5 3:9e4f9e212fd5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/dialog/dialog.c` 負責畫文字、外框、開關動畫、嘴型與是／否確認框 | src src/dialog/dialog.c:95-301 fd2_display_dialog_scene；src src/dialog/dialog.c:317-337 fd2_portrait_blink_animation_step；src src/dialog/dialog.c:523-597 fd2_assemble_dialog_frame_layered；src src/dialog/dialog.c:884-1098 fd2_dialog_yes_no_prompt_loop | 修改 | 原本用一條箭頭流程描述，只涵蓋其中一種對話框 |
| 文字格式、頭像、字模的正本 | repo resource_info/fdtxt.md；repo resource_info/dato.md；repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原本只寫檔名；格式都在 resource_info/ |

## L9-28 20:a8f9666e43d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_display_dialog_scene` 顯示一頁文字並執行控制碼 | ghidra 0x15F84-0x164E3 fd2_display_dialog_scene | 保留 | |
| `fd2_play_dialog_open_animation` 開啟動畫；`fd2_close_dialog_panels_then_slide_out_to_cursor` 關閉動畫 | ghidra 0x165AC-0x1685B fd2_play_dialog_open_animation；ghidra 0x16B43-0x16C52 fd2_close_dialog_panels_then_slide_out_to_cursor | 保留 | |
| `fd2_assemble_dialog_frame_layered` 拼出任意大小的外框 | ghidra 0x168B6-0x16B41 fd2_assemble_dialog_frame_layered | 保留 | |
| `fd2_paint_portrait_to_dialog_area` 在目前位置重畫一個畫格 | ghidra 0x16559-0x165AB fd2_paint_portrait_to_dialog_area | 保留 | |
| `fd2_portrait_blink_animation_step` 嘴型、音效與等待 | ghidra 0x164E8-0x16558 fd2_portrait_blink_animation_step | 修改 | 原本只寫嘴巴動畫，漏了它也播放打字音效並決定出字的速度 |
| `fd2_wait_for_input_dialog_with_blink` 等待按鍵 | ghidra 0x16C57-0x16E1F fd2_wait_for_input_dialog_with_blink | 保留 | |
| `fd2_scroll_portrait_dialog_text_up_one_line` 上捲一行 | ghidra 0x16E24-0x16F0A fd2_scroll_portrait_dialog_text_up_one_line | 保留 | |
| `fd2_dialog_open_speaker_portrait` 開啟滑入的對話框；`fd2_slide_panel_down_step` 畫一個畫格 | ghidra 0x1956B-0x196CA fd2_dialog_open_speaker_portrait；ghidra 0x1974C-0x197E0 fd2_slide_panel_down_step | 保留 | |
| 兩個滑出函式，差別是要不要重畫戰場 | ghidra 0x196CB-0x1974B fd2_close_battle_dialog_with_slide_out；ghidra 0x2D31B-0x2D391 fd2_close_intro_dialog_with_slide_out | 修改 | 原本漏列戰場用的那一個 |
| `fd2_show_portrait_dialog_with_input` 顯示結局動畫的一段對話 | ghidra 0x2C39B-0x2C404 fd2_show_portrait_dialog_with_input；run 列出 0x2C39B 的交叉參考，12 處都在 fd2_play_game_ending_cinematic | 修改 | 原本只列出名稱，沒有說明用途 |
| 是／否確認框的兩個函式 | ghidra 0x19953-0x19DF2 fd2_dialog_yes_no_prompt_loop；ghidra 0x197E5-0x1994E fd2_animate_dialog_page_advance_collapse | 保留 | |
| 畫一個字；保存與貼回十字選單下面的畫面 | ghidra 0x4EA2A-0x4EAE5 fd2_blit_glyph_1bpp_with_outline；ghidra 0x175A9-0x17642 fd2_backup_cross_menu_area_to_buffer；ghidra 0x17643-0x176B3 fd2_restore_cross_menu_area_from_buffer | 保留 | |

## L30-32 3:f7a5f1b26fcd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_scroll_map_bg_down_by_rows` 捲動第 24 章的戰場背景 | ghidra 0x24D22-0x24DF1 fd2_scroll_map_bg_down_by_rows；repo program_info/gfx.md | 改成連結 | 原本只把名稱列在清單中，沒有說明它與對話無關；捲動的機制在 gfx.md |
| `fd2_cleanup_dialog_sprite_buffer` 貼回一塊畫面並釋放，戰場動畫也用 | ghidra 0x15E71-0x15E9D fd2_cleanup_dialog_sprite_buffer；run 列出 0x15E71 的交叉參考，fd2_animate_attack_hit_sequence、fd2_run_full_turn_cycle、fd2_render_phase_banner_frame 等也呼叫 | 修改 | 原本只列出名稱 |

## L36-42 7:af7cdd678350

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 說話者對話框由控制碼開啟、由 `fd2_display_dialog_scene` 關閉，位置在上方或下方 | ghidra 0x16174, 0x1625E, 0x16397, 0x16413, 0x164C7-0x164D7 fd2_display_dialog_scene；run 列出 0x165AC 與 0x16B43 的交叉參考，全部在 fd2_display_dialog_scene | 修改 | 原寫「兩層入口」，說外層先開好頭像框、內層再逐字播放；其實是兩種互不相干的對話框 |
| 滑入式對話框由呼叫者開啟，一律在下方，由呼叫者呼叫滑出函式關閉 | ghidra 0x195E1-0x195F4 fd2_dialog_open_speaker_portrait；ghidra 0x2C3AF, 0x2C3F9 fd2_show_portrait_dialog_with_input；src src/ui_menu/shop.c:342-358 | 修改 | 同上 |
| 開啟動畫的差別 | ghidra 0x1661A-0x16699, 0x166E9-0x16846 fd2_play_dialog_open_animation；ghidra 0x196A2-0x196C7 fd2_dialog_open_speaker_portrait | 保留 | |
| 說話者對話框用在章節劇情；滑入式用在系統訊息、戰場訊息、城鎮設施、結局動畫 | run 解出 FDTXT.DAT，說話者控制碼只出現在第 0 筆以外；run 列出 0x1956B 的交叉參考，共 26 個函式：戰場選單、踩格事件、掉落、升級、狀態訊息、城鎮選單、存讀檔、結局 | 修改 | 原寫「外層由選單、過場、章節事件開啟」；章節劇情多半走控制碼 |

## L46-60 13:60d33d2d77e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式原型 | src src/dialog/dialog.c:95-100 fd2_display_dialog_scene；ghidra 0x15F84 fd2_display_dialog_scene | 修改 | 參數名改成 `src/` 的寫法 |
| `text_base` 是一筆文字，`page_idx` 是頁碼，由頁表取得起點 | ghidra 0x15F95, 0x15FB5-0x15FBD fd2_display_dialog_scene；run 列出 0x53A79 與 0x53A7D 的交叉參考 | 修改 | 原寫「通常是本章文字」，漏了全遊戲共用文字 |
| `render_pos` 是位址、`render_pitch` 是列距，目的地可以是緩衝區 | ghidra 0x15FF5-0x1600B fd2_display_dialog_scene；src src/anim/aniend.c:771-774 fd2_play_final_chapter_30_ending | 修改 | 原本沒有說明 |
| 三個顏色直接交給畫字的函式，背景 0 不填底色 | ghidra 0x1645F-0x16477 fd2_display_dialog_scene；ghidra 0x4EA70-0x4EA72 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| `line_height` 是行距：19、結局的角色介紹 20、旁白 25 列 | ghidra 0x15FF5-0x16002, 0x1634A-0x16360 fd2_display_dialog_scene；src src/include/dialog.h:167-171；src src/anim/aniend.c:771-774,906-909 fd2_play_final_chapter_30_ending | 修改 | 原把第 8 個參數寫成 glyph_height（字高）；它是與行數相乘的行距 |
| `blink_flag` 不是 0 時逐字顯示，0 時一次畫完 | ghidra 0x16497-0x164A2 fd2_display_dialog_scene | 修改 | 原本沒有說明 |
| 回傳下一個字的位址，供插入文字接續 | ghidra 0x1607B, 0x164E1 fd2_display_dialog_scene | 保留 | |
| 選單、狀態畫面與清單的文字也由它畫 | run 列出 0x15F84 的交叉參考，含 fd2_render_full_char_stat_panel、fd2_render_shop_item_grid、fd2_draw_spell_selection_list、fd2_render_save_slot_grid | 修改 | 原本沒有寫，補上 |

## L62-64 3:88831085db60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐個讀 16-bit 值直到 `END`，負數是控制碼 | ghidra 0x1630D-0x16313 fd2_display_dialog_scene；repo resource_info/fdtxt.md | 改成連結 | 原本逐碼列出 10 個控制碼，與 fdtxt.md 重複；其中 0xFFEF、0xFFEE 寫「載敵方」、0xFFED、0xFFEC 寫「載友方」不對，前兩個以角色編號找單位，後兩個是戰場單位陣列的位置，都不分敵我（0x16183、0x1626D、0x163A1～0x163B7、0x1641D～0x16433） |
| 畫完一字往右移 16 像素；不自動換行也不檢查範圍 | ghidra 0x1645F-0x16482 fd2_display_dialog_scene | 修改 | 後半句原本沒有寫 |
| 插入共用文字時以固定的顏色與行距遞迴呼叫 | ghidra 0x16055-0x16078, 0x1608B-0x160A3 fd2_display_dialog_scene | 修改 | 原本沒寫不沿用外層的設定 |

## L68-74 5:411cb2562cba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有按鍵時每 2 次換一個嘴型、播放音效、等 1 tick | ghidra 0x164F2-0x16550 fd2_portrait_blink_animation_step；ghidra 0x17AA9-0x17AEC | 修改 | 原本沒有寫音效與等待 |
| 有按鍵時剩下的文字不停頓，到 `PAGE_BREAK` 或換人說話才恢復 | ghidra 0x16486-0x1649C, 0x1603C, 0x16208 fd2_display_dialog_scene | 修改 | 原本沒有寫，補上 |
| 只檢查不讀走，所以接下來的等待會讀到同一個鍵 | ghidra 0x10620-0x10651；ghidra 0x164B3-0x164BF fd2_display_dialog_scene；ghidra 0x16CF3-0x16CFA, 0x16DD0-0x16DE3 fd2_wait_for_input_dialog_with_blink；run 檢視 0x15F84～0x164E7，沒有呼叫清空鍵盤緩衝區的 0x4E031 | 修改 | 原本沒有寫，補上 |
| 呼叫者先清空緩衝區時例外，例如出戰編成後的最後確認 | src src/ui_menu/promote.c:834-841 | 修改 | 同上 |

## L78-87 8:32a9a80ad3bc

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文字區寬 208 像素、每行 13 字、4 行 | ghidra 0x16E69 fd2_scroll_portrait_dialog_text_up_one_line；ghidra 0x15FE5 fd2_display_dialog_scene；run 解出 FDTXT.DAT，除下面 4 行以外，說話者對話框的每一行都不超過 13 字 | 修改 | 原本只寫第 3 行時捲動 |
| 上方從 (15, 9)、下方從 (95, 119) 開始 | ghidra 0x16218, 0x162FD fd2_display_dialog_scene | 修改 | 原本只寫線性位址 |
| 在第 4 行換行時先捲動，分六次共 19 列，中間不等待 | ghidra 0x1633A-0x16346 fd2_display_dialog_scene；ghidra 0x16E65-0x16F04 fd2_scroll_portrait_dialog_text_up_one_line | 修改 | 補上捲動的方式 |
| 第 10 章第 4 頁一行 15 字、第 23 章第 12 頁三行 14 字 | data FDTXT.DAT[10]；data FDTXT.DAT[23]；src src/field/chend1.c:472-520 fd2_chapter_10_end；run 自寫腳本逐頁計算說話者對話框每一行的字數 | 修改 | 原本沒有寫，補上 |
| 是否捲動看頭像位置，頭像在下方的滑入式對話框也會捲 | ghidra 0x15FCD-0x15FE3 fd2_display_dialog_scene；ghidra 0x16E31-0x16E47 fd2_scroll_portrait_dialog_text_up_one_line；ghidra 0x19660 fd2_dialog_open_speaker_portrait | 修改 | 原本沒有寫，補上 |
| 搬動範圍偏左 1 像素，最右一欄沒搬到 | ghidra 0x16E7D, 0x16E8B, 0x16ED3, 0x16EE1 fd2_scroll_portrait_dialog_text_up_one_line；repo program_info/known_bugs.md | 改成連結 | 原本沒有寫；完整敘述在 known_bugs.md |
| 捲動後留下看得出來的殘影的只有四處對話 | ghidra 0x16E7D, 0x16E8B, 0x16ED3, 0x16EE1 fd2_scroll_portrait_dialog_text_up_one_line；run 以字模模擬全部 34 筆對話的捲動，文字區內只有第 23、26 章的兩頁留下像素；run 以未修改的原版播第 10、23 章的那兩頁，超出文字區的筆畫在捲動後仍留著；run 以未修改的原版播第 26 章結尾那一頁，第 222 欄留下 8 點，位置與模擬相同；run 相關結果 R-13 (i)：第三處是第 27 章沒有天空之鑰的結局，由另一個函式開始畫字，以未修改的原版確認；repo program_info/known_bugs.md | 改成連結 | 是哪四處寫在 known_bugs.md |
| 畫在頭像上的部分會被蓋掉 | repo program_info/known_bugs.md | 改成連結 | 新增；正本是第 62 項 |

## L91-101 8:0968cb77f01d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 已有對話框時先閉嘴、等按鍵、關閉 | ghidra 0x16149-0x16171 fd2_display_dialog_scene | 修改 | 原本只畫成流程圖 |
| 記下位置、找說話者、載入頭像、播放動畫、畫頭像、回到第一行 | ghidra 0x16174-0x16225, 0x1625E-0x1630A fd2_display_dialog_scene | 修改 | 同上 |
| 以角色編號找說話者，結果在 `data_fd2_dialog_current_speaker_char_ptr` | ghidra 0x12C60-0x12CE9 fd2_find_char_by_id_or_template；ghidra 0x161A7, 0x1628C fd2_display_dialog_scene | 修改 | 原寫「載敵方 sprite」 |
| 都找不到時指標是 0，不檢查就使用 | ghidra 0x12C77, 0x12CB2-0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x161A7-0x161AD, 0x1628C-0x16292 fd2_display_dialog_scene；repo program_info/known_bugs.md | 改成連結 | 原本沒有寫；完整敘述在 known_bugs.md |
| 頁面結束時等按鍵再關閉，位置設成 0 | ghidra 0x164AC-0x164D7 fd2_display_dialog_scene | 修改 | 原寫「收框時寫 0」；換人說話的那次關閉不寫 0，滑入式對話框也不寫 |
| 說話者不在場時頭像變成索爾轉職前的頭像，例如第 14 章開場 | ghidra 0x12C60-0x12C77 fd2_find_char_by_id_or_template；ghidra 0x161A7, 0x1628C；ghidra 0x3347C；repo program_info/known_bugs.md；run 以未修改的原版讀取沒有凱麗的第 14 章存檔：指標是 0，載入的頭像與 DATO.DAT 第 0 筆逐 byte 相同 | 修改 | 原來寫未能以 runtime 確認；會遇到的全部對話列在 known_bugs.md |

## L105-114 7:1d04a86603e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 游標先移到說話者，標記從那一格飛到對話框左上角，每個位置 10 毫秒，步數是視窗欄加列 | ghidra 0x165C4-0x16699 fd2_play_dialog_open_animation；data FDOTHER.DAT[5] | 修改 | 原寫「游標插值」，沒有說明是什麼在飛 |
| 說話者在視窗左上角時不飛 | ghidra 0x16604-0x16610 fd2_play_dialog_open_animation | 修改 | 原本沒有寫，補上 |
| 戰場上沒有活著的這個單位時原地開啟，關閉也不飛 | ghidra 0x1618B-0x1619A, 0x16275-0x16284 fd2_display_dialog_scene；ghidra 0x165B9-0x165BE, 0x166A1-0x166C3 fd2_play_dialog_open_animation；ghidra 0x16B9D fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x12CA0-0x12CAA fd2_find_char_by_id_or_template | 修改 | 原本沒有寫，補上 |
| 外框五段：4×2、8×3、12×4、16×5、19×5 格，前四段後停 10 毫秒 | ghidra 0x1671A-0x1673D, 0x16760-0x16783, 0x167A6-0x167C9, 0x167EC-0x1680F, 0x16832-0x1684E fd2_play_dialog_open_animation | 修改 | 原寫五段是上緣、上內、中間、下內、下緣，不對；是同一個左上角、越來越大的五個完整外框 |
| 每段之前保存 310×86 的畫面到新配置的緩衝區 | ghidra 0x166CF-0x166E7, 0x166E9-0x16712 fd2_play_dialog_open_animation；src src/dialog/dialog.c:1267 data_fd2_dialog_frame_layer_save_buffer_ptrs | 保留 | |
| 關閉時由最後一段往前貼回並釋放，再飛回游標 | ghidra 0x16B58-0x16C50 fd2_close_dialog_panels_then_slide_out_to_cursor | 保留 | |

## L118-124 6:a478779ca81c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 配置三塊 64,000 bytes 的緩衝區及各自的內容 | ghidra 0x1957A-0x195F4 fd2_dialog_open_speaker_portrait；ghidra 0x19762-0x197DB fd2_slide_panel_down_step | 修改 | 原本只寫「三個 slide workspace」，並說正本在 ui_menu.md，但那裡沒有 |

## L126-132 5:aea11e12bb38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 滑入 6 格，每格 13 列，停在第 112 列，格間不等待 | ghidra 0x196A2-0x196C7 fd2_dialog_open_speaker_portrait；ghidra 0x1974C-0x197E0 fd2_slide_panel_down_step | 保留 | |
| 只有第 112 列起 310×86 會滑動，城鎮設施的頭像不會畫出來 | ghidra 0x1975D, 0x1978E-0x197C0 fd2_slide_panel_down_step；ghidra 0x19604-0x19654 fd2_dialog_open_speaker_portrait | 修改 | 原本沒有寫，補上 |
| 文字起點由呼叫者指定：95 或 99 欄；城鎮設施 12 欄 | src src/battle/btl_turn.c:1067-1073 fd2_roll_stat_gain_and_show_message；src src/ui_menu/menufld.c:87-90；src src/ui_menu/shop.c:346-354；run 列出 src/ 中全部呼叫處的起點 | 修改 | 原本沒有寫，補上 |
| 兩個滑出函式：5 格、貼回、釋放；戰場的再重畫戰場 | ghidra 0x196CB-0x1974B fd2_close_battle_dialog_with_slide_out；ghidra 0x2D31B-0x2D391 fd2_close_intro_dialog_with_slide_out | 修改 | 原本沒有寫 |

## L136-148 11:08551f728a2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數與框線厚 3 像素 | ghidra 0x168C7-0x16906, 0x16B02-0x16B25 fd2_assemble_dialog_frame_layered | 保留 | |
| 圖取自 FDOTHER.DAT[5] 第 0x01～0x11 張，各部位的編號 | ghidra 0x16906-0x16A52, 0x16A65-0x16A9A, 0x16AB4-0x16AEE, 0x16B02-0x16B25 fd2_assemble_dialog_frame_layered | 修改 | 原把 5～8 說成內框角、0xE～0x11 說成中列邊與底列次要角；它們是四條邊的第一格與最後一格 |
| 各張的大小 | data FDOTHER.DAT[5]+0x476-0x81E | 修改 | 原本沒有寫，補上 |
| 兩種對話框都是 19×5 格，共 310×86 像素 | ghidra 0x16832-0x16846 fd2_play_dialog_open_animation；ghidra 0x195E1-0x195F4 fd2_dialog_open_speaker_portrait | 修改 | 補上實際大小 |
| 狀態畫面與結局的角色介紹用它畫頭像的外框，5×5 格 | run 列出 0x168B6 的交叉參考，共 4 個函式；src src/gfx/rndstat.c:118-133 fd2_render_status_screen_static_layout；src src/anim/aniend.c:855-857 fd2_play_final_chapter_30_ending | 保留 | |

## L152-163 8:a25634b2605f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 調色盤動畫照常，每 2 tick 一步 | ghidra 0x16D00-0x16D18 fd2_wait_for_input_dialog_with_blink | 保留 | |
| 眨眼的倒數 2～31，閉眼一步後重抽 | ghidra 0x16C99-0x16CAA, 0x16D56-0x16D95 fd2_wait_for_input_dialog_with_blink | 修改 | 原把畫格 3 說成張嘴、畫格 0 說成閉嘴；畫格 3 是閉眼，單位也是步而不是 tick |
| 箭頭只在參數 1 時畫，兩張圖每 3 步交替，按鍵後蓋掉 | ghidra 0x16CC9-0x16CF0, 0x16D1A-0x16D53, 0x16DAB-0x16DCD fd2_wait_for_input_dialog_with_blink | 保留 | |
| `PAGE_BREAK` 與部分城鎮選單傳 1，換人與頁面結束傳 0 | ghidra 0x16032, 0x1615A, 0x164BD fd2_display_dialog_scene；src src/ui_menu/shop.c:356,391,431,562,725；src src/ui_menu/promote.c:516,917,948 | 修改 | 原本沒有說誰會傳 1 |
| 箭頭在第 4 行的位置，離左緣 96 像素，地圖指標是 0 時 48 像素 | ghidra 0x16C74-0x16C85, 0x16CAD-0x16CC2 fd2_wait_for_input_dialog_with_blink | 修改 | 原寫的式子沒有說清楚兩種欄位的條件 |
| INT 16h 讀出並回傳掃描碼 | ghidra 0x16DD0-0x16E1F fd2_wait_for_input_dialog_with_blink | 保留 |  |
| 換碼 | repo program_info/input.md | 改成連結 | 正本是 input.md；原本在這裡寫出換成哪個鍵 |
| 不處理 tick 變小，眨眼與箭頭停住 | ghidra 0x16D0E-0x16D18 fd2_wait_for_input_dialog_with_blink；repo program_info/known_bugs.md | 改成連結 | 原本沒有寫；完整敘述在 known_bugs.md |

## L167-172 5:747fde073238

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫者先開對話框並顯示問題，函式本身不顯示文字 | ghidra 0x19953-0x19DF2 fd2_dialog_yes_no_prompt_loop；src src/field/chtrans.c:578-586 | 修改 | 原寫「打字機式逐字動畫」，不對；本體沒有畫任何文字 |
| 保存畫面，游標放在「是」 | ghidra 0x19972, 0x1999C-0x199B1 fd2_dialog_yes_no_prompt_loop；src src/include/ui_menu.h:81-83 | 修改 | 原本沒有寫 |
| 兩個框從 (248, 168) 往左右分開，4 格，每格 4 像素 | ghidra 0x19990-0x19996, 0x19A44-0x19B05 fd2_dialog_yes_no_prompt_loop | 保留 | |
| 每 2 tick 一步，選中的框每 2 步換一張圖 | ghidra 0x19B19-0x19B49, 0x19D16-0x19D2C fd2_dialog_yes_no_prompt_loop | 修改 | 補上閃動 |
| 頭像隨機眨眼：第一次 2～31，之後 10～39 | ghidra 0x1997C-0x1998D, 0x19B91-0x19C46 fd2_dialog_yes_no_prompt_loop | 修改 | 原本沒有寫；這就是舊說法中的「打字」 |

## L174-178 5:b06f70a7f1f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各按鍵的結果 | ghidra 0x19D7C-0x19DF2 fd2_dialog_yes_no_prompt_loop | 保留 | |

## L180-183 3:387a20a2415e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳 1 只表示確認，選哪一個看游標 | ghidra 0x19D99-0x19DA8, 0x19DD0, 0x19DE8 fd2_dialog_yes_no_prompt_loop；src src/ui_menu/menufld.c:115 | 修改 | 原寫「回 1（Yes/確定）」，選「否」按 Enter 也回傳 1 |
| 呼叫者都接著收起確認框，4 格靠回中間，再貼回 | ghidra 0x1980B-0x1994E fd2_animate_dialog_page_advance_collapse；run 比對 0x19953 與 0x197E5 的交叉參考，17 處呼叫一一成對 | 保留 | |

## L185-191 6:a86b4b63fd08

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖指標 0、1、其他三種情形是否重畫戰場 | ghidra 0x19A09-0x19A3F, 0x19B56-0x19B8C fd2_dialog_yes_no_prompt_loop；ghidra 0x1981B-0x19851 fd2_animate_dialog_page_advance_collapse；src src/include/battle.h:175-177 | 修改 | 原本只寫「大於 1 時重建戰場」，沒有說 1 是什麼 |
| 指標是 0 時頭像原樣畫，否則翻轉 | ghidra 0x19BA4-0x19BD8, 0x19C0A-0x19C3E fd2_dialog_yes_no_prompt_loop | 修改 | 原本沒有寫，補上 |
| 1 用在進入戰場前的詢問 | src src/field/chtrans.c:383,585；src src/ui_menu/promote.c:839 | 修改 | 同上 |

## L195-201 5:1ed6e2537ea3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 背景色不是 0 時先填 16×16 | ghidra 0x4EA70-0x4EA94 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 有筆畫的像素畫筆畫色，正下方與左下方畫陰影 | ghidra 0x4EAB1-0x4EAE1 fd2_blit_glyph_1bpp_with_outline | 保留 | |
| 0x0A 是字母 A，只填背景；空白是 0x00B5 | ghidra 0x4EA9B-0x4EA9E fd2_blit_glyph_1bpp_with_outline；data FDOTHER.DAT[4]+0x140-0x15F；data FDOTHER.DAT[4]+0x16A0-0x16BF | 修改 | 原寫 10 是「空白跳過」；字模檔的這一格是完整的 A |
| 陰影可能超出 1 像素，不檢查編號 | ghidra 0x4EAA0, 0x4EACE-0x4EAD3 fd2_blit_glyph_1bpp_with_outline | 修改 | 原本沒有寫，補上 |
| 參數存進 0x627A3 再讀，背景色不再讀取；+0 另外由兩個函式共用 | ghidra 0x4EA2E-0x4EA69 fd2_blit_glyph_1bpp_with_outline；run 列出 0x627A3 的交叉參考，另有 fd2_blit_sprite_with_stride_setup 寫入、fd2_blit_sprite_with_stride_loop 讀取 | 修改 | 補上背景色存入後不再讀取，刪掉逐欄清單 |

## L205-209 4:96f57506fada

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開啟十字選單時先畫戰場再保存以游標為中心的 3×3 格，5,184 bytes | ghidra 0x175CC-0x1763E fd2_backup_cross_menu_area_to_buffer；src src/ui_menu/menucfg.c:125-161 fd2_open_cross_menu_with_slide | 保留 | |
| 滑開與收合的每格都先貼回底圖 | src src/ui_menu/menucfg.c:125-195 fd2_open_cross_menu_with_slide；src src/ui_menu/menucfg.c:226-284 fd2_close_cross_menu_with_slide | 修改 | 原寫「選單關閉時貼回」；開啟與關閉的每個畫格都會貼回 |
| 緩衝區保留到下一次開啟才釋放 | ghidra 0x175B5-0x175D9 fd2_backup_cross_menu_area_to_buffer；run 0x53A71 的交叉參考只在保存與貼回兩個函式 | 修改 | 補上 |

## L213-231 19:14e3bc70d179

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x53C67 是頭像位置，各值見 dato.md；關閉說話者對話框後是 0，其他留著原值 | ghidra 0x53C67 data_fd2_dialog_active_portrait_blit_offset；run 列出 0x53C67 的寫入處，寫 0 的只有 0x164D7；repo resource_info/dato.md | 改成連結 | 原把 0x728 稱左側、0x9017 稱右側，左右相反：0x728 是第 5 列第 232 欄（右上），0x9017 是第 115 列第 87 欄、往左畫（左下） |
| 頭像、說話者、兩個文字指標、字模、介面圖、選項框圖的位址 | ghidra 0x53A85 data_fd2_portrait_sprite_buf_ptr；ghidra 0x53C1B data_fd2_dialog_current_speaker_char_ptr；ghidra 0x53A79 data_fd2_current_chapter_text_ptr；ghidra 0x53A7D data_fd2_all_game_text_ptr；ghidra 0x53A75 data_fd2_chinese_font_sheet；ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；ghidra 0x53A89 data_fd2_menu_dialog_box_sprite_sheet_ptr | 修改 | 原寫頭像的「首 byte 是 header 大小」；那是畫格 0 位移的低 byte，格式見 dato.md |
| 0x53AD9 是人名、道具、法術或職業的名稱頁 | ghidra 0x53AD9 data_fd2_dialog_last_action_text_id_param；run 列出全部寫入處，逐一對照 src/ 寫入的值：角色或形態編號 + 1、道具、法術、職業編號加名稱頁的起點 | 修改 | 原本只寫是頁碼 |
| 0x53ADD 是撿取道具時換下的那一件 | ghidra 0x1937B fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:116-131 | 修改 | 同上 |
| 0x53AE1 是要顯示的數值 | ghidra 0x160AE fd2_display_dialog_scene；ghidra 0x53AE1 data_fd2_dialog_last_action_value_param | 保留 | |
| 五段外框與十字選單的底圖 | ghidra 0x53A18 data_fd2_dialog_frame_layer_save_buffer_ptrs；ghidra 0x53A71 data_fd2_cross_menu_area_backup_buffer | 保留 | |
| 嘴型的順序與次數，換對話不重設 | ghidra 0x164F2-0x16532 fd2_portrait_blink_animation_step；run 0x53A10 與 0x53A14 的交叉參考都在這個函式 | 修改 | 補上不重設 |
| 0x53C13、0x53C17 是選中圖的閃動，確認框與十字選單共用 | ghidra 0x19B21-0x19B51 fd2_dialog_yes_no_prompt_loop；ghidra 0x178C8-0x178F8 fd2_wait_input_with_dialog_repaint；ghidra 0x17A85 fd2_repaint_cross_menu_icons | 修改 | 原本漏列 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」一節 | repo program_info/dialog.md | 刪除 | 原在開頭；與函式表重複 |
| 「對話流程」的兩層流程圖 | ghidra 0x15F84 fd2_display_dialog_scene | 刪除 | 原圖把兩種對話框畫成外層與內層，也說 `fd2_paint_portrait_to_dialog_area` 只在翻頁與收框時使用；改成「兩種對話框」與各節的步驟 |
| 地圖小圖快取的格式、流程與四個全域 | repo program_info/rsrc.md；repo resource_info/fd2_tmp.md | 刪除 | 原有一節；與對話框無關，正本在 rsrc.md，舊文的「命中則不讀檔」與舊欄位名 `pSprite_state[0]` 也不對 |
| 0x728 是左側、0x9017 是右側，左邊角色面向右、右邊鏡射面向左 | ghidra 0x1657E-0x165A2 fd2_paint_portrait_to_dialog_area；ghidra 0x4E906-0x4E90C fd2_dialog_sprite_blit_mirrored；repo resource_info/dato.md | 刪除 | 原在「Speaker 切換」；左右相反，位置與方向的正本是 dato.md |
| 五個城鎮設施的頭像位置數值，稱為「章節 intro 專屬定位」 | repo resource_info/dato.md | 刪除 | 原在「Speaker 切換」；它們是城鎮設施的說話者，正本是 dato.md |
| 左右鍵游標的正本在 ui_menu.md | repo program_info/ui_menu.md | 刪除 | 原在 Yes/No 一節；游標在這裡的意義已直接寫明 |
