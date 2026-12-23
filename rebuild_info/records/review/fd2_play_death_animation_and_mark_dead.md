# fd2_play_death_animation_and_mark_dead

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001db65-0001db73 | src/anim/anicombt.c:463-476 | 行為相同 | 入口 `PUSH 0xa8`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x7C`：框架底是 30 項 uint32 的位址陣列（0x78 byte），[ESP+0x78] 是暫存緩衝區指標。沒有參數。整個函式 256 條指令，重建版也是 256 條，只有欄位址那一段的 3 條用的暫存器不同（見 0x1DBE7 那一列），其餘逐條相同 |
| 0001db76-0001db83 | src/anim/anicombt.c:478-479 | 行為相同 | EBP（收集個數）與 ESI（單位索引）清 0，先到測試；0x1DB7C `INC ESI` 是各個 `continue` 的目的地；`CMP ESI,[0x53beb]`（`data_fd2_battle_runtime_char_count`）、`JGE`，有號，每次重讀；單位數 0 時一次都不做 |
| 0001db89-0001db9e | src/anim/anicombt.c:480-482 | 行為相同 | 索引 × 0x50 加 `[0x53a45]`（`data_fd2_battle_runtime_char_array_ptr`）得 EBX；`MOVZX` 讀 +0 `pos_x`（ECX）與 +1 `pos_y`（EDI） |
| 0001dba2-0001dba6 | src/anim/anicombt.c:483-484 | 行為相同 | `TEST byte [EBX+5],1`、`JNE 0x1DB7C`：已標記死亡的略過；`(int)CHARFLAG_DEAD` 產生直接測試記憶體的寫法 |
| 0001dba8-0001dbae | src/anim/anicombt.c:485-486 | 行為相同 | `MOVZX EDX,word [EBX+0x40]`、`TEST`、`JNE`：`hp_current` 不為 0 的略過 |
| 0001dbb0-0001dbc9 | src/anim/anicombt.c:487-490 | 行為相同 | x 與 `[0x53aa9]` − 1 比、`JL` 略過；與 `[0x53aa9]` + `[0x51a87]`（視窗寬）比、`JG` 略過；都是有號比較 |
| 0001dbcb-0001dbe5 | src/anim/anicombt.c:491-494 | 行為相同 | y 與 `[0x53aad]` − 1 比、`JL` 略過；與 `[0x53aad]` + `[0x51a8b]`（視窗高）+ 1 比、`JG` 略過；都是有號比較 |
| 0001dbe7-0001dbff | src/anim/anicombt.c:495-500 | 行為相同 | (x − 1 − `[0x53aa9]`) × 0x18，加 `[0x53a49]`（`data_fd2_graphics_work_area_ptr`）+ 0x8088，結果仍在 ECX。原版乘積在 EBX、起點在 EDX，以 `LEA ECX,[EDX+EBX]` 相加；重建版乘積在 EDX、起點直接在 ECX，以 `ADD ECX,EDX` 相加。條數與結果相同，之後 EBX、EDX 都重新賦值 |
| 0001dc02-0001dc2d | src/anim/anicombt.c:501-505 | 行為相同 | (y − 1 − `[0x53aad]`) × 0x2AC0（×5、×4、減 1 倍、×64、×9）加到欄位址，減 0xAB0（6 列），存入 `[ESP+EBP*4]`；`INC EBP`、`JMP 0x1DB7C`。個數沒有與 30 比較，兩邊相同 |
| 0001dc32-0001dc34 | src/anim/anicombt.c:507 | 行為相同 | `TEST EBP,EBP`、`JNE 0x1DC67` |
| 0001dc36-0001dc65 | src/anim/anicombt.c:508-513 | 行為相同 | 沒有收集到時走訪全部單位（有號比較，每次重讀單位數），`hp_current` 是 0 的以 `MOV byte [EBX+5],1` 覆寫整個 `flags`；結束時 `JGE 0x1DEB6` 直接到結尾返回，不畫也不等待 |
| 0001dc67-0001dc69 | src/anim/anicombt.c:517 | 行為相同 | EDI（畫格）清 0，`JMP 0x1DCA9` 先到測試 |
| 0001dc6b-0001dca5 | src/anim/anicombt.c:532-536 | 行為相同 | 內層迴圈結束後：呼叫 fd2_redraw_terrain_tiles_under_chars（0x129EC）；推入 0xC0、0x138、0x1C8、`[0x53a49]` + 0x8088、0x140、0xA0504 呼叫 fd2_blit_rectangle（0x11EB0，cdecl 六個參數）；`PUSH 1` 呼叫 fd2_wait_n_bios_ticks（0x17AA9） |
| 0001dca8-0001dcac | src/anim/anicombt.c:517 | 行為相同 | `INC EDI`、`CMP EDI,0xD`、`JGE 0x1DD25`：13 個畫格 |
| 0001dcb2-0001dcd9 | src/anim/anicombt.c:518-521 | 行為相同 | 推入 `[0x53aad]`、`[0x53aa9]`、8、0xD、0x1C8、`[0x53a49]` + 0x8088 呼叫 fd2_composite_battle_tile_map（0x11EEE，六個參數） |
| 0001dcdc-0001dce7 | src/anim/anicombt.c:523 | 行為相同 | ESI 清 0，先到測試；有號比較單位數，結束時跳到 0x1DC6B |
| 0001dce9-0001dcff | src/anim/anicombt.c:524-526 | 行為相同 | 單位位址算在 EBX；`TEST byte [EBX+5],1`、`JNE 0x1DCE0`：已標記死亡的不畫 |
| 0001dd01-0001dd17 | src/anim/anicombt.c:527-528 | 行為相同 | `hp_current` 是 0 時，畫格以 `SAR EDX,0x1F`、`IDIV ECX`（ECX = 4）有號取餘數，DL 寫入 +3 `facing`；畫格不是負數 |
| 0001dd1a-0001dd23 | src/anim/anicombt.c:529-530 | 行為相同 | `PUSH ESI` 呼叫 fd2_paint_char_sprite_at_world_pos（0x127E0，一個參數）；HP 不為 0 的單位也畫 |
| 0001dd25-0001dd50 | src/anim/anicombt.c:539-543 | 行為相同 | 走訪全部單位，`hp_current` 是 0 的以 `MOV byte [EBX+5],1` 覆寫整個 `flags`，包括視窗外的單位 |
| 0001dd52-0001dd61 | src/anim/anicombt.c:546 | 行為相同 | `PUSH 0x25680` 呼叫 malloc（0x36D16），結果存 `[ESP+0x78]` 並留在 EBX；不檢查是否為 0 |
| 0001dd65-0001dd86 | src/anim/anicombt.c:547-550 | 行為相同 | 同樣六個參數呼叫 fd2_composite_battle_tile_map，目的是暫存緩衝區 + 0x8088 |
| 0001dd89-0001dd9a | src/anim/anicombt.c:551-554 | 行為相同 | `[0x53a49]` 存入 ESI，換成暫存緩衝區，呼叫 fd2_composite_all_chars_overlay（0x127A9，沒有參數），再把 ESI 寫回：全域寫入兩次，順序相同 |
| 0001dda0-0001ddaf | src/anim/anicombt.c:556 | 行為相同 | 推入 1、3、`[0x53eec]`（`data_fd2_audio_fdother_sfx_bank_buf_ptr`）呼叫 fd2_play_sfx_with_handle（0x25A96） |
| 0001ddb2-0001ddb4 | src/anim/anicombt.c:559 | 行為相同 | EDI（畫格）清 0，`JMP 0x1DE13` 先到測試 |
| 0001ddb6-0001ddbf | src/anim/anicombt.c:561-563 | 行為相同 | 精靈編號 = 畫格 + 0x44；`[0x53a81]`（`data_fd2_ui_anim_sprite_sheet_ptr`）加上它 +6 起位移表的第「編號」項 |
| 0001ddc3-0001ddd2 | src/anim/anicombt.c:564 | 行為相同 | 推入 0x1C8、精靈位址、`[ESP+ESI*4+8]`（位址陣列第 ESI 項，推入兩個參數後的位移）呼叫 fd2_blit_sprite_with_decoded_pixels（0x4E85B，三個參數） |
| 0001ddd5-0001ddd8 | src/anim/anicombt.c:560 | 行為相同 | `INC ESI`、`CMP ESI,EBP`、`JL`：有號，以收集個數為上限 |
| 0001ddda-0001de0f | src/anim/anicombt.c:566-569 | 行為相同 | 把工作區的戰場視窗拷到畫面、等 1 個 BIOS tick，引數同第一段 |
| 0001de12-0001de1a | src/anim/anicombt.c:559-560 | 行為相同 | `INC EDI`、`CMP EDI,6`、`JGE 0x1DE1C`：畫格 0～5；`XOR ESI,ESI` 是內層迴圈的初值 |
| 0001de1c-0001de21 | src/anim/anicombt.c:573 | 行為相同 | EDI = 6，先到測試 |
| 0001de23-0001de2c | src/anim/anicombt.c:576-578 | 行為相同 | 與 0x1DDB6-0x1DDBF 相同的查表 |
| 0001de30-0001de3f | src/anim/anicombt.c:579 | 行為相同 | 與 0x1DDC3-0x1DDD2 相同的繪製 |
| 0001de42-0001de45 | src/anim/anicombt.c:575 | 行為相同 | `INC ESI`、`CMP ESI,EBP`、`JL` |
| 0001de47-0001de7c | src/anim/anicombt.c:581-584 | 行為相同 | 拷到畫面、等 1 個 BIOS tick，引數同第一段 |
| 0001de7f-0001de83 | src/anim/anicombt.c:573 | 行為相同 | `INC EDI`、`CMP EDI,0xC`、`JGE 0x1DEA0`：畫格 6～11 |
| 0001de85-0001de9e | src/anim/anicombt.c:574-575 | 行為相同 | 推入 0x25680、`[ESP+0x7C]`（推入一個參數後的暫存緩衝區）、`[0x53a49]` 呼叫 memmove（0x373C4）還原工作區；`XOR ESI,ESI` 是內層迴圈的初值 |
| 0001dea0-0001dea9 | src/anim/anicombt.c:587 | 行為相同 | 以 `[ESP+0x78]` 呼叫 free（0x37416） |
| 0001deac-0001deb3 | src/anim/anicombt.c:588 | 行為相同 | `PUSH 0` 呼叫 fd2_composite_battle_frame（0x11CAC） |
| 0001deb6-0001debd | src/anim/anicombt.c:513、589 | 行為相同 | `ADD ESP,0x7C`、還原四個暫存器、`RET`，兩條路徑共用；沒有回傳值 |
