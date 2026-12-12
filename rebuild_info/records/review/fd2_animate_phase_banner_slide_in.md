# fd2_animate_phase_banner_slide_in

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f1cc-0001f1d9 | src/anim/anicombt.c:1138-1143 | 行為相同 | `PUSH 0x2c`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有區域框架。cdecl、一個堆疊參數 banner_sprite_id 在入口 +4，呼叫者 fd2_run_full_turn_cycle（0x1A527、0x1A5D1）以 `ADD ESP,0x4` 清除（`watcom_abi.md`）。重建版同為 `PUSH 0x2c`、保存同樣四個暫存器 |
| 0001f1da-0001f1fe | src/anim/anicombt.c:1145-1147 | 行為相同 | EBP（block_size）設 1；推入 0xFA00（`SCREEN_SIZE`）呼叫 malloc（0x36D16），回傳值存進 ESI（screen_buf）；推入 0xFA00、0xA0000（`SCREEN_BASE`）、EAX 呼叫 memmove（0x373C4），把整個畫面複製到 screen_buf，`ADD ESP,0xc`，回傳值不用。重建版指令逐條相同 |
| 0001f201-0001f21b | src/anim/anicombt.c:1149-1151 | 行為相同 | EBX（slide_step）設 4，先跳到測試；本體推入 `[ESP+0x14]`（入口 +4，banner_sprite_id）與 `IMUL EAX,EBX,0x19`（32 位元乘法），呼叫 fd2_render_phase_banner_frame（0x1F42D，cdecl 兩個參數），`ADD ESP,0x8`，`DEC EBX`；測試 `TEST EBX,EBX`／`JGE` 是有號的 `slide_step >= 0`，所以 slide_step 為 4、3、2、1、0 共 5 圈，位移 100、75、50、25、0。slide_step 宣告為 `int32`，`slide_step >= 0` 編成相同的 `TEST`／`JGE`（改寫前的 `-1 < (int32)frame_iter` 編成 `CMP EBX,-1`／`JG`，行為相同、指令不同） |
| 0001f21d-0001f236 | src/anim/anicombt.c:1152-1153 | 行為相同 | 推入 banner_sprite_id（`[ESP+0x14]`，前一個呼叫已 `ADD ESP,0x8` 回到同一深度）與 1 呼叫 fd2_render_phase_banner_frame，再推入 banner_sprite_id 與 0 呼叫一次，各自 `ADD ESP,0x8`。重建版逐條相同 |
| 0001f239-0001f25a | src/anim/anicombt.c:1155-1156 | 行為相同 | 推入 0xFA00、ESI、`[0x53A49]`（`data_fd2_graphics_work_area_ptr` 的值）呼叫 memmove，把畫面複製寫到工作區開頭；推入 0xFA00、0、ESI 呼叫 memset（0x375C0）把 screen_buf 清成 0，兩者回傳值都不用、各 `ADD ESP,0xc`。重建版逐條相同，fixup 指向同名符號 |
| 0001f25d-0001f25f | src/anim/anicombt.c:1158 | 行為相同 | `XOR EDI,EDI`（frame = 0），跳到 0x1F2EE 的測試；重建版相同 |
| 0001f264-0001f271 | src/anim/anicombt.c:1159-1160 | 行為相同 | 推入 `[0x53A49]`（來源，每圈重新讀取）、ESI（目的）、EBP（block_size）呼叫 fd2_scroll_buffer_block_with_wrap（0x4E809，cdecl 三個參數），`ADD ESP,0xc`。重建版逐條相同 |
| 0001f274-0001f296 | src/anim/anicombt.c:1161-1163 | 行為相同 | 推入 banner_sprite_id（`[ESP+0x14]`）、0x56、0x59、0x140（`SCREEN_PITCH`）、ESI、`[0x53A81]`（`data_fd2_ui_anim_sprite_sheet_ptr` 的值），呼叫 fd2_alloc_and_blit_indexed_sprite_chunk（0x15F0E，cdecl 六個參數），`ADD ESP,0x18`；回傳的備份緩衝區直接推入呼叫 free（0x37416），`ADD ESP,0x4`。src/ 寫成 `free(fd2_alloc_and_blit_indexed_sprite_chunk(...))`，重建版逐條相同 |
| 0001f299-0001f2bc | src/anim/anicombt.c:1164-1166 | 行為相同 | 推入 0x51（`UI_SPRITE_PHASE_BANNER_RIGHT`）、0x56、0xA9、0x140、ESI、`[0x53A81]` 呼叫 fd2_alloc_and_blit_indexed_sprite_chunk，回傳值直接交給 free；重建版逐條相同 |
| 0001f2bf-0001f2cc | src/anim/anicombt.c:1167 | 行為相同 | 推入 EDI（frame，0～0xF）、0xFF（`VGA_DAC_LAST_INDEX`）、0x10（`PHASE_BANNER_FADE_FIRST_INDEX`）呼叫 fd2_set_vga_palette_range（0x11D40，cdecl 三個參數），色盤 0x10～0xFF 以基底色盤減去 frame 寫入，`ADD ESP,0xc`。重建版逐條相同 |
| 0001f2cf-0001f2df | src/anim/anicombt.c:1168 | 行為相同 | 推入 0xFA00、ESI、0xA0000 呼叫 memmove，把合成的畫格推到畫面，`ADD ESP,0xc`，回傳值不用；重建版逐條相同 |
| 0001f2e2-0001f2e9 | src/anim/anicombt.c:1169 | 行為相同 | 推入 1 呼叫 fd2_wait_n_bios_ticks（0x17AA9，cdecl 一個參數），`ADD ESP,0x4`；重建版相同 |
| 0001f2ec-0001f2f1 | src/anim/anicombt.c:1158,1170 | 行為相同 | `INC EBP`（block_size++）、`INC EDI`（frame++），`CMP EDI,0x10`／`JL` 是有號的 `frame < 0x10`：frame 宣告為 `int32`，16 圈，block_size 依序 1～16。重建版逐條相同 |
| 0001f2f7-0001f309 | src/anim/anicombt.c:1173-1175 | 行為相同 | 推入 ESI 呼叫 free，`ADD ESP,0x4`；呼叫 fd2_clear_keyboard_buffer（0x4E031，沒有參數）；POP EBP、EDI、ESI、EBX 後 `RET`，沒有回傳值（EAX 是 callee 留下的值，呼叫者不使用）。重建版相同 |
