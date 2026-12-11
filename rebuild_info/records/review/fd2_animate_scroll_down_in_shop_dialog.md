# fd2_animate_scroll_down_in_shop_dialog

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002e26c-0002e277 | src/anim/aniui.c:478-481 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`、`PUSH ESI` 保存 callee-saved 暫存器，EBX 放 `row`、ESI 放 `step`；函式沒有參數（本體不讀入口堆疊，EAX、EDX 都先寫入才讀）、沒有回傳值 |
| 0002e278-0002e27a | src/anim/aniui.c:483 | 行為相同 | `XOR ESI,ESI`、`JMP 0x2E2D9`：`step = 0` 後先跳到條件判斷，與 for 迴圈先判斷再執行相同 |
| 0002e27c-0002e29d | src/anim/aniui.c:486-492 | 行為相同 | `PUSH 0x11C`（`MENU_LIST_SCROLL_WIDTH`）；`row` 以 SHL 2、ADD、SHL 6 乘上 0x140（`SCREEN_PITCH`），`LEA EDX,[EAX+0xA8FCA]` 推入為來源（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, MENU_LIST_SCROLL_LEFT, MENU_LIST_SCROLL_TOP)` = 0xA0000 + 0x73×0x140 + 0x0A），`ADD EAX,0xA974A` 推入為目的（第 0x79 列，下方 6 列）；`CALL memmove`（0x373C4）是 cdecl，由右到左推入 n、src、dst，`ADD ESP,0xC` 由呼叫者清除。row 只在 0..0x49 之間，乘積不溢位，號性無關 |
| 0002e2a0-0002e2a3 | src/anim/aniui.c:485 | 行為相同 | `DEC EBX`、`TEST EBX,EBX`／`JGE 0x2E27C`：`row--` 後 `row >= 0` 的有號比較（`row` 是 int），row 從 0x49 到 0 共 0x4A 次；由下往上搬，重疊的 6 列下移不會讀到已被覆寫的列 |
| 0002e2a5-0002e2a7 | src/anim/aniui.c:494 | 行為相同 | `XOR EBX,EBX`、`JMP 0x2E2C9`：清除迴圈 `row = 0`，先判斷條件 |
| 0002e2a9-0002e2c5 | src/anim/aniui.c:495-498 | 行為相同 | `PUSH 0x11C`（`MENU_LIST_SCROLL_WIDTH`）、`PUSH 0x49`（`MENU_LIST_SCROLL_BG_COLOR`）；`row`×0x140 加 0xA8FCA（捲動區第 0 列）推入為目的；`CALL memset`（0x375C0），cdecl，`ADD ESP,0xC` |
| 0002e2c8-0002e2cc | src/anim/aniui.c:494 | 行為相同 | `INC EBX`、`CMP EBX,6`／`JL 0x2E2A9`：`row < (int)MENU_LIST_SCROLL_STEP_ROWS` 的有號比較，清除第 0..5 列共 6 次 |
| 0002e2ce-0002e2d5 | src/anim/aniui.c:500 | 行為相同 | `PUSH 0xA`、`CALL delay`（0x375B2）、`ADD ESP,4`：CRT 的 delay(10)，cdecl，每趟一次 |
| 0002e2d8-0002e2dc | src/anim/aniui.c:483 | 行為相同 | `INC ESI`、`CMP ESI,3`／`JGE 0x2E2E5`：`step++` 後 `step < 3` 的有號比較，第 1 段共 3 趟，跑完到第 2 段 |
| 0002e2de-0002e2e3 | src/anim/aniui.c:485 | 行為相同 | `MOV EBX,0x49`、`JMP 0x2E2A1`：每趟開頭 `row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_STEP_ROWS - 1`（0x50 − 6 − 1 = 0x49）後跳到 `row >= 0` 的判斷；編譯器把迴圈本體排在前面、初值排在後面，次序與 for 迴圈相同 |
| 0002e2e5-0002e2ea | src/anim/aniui.c:504 | 行為相同 | `MOV EBX,0x47`、`JMP 0x2E311`：`row = MENU_LIST_SCROLL_HEIGHT - MENU_LIST_SCROLL_LAST_STEP_ROWS - 1`（0x50 − 8 − 1 = 0x47），先判斷條件 |
| 0002e2ec-0002e30d | src/anim/aniui.c:505-511 | 行為相同 | 同第 1 段的搬移：n = 0x11C，來源 `row`×0x140 + 0xA8FCA，目的 `row`×0x140 + 0xA99CA（第 0x7B 列，`MENU_LIST_SCROLL_TOP + MENU_LIST_SCROLL_LAST_STEP_ROWS`，下方 8 列）；`CALL memmove`（0x373C4），`ADD ESP,0xC` |
| 0002e310-0002e313 | src/anim/aniui.c:504 | 行為相同 | `DEC EBX`、`TEST EBX,EBX`／`JGE 0x2E2EC`：有號 `row >= 0`，row 從 0x47 到 0 共 0x48 次，由下往上搬 |
| 0002e315-0002e317 | src/anim/aniui.c:513 | 行為相同 | `XOR EBX,EBX`、`JMP 0x2E339`：`row = 0`，先判斷條件 |
| 0002e319-0002e335 | src/anim/aniui.c:514-517 | 行為相同 | `PUSH 0x11C`、`PUSH 0x49`、目的 `row`×0x140 + 0xA8FCA；`CALL memset`（0x375C0），`ADD ESP,0xC`；最後一段之後沒有 delay，與 src/ 相同 |
| 0002e338-0002e33c | src/anim/aniui.c:513 | 行為相同 | `INC EBX`、`CMP EBX,8`／`JL 0x2E319`：`row < (int)MENU_LIST_SCROLL_LAST_STEP_ROWS` 的有號比較，清除第 0..7 列共 8 次 |
| 0002e33e-0002e340 | src/anim/aniui.c:519 | 行為相同 | `POP ESI`、`POP EBX`、`RET`：還原保存的暫存器，沒有參數要清除；EAX 不是回傳值 |
