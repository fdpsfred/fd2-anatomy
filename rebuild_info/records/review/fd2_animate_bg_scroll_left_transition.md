# fd2_animate_bg_scroll_left_transition

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00029ded-00029dfa | src/anim/anispell.c:228-234 | 行為相同 | 編譯器序言 `PUSH 0x2c`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP 四個暫存器，沒有區域框架；六個 cdecl 堆疊參數從 [ESP+0x14] 起（保存後 ESP 為入口 −0x10）。整個函式重建版與原版 117 條指令逐條相同，暫存器也相同 |
| 00029dfb-00029e04 | src/anim/anispell.c:242 | 行為相同 | `MOV EBP,[ESP+0x24]`：第 5 個參數 `workspace` 留在 EBP；`MOV ESI,1` 是 `frame_iter = 1`，`JMP 0x29E59` 先到迴圈測試 |
| 00029e06-00029e2c | src/anim/anispell.c:243-245 | 行為相同 | 由右而左推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x280、EDI（工作區 + 0x140，第 0 列第 320 欄）、列 0x32、欄 0，以及圖層：計數以 SAR 31 擴展後有號 `IDIV` 3，餘數 × 4 索引 0x5410B（fixup 指向 data_fd2_battle_special_cinematic_bg_layers，3 個 dword）；計數 1～9 都是正值，餘數 0～2。`CALL 0x4E63D`（fd2_rle_blit_sprite）、`ADD ESP,0x18` |
| 00029e2f-00029e55 | src/anim/anispell.c:246-248 | 行為相同 | 推入 200 列、320 byte、來源列距 0x280、來源 `workspace` + 計數 × 32（`MOV EAX,ESI`、`SHL EAX,5`、`ADD EAX,EBP`）、目的列距 0x140、目的 0xA0000，`CALL 0x11EB0`（fd2_blit_rectangle）、`ADD ESP,0x18`。視窗由第 32 欄移到第 288 欄。位址寫成 byte 指標加位移，寫成兩個整數相加時圖層的索引多兩條指令 |
| 00029e58-00029e62 | src/anim/anispell.c:242 | 行為相同 | `INC ESI`；`LEA EDI,[EBP+0x140]` 是各引數中的 `workspace + SCREEN_WIDTH`，由編譯器合併後在測試之前算好，所以第一圈之前與迴圈之後 EDI 都有值；`CMP ESI,0xA`、有號 `JL`：固定 9 圈 |
| 00029e64-00029e71 | src/anim/anispell.c:252 | 行為相同 | `memset(workspace, 0, 0x1F400)`（`COMPOSITE_AREA_SIZE`，0x280 × 200），`CALL 0x375C0`、`ADD ESP,0xC` |
| 00029e74-00029e84 | src/anim/anispell.c:253 | 行為相同 | `memset(backdrop, 0, 0xFA00)`（`SCREEN_SIZE`），推入兩個引數後 [ESP+0x28] 是第 4 個參數 |
| 00029e87-00029e9f | src/anim/anispell.c:254 | 行為相同 | fd2_rle_blit_sprite 的引數：第 6 個參數 `background`（五次 PUSH 後的 [ESP+0x3C]）、欄 0、列 0x32、`backdrop`、列距 0x140、−1；`ADD ESP,0x18` |
| 00029ea2-00029ec0 | src/anim/anispell.c:255 | 行為相同 | fd2_rle_blit_sprite 的引數：第 3 個參數 `platform`（五次 PUSH 後的 [ESP+0x30]）、欄 0xA4、列 0x9D、`backdrop`、列距 0x140、−1；呼叫者傳入的是 TAI.DAT 的地形底座，先畫底座，單位之後畫在上面 |
| 00029ec3-00029ed0 | src/anim/anispell.c:256 | 行為相同 | `CALL 0x2A289`（fd2_render_mini_char_status_panel_by_team），引數 `backdrop`、`char_idx`；`ADD ESP,8` |
| 00029ed3-00029ef1 | src/anim/anispell.c:257-258 | 行為相同 | fd2_blit_rectangle：目的 EDI（工作區右半邊）、列距 0x280，來源 `backdrop`、列距 0x140，320 byte × 200 列 |
| 00029ef4-00029f07 | src/anim/anispell.c:259-260 | 行為相同 | `CALL 0x2935B`（fd2_blit_indexed_sprite）：第 2 個參數 `char_sheet`、精靈 0、目的 EDI、列距 0x280、−1；`ADD ESP,0x14` |
| 00029f0a-00029f0f | src/anim/anispell.c:264 | 行為相同 | `MOV ESI,1`、`JMP 0x29F68`：`frame_iter = 1`，先到迴圈測試 |
| 00029f11-00029f3a | src/anim/anispell.c:265-267 | 行為相同 | 同第一段，目的改為 EBP（工作區左半邊），圖層索引是（計數 + 1）除以 3 的餘數：`LEA EDI,[ESI+1]` 的值也是迴圈遞增後的計數；計數 1～10，餘數 0～2，第一圈取第 2 層 |
| 00029f3d-00029f63 | src/anim/anispell.c:268-270 | 行為相同 | 同第一段的視窗複製；計數 10 時來源是工作區 + 320 byte，正好是右半邊的整個場景 |
| 00029f66-00029f6b | src/anim/anispell.c:264 | 行為相同 | `MOV ESI,EDI` 是 `frame_iter++`；`CMP ESI,0xA`、有號 `JLE`：固定 10 圈 |
| 00029f6d-00029f71 | src/anim/anispell.c:272 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，沒有回傳值，由呼叫者清除 0x18 byte 的引數 |
