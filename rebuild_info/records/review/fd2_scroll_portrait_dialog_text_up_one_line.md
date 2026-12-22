# fd2_scroll_portrait_dialog_text_up_one_line

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016e24-00016e30 | src/dialog/dialog.c:671-675 | 行為相同 | `PUSH 0x1C`、`CALL 0x36CD7`（`__CHK`）與保存 EBX、ESI、EDI。沒有參數、沒有堆疊區域變數：ESI 是 `text_origin`，EDI 是 `pass`，EBX 是 `row`。重建版整個函式 81 條指令與原版逐條相同 |
| 00016e31-00016e47 | src/dialog/dialog.c:677-678 | 行為相同 | 兩次讀 0x53C67 `data_fd2_dialog_active_portrait_blit_offset`（dword）做相等比較：等於 0x728 就 `JZ 0x16E4D` 進入捲動；再比 0x9017，不等就 `JNZ 0x16F07` 到結尾，不寫任何狀態。src/ 的 `\|\|` 順序與兩個常數（`DIALOG_PORTRAIT_POS_TOP`、`DIALOG_PORTRAIT_POS_BOTTOM`）的值相同；相等比較沒有號性問題 |
| 00016e4d-00016e60 | src/dialog/dialog.c:679-683 | 行為相同 | 第三次讀 0x53C67：等於 0x728 時 ESI = 0xA0B4F（0xA0000 + 9 × 0x140 + 15），否則 ESI = 0xA951F（0xA0000 + 119 × 0x140 + 95）。src/ 的 `PIXEL_ADDR` 算出同樣的兩個值，先後順序相同 |
| 00016e65-00016e67 | src/dialog/dialog.c:686 | 行為相同 | `XOR EDI,EDI`，跳到 0x16EB2 的測試：`pass` 從 0 開始，先測試再執行 |
| 00016e69-00016e92 | src/dialog/dialog.c:688-690 | 行為相同 | 由右到左推入 0xD0、來源（EBX + 3）× 0x140 + ESI − 1、目的 EBX × 0x140 + ESI − 1，呼叫 0x373C4 `memmove`（cdecl，`ADD ESP,0xC`）。×0x140 以 ×4 加自己再 ×64 合成。來源在目的之後 960 bytes、每次只搬 208 bytes，單次呼叫的兩段不重疊。src/ 的長度 `PORTRAIT_DIALOG_TEXT_WIDTH` 與兩個位址相同 |
| 00016e95-00016e99 | src/dialog/dialog.c:687 | 行為相同 | `INC EBX`、`CMP EBX,0x48`、`JL`（有號）：`row` 是 int，0～0x47 共 72 次 |
| 00016e9b-00016eae | src/dialog/dialog.c:692-693 | 行為相同 | 推入 0xD0、0x4A、ESI + 0x5A00（0x48 × 0x140），呼叫 0x375C0 `memset`：從 ESI 本身起算，不減 1，所以比搬移的範圍右移一個像素；只填第 0x48 列，第 0x49～0x4B 列不寫。src/ 同樣不減 1，標頭寫明這兩點 |
| 00016eb1-00016eb9 | src/dialog/dialog.c:686-687 | 行為相同 | `INC EDI`、`CMP EDI,5`、`JGE 0x16EBB`（有號）：5 趟。每趟先 `XOR EBX,EBX` 再跳到內層測試 0x16E96 |
| 00016ebb-00016ebd | src/dialog/dialog.c:697 | 行為相同 | 最後一趟：`XOR EBX,EBX`，跳到 0x16EEC 的測試 |
| 00016ebf-00016ee8 | src/dialog/dialog.c:698-700 | 行為相同 | 與 0x16E69 起的呼叫相同，來源改為（EBX + 4）× 0x140 + ESI − 1，補足 5 × 3 + 4 = 19 列；呼叫 0x373C4 `memmove`。src/ 的 `row + 4` 相同 |
| 00016eeb-00016eef | src/dialog/dialog.c:697 | 行為相同 | `INC EBX`、`CMP EBX,0x48`、`JL`（有號）：72 次 |
| 00016ef1-00016f04 | src/dialog/dialog.c:702-703 | 行為相同 | 推入 0xD0、0x4A、`ADD ESI,0x5A00` 後的 ESI，呼叫 0x375C0 `memset`，再填一次第 0x48 列。ESI 之後不再使用，直接改寫它與另算一個位址結果相同 |
| 00016f07-00016f0a | src/dialog/dialog.c:704-705 | 行為相同 | 還原 EDI、ESI、EBX，`RET`；沒有設定回傳值，src/ 是 `void` |
