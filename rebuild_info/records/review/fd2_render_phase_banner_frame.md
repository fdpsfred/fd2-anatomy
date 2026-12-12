# fd2_render_phase_banner_frame

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f42d-0001f438 | src/gfx/rndscene.c:950-953 | 行為相同 | `PUSH 0x24`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI，沒有區域框架。cdecl、兩個堆疊參數在入口 +4（x_offset）、+8（banner_sprite_id），呼叫者以 `ADD ESP,0x8` 清除（`watcom_abi.md`）。重建版同為 `PUSH 0x24`、保存 EBX、ESI |
| 0001f439-0001f468 | src/gfx/rndscene.c:955-958 | 行為相同 | 由右到左推入 banner_sprite_id（`[ESP+0x10]`，入口 +8）、0x52（列索引）、`0x55 - x_offset`（`SUB` 32 位元、無號環繞，不做範圍檢查）、0x1C8（`WORK_AREA_PITCH`）、`[0x53A49] + 0x8088`（`data_fd2_graphics_work_area_ptr` 的值加 `WORK_AREA_VIEW_OFFSET`）、`[0x53A81]`（`data_fd2_ui_anim_sprite_sheet_ptr` 的值），呼叫 fd2_alloc_and_blit_indexed_sprite_chunk（0x15F0E，cdecl 六個參數），回傳的備份緩衝區存進 ESI，`ADD ESP,0x18`。重建版指令逐條相同，fixup 指向同名符號 |
| 0001f46b-0001f496 | src/gfx/rndscene.c:959-962 | 行為相同 | 推入 0x51（`UI_SPRITE_PHASE_BANNER_RIGHT`）、0x52、`x_offset + 0xA5`（`[ESP+0x14]`，入口 +4；32 位元加法）、0x1C8、重新讀取的 `[0x53A49] + 0x8088`、`[0x53A81]`，呼叫 fd2_alloc_and_blit_indexed_sprite_chunk，回傳值存進 EBX，`ADD ESP,0x18`。src/ 每個引數重寫一次運算式（`(uint32)(ptr + WORK_AREA_VIEW_OFFSET)` 的指標運算形式），重建版同樣在呼叫前重新讀取全域指標，欄位移與目的位址都算在 EAX，指令逐條相同 |
| 0001f499-0001f4c2 | src/gfx/rndscene.c:964-966 | 行為相同 | 推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x1C8（`WORK_AREA_PITCH`）、重新讀取的 `[0x53A49] + 0x8088`、0x140（`SCREEN_PITCH`）、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數），`ADD ESP,0x18`。重建版逐條相同 |
| 0001f4c5-0001f4cc | src/gfx/rndscene.c:967 | 行為相同 | 推入 1 呼叫 fd2_wait_n_bios_ticks（0x17AA9，cdecl 一個參數），`ADD ESP,0x4`；重建版相同 |
| 0001f4cf-0001f4e5 | src/gfx/rndscene.c:969-971 | 行為相同 | 推入 0x1C8、重新讀取的 `[0x53A49] + 0x8088`、ESI（第一個精靈的備份緩衝區），呼叫 fd2_cleanup_dialog_sprite_buffer（0x15E71，cdecl 三個參數），`ADD ESP,0xC`；重建版逐條相同 |
| 0001f4e8-0001f4fe | src/gfx/rndscene.c:972-975 | 行為相同 | 推入 0x1C8、重新讀取的 `[0x53A49] + 0x8088`、EBX（第二個精靈的備份緩衝區），呼叫 fd2_cleanup_dialog_sprite_buffer；之後 `JMP 0x184BA` 跳進 fd2_render_status_screen_slide_frame 的尾段（`ADD ESP,0xC`、`POP ESI`、`POP EBX`、`RET`），跳入時的框架深度與該尾段相同，是編譯器合併相同結尾的結果。重建版在本體內以 `ADD ESP,0xC`、`POP ESI`、`POP EBX`、`RET` 結束，清除的參數、還原的暫存器與返回都相同；沒有回傳值（EAX 是 callee 留下的值，呼叫者不使用） |
