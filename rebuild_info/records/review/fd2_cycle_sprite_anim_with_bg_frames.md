# fd2_cycle_sprite_anim_with_bg_frames

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002a5d0-0002a5d5 | src/anim/anispell.c:401-403 | 行為相同 | 編譯器序言 `PUSH 0x34`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述。原版有兩個區域變數在堆疊（`SUB ESP,0x8`）；探測量只影響堆疊不足時的檢查門檻 |
| 0002a5da-0002a5e1 | src/anim/anispell.c:401-408 | 行為相同 | 保存 EBX、ESI、EDI、EBP，配置區域變數，入口 +4 的 pose_sheet 讀進 EDI；cdecl、三個參數都在堆疊（`watcom_abi.md`），沒有回傳值 |
| 0002a5e5-0002a5ed | src/anim/anispell.c:410-413 | 行為相同 | 依序 pose_idx（ESI）= 0、bg_layer_idx（[ESP+4]）= 0、redraw_count（EBP）= 0、frame（[ESP]）= 0，都是 32 位元；src/ 的三個指定與 for 的起始式順序相同 |
| 0002a5f0-0002a5f0 | src/anim/anispell.c:413 | 行為相同 | `JMP 0x2a5ff`：進入迴圈時先到條件判斷，第一個畫格之前不等待也不遞增；for 敘述先判斷條件，frame_total ≤ 0 時本體 0 次。原版的排列是「`JMP` 到條件、等待與遞增、條件、本體、`JMP` 回等待」；目前的建置（WCC386）把條件放在本體之後，行為相同，回到姿勢 0 的路徑比原版少一條 `JMP`（時序敏感函式的計數差異，見函式紀錄的痕跡候選） |
| 0002a5f2-0002a5fc | src/anim/anispell.c:413,433 | 行為相同 | `PUSH 0x1`、`CALL fd2_wait_n_bios_ticks`（0x17AA9）、`ADD ESP,0x4`（cdecl，一個參數），之後 `INC dword ptr [ESP]` 把畫格計數加 1：本體最後的等待與 for 的遞增式。每畫完一個畫格等一次，最後一個畫格之後也等 |
| 0002a5ff-0002a606 | src/anim/anispell.c:413 | 行為相同 | 畫格計數與入口 +0xC 的 frame_total 比較，`JGE` 是有號比較，計數 ≥ frame_total 就離開；src/ 的 frame 與 frame_total 都是 int32，`frame < frame_total` 為有號比較 |
| 0002a60c-0002a61c | src/anim/anispell.c:414 | 行為相同 | 推入 0x1F400（`COMPOSITE_AREA_SIZE`）、0、入口 +8 的 composite，呼叫 memset（0x375C0），`ADD ESP,0xC`；參數順序是 `memset(composite, 0, size)`，回傳值不用 |
| 0002a61f-0002a630 | src/anim/anispell.c:415 | 行為相同 | 讀背景圖層索引、加 1、以 `SAR EDX,0x1f` 符號擴展後 `IDIV` 3（`CINEMATIC_BG_LAYER_COUNT`），餘數寫回；有號 32 位元取餘數。src/ 的 bg_layer_idx 是 int32，`(bg_layer_idx + 1) % 3` 同樣是有號取餘數；索引只在 0～2，被除數不為負。目前的建置把索引放在暫存器，取餘數是 6 條指令，比原版的 7 條少 1 條（同上） |
| 0002a634-0002a64f | src/anim/anispell.c:416-418 | 行為相同 | 由後往前推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x280（`COMPOSITE_AREA_PITCH`）、composite、0x32（第 50 列）、0、`[EDX*4+0x5410b]`（`data_fd2_battle_special_cinematic_bg_layers` 的第「剛算出的餘數」項，fixup 指向該陣列），呼叫 fd2_rle_blit_sprite（0x4E63D），`ADD ESP,0x18`；六個參數的順序與 src/ 相同，索引是更新後的值 |
| 0002a652-0002a664 | src/anim/anispell.c:419-420 | 行為相同 | 推入 −1、0x280、composite、ESI（pose_idx）、EDI（pose_sheet），呼叫 fd2_blit_indexed_sprite（0x2935B），`ADD ESP,0x14`；五個參數的順序與 src/ 相同 |
| 0002a667-0002a689 | src/anim/anispell.c:421-422 | 行為相同 | 推入 0xC8（`SCREEN_HEIGHT`）、0x140（`SCREEN_WIDTH`）、0x280、composite、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18`；把合成工作區左邊 320×200 複製到畫面 |
| 0002a68c-0002a69a | src/anim/anispell.c:424-426 | 行為相同 | `[EDI+ESI*4+0x8]` 讀 `anim_sheet.frame_offsets[pose_idx]`（int32），`MOVZX` 讀 `[位移+EDI+0x6]` 的 `anim_frame.hold_count`（uint8，零擴展）；`INC EBP` 後 `CMP EBP,EDX`、`JNZ` 到等待：停留計數先加 1 再做 32 位元的相等比較，不相等就保持同一個姿勢。hold_count 為 0 時要等計數繞回才相等，src/ 的 redraw_count 是 uint32，行為相同 |
| 0002a6a0-0002a6a8 | src/anim/anispell.c:427-429 | 行為相同 | `XOR EBP,EDX`：兩者此時相等，結果是 0，即 `redraw_count = 0`（Watcom 把相等分支中的歸零編成兩個相等暫存器的 XOR，重建版的機器碼同樣是這條指令）；`MOVZX` 讀 `[EDI]` 的 `anim_sheet.frame_count`（uint8），`INC ESI` 後 `CMP ESI,EDX`、`JNZ` 到等待：pose_idx 先加 1 再與姿勢總數做相等比較 |
| 0002a6ae-0002a6b0 | src/anim/anispell.c:430-432 | 行為相同 | `XOR ESI,EDX` 把 pose_idx 歸 0（同上），`JMP 0x2a5f2` 到等待；frame_count 為 0 時永遠不相等，pose_idx 一直增加，src/ 相同 |
| 0002a6b5-0002a6bc | src/anim/anispell.c:434-435 | 行為相同 | 釋放區域變數，還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
