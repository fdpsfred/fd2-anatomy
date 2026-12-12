# fd2_render_signed_modifier_with_icon

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001aeb1-0001aeb6 | src/gfx/rndstat.c:804-806 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述 |
| 0001aebb-0001aebc | src/gfx/rndstat.c:807-810 | 行為相同 | 保存 EBX，`MOV EBX,0x83`（`UI_SPRITE_SIGN_PLUS`）當 sign_sprite_idx 的初值；cdecl、三個參數都在堆疊（`watcom_abi.md`），沒有區域變數 |
| 0001aec1-0001aec6 | src/gfx/rndstat.c:811 | 行為相同 | `CMP dword ptr [ESP+0x10],0`（入口 +0xC 的 modifier）後 `JGE`：32 位元有號比較，不小於 0 跳到 0x1AEDD；與 src/ 中 int32 的 `modifier < 0` 相同，邊界 0 走正號 |
| 0001aec8-0001aed9 | src/gfx/rndstat.c:812-813 | 行為相同 | 推入 modifier，`MOV EBX,0x84`（`UI_SPRITE_SIGN_MINUS`），呼叫 CRT 的 abs（0x375E2），`ADD ESP,4`，回傳的 EAX 寫回入口 +0xC 的參數槽；指派順序不影響結果（abs 不讀 EBX），與 src/ 的兩句相同 |
| 0001aedd-0001aee5 | src/gfx/rndstat.c:816-818 | 行為相同 | 讀 0x53A81（`data_fd2_ui_anim_sprite_sheet_ptr`，fixup 指向該全域）的值進 EDX，EAX=EBX，`ADD EDX,[EDX+EAX*4+6]`：精靈表起點加上位移表第 sign_sprite_idx 項的 32 位元值，與 src/ 的 `sheet + *(int32 *)(sheet + 6 + idx * 4)` 相同 |
| 0001aee9-0001aefd | src/gfx/rndstat.c:819-820 | 行為相同 | 由後往前推入 -1（`RLE_PALETTE_OP_PASSTHROUGH`）、入口 +8 的 stride、入口 +4 的 dst、0、0、精靈位址，呼叫 fd2_rle_blit_sprite（0x4E63D），`ADD ESP,0x18`；參數順序與 src/ 相同，回傳值不用 |
| 0001af00-0001af19 | src/gfx/rndstat.c:822-823 | 行為相同 | 推入 2（位數）、0x1F（`UI_SPRITE_DIGITS_WHITE`）、入口 +0xC 的 modifier（為負時已是 abs 的結果）、入口 +8 的 stride、入口 +4 的 dst 加 8，呼叫 fd2_render_decimal_number_to_buffer（0x187D6），`ADD ESP,0x14`；參數與 src/ 相同，回傳值不用 |
| 0001af1c-0001af1d | src/gfx/rndstat.c:824 | 行為相同 | 還原 EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
