# fd2_render_mini_char_status_panel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00018c6d-00018c82 | src/gfx/rndstat.c:623-624 | 行為相同 | `PUSH 0x44`／`CALL __CHK` 是編譯器的堆疊探測序言，src/ 不寫；保存 EBX、ESI、EDI、EBP 並 `SUB ESP,0xC` 配置三個 int32 區域變數。之後 ESP 為入口 −0x1C，[ESP+0x24] 是入口 +8 的 `stride`（存 EDI，全函式不再改動），[ESP+0x28] 是入口 +0xC 的 `char_idx`；cdecl 三個堆疊參數，與宣告 `(uint32 buf, uint32 stride, uint32 char_idx)` 的順序一致 |
| 00018c86-00018c96 | src/gfx/rndstat.c:632 | 行為相同 | SHL 2、ADD、SHL 4 是 `char_idx` × 0x50（`runtime_char` 80 byte）；加上 [0x53A45] `data_fd2_battle_runtime_char_array_ptr` 得 `rc`，存 ESI。乘法在 32 位元上做，與 C 的指標索引相同 |
| 00018c98-00018cb0 | src/gfx/rndstat.c:634-637 | 行為相同 | 四個 `MOVSX` 讀 +0x40 `hp_current`、+0x42 `hp_max`、+0x44 `mp_current`、+0x46 `mp_max` 的 word 並有號擴展，與 `(int32)(int16)` 相同；`hp_cur` 留在 EBP，其餘存框架 −0x14（`hp_max`）、−0x18（`mp_cur`）、−0x1C（`mp_max`）。四個值都在進入時一次讀出，之後的呼叫不重讀 |
| 00018cb3-00018cc6 | src/gfx/rndstat.c:640-642 | 行為相同 | EAX = [0x53A81] `data_fd2_ui_anim_sprite_sheet_ptr`，`ADD EAX,[EAX+0x5E]` 讀精靈表 +0x5E 的 dword 位移（+6 起位移表第 0x16 項）加回表頭，得 `backdrop_src`；推入 EDI（`stride`）、EAX、[ESP+0x28]（入口 +4 的 `buf`），呼叫 0x4E8AF `fd2_dialog_sprite_blit_normal(buf, backdrop_src, stride)`，呼叫者以 `ADD ESP,0xC` 清除 |
| 00018cc9-00018ce3 | src/gfx/rndstat.c:650-652 | 行為相同 | 推入 [ESP+8] 即 −0x14 的 `hp_max`、EBP 的 `hp_cur`、0x17 `UI_SPRITE_HP_BAR_START`、`stride`；`IMUL EAX,EDI,0x16` 加上 EBX = [ESP+0x30]（入口 +4 的 `buf`）+ 0x15，得 `stride * 0x16 + buf + 0x15`。呼叫 0x18795 `fd2_render_hp_or_mp_bar_proportional`，五個參數順序與 src/ 相同，`ADD ESP,0x14` 清除。EBX 留給下一段的 MP 條 |
| 00018ce6-00018cff | src/gfx/rndstat.c:653-655 | 行為相同 | 推入 [ESP] 即 −0x1C 的 `mp_max`、[ESP+8]（前一個推入後）即 −0x18 的 `mp_cur`、0x1A `UI_SPRITE_MP_BAR_START`、`stride`；`stride` SHL 5 再減 `stride` 是 `stride * 0x1f`，加 EBX（`buf + 0x15`）。呼叫 0x18795，`ADD ESP,0x14` 清除 |
| 00018d02-00018d22 | src/gfx/rndstat.c:657-658 | 行為相同 | 推入 2（位數）、0x1F `UI_SPRITE_DIGITS_WHITE`、`MOVZX` 讀 ESI+0x21 的 byte `level`（零擴展，與 uint8 欄位提升成 int32 相同；ESI 經前面的呼叫未被改動）、`stride`；EBX = `stride` SHL 2，EAX = [ESP+0x30]（`buf`）+ 0x84 + EBX，即 `buf + 0x84 + stride * 4`。呼叫 0x187D6 `fd2_render_decimal_number_to_buffer`，`ADD ESP,0x14` 清除。EBX 留給角色名稱 |
| 00018d25-00018d3f | src/gfx/rndstat.c:660-661 | 行為相同 | 推入 3（位數）、[ESP+0xC] 即 −0x14 的 `hp_max`、EBP 的 `hp_cur`、`stride`；`IMUL EAX,EDI,0x15` 加 EBP = [ESP+0x30]（`buf`）+ 0x7E（此時才覆寫 `hp_cur`，它已在前面推入）。呼叫 0x1875D `fd2_render_number_white_when_full(stride * 0x15 + buf + 0x7e, stride, hp_cur, hp_max, 3)`，`ADD ESP,0x14` 清除 |
| 00018d42-00018d58 | src/gfx/rndstat.c:662-663 | 行為相同 | 推入 3、[ESP+4] 即 −0x1C 的 `mp_max`、[ESP+0xC] 即 −0x18 的 `mp_cur`、`stride`；`IMUL EAX,EDI,0x1E` 加 EBP（`buf + 0x7e`）。呼叫 0x1875D，`ADD ESP,0x14` 清除 |
| 00018d5b-00018d87 | src/gfx/rndstat.c:665-669 | 行為相同 | 推入 0（眨眼旗標）、0（行高）、0 `DIALOG_TEXT_BG_NONE`、0x4C `DIALOG_TEXT_SHADOW_COLOR`、0xCD `DIALOG_TEXT_FILL_COLOR`、`stride`、[ESP+0x38]（`buf`）+ 5 + EBX（`stride * 4`）、`MOVZX` 讀 ESI+8 的 `char_id` 再 INC（`(uint32)rc->char_id + 1`）、[0x53A7D] `data_fd2_all_game_text_ptr`；呼叫 0x15F84 `fd2_display_dialog_scene`，九個參數順序與 src/ 相同，`ADD ESP,0x24` 清除。回傳值不用；`JMP 0x1317D` 進入與 `fd2_walk_step_left` 共用的尾段（`ADD ESP,0xC`、POP 四個暫存器、RET），與 C 的 void 返回相同。整個函式沒有條件跳躍、迴圈或全域寫入 |
