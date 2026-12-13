# fd2_composite_battle_frame

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011cac-00011cb6 | src/gfx/rndscene.c:94-95 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，`PUSH EBX` 保存 EBX；本函式不用 EBX，保存它是因為結尾與 fd2_render_combat_combatant_panels 共用（0x11D3E `POP EBX`），那一邊用 EBX。沒有堆疊框架。重建版的探測量與這三條相同，`PUSH EBX` 也在 |
| 00011cb7-00011cc3 | src/gfx/rndscene.c:96-99 | 行為相同 | `CALL 0x1297D` 是 fd2_tick_chapter_palette_animation（無參數），回傳值不用。`CMP dword ptr [ESP+8],0`（`PUSH EBX` 後的入口 +4，即 `skip_palette_cycle`，int）／`JNZ 0x11CC8` 是 `skip_palette_cycle == 0` 的零比較，為 0 時落入 `CALL 0x4DFCC`（fd2_update_palette_cycle_anim，無參數）。重建版相同 |
| 00011cc8-00011ced | src/gfx/rndscene.c:105-108 | 行為相同 | 由右而左推入 `[0x53AAD]`（fixup 指向 data_fd2_battle_view_window_origin_y，dword）、`[0x53AA9]`（data_fd2_battle_view_window_origin_x）、`BATTLE_VIEW_ROWS`（8）、`BATTLE_VIEW_COLS`（0xD）、`WORK_AREA_PITCH`（0x1C8），再以 `MOV EAX,[0x53A49]`（data_fd2_graphics_work_area_ptr）、`ADD EAX,0x8088`（`WORK_AREA_VIEW_OFFSET`）推入視窗原點；`CALL 0x11EEE` 呼叫 fd2_composite_battle_tile_map（cdecl 6 個 dword 參數），`ADD ESP,0x18` 由呼叫者清除。工作區位址在每個呼叫各自重讀全域：src/ 在三個呼叫各寫一次 `(uint32)data_fd2_graphics_work_area_ptr + WORK_AREA_VIEW_OFFSET`（存進區域變數時會在第一個呼叫前算一次並留在 EBX）。重建版相同 |
| 00011cf0-00011cf5 | src/gfx/rndscene.c:109-110 | 行為相同 | `CALL 0x122DC`（fd2_paint_cursor_overlay_pattern）、`CALL 0x127A9`（fd2_composite_all_chars_overlay），都沒有參數，回傳值不用。重建版相同 |
| 00011cfa-00011d0f | src/gfx/rndscene.c:111-112 | 行為相同 | 推入 `WORK_AREA_PITCH`（0x1C8），重讀 `[0x53A49]` 加 0x8088 後推入，`CALL 0x1ACF3` 呼叫 fd2_render_terrain_info_hud_panel（cdecl 2 個參數），`ADD ESP,0x8`。重建版相同 |
| 00011d12-00011d3f | src/gfx/rndscene.c:113-116 | 行為相同 | 由右而左推入 `BATTLE_VIEW_HEIGHT`（0xC0）、`BATTLE_VIEW_WIDTH`（0x138）、`WORK_AREA_PITCH`（0x1C8）、重讀 `[0x53A49]` 加 0x8088 的來源位址、`SCREEN_PITCH`（0x140）與 `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`（0xA0504），`CALL 0x11EB0` 呼叫 fd2_blit_rectangle（cdecl 6 個參數），`ADD ESP,0x18`、`POP EBX`、`RET`（不帶 byte 數），沒有回傳值。0x11D2C 起（`PUSH 0x140` 到 `RET`）是與 fd2_render_combat_combatant_panels 共用的尾段，那一邊在 0x1E734 跳進來；重建版的目的檔同樣由後者跳到本函式的 `PUSH 0x140` |
