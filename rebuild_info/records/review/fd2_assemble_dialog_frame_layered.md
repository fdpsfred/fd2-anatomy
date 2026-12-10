# fd2_assemble_dialog_frame_layered

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000168b6-000168c7 | src/dialog/dialog.c:525-535 | 行為相同 | 入口 `PUSH 0x44`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x20` 配置區域變數。cdecl、六個堆疊參數在入口 +4（目的）、+8（列距，放 ESI）、+0xC（欄位移）、+0x10（列位移）、+0x14（欄數）、+0x18（列數），呼叫者清除 |
| 000168cb-000168dd | src/dialog/dialog.c:537-538 | 行為相同 | 第 5 個參數減 2 存 `[ESP+0x14]`、第 6 個參數減 2 存 `[ESP+0x10]`。重建版兩個變數在框架上的位置對調，不影響行為 |
| 000168e1-000168f1 | src/dialog/dialog.c:539-540 | 行為相同 | ESI × 16（`SHL 4`）存 `[ESP+0x18]`；ESI × 3（`SHL 2`、`SUB`）存 `[ESP+0x1C]` |
| 000168f5-00016904 | src/dialog/dialog.c:541-542 | 行為相同 | `MOV EAX,[ESP+0x40]`、`IMUL EAX,ESI`（列位移 × 列距，32 位元乘法只取低 32 位元，號性不影響）、`ADD EAX,[ESP+0x34]`（加目的）、`MOV EBP,[ESP+0x3c]`、`ADD EBP,EAX`（加欄位移）：左上角位址放 EBP。重建版把乘積直接算在 EBP（`MOV EBP,[ESP+0x40]`、`IMUL EBP,ESI`、`ADD EBP,[ESP+0x34]`、`ADD EBP,[ESP+0x3c]`），少 0x16900 的 `MOV EBP,[ESP+0x3c]` 一條，值相同；這是整個函式的暫存器配置造成的差別，沒有自然的寫法能重現原版（`rebuild_info/original_compiler.md`「暫存器配置造成的一條搬移」、`tests/timing/register_move.tsv`） |
| 00016906-00016915 | src/dialog/dialog.c:545-546 | 行為相同 | 推入 1（`UI_SPRITE_FRAME_CORNER_TOP_LEFT`）、`[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`、ESI、EBP 呼叫 fd2_blit_sheet_sprite_at_offset（0x1685C，cdecl 四個參數）；以下每個呼叫的第 2、3 個引數都相同 |
| 00016918-0001693b | src/dialog/dialog.c:547-548 | 行為相同 | 精靈 2；位址 = EBP + 3（存框架底，後面沿用）+ 欄數 × 16（和存 `[ESP+4]`） |
| 0001693e-0001695f | src/dialog/dialog.c:549-550 | 行為相同 | 精靈 3；EDI = `[ESP+0x1C]`（列距 × 3）+ EBP，EBX = `[ESP+0x18]`（列距 × 16）× 列數（`IMUL`，低 32 位元），位址 = EDI + EBX。`border_pitch` 是 `int` 時求值順序與原版相同 |
| 00016962-0001697b | src/dialog/dialog.c:551-552 | 行為相同 | 精靈 4；位址 = `[ESP+4]`（右上角）+ 列距 × 3 + EBX |
| 0001697e-00016990 | src/dialog/dialog.c:555-556 | 行為相同 | 精靈 5；位址 = 框架底的 EBP + 3 |
| 00016993-000169ba | src/dialog/dialog.c:557-558 | 行為相同 | 精靈 6；（欄數 − 2）× 16 存 `[ESP+8]`，加 EBP + 0x13，和存 `[ESP+0xC]` |
| 000169bd-000169d6 | src/dialog/dialog.c:559-560 | 行為相同 | 精靈 7；位址 = EBP + 3 + 列距 × 3 + EBX |
| 000169d9-000169f2 | src/dialog/dialog.c:561-562 | 行為相同 | 精靈 8；位址 = `[ESP+0xC]` + 列距 × 3 + EBX |
| 000169f5-00016a04 | src/dialog/dialog.c:565-566 | 行為相同 | 精靈 0xE；位址 = EDI（列距 × 3 + EBP） |
| 00016a07-00016a1d | src/dialog/dialog.c:567-568 | 行為相同 | 精靈 0xF；EBX = EDI + 0x23 + `[ESP+8]`（EBX 原本的列距 × 16 × 列數到這裡不再使用） |
| 00016a20-00016a41 | src/dialog/dialog.c:569-570 | 行為相同 | 精靈 0x10；（列數 − 2 + 1）× 列距 × 16（`IMUL`）存 `[ESP+4]`，`ADD EDI,EDX` |
| 00016a44-00016a57 | src/dialog/dialog.c:571-572 | 行為相同 | 精靈 0x11；`ADD EBX,[ESP+0x10]`（PUSH 之後即 `[ESP+4]` 的同一個乘積） |
| 00016a5a-00016a63 | src/dialog/dialog.c:575-576 | 行為相同 | `CMP dword [ESP+0x14],0`、`JLE 0x16AA9`（有號）：欄數不大於 2 時整段略過；`XOR EBX,EBX`、先到測試 |
| 00016a65-00016a7e | src/dialog/dialog.c:577-578 | 行為相同 | 精靈 9；EDI = EBP + 0x13 + EBX × 16 |
| 00016a81-00016a9f | src/dialog/dialog.c:579-580 | 行為相同 | 精靈 0xC；EDI 加列距 × 16 × 列數（每次重算的 `IMUL`）再加列距 × 3 |
| 00016aa2-00016aa7 | src/dialog/dialog.c:576、581-582 | 行為相同 | `INC EBX`、`CMP EBX,[ESP+0x14]`、`JL 0x16A65`（有號） |
| 00016aa9-00016ab2 | src/dialog/dialog.c:583-584 | 行為相同 | `CMP dword [ESP+0x10],0`、`JLE 0x16AFE`（有號）：列數不大於 2 時略過；`XOR EBX,EBX`、先到測試 |
| 00016ab4-00016ad5 | src/dialog/dialog.c:585-586 | 行為相同 | 精靈 0xA；EDI = EBX + 1，EBX = 列距 × 16 × EDI + 列距 × 3 + EBP |
| 00016ad8-00016af3 | src/dialog/dialog.c:587-588 | 行為相同 | 精靈 0xB；位址 = 欄數 × 16 + EBX + 3 |
| 00016af6-00016afc | src/dialog/dialog.c:584、589-590 | 行為相同 | `MOV EBX,EDI`（i + 1 寫回計數）、`CMP EBX,[ESP+0x10]`、`JL 0x16AB4`（有號） |
| 00016afe-00016b00 | src/dialog/dialog.c:593 | 行為相同 | `XOR EDI,EDI`、`JMP 0x16B35` 先到外層測試 |
| 00016b02-00016b2a | src/dialog/dialog.c:595-596 | 行為相同 | 精靈 0xD（`UI_SPRITE_FRAME_FILL`）；位址 = 列距 × 3 + EBP + EBX × 16 + 3 + 列距 × 16 × EDI（`IMUL`）。重建版 EAX、EDX 對調，條數相同 |
| 00016b2d-00016b32 | src/dialog/dialog.c:594、597 | 行為相同 | `INC EBX`、`CMP EBX,[ESP+0x44]`（欄數）、`JL 0x16B02`（有號；欄數不大於 0 時本體 0 次） |
| 00016b34-00016b41 | src/dialog/dialog.c:593-594、598-599 | 行為相同 | `INC EDI`、`CMP EDI,[ESP+0x48]`（列數）、`JGE 0x11452`（有號）：結束時跳到 fd2_noop_stub_1452 的結尾（`ADD ESP,0x20`、四個 `POP`、`RET`），重建版是自己的同一組指令；未結束時 `XOR EBX,EBX`、`JMP 0x16B2E` 進內層測試 |
