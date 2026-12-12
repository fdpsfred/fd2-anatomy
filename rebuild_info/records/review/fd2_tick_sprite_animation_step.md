# fd2_tick_sprite_animation_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002673f-0002674f | src/anim/anisummn.c:36-39 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL 0x36CD7`（__CHK）的堆疊探測，保存 EBX／ESI，沒有堆疊框架也沒有放在堆疊的區域變數。cdecl 堆疊參數：推入兩個暫存器後 `MOV ESI,[ESP+0xC]` 是入口 +4 的 `p_frame_idx`、`MOV EBX,[ESP+0x10]` 是入口 +8 的 `p_hold_ticks`，兩個都是 byte 指標，整個函式留在暫存器。`dst_buf`（入口 +0xC）、`dst_stride`（入口 +0x10）、`sheet`（入口 +0x14）都是 dword，之後直接從堆疊讀。重建版的指令與暫存器配置相同 |
| 00026753-0002676a | src/anim/anisummn.c:41-42 | 行為相同 | 由右而左推入 `RLE_PALETTE_OP_PASSTHROUGH`（`PUSH -0x1`，32 位元 0xFFFFFFFF，enum 常數當引數與字面值同指令）、`dst_stride`（[ESP+0x1C]＝入口 +0x10）、`dst_buf`（[ESP+0x1C]＝入口 +0xC）、`*p_frame_idx`（`MOVZX EAX,byte ptr [ESI]` 無號擴展成 dword）、`sheet`（[ESP+0x2C]＝入口 +0x14，指標轉成 uint32 不改位元），`CALL 0x2935B` 呼叫 fd2_blit_indexed_sprite（cdecl 五個 dword 參數），`ADD ESP,0x14` 由呼叫者清除。沒有使用回傳值。重建版相同 |
| 0002676d-0002677e | src/anim/anisummn.c:43-49 | 行為相同 | 呼叫後重讀 `*p_frame_idx`（`MOVZX EAX,byte ptr [ESI]`，無號 0～255），`SHL EAX,0x2` 乘上 `sizeof(int32)`，`ADD EAX,[ESP+0x1C]` 加上 `sheet`（ESP 已回到入口 −8，即入口 +0x14），`MOV EDX,[ESP+0x1C]` 再載入 `sheet`、`ADD EDX,[EAX+0x8]` 加上 `anim_sheet.frame_offsets`（+0x8）第 `*p_frame_idx` 項的 32 位元位移，得本畫格 `anim_frame` 的位址，`MOV EAX,EDX` 放進 `frame`。位移加到基底是 32 位元 `ADD`，沒有號性判斷；不檢查索引是否小於 `frame_count`，與原版相同。src 以 byte 運算加 `offsetof(anim_sheet, frame_offsets)` 寫出同一個位址（理由見 src 的註解）。重建版相同 |
| 00026780-0002678b | src/anim/anisummn.c:50-54 | 行為相同 | `INC byte ptr [EBX]` 是 `++*p_hold_ticks`（byte 讀改寫，8 位元環繞），`MOVZX EDX,byte ptr [EBX]` 重讀遞增後的值，`MOVZX EAX,byte ptr [EAX+0x6]` 讀 `frame->hold_count`（`anim_frame` +0x6，uint8），`CMP EDX,EAX`／`JNZ 0x26792` 是兩個無號擴展的 byte 的 32 位元相等比較，不相等時直接返回。遞增不論比較結果都會執行一次。重建版相同 |
| 0002678d-00026790 | src/anim/anisummn.c:55-56 | 行為相同 | 相等時 `MOV byte ptr [EBX],0x0` 是 `*p_hold_ticks = 0`，`INC byte ptr [ESI]` 是 `(*p_frame_idx)++`（byte 讀改寫，不檢查上限，結束或循環由呼叫者處理）。兩次寫入都是 byte，寫到呼叫者傳入的位址（兩個呼叫處都是 0x53F80 與 0x53F7E 的全域）。重建版相同 |
| 00026792-00026794 | src/anim/anisummn.c:57-58 | 行為相同 | `POP ESI`／`POP EBX` 後 `RET`（不帶 byte 數，cdecl）。沒有回傳值：EAX 殘留 `hold_count`，兩個呼叫者都不讀（0x2660E 後經 0x2669E 走到 0x266A1 的 `XOR EAX,EAX`；0x2667B 後 0x26683 以 `MOVZX` 覆寫 EAX）。重建版相同 |
