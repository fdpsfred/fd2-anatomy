# fd2_animate_scroll_up_in_shop_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002e19b-0002e1a6 | src/anim/aniui.c:409-412 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `row`（EBX）與 `step`（ESI）都在暫存器。函式不讀任何堆疊參數，與 src/ 的 `void` 參數列相同 |
| 0002e1a7-0002e1a9 | src/anim/aniui.c:414 | 行為相同 | `XOR ESI,ESI` 是 `step = 0`；`JMP 0x2E209` 直接到外層迴圈條件，第一次進入不經過遞增 |
| 0002e1ab-0002e1cc | src/anim/aniui.c:416-422 | 行為相同 | 堆疊參數由右到左推入：`PUSH 0x11C` 是 n＝`MENU_LIST_SCROLL_WIDTH`；`MOV EAX,EBX`、`SHL EAX,2`、`ADD EAX,EBX`、`SHL EAX,6` 是 32 位元的 `row * SCREEN_PITCH`（×0x140），row 在 0～0x49，不會溢位；`LEA EDX,[EAX+0xA974A]` 推入成為 src＝第 121 列（`MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_STEP_ROWS`）第 10 欄的畫面位址，`ADD EAX,0xA8FCA` 推入成為 dst＝第 115 列第 10 欄的畫面位址；`CALL 0x373C4` 是 memmove（cdecl，`ADD ESP,0xC` 由呼叫者清除），回傳值不用。來源在目的下方 6 列、由上往下逐列複製，每列 0x11C byte 不重疊，不會讀到已被覆寫的列。寫入只有 VGA 畫面，沒有全域變數 |
| 0002e1cf-0002e1d3 | src/anim/aniui.c:415 | 行為相同 | `INC EBX` 是 `row++`；`CMP EBX,0x4A`、`JL` 是有號比較，src/ 的 `row` 是 int、`(int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS)`（0x4A）同為有號。0x2E20E 把 EBX 清零後從 0x2E1D0 的條件進入，row 從 0 起，迴圈 0x4A 次、至少 1 次 |
| 0002e1d5-0002e1d7 | src/anim/aniui.c:424 | 行為相同 | `XOR EBX,EBX` 是 `row = 0`；`JMP 0x2E1F9` 先檢查條件 |
| 0002e1d9-0002e1f5 | src/anim/aniui.c:425-429 | 行為相同 | `PUSH 0x11C` 是 n＝`MENU_LIST_SCROLL_WIDTH`，`PUSH 0x49` 是填入值 `MENU_LIST_SCROLL_BG_COLOR`；`row * SCREEN_PITCH` 同上一段的 ×0x140 計算，`ADD EAX,0xAEC4A` 推入成為 dst＝第 189 列（`MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS`）第 10 欄的畫面位址；`CALL 0x375C0` 是 memset（cdecl，`ADD ESP,0xC`），回傳值不用 |
| 0002e1f8-0002e1fc | src/anim/aniui.c:424 | 行為相同 | `INC EBX` 是 `row++`；`CMP EBX,6`、`JL` 是有號比較，與 `row < (int)MENU_LIST_SCROLL_STEP_ROWS` 相同；迴圈 6 次，清除捲動區最下方第 0x4A～0x4F 列 |
| 0002e1fe-0002e205 | src/anim/aniui.c:431 | 行為相同 | `PUSH 0xA`、`CALL 0x375B2`（delay）、`ADD ESP,4` 是 `delay(10)`，每趟一次 |
| 0002e208-0002e210 | src/anim/aniui.c:414-415 | 行為相同 | `INC ESI` 是 `step++`；`CMP ESI,3`、`JGE 0x2E212` 是有號比較，與 `step < 3` 相同，外層迴圈 3 次；條件成立時 `XOR EBX,EBX` 是內層的 `row = 0`，`JMP 0x2E1D0` 到內層條件 |
| 0002e212-0002e214 | src/anim/aniui.c:434 | 行為相同 | `XOR EBX,EBX` 是 `row = 0`；`JMP 0x2E23B` 先檢查條件 |
| 0002e216-0002e237 | src/anim/aniui.c:435-441 | 行為相同 | 與第 1 段 memmove 相同的推入順序：n＝0x11C（`MENU_LIST_SCROLL_WIDTH`），`row * SCREEN_PITCH` 以 ×5、×64 算出；`LEA EDX,[EAX+0xA99CA]` 是 src＝第 123 列（`MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS`）第 10 欄，`ADD EAX,0xA8FCA` 是 dst＝第 115 列第 10 欄；`CALL 0x373C4` memmove、`ADD ESP,0xC`。由上往下複製、來源在目的下方 8 列 |
| 0002e23a-0002e23e | src/anim/aniui.c:434 | 行為相同 | `INC EBX`；`CMP EBX,0x48`、`JL` 是有號比較，與 `row < (int)(MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS)`（0x48）相同；迴圈 0x48 次 |
| 0002e240-0002e242 | src/anim/aniui.c:443 | 行為相同 | `XOR EBX,EBX` 是 `row = 0`；`JMP 0x2E264` 先檢查條件 |
| 0002e244-0002e260 | src/anim/aniui.c:444-448 | 行為相同 | `PUSH 0x11C`、`PUSH 0x49` 是 n 與填入值 `MENU_LIST_SCROLL_BG_COLOR`；`ADD EAX,0xAE9CA` 是 dst＝第 187 列（`MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS`）第 10 欄加 `row * SCREEN_PITCH`；`CALL 0x375C0` memset、`ADD ESP,0xC`。最後一段之後沒有 delay，src/ 也沒有 |
| 0002e263-0002e267 | src/anim/aniui.c:443 | 行為相同 | `INC EBX`；`CMP EBX,8`、`JL` 是有號比較，與 `row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS` 相同；迴圈 8 次，清除第 0x48～0x4F 列 |
| 0002e269-0002e26b | src/anim/aniui.c:450 | 行為相同 | `POP ESI`、`POP EBX` 還原保存的暫存器，`RET` 由呼叫者清除參數（無參數）；沒有回傳值，src/ 為 `void` |
