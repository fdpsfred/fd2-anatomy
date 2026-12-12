# fd2_animate_shop_transaction_feedback

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002f4c6-0002f4d0 | src/anim/aniui.c:549-552 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：`frame` 與 `brightness` 都放在 EBX。函式不讀任何堆疊參數或呼叫者設定的暫存器，與 src/ 的 `void` 參數列相同 |
| 0002f4d1-0002f4d8 | src/anim/aniui.c:554 | 行為相同 | `CMP dword ptr [0x5412B],1`、`JNZ 0x2F50C`：以 32 位元讀 `data_fd2_ui_town_menu_cursor`（src/ 宣告為 `int32`），與 `TOWN_MENU_WEAPON_SHOP`（1）做相等比較，號性不影響結果；不等時到下一個 `else if` |
| 0002f4da-0002f4dc | src/anim/aniui.c:555 | 行為相同 | `XOR EBX,EBX` 是 `frame = 0`；`JMP 0x2F505` 先檢查條件 |
| 0002f4de-0002f4f7 | src/anim/aniui.c:556-558 | 行為相同 | 參數由右到左推入：`LEA EAX,[EBX+0x17]` 是 `frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST`（第 4 個參數 sprite_idx）；`PUSH dword ptr [0x54147]` 是 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 的值（sheet）；`PUSH 0x140` 是 `SCREEN_PITCH`；`PUSH 0xA38E9` 是 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 169, 45)`（0xA0000 + 45 × 0x140 + 169）。`CALL 0x16886` 是 fd2_blit_indexed_sprite_rle（cdecl，`ADD ESP,0x10` 由呼叫者清除），寫入只有 VGA 畫面 |
| 0002f4fa-0002f501 | src/anim/aniui.c:559 | 行為相同 | `PUSH 2`、`CALL 0x17AA9`（fd2_wait_n_bios_ticks）、`ADD ESP,4` 是 `fd2_wait_n_bios_ticks(2)` |
| 0002f504-0002f508 | src/anim/aniui.c:555 | 行為相同 | `INC EBX` 是 `frame++`；`CMP EBX,5`、`JL` 是有號比較，與 int 的 `frame < 5` 相同；迴圈 5 次，畫格 0x17～0x1B |
| 0002f50a | src/anim/aniui.c:561 | 行為相同 | `JMP 0x2F543` 跳到道具店分支結尾的 `fd2_paint_portrait_to_dialog_area(0)`：兩個分支的結尾相同，由編譯器合併成同一段（src/ 各寫一次） |
| 0002f50c-0002f513 | src/anim/aniui.c:562 | 行為相同 | `CMP dword ptr [0x5412B],3`、`JNZ 0x2F552`：與 `TOWN_MENU_ITEM_SHOP`（3）的相等比較 |
| 0002f515-0002f51c | src/anim/aniui.c:563 | 行為相同 | `PUSH 1`、`CALL 0x17AA9`、`ADD ESP,4` 是 `fd2_wait_n_bios_ticks(1)` |
| 0002f51f-0002f536 | src/anim/aniui.c:564-565 | 行為相同 | `PUSH 0x17` 是 `MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST`；`PUSH dword ptr [0x54147]` 是圖集指標；`PUSH 0x140` 是 `SCREEN_PITCH`；`PUSH 0xA3154` 是 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 148, 39)`（0xA0000 + 39 × 0x140 + 148）；`CALL 0x16886`、`ADD ESP,0x10` |
| 0002f539-0002f540 | src/anim/aniui.c:566, 586 | 行為相同 | `PUSH 8` 後 `CALL 0x17AA9`、`ADD ESP,4` 是 `fd2_wait_n_bios_ticks(8)`。0x2F53B 的 `CALL` 與 `ADD ESP,4` 也是教會分支 0x2F5FD 跳入的共用點，那條路徑在 0x2F5FB 推入 5，是 src/ 第 586 行的 `fd2_wait_n_bios_ticks(5)`：兩個分支的結尾「等待 n tick、畫回肖像 0」相同，由編譯器合併（src/ 各寫一次） |
| 0002f543-0002f54d | src/anim/aniui.c:561, 567, 587, 596 | 行為相同 | `PUSH 0`、`CALL 0x16559`（fd2_paint_portrait_to_dialog_area）、`ADD ESP,4` 是武器店（0x2F50A 跳來）、道具店（落下）與教會（經 0x2F5FD→0x2F53B）三個分支共用的 `fd2_paint_portrait_to_dialog_area(0)`；`JMP 0x2F63B` 到 `if` 鏈之後的 `fd2_clear_keyboard_buffer()` |
| 0002f552-0002f559 | src/anim/aniui.c:568 | 行為相同 | `CMP dword ptr [0x5412B],4`、`JNZ 0x2F602`：與 `TOWN_MENU_CHURCH`（4）的相等比較 |
| 0002f55f-0002f570 | src/anim/aniui.c:569-570 | 行為相同 | `PUSH 3`、`CALL 0x16559`、`ADD ESP,4` 是 `fd2_paint_portrait_to_dialog_area(3)`；`PUSH 2`、`CALL 0x17AA9`、`ADD ESP,4` 是 `fd2_wait_n_bios_ticks(2)` |
| 0002f573-0002f575 | src/anim/aniui.c:571 | 行為相同 | `XOR EBX,EBX` 是 `frame = 0`；`JMP 0x2F59E` 先檢查條件 |
| 0002f577-0002f590 | src/anim/aniui.c:572-574 | 行為相同 | 與武器店分支相同的推入順序：`LEA EAX,[EBX+0x17]` 是 `frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST`，圖集指標、`SCREEN_PITCH`，`PUSH 0xA2893` 是 `PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 147, 32)`（0xA0000 + 32 × 0x140 + 147）；`CALL 0x16886`、`ADD ESP,0x10` |
| 0002f593-0002f59a | src/anim/aniui.c:575 | 行為相同 | `fd2_wait_n_bios_ticks(2)` |
| 0002f59d-0002f5a1 | src/anim/aniui.c:571 | 行為相同 | `INC EBX`；`CMP EBX,9`、`JL` 是有號比較，與 `frame < 9` 相同；迴圈 9 次，畫格 0x17～0x1F |
| 0002f5a3-0002f5a5 | src/anim/aniui.c:577 | 行為相同 | `XOR EBX,EBX` 是 `brightness = 0`；`JMP 0x2F5C4` 先檢查條件 |
| 0002f5a7-0002f5b4 | src/anim/aniui.c:578 | 行為相同 | `PUSH EBX`（brightness_add）、`PUSH 0xFF`（`VGA_DAC_LAST_INDEX`）、`PUSH 0`（start_idx），`CALL 0x11DF2`（fd2_set_vga_palette_range_with_add）、`ADD ESP,0xC`：整個色盤加上 brightness。int 的 `brightness` 傳給 `uint32` 參數，值在 0～0x3E，位元相同 |
| 0002f5b7-0002f5be | src/anim/aniui.c:579 | 行為相同 | `PUSH 4`、`CALL 0x375B2`（delay）、`ADD ESP,4` 是 `delay(4)` |
| 0002f5c1-0002f5c7 | src/anim/aniui.c:577 | 行為相同 | `ADD EBX,2` 是 `brightness += 2`；`CMP EBX,0x40`、`JL` 是有號比較：`brightness` 是 int，與 enum 常數 `VGA_DAC_LEVEL_COUNT`（0x40）比大小是有號，不必轉型；迴圈 32 次，brightness 取 0、2、…、0x3E |
| 0002f5c9-0002f5d0 | src/anim/aniui.c:581 | 行為相同 | `PUSH 0xA`、`CALL 0x17AA9`、`ADD ESP,4` 是 `fd2_wait_n_bios_ticks(10)` |
| 0002f5d3-0002f5d8 | src/anim/aniui.c:582 | 行為相同 | `MOV EBX,0x3E` 是 `brightness = VGA_DAC_LEVEL_COUNT - 2`；`JMP 0x2F5F7` 先檢查條件 |
| 0002f5da-0002f5f1 | src/anim/aniui.c:583-584 | 行為相同 | 與加亮迴圈相同的 `fd2_set_vga_palette_range_with_add(0, VGA_DAC_LAST_INDEX, brightness)`（`ADD ESP,0xC`）與 `delay(4)`（`ADD ESP,4`） |
| 0002f5f4-0002f5f9 | src/anim/aniui.c:582 | 行為相同 | `SUB EBX,2` 是 `brightness -= 2`；`TEST EBX,EBX`、`JGE` 是有號的 `brightness >= 0`；迴圈 32 次，最後一步是 0，色盤回到原值 |
| 0002f5fb-0002f5fd | src/anim/aniui.c:586 | 行為相同 | `PUSH 5` 後 `JMP 0x2F53B`：借用道具店分支的 `CALL 0x17AA9`、`ADD ESP,4` 完成 `fd2_wait_n_bios_ticks(5)`，再經 0x2F543 的 `fd2_paint_portrait_to_dialog_area(0)`（第 587 行），見 0002f539 與 0002f543 兩段 |
| 0002f602-0002f609 | src/anim/aniui.c:588 | 行為相同 | `CMP dword ptr [0x5412B],5`、`JNZ 0x2F63B`：與 `TOWN_MENU_MYSTERY_SHOP`（5）的相等比較；其他值（酒店 0、出口 2 等）直接到 `fd2_clear_keyboard_buffer()`，不播動畫 |
| 0002f60b-0002f60d | src/anim/aniui.c:589 | 行為相同 | `XOR EBX,EBX` 是 `frame = 0`；`JMP 0x2F636` 先檢查條件 |
| 0002f60f-0002f628 | src/anim/aniui.c:590-592 | 行為相同 | 推入 `frame + MENU_SCREEN_SPRITE_TRADE_ANIM_FIRST`（`LEA EAX,[EBX+0x17]`）、圖集指標、`SCREEN_PITCH`、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 131, 28)`（0xA2383 = 0xA0000 + 28 × 0x140 + 131）；`CALL 0x16886`、`ADD ESP,0x10` |
| 0002f62b-0002f632 | src/anim/aniui.c:593 | 行為相同 | `fd2_wait_n_bios_ticks(2)` |
| 0002f635-0002f639 | src/anim/aniui.c:589 | 行為相同 | `INC EBX`；`CMP EBX,7`、`JL` 是有號的 `frame < 7`；迴圈 7 次，畫格 0x17～0x1D。迴圈結束後落到 0x2F63B，不畫回肖像，src/ 的神秘商店分支也沒有 |
| 0002f63b-0002f641 | src/anim/aniui.c:596-597 | 行為相同 | `CALL 0x4E031`（fd2_clear_keyboard_buffer）是所有路徑共同的結尾；`POP EBX` 還原，`RET` 沒有參數要清除；EAX 不作回傳值，src/ 為 `void` |
