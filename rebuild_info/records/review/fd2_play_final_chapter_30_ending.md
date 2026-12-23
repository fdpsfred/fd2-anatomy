# fd2_play_final_chapter_30_ending

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002c405-0002c413 | src/anim/aniend.c:761-782 | 行為相同 | `PUSH 0x5C`／`CALL __CHK` 堆疊探測，保存 EBX、ESI、EDI、EBP，配置 0x24 byte 框架；重建版的探測值與框架大小相同。沒有參數、`void`。框架內有四個槽的位置與原版互換：原版 [ESP]＝`tick_count`、[ESP+4]＝`banner_sprite`、[ESP+0x1C]＝`blink_countdown`、[ESP+0x20]＝`form_id`，重建版依序是 [ESP+4]、[ESP]、[ESP+0x20]、[ESP+0x1C]；區域變數宣告的先後試過不改變位置（與 `rebuild_info/original_compiler.md` 所記相同），每個槽各自的讀寫對應不變 |
| 0002c416-0002c430 | src/anim/aniend.c:784-788 | 行為相同 | 四個初值：`attack_sheet`（[ESP+0x18]）、`banner_sprite`（[ESP+4]）、`idle_sheet`（[ESP+0xC]）寫 0，`backdrop_image` 是 EBP（`XOR EBP,EBP`），`blink_countdown` byte 寫 0。EBP 為 0 期間編譯器拿它當之後幾個 0 引數與 `i = 0` 的來源（0x2C45F、0x2C469、0x2C46C、0x2C492、0x2C59D） |
| 0002c435-0002c43c | src/anim/aniend.c:790 | 行為相同 | `fd2_load_chapter_battle_data(CH30_ENDING_MAP)`：推入 0x1E，cdecl `ADD ESP,4` |
| 0002c43f | src/anim/aniend.c:791 | 行為相同 | 把 0xC88（`PIXEL_ADDR(0, SCREEN_PITCH, 8, 10)`）寫進 dword 全域 0x53C67 `data_fd2_dialog_active_portrait_blit_offset` |
| 0002c449-0002c466 | src/anim/aniend.c:793-794 | 行為相同 | `malloc(0x36B00)`，回傳存進 ESI（`workspace`）與 EBX；`memset(workspace, 0, 0x36B00)`，0 由 EBP 推入；兩次 cdecl 清除 |
| 0002c469-0002c48d | src/anim/aniend.c:795-798 | 行為相同 | `fd2_display_dialog_scene([0x53A79], 0x2C, workspace + 0x12C30, 0x140, 0xCD, 0x4C, 0, 0x19, 0)`：由右往左推入，EBX 加 0x12C30 當第 3 個參數，第 1 個參數是 `data_fd2_current_chapter_text_ptr` 的值；9 個參數 `ADD ESP,0x24`，回傳值不用 |
| 0002c490-0002c496 | src/anim/aniend.c:800-801 | 行為相同 | `shared_byte`（BL）= 0x28；`i`（[ESP+0x14]）= 0（由 EBP 寫入）；跳到迴圈測試 |
| 0002c498-0002c4ae | src/anim/aniend.c:801, 811 | 行為相同 | 迴圈尾：`fd2_wait_n_bios_ticks(1)`、`i++`；測試 `i < 500` 為有號 `JGE` 跳出到 0x2C548，`i` 是 `int`。迴圈 500 次 |
| 0002c4b4-0002c4c4 | src/anim/aniend.c:802 | 行為相同 | `fd2_set_vga_palette_range(0, 0xFF, shared_byte)`：第 3 個參數 `MOVZX EAX,BL` 零擴展，與 `uint8` 傳給 `uint32` 參數相同 |
| 0002c4c7-0002c4f6 | src/anim/aniend.c:803-804 | 行為相同 | `fd2_blit_rectangle(0xA0000, 0x140, workspace + i * 0x140, 0x140, 0x140, 0xC8)`：`i * 0x140` 以 SHL 2／ADD／SHL 6 算出（`i` 是 `int`，`i` 不超過 499，不溢位）再加 ESI；6 個參數 `ADD ESP,0x18`。原版把 `i` 載入 EDI 算乘積，EDI 跨過呼叫保留到下一段的 `CMP EDI,0xC8`（0x2C4D6、0x2C4F9）；重建版載入 EDX，比較時再讀一次 [ESP+0x14]，值相同。乘數轉型、指標運算與運算元對調都試過，指令不變 |
| 0002c4f9-0002c519 | src/anim/aniend.c:805-807 | 行為相同 | `i < 200`（有號 `JGE` 0xC8）、`shared_byte` 非 0（`TEST BL,BL`，寫成真值測試）、`i % 5 == 0`（`SAR EDX,0x1F`／`IDIV` 有號取餘數）三者成立才 `DEC BL`；短路順序相同 |
| 0002c51b-0002c543 | src/anim/aniend.c:808-810 | 行為相同 | `i > 300`（有號 `JLE` 0x12C 時回迴圈尾）且 `i % 5 == 0`（有號 `IDIV`）時 `INC BL`；BL 為 byte，加減都在 8 位元內環繞，與 `uint8` 相同（實際範圍 0x00～0x28） |
| 0002c548-0002c54e | src/anim/aniend.c:813 | 行為相同 | `free(workspace)`（ESI） |
| 0002c551-0002c580 | src/anim/aniend.c:815-817 | 行為相同 | `malloc(0x1F400)` → ESI（`workspace`）；`malloc(0xFA00)` → EBX 與 [ESP+0x10]（`backdrop`）；`malloc(0xFA00)` → [ESP+8]（`card_bg`）；各自 cdecl 清除 |
| 0002c584-0002c597 | src/anim/aniend.c:819-821 | 行為相同 | `banner_sprite = fd2_load_dat_resource(0x52393, banner_sprite, 3)`：第 2 個參數推入仍是初值 0 的 [ESP+4]（0x2C586），第 1 個參數是 TAI.DAT 檔名字串 `data_fd2_string_resource_filename_tai_dat`；回傳寫回 [ESP+4] |
| 0002c59b-0002c5c8 | src/anim/aniend.c:822-825 | 行為相同 | `backdrop_image = fd2_load_dat_resource(0x51A4D, backdrop_image, 0x38)`：第 2 個參數是 EBP（仍為 0），檔名 `data_fd2_string_resource_filename_fdother_dat`；回傳存 EDI。`fd2_rle_blit_sprite(EAX, 0, 0, backdrop, 0x140, -1)` 6 個參數 `ADD ESP,0x18`；`free(EDI)` |
| 0002c5cb-0002c5d4 | src/anim/aniend.c:826 | 行為相同 | `fd2_set_bgm_track_with_fade(4, 0)`：推入 0、4，`ADD ESP,8` |
| 0002c5d7-0002c5f1 | src/anim/aniend.c:828, 945 | 行為相同 | `i` = dword 全域 0x53BFB（`data_fd2_shared_menu_party_member_count`，`int32`）減 1，跳到測試；迴圈尾 0x2C5E3 呼叫 `fd2_play_palette_fade_to_black()` 再 `i--`；測試 `CMP [i],0`／有號 `JL` 跳到 0x2C9AE 結束。人數為 0 時一次都不跑 |
| 0002c5f7-0002c608 | src/anim/aniend.c:829-836 | 行為相同 | 沿用上一段 `CMP [i],0` 的旗標：`JNZ`，`i == 0` 時 BL = 1；`i == 1`（`CMP`／`JNZ`）時 BL = 0；其餘 BL = `i` 的低 byte。`if`／`else if`／`else` 的區塊順序與原版相同 |
| 0002c60c-0002c624 | src/anim/aniend.c:837-838 | 行為相同 | `member`（EBP）= `data_fd2_battle_runtime_char_array_ptr`（0x53A45 的值）+ `MOVZX(BL)` × 0x50（SHL 2／ADD／SHL 4），`sizeof(runtime_char)` = 0x50；`form_id` = `[EBP+7]`（`runtime_char.form_id`）存到 byte 槽 |
| 0002c628-0002c65f | src/anim/aniend.c:840-847 | 行為相同 | `form_id * 3` 以 SHL 2／SUB 算在 EAX 並複製到 EBX；`INC EAX` 得 +1（`FIGANI_SHEET_ATTACK`）。`attack_sheet = fd2_load_dat_resource(0x52388, attack_sheet, form_id*3+1)`，回傳寫 [ESP+0x18]；`idle_sheet = fd2_load_dat_resource(0x52388, idle_sheet, form_id*3)`，回傳存 EBX 與 [ESP+0xC]；檔名 `data_fd2_string_resource_filename_figani_dat`，各 `ADD ESP,0xC`。舊緩衝區由 callee 釋放 |
| 0002c663-0002c67a | src/anim/aniend.c:849-851 | 行為相同 | `fd2_play_char_intro_slide_in_anim(i, 1, idle_sheet, 0, workspace, backdrop, banner_sprite)`：由右往左推入 [ESP+4]、[ESP+0x10]、ESI、0、EAX、1、[ESP+0x14]（推入時的位移已含先前推入的 byte 數），第 1 個參數是迴圈索引 `i` 而不是 `member` 的位置；7 個參數 `ADD ESP,0x1C` |
| 0002c67d-0002c68b | src/anim/aniend.c:852-853 | 行為相同 | `fd2_step_figani_pose_animation(idle_sheet, 0, workspace, 0x140)`（EBX、0、ESI、0x140），`ADD ESP,0x10` |
| 0002c68e-0002c690 | src/anim/aniend.c:855 | 行為相同 | `t` = 0（`XOR EDI,EDI`），跳到測試 0x2C6F4 |
| 0002c692-0002c6f3 | src/anim/aniend.c:856-862 | 行為相同 | 每畫格：`fd2_blit_rectangle(workspace, 0x140, backdrop, 0x140, 0x140, 0xC8)`；`fd2_step_figani_pose_animation(idle_sheet, -1, workspace, 0x140)`；`fd2_blit_rectangle(0xA0000, 0x140, workspace, 0x140, 0x140, 0xC8)`；`fd2_wait_n_bios_ticks(1)`；`t++`。20 次 |
| 0002c6f4-0002c6f7 | src/anim/aniend.c:855 | 行為相同 | 姿勢停留迴圈的測試：`t`（EDI）< 0x14 有號 `JL` 回本體 0x2C692 |
| 0002c6f9-0002c6fb | src/anim/aniend.c:865 | 行為相同 | `t` = 0，跳到測試 0x2C773 |
| 0002c6fd-0002c70a | src/anim/aniend.c:866 | 行為相同 | `frame`（EBX）= `attack_sheet` + `*(int32 *)(attack_sheet + t*4 + 8)`（`anim_sheet.frame_offsets[t]`，有號 dword 位移） |
| 0002c70d-0002c72b | src/anim/aniend.c:867-868 | 行為相同 | `fd2_blit_rectangle(workspace, 0x140, backdrop, 0x140, 0x140, 0xC8)` |
| 0002c72e-0002c740 | src/anim/aniend.c:869-870 | 行為相同 | `fd2_blit_indexed_sprite(attack_sheet, t, workspace, 0x140, -1)`：5 個參數 `ADD ESP,0x14` |
| 0002c743-0002c762 | src/anim/aniend.c:871-872 | 行為相同 | `fd2_blit_rectangle(0xA0000, 0x140, workspace, 0x140, 0x140, 0xC8)` |
| 0002c765-0002c772 | src/anim/aniend.c:873, 865 | 行為相同 | `fd2_wait_n_bios_ticks(frame->hold_count)`：`MOVZX EAX,byte [EBX+6]`（`anim_frame.hold_count`）；`t++` |
| 0002c773-0002c77d | src/anim/aniend.c:865 | 行為相同 | 測試 `t < attack_sheet->first_part_frame_count`：每次重新讀 [ESP+0x18] 再 `MOVZX` byte +2，有號 `JL`；為 0 時一次都不跑 |
| 0002c783-0002c795 | src/anim/aniend.c:876 | 行為相同 | `memmove(card_bg, backdrop, 0xFA00)`：推入 0xFA00、[ESP+0x14]（`backdrop`）、[ESP+0x10]（`card_bg`），`ADD ESP,0xC` |
| 0002c798-0002c7b1 | src/anim/aniend.c:877-879 | 行為相同 | `data_fd2_portrait_sprite_buf_ptr = fd2_load_dat_resource(0x51A70, data_fd2_portrait_sprite_buf_ptr, form_id)`：`MOVZX` byte 槽，舊值由 0x53A85 讀出推入，回傳寫回 0x53A85；檔名 `data_fd2_string_resource_filename_dato_dat` |
| 0002c7b6-0002c7cc | src/anim/aniend.c:880-881 | 行為相同 | `fd2_assemble_dialog_frame_layered(card_bg, 0x140, 5, 7, 5, 5)`，6 個參數 `ADD ESP,0x18` |
| 0002c7cf-0002c7df | src/anim/aniend.c:883-887 | 行為相同 | `CMP [i],0`／`JZ`：`i != 0` 時 `tick_count` = 0xDC，否則 0x1B8；`if` 在前、跳走的是後寫的 `else`，與原版排列相同 |
| 0002c7e6-0002c7e8 | src/anim/aniend.c:889 | 行為相同 | `t` = 0，跳到測試 0x2C967 |
| 0002c7ed | src/anim/aniend.c:896 | 行為相同 | `blink_countdown--`（byte `DEC`），接著落入下一段 |
| 0002c7f1-0002c801 | src/anim/aniend.c:898-903 | 行為相同 | `MOVZX` 倒數後 `CMP EAX,2`／有號 `JGE`（零擴展值，有號無號相同）：小於 2 時 BL = 0xC，否則 0；`MOVZX EAX,BL` |
| 0002c804-0002c820 | src/anim/aniend.c:904-907 | 行為相同 | `portrait_frame`（EBX）= `data_fd2_portrait_sprite_buf_ptr` + `*(int32 *)(data_fd2_portrait_sprite_buf_ptr + BL)`，在推入任何引數之前算好；`fd2_dialog_sprite_blit_normal(data_fd2_dialog_active_portrait_blit_offset + workspace, portrait_frame, 0x140)`，3 個參數 `ADD ESP,0xC`；這個 callee 宣告 `modify [eax ebx ecx edx]`，EBX 之後重新賦值才使用 |
| 0002c823-0002c834 | src/anim/aniend.c:908-909 | 行為相同 | `fd2_step_figani_pose_animation(idle_sheet, -1, workspace, 0x140)` |
| 0002c837-0002c85d | src/anim/aniend.c:911-913 | 行為相同 | `fd2_display_dialog_scene([0x53A79], 0xA, workspace + 0x16E9, 0x140, 0xCD, 0x4C, 0, 0, 0)` |
| 0002c860-0002c88a | src/anim/aniend.c:914-916 | 行為相同 | `fd2_display_dialog_scene([0x53A7D], member->char_id + 1, workspace + 0x171B, …)`：`MOVZX [EBP+8]`（`runtime_char.char_id`）`INC`，第 1 個參數是 `data_fd2_all_game_text_ptr` 的值 |
| 0002c88d-0002c8b3 | src/anim/aniend.c:917-919 | 行為相同 | `fd2_display_dialog_scene([0x53A79], 0xB, workspace + 0x2FE9, …)` |
| 0002c8b6-0002c8e4 | src/anim/aniend.c:920-923 | 行為相同 | `fd2_display_dialog_scene([0x53A7D], member->job_id + 0x96, workspace + 0x301B, …)`：`MOVZX [EBP+0x20]`（`runtime_char.job_id`）加 0x96，32 位元加法 |
| 0002c8e7-0002c8f7 | src/anim/aniend.c:924-929 | 行為相同 | `t < 0xDC`（有號 `JGE`）時 BL = byte `[EBP+8]` + 0xC（8 位元加法，`(uint8)` 截斷相同），否則 BL = 0x2D |
| 0002c8f9-0002c921 | src/anim/aniend.c:930-933 | 行為相同 | `fd2_display_dialog_scene([0x53A79], MOVZX(BL), workspace + 0x7D08, 0x140, 0xCD, 0x4C, 0, 0x14, 0)` |
| 0002c924-0002c943 | src/anim/aniend.c:935-936 | 行為相同 | `fd2_blit_rectangle(0xA0000, 0x140, workspace, 0x140, 0x140, 0xC8)` |
| 0002c946-0002c94d | src/anim/aniend.c:937 | 行為相同 | `fd2_wait_n_bios_ticks(1)` |
| 0002c950-0002c961 | src/anim/aniend.c:939-943 | 行為相同 | `fd2_check_keyboard_buffer_nonempty()` 回傳 `int`，`TEST EAX,EAX` 非 0 時 `i` = 1 並呼叫 `fd2_clear_keyboard_buffer()`；不跳出獨白迴圈 |
| 0002c966-0002c96a | src/anim/aniend.c:889 | 行為相同 | `t++`；`t < tick_count` 有號比較，`JGE` 跳到迴圈尾 0x2C5E3（淡出、`i--`） |
| 0002c970-0002c98e | src/anim/aniend.c:890-891 | 行為相同 | 獨白每畫格先 `fd2_blit_rectangle(workspace, 0x140, card_bg, 0x140, 0x140, 0xC8)` |
| 0002c991-0002c996 | src/anim/aniend.c:893 | 行為相同 | `CMP byte [blink_countdown],0`（真值測試寫法）／`JNZ` 跳到 0x2C7ED 的 `else` |
| 0002c99c-0002c9a9 | src/anim/aniend.c:894 | 行為相同 | `fd2_advance_rng_state()` 抽一次亂數，`AND AL,0x1F`、`ADD AL,0x28` 存回 byte 倒數，跳到 0x2C7F1；`(uint8)((x & 0x1F) + 0x28)` 只用低 byte，結果相同 |
| 0002c9ae-0002c9e4 | src/anim/aniend.c:948-952 | 行為相同 | 依序 `free(backdrop)`、`free(card_bg)`、`free(attack_sheet)`、`free(banner_sprite)`、`free(workspace)`，各 `ADD ESP,4`；`idle_sheet` 不釋放，與原版相同 |
| 0002c9e7 | src/anim/aniend.c:953 | 行為相同 | 原版 `JMP 0x28A64` 進入 fd2_play_figani_char_intro_animation 的尾段（`ADD ESP,0x24`、POP EBP／EDI／ESI／EBX、`RET`），兩個函式的框架大小與保存的暫存器相同；重建版自己的尾段是同樣的指令，呼叫者不用 EAX |
