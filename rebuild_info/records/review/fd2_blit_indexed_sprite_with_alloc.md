# fd2_blit_indexed_sprite_with_alloc

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015e9e-00015eac | src/gfx/blitspr.c:100-106 | 行為相同 | `PUSH 0x30`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；`PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP` 保存放 `height`（EBX）、`backup`（ESI）、`sprite_hdr`（EDI）與 `block_offset`（EBP）的暫存器；`SUB ESP,0x4` 配置唯一的區域槽（入口 −0x14）放 `width`。cdecl、參數全在堆疊，依由左到右是入口 +4 `sprite_hdr`、+8 `dst`、+0xC `dst_pitch`、+0x10 `x`、+0x14 `y`；兩個呼叫者 0x16655-0x16667（fd2_play_dialog_open_animation）與 0x16C18-0x16C2A（fd2_close_dialog_panels_then_slide_out_to_cursor）都依由右到左推入 y、x、0x140、0xA0000、精靈位址，以 `ADD ESP,0x14` 清除 |
| 00015eaf-00015eb9 | src/gfx/blitspr.c:108-109 | 行為相同 | `MOV EDI,[ESP+0x18]` 是入口 +4 的 `sprite_hdr`；`MOVSX EBX,word ptr [EDI]`、`MOV [ESP],EBX` 是 `width = (int16)((image_header *)sprite_hdr)->width`（`image_header.width` 在 +0，`uint16` 轉 `int16` 再有號擴展成 `int32`）；`MOVSX EBX,word ptr [EDI+0x2]` 是 `height = (int16)…->height`（+2），留在 EBX |
| 00015ebd-00015ec6 | src/gfx/blitspr.c:110 | 行為相同 | `MOV EBP,[ESP+0x28]`（入口 +0x14 的 `y`）、`IMUL EBP,[ESP+0x20]`（入口 +0xC 的 `dst_pitch`）、`ADD EBP,[ESP+0x24]`（入口 +0x10 的 `x`）是 `block_offset = y * dst_pitch + x`；32 位元乘法的低 32 位元與號性無關，加法同 |
| 00015eca-00015edb | src/gfx/blitspr.c:112-113 | 行為相同 | `MOV ESI,[ESP]`、`IMUL ESI,EBX`、`ADD ESI,0x8` 是 `width * height + sizeof(saved_screen_block_header)`（`ASSERT_SIZE` 為 8），`PUSH ESI`、`CALL 0x36D16`（malloc）、`MOV ESI,EAX` 存成 `backup`，`ADD ESP,0x4` 清參數；回傳值不檢查，與 src/ 相同 |
| 00015ede-00015ef2 | src/gfx/blitspr.c:114-115 | 行為相同 | 依由右到左推入 `dst_pitch`（`PUSH [ESP+0x20]`，入口 +0xC）、`block_offset`（EBP）、`dst`（推入兩個後 `PUSH [ESP+0x24]` 是入口 +8）、`height`（EBX）、`width`（推入四個後 `PUSH [ESP+0x10]` 是入口 −0x14 的區域槽）、`backup`（EAX，與 ESI 相同），`CALL 0x4E96F` 是 `fd2_save_screen_block_to_buffer(out_buf, width, height, src_base, src_offset, stride)`，`ADD ESP,0x18` 清 6 個參數；`(uint32)` 轉型不產生指令 |
| 00015ef5-00015f04 | src/gfx/blitspr.c:116 | 行為相同 | 推入 `dst_pitch`（`PUSH [ESP+0x20]`，入口 +0xC）與 `sprite_hdr`（EDI），`ADD EBP,[ESP+0x24]`（推入兩個後為入口 +8 的 `dst`）算出 `block_offset + dst` 後 `PUSH EBP`，`CALL 0x4E9E4` 是 `fd2_blit_sprite_with_stride_setup(dst, sprite_hdr, stride)`，`ADD ESP,0xC` 清 3 個參數 |
| 00015f07-00015f09 | src/gfx/blitspr.c:117 | 行為相同 | `MOV EAX,ESI` 是 `return backup`；`JMP 0x22BBE` 跳到別的函式內相同的收尾（`ADD ESP,0x4`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`），是編譯器合併相同尾段的產物，釋放區域槽、還原保存的暫存器，`RET` 不清參數 |
