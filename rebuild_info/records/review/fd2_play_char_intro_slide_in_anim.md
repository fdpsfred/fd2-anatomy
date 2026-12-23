# fd2_play_char_intro_slide_in_anim

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00029164-00029171 | src/anim/anicine.c:656-660 | 行為相同 | 整個函式：cdecl、七個 32 位元堆疊參數（入口 ESP+4～+0x1C），以不帶位元組數的 RET 返回，沒有回傳值（呼叫者 0x28E7B 清除參數後不讀 EAX）。`PUSH 0x2C`、`CALL __CHK` 是編譯器的堆疊探測，保存 EBX/ESI/EDI/EBP，沒有區域框架。重建版與原版的 142 條指令逐條相同。改名依詞彙補充請求第 54 則 |
| 00029172-00029191 | src/anim/anicine.c:663 | 行為相同 | EDI 取第 5 個參數（workspace）並全程保存；第 1 個參數乘 0x50（`SHL 2`、`ADD`、`SHL 4`）加 `data_fd2_battle_runtime_char_array_ptr`（0x53A45）的值，`MOVZX` 讀 `runtime_char.team`（+6，uint8），為 0（`TEAM_ENEMY`）跳到 0x2927E；src/ 的 if 區塊是不為 0 的一邊，與原版落下的一邊相同。索引不檢查範圍，兩邊相同 |
| 00029197-0002919c | src/anim/anicine.c:664 | 行為相同 | 計數 ESI＝8，跳到迴圈尾的條件判斷 |
| 0002919e-000291be | src/anim/anicine.c:670-671 | 行為相同 | cdecl 由右而左推入 −1、0x280、workspace 加計數 × 10（IMUL 後 ADD，留在 EBP）、0x9D、0xA4、第 7 個參數（platform），呼叫 fd2_rle_blit_sprite（0x4E63D），清除 0x18。計數範圍 8～0，乘法與加法都是 32 位元，與號性無關 |
| 000291c1-000291d4 | src/anim/anicine.c:672-673 | 行為相同 | 推入 −1、0x280、同一個 EBP、0、第 3 個參數（char_sheet），呼叫 fd2_blit_indexed_sprite（0x2935B），清除 0x14；單位因此畫在地形底座的上面、一起位移 |
| 000291d7-000291f6 | src/anim/anicine.c:674 | 行為相同 | 推入 200、320、0x280、workspace、320、0xA0000，呼叫 fd2_blit_rectangle（0x11EB0）：工作區左半邊推到畫面 |
| 000291f9-00029209 | src/anim/anicine.c:675 | 行為相同 | 推入計數 × 6、0xFF、0，呼叫 fd2_set_vga_palette_range（0x11D40）：減亮量由 48 降到 0 |
| 0002920c-0002920f | src/anim/anicine.c:664 | 行為相同 | `DEC ESI`、`TEST`、`JL`：有號比較，計數小於 0 才離開，迴圈 9 次；src/ 的 frame 是 int、條件 `frame >= 0` |
| 00029211-0002922f | src/anim/anicine.c:665 | 行為相同 | 迴圈本體的開頭排在條件判斷之後：推入 200、320、320、第 6 個參數（backdrop）、0x280、workspace，呼叫 fd2_blit_rectangle，清掉上一個畫格 |
| 00029232-00029253 | src/anim/anicine.c:666-669 | 行為相同 | 第 2 個參數（skip_other_unit）與 0 相等時推入 −1、0x280、workspace、0、第 4 個參數（other_sheet），呼叫 fd2_blit_indexed_sprite；不為 0 時略過、不讀第 4 個參數。兩條路都回到 0x2919E |
| 00029258-00029276 | src/anim/anicine.c:677-678 | 行為相同 | 迴圈結束後不論旗標，推入 −1、320、backdrop、0x9D、0xA4、platform，呼叫 fd2_rle_blit_sprite：底座留在背景緩衝區 |
| 00029279-0002927d | src/anim/anicine.c:679 | 行為相同 | 還原 EBP/EDI/ESI/EBX 後 RET |
| 0002927e-000292a3 | src/anim/anicine.c:682-685 | 行為相同 | `TEAM_ENEMY` 的分支：旗標為 0 時在迴圈前把底座畫進背景緩衝區（引數與 0x29258-0x29271 相同）；不為 0 時完全不用第 7 個參數 |
| 000292a6-000292ab | src/anim/anicine.c:686 | 行為相同 | 計數 ESI＝8，跳到條件判斷 |
| 000292ad-000292d2 | src/anim/anicine.c:695-696 | 行為相同 | 推入 200、320、0x280、workspace 加 0x140（`LEA EBX,[EDI+0x140]`）、320、0xA0000，呼叫 fd2_blit_rectangle：工作區右半邊推到畫面 |
| 000292d5-000292e5 | src/anim/anicine.c:697 | 行為相同 | 推入計數 × 6、0xFF、0，呼叫 fd2_set_vga_palette_range |
| 000292e8-000292eb | src/anim/anicine.c:686 | 行為相同 | `DEC ESI`、`TEST`、`JL 0x29112`：有號比較，迴圈 9 次；離開時跳進 fd2_play_full_combat_cinematic 本體內相同的結尾（POP EBP/EDI/ESI/EBX、RET），重建版在同一個檔，編譯器同樣合併 |
| 000292f1-00029315 | src/anim/anicine.c:687-688 | 行為相同 | 推入 200、320、320、backdrop、0x280、workspace 加 0x140（EBX），呼叫 fd2_blit_rectangle |
| 00029318-00029332 | src/anim/anicine.c:689-690 | 行為相同 | 推入 −1、0x280、EBX 減計數 × 10、0、char_sheet，呼叫 fd2_blit_indexed_sprite：由左往右滑到定位 |
| 00029335-00029356 | src/anim/anicine.c:691-694 | 行為相同 | 旗標為 0 時推入 −1、0x280、EBX（不位移）、0、other_sheet，呼叫 fd2_blit_indexed_sprite，畫在滑入的單位之上；不為 0 時略過。之後回到 0x292AD |
