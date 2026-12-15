# fd2_chapter_transition_with_intro

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d093-0002d098 | src/field/chtrans.c:563-564 | 行為相同 | 編譯器序言 `PUSH 0x3c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生。整個函式：cdecl，沒有參數，回傳 int；唯一呼叫者 fd2_chapter_transition_menu 在 0x2CF34 只取低 byte 當 menu_done。框架 `SUB ESP,4`：town_variant（uint8）在 [ESP]；EBP 是 result，EBX 是 prompt_result（迴圈中是 frame），ESI 是除數 10，EDI 是 snapshot_buf。三條返回路徑都 JMP 到 fd2_save_current_state_to_slot 的尾段 0x301EC（ADD ESP,4、POP EBP／EDI／ESI／EBX、RET）；重建版與原版逐條相同（fndiff 0 條不同） |
| 0002d09d-0002d0a4 | src/field/chtrans.c:563-573 | 行為相同 | 保存 EBX、ESI、EDI、EBP，配置 4 byte 框架；`XOR EBP,EBP` 是 result = 0 |
| 0002d0a6-0002d0b6 | src/field/chtrans.c:574-577 | 行為相同 | 推入 data_fd2_chapter_current_chapter_id（0x53C03）呼叫 fd2_get_chapter_intro_metadata_entry（0x4E4B9），cdecl 清 4 byte；讀回傳項目 +0 的 byte（chapter_intro_metadata_entry.category）存進 [ESP] 的 town_variant |
| 0002d0b9-0002d0c1 | src/field/chtrans.c:578 | 行為相同 | fd2_set_bgm_track_with_fade(BGM_TRACK_STOP −1, BGM_LOOP_FOREVER 0)，清 8 byte；第 2 個參數以 `PUSH EBP` 推入：編譯器知道此時 EBP（result）是 0 |
| 0002d0c4-0002d0cb | src/field/chtrans.c:580 | 行為相同 | `CMP [0x5412B],2`：data_fd2_ui_town_menu_cursor 等於 TOWN_MENU_EXIT 才進入確認對話，否則跳到 0x2D190；int32 相等比較 |
| 0002d0d1-0002d0d8 | src/field/chtrans.c:581 | 行為相同 | fd2_dialog_open_speaker_portrait(UNIT_UNUSED_4B 0x4B)，清 4 byte |
| 0002d0db-0002d102 | src/field/chtrans.c:582-584 | 行為相同 | fd2_display_dialog_scene(data_fd2_all_game_text_ptr [0x53A7D], GAME_TEXT_ENTER_BATTLEFIELD_PROMPT 0x201, PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 95, 119)=0xA951F, SCREEN_PITCH 0x140, DIALOG_TEXT_FILL_COLOR 0xCD, DIALOG_TEXT_SHADOW_COLOR 0x4C, DIALOG_TEXT_BG_COLOR 0x4A, DIALOG_LINE_HEIGHT 0x13, 1)，九個參數由右往左推入，清 0x24 byte |
| 0002d105-0002d115 | src/field/chtrans.c:585-586 | 行為相同 | data_fd2_battle_tile_map_ptr（0x53A51）寫入 BATTLE_TILE_MAP_DIALOG_ONLY 1；fd2_paint_portrait_to_dialog_area(0)，參數以 `PUSH EBP`（0）推入，清 4 byte |
| 0002d118-0002d12a | src/field/chtrans.c:587-590 | 行為相同 | prompt_result = fd2_dialog_yes_no_prompt_loop()（存 EBX）；fd2_animate_dialog_page_advance_collapse()；data_fd2_battle_tile_map_ptr 以 EBP（0）寫回 0；fd2_close_intro_dialog_with_slide_out() |
| 0002d12f-0002d13b | src/field/chtrans.c:597-598 | 行為相同 | `CMP EBX,-1`（DIALOG_PROMPT_CANCELLED）相等跳 0x2D189；`CMP [0x53C57],0`（data_fd2_ui_menu_cursor_idx 是否為 DIALOG_CHOICE_YES）不等跳 0x2D189；`&&` 的短路順序相同，拒絕的 else 區塊排在接受的區塊之後 |
| 0002d13d-0002d15f | src/field/chtrans.c:599-602 | 行為相同 | `CMP [0x53C03],0x1B`／`JGE`：章節 < CH28 時，`CMP [0x53BFB],0x10`／`JG` 隊伍人數 > RECRUIT_PARTY_THRESHOLD 進招募；否則 `CMP [0x53C03],0x1A`／`JLE`（章節 > CH27）與 `CMP [0x53BFB],0x14`／`JLE`（人數 > RECRUIT_PARTY_THRESHOLD_CH28），任一不成立跳 0x2D182。四個比較都是有號，src/ 都轉成 int；`> (int)CH27` 照原版的比較常數寫，寫成 `>= (int)CH28` 會編成 `CMP 0x1B`／`JL` |
| 0002d161-0002d17c | src/field/chtrans.c:603-611 | 行為相同 | data_fd2_battle_runtime_char_array_ptr（0x53A45）= data_fd2_shared_menu_party_roster_buffer_ptr（0x53BF7）；呼叫 fd2_run_recruitment_or_branch_screen（0x318AD）；無條件把指標清 0；`TEST EAX,EAX`／`JE 0x301EC` 結果為 0 時直接以 EAX 的 0 返回（src/ 的 return 0） |
| 0002d182-0002d187 | src/field/chtrans.c:607-614 | 行為相同 | `MOV EBP,1`：result = 1，招募成功與不需招募兩條路徑共用（src/ 兩個分支各寫一次，編譯器合併）；JMP 到 0x2D190 |
| 0002d189-0002d18b | src/field/chtrans.c:615-617 | 行為相同 | 取消或選「否」：`XOR EAX,EAX` 後 JMP 到尾段 0x301EC 返回 0；此時還沒有配置快照，不必釋放 |
| 0002d190-0002d1b9 | src/field/chtrans.c:620-623 | 行為相同 | data_fd2_battle_runtime_char_array_ptr = data_fd2_shared_menu_party_roster_buffer_ptr；malloc(SCREEN_SIZE 0xFA00)，結果存 EDI（snapshot_buf）；memmove(snapshot_buf, SCREEN_BASE 0xA0000, SCREEN_SIZE)，清 12 byte |
| 0002d1bc-0002d1c6 | src/field/chtrans.c:625 | 行為相同 | frame（EBX）= 1，除數 10 放 ESI，跳到測試 0x2D25E；迴圈 10 次（1..10） |
| 0002d1cb-0002d1da | src/field/chtrans.c:637-638 | 行為相同 | 先推入第 4 個參數 SCALED_BLIT_FP_PIXEL - frame * 9（frame×9 以 `SHL 3` 加回自己，`MOV EAX,0x80`／`SUB`），再推入第 3 個參數 snapshot_buf（EDI） |
| 0002d1db-0002d1e9 | src/field/chtrans.c:629-634 | 行為相同 | 索引 data_fd2_ui_town_menu_cursor + town_variant * 6：town_variant 在兩次推入後位於 [ESP+8]，零擴展乘 6，加上 0x5412B 的值放 ECX；寫在引數內才排在兩次推入之後，x、y 兩處共用 ECX |
| 0002d1eb-0002d207 | src/field/chtrans.c:633-636 | 行為相同 | 第 2 個參數：y 表 data_fd2_chapter_intro_portrait_pose_y_row_table（0x52647）零擴展，減 SCREEN_HEIGHT / 2（0x64），乘 frame，`SAR EDX,0x1F`／`IDIV ESI` 有號除以 10，`SHL 7`（乘 SCALED_BLIT_FP_PIXEL），加 0x3200（(SCREEN_HEIGHT / 2) * SCALED_BLIT_FP_PIXEL） |
| 0002d208-0002d227 | src/field/chtrans.c:629-632 | 行為相同 | 第 1 個參數：x 表 data_fd2_chapter_intro_portrait_pose_x_column_table（0x52635）零擴展，減 0x96，乘 frame，有號除以 10，乘 0x80，加 0x5000（(SCREEN_WIDTH / 2) * SCALED_BLIT_FP_PIXEL） |
| 0002d228-0002d22d | src/field/chtrans.c:628 | 行為相同 | 呼叫 fd2_blit_scaled_chapter_pose（0x2FB9F），清 16 byte |
| 0002d230-0002d245 | src/field/chtrans.c:639-640 | 行為相同 | memmove(SCREEN_BASE, data_fd2_graphics_work_area_ptr [0x53A49], SCREEN_SIZE)，清 12 byte |
| 0002d248-0002d25a | src/field/chtrans.c:641 | 行為相同 | fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX 0xFF, frame * 4)（`SHL 2`），清 12 byte；第 3 個參數是從每個分量減去的量（0x11D91 相減、小於 0 寫 0），畫面逐格變暗 |
| 0002d25d-0002d261 | src/field/chtrans.c:625 | 行為相同 | frame++；`CMP EBX,0xA`／`JLE` 有號比較，與 `frame <= 10`（int）相同 |
| 0002d267-0002d275 | src/field/chtrans.c:643 | 行為相同 | fd2_set_vga_palette_range(0, VGA_DAC_LAST_INDEX, VGA_DAC_LEVEL_COUNT 0x40)：減量大於分量上限 0x3F，整個色盤成為黑色，清 12 byte |
| 0002d278-0002d289 | src/field/chtrans.c:644 | 行為相同 | memset(SCREEN_BASE, 0, SCREEN_SIZE)，清 12 byte |
| 0002d28c-0002d2a7 | src/field/chtrans.c:646-648 | 行為相同 | `CMP [0x5412B],0`（TOWN_MENU_TAVERN）相等時 fd2_set_bgm_track_with_fade(BGM_TRACK_BATTLE_PREP 0xD, BGM_LOOP_FOREVER 0)，推入 snapshot_buf 呼叫 fd2_run_chapter_intro_menu_typeB（0x2FC85），JMP 到共用的 0x2D2F0 清參數 |
| 0002d2a9-0002d2c4 | src/field/chtrans.c:649-651 | 行為相同 | `CMP [0x5412B],4`（TOWN_MENU_CHURCH）相等時 fd2_set_bgm_track_with_fade(BGM_TRACK_TOWN 0xB, 0)，呼叫 fd2_run_chapter_intro_menu_typeC（0x3072F），JMP 到 0x2D2F0 |
| 0002d2c6-0002d2cd | src/field/chtrans.c:652-654 | 行為相同 | `CMP [0x5412B],2`（TOWN_MENU_EXIT）相等時跳到 0x2D301：不換音樂、不進選單，result 保留確認對話設的 1 |
| 0002d2cf-0002d2e7 | src/field/chtrans.c:656-662 | 行為相同 | `CMP [0x5412B],3`（TOWN_MENU_ITEM_SHOP）相等跳 0x2D2DE 推入 (0, BGM_TRACK_ITEM_SHOP 0xF)；其他值推入 (0, BGM_TRACK_SHOP 0xE) 後 JMP 到共用的 `CALL` 0x2D2E2，兩個分支的呼叫由編譯器合併；src/ 把道具店寫在 else，區塊順序與原版相同；清 8 byte |
| 0002d2ea-0002d2f3 | src/field/chtrans.c:663 | 行為相同 | 推入 snapshot_buf 呼叫 fd2_run_chapter_intro_menu_main（0x2E341）；0x2D2F0 的清 4 byte 與 `MOV EBP,EAX`（result = 選單回傳值）由三個選單共用 |
| 0002d2f5-0002d2fe | src/field/chtrans.c:665 | 行為相同 | fd2_set_bgm_track_with_fade(BGM_TRACK_CHAPTER_INTRO 0xA, BGM_LOOP_FOREVER 0)，清 8 byte |
| 0002d301-0002d316 | src/field/chtrans.c:667-671 | 行為相同 | free(snapshot_buf)，清 4 byte；data_fd2_battle_runtime_char_array_ptr 清 0；`MOV EAX,EBP` 回傳 result，JMP 到尾段 0x301EC |
