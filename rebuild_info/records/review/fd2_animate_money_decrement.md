# fd2_animate_money_decrement

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d516-0002d523 | src/anim/aniui.c:255-263 | 行為相同 | 編譯器序言 `PUSH 0x58`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；保存 EBX、ESI、EDI，`SUB ESP,0x3C` 配置三個 20 byte 的陣列：[ESP] 是 `target_digits`、[ESP+0x14] 是 `roll_frames`、[ESP+0x28] 是 `shown_digits`。ESI 是 `i`、EBX 是 `digit`、EDI 是 `all_match`、ECX 是 `roll_frame`。一個 `uint32` 參數、無回傳值。整個函式與原版逐條相同（`fndiff.py` 0 處不同） |
| 0002d526-0002d53b | src/anim/aniui.c:265 | 行為相同 | 由右往左推入 `data_fd2_shared_party_total_gold`（0x53BF3，dword）、格式字串 0x50260 `"%0.8d"`、`shown_digits` 的位址（兩次 PUSH 後 [ESP+0x30]），`CALL sprintf`（0x377D9）、`ADD ESP,0xC`：扣款前的金額以有號十進位補 0 到 8 位 |
| 0002d53e-0002d54b | src/anim/aniui.c:266-268 | 行為相同 | `i` 從 0 起先跳到條件，`CMP ESI,8`／`JL` 是有號的 `i < GOLD_DISPLAY_DIGITS`，固定 8 次；`SUB byte ptr [ESP+ESI+0x28],0x30` 把字元減 `'0'` 寫回同一個 byte |
| 0002d54d-0002d551 | src/anim/aniui.c:270 | 行為相同 | [ESP+0x4C]（0x3C 的框架加三次 PUSH 與返回位址）是參數 `delta`，`SUB dword ptr [0x53BF3],EAX` 一次減去；32 位元減法，不檢查金額是否足夠 |
| 0002d557-0002d56c | src/anim/aniui.c:272 | 行為相同 | 再讀一次扣款後的金額，格式字串 0x50266（內容相同的另一份），目的是 `target_digits`（兩次 PUSH 後 [ESP+8]）；`ADD ESP,0xC` 清掉 3 個參數 |
| 0002d56f-0002d57b | src/anim/aniui.c:273-275 | 行為相同 | 同 0x2D53E 的迴圈，對象是 `target_digits`，有號 `JL`，固定 8 次 |
| 0002d57d-0002d584 | src/anim/aniui.c:278-279 | 行為相同 | 外層迴圈每一輪開頭 `MOV EDI,1` 設 `all_match`，`XOR ESI,ESI` 後跳到比對迴圈的條件；外層是後測式，至少執行一輪 |
| 0002d586-0002d586 | src/anim/aniui.c:288 | 行為相同 | 兩位相同（0x2D59C 的 `JE`）時 `roll_frames[i]` 寫 0：這一位不捲動 |
| 0002d58b-0002d58f | src/anim/aniui.c:279 | 行為相同 | `INC ESI` 後 `CMP ESI,8`／`JGE 0x2D5BC` 是有號的迴圈條件，固定比對 8 位 |
| 0002d591-0002d59c | src/anim/aniui.c:280 | 行為相同 | `shown_digits[i]` 與 `target_digits[i]` 各以 `MOVZX` 擴展後比較，相等跳到 0x2D586，不等往下 |
| 0002d59e-0002d5a3 | src/anim/aniui.c:281-282 | 行為相同 | `roll_frames[i]` 寫 9（`MONEY_DIGIT_HEIGHT`，剩餘畫格數），`XOR EDI,EDI` 清 `all_match` |
| 0002d5a5-0002d5b3 | src/anim/aniui.c:283-284 | 行為相同 | `DEC byte` 把 `shown_digits[i]` 減 1，以 `MOVZX` 重讀後與 0xFF 比較：無號 byte 由 0 減 1 才會相等，不等就跳回遞增 |
| 0002d5b5-0002d5ba | src/anim/aniui.c:285 | 行為相同 | 由 0 繞回時寫 9，不向前一位借位；`JMP 0x2D58B` 比對下一位 |
| 0002d5bc-0002d5be | src/anim/aniui.c:292 | 行為相同 | `TEST EDI,EDI`、`JNZ 0x2D613`：全部相同時略過畫格迴圈，不畫也不等待 |
| 0002d5c0-0002d5c2 | src/anim/aniui.c:295 | 行為相同 | `XOR ESI,ESI` 把 `i` 歸 0 當畫格計數，先跳到條件 |
| 0002d5c4-0002d5cb | src/anim/aniui.c:307 | 行為相同 | 位數迴圈結束（0x2D5DC）後 `PUSH 0xA`、`CALL delay`（0x375B2）、`ADD ESP,4`：每個畫格等 10 毫秒 |
| 0002d5ce-0002d5d2 | src/anim/aniui.c:295 | 行為相同 | `INC ESI`、`CMP ESI,9`、`JGE 0x2D613` 是有號的 `i < MONEY_DIGIT_HEIGHT`，固定 9 格 |
| 0002d5d4-0002d5dc | src/anim/aniui.c:296 | 行為相同 | `digit` 從 0 起，`INC EBX`、`CMP EBX,8`、`JGE 0x2D5C4` 是有號的 `digit < GOLD_DISPLAY_DIGITS`，每格走訪 8 位 |
| 0002d5de-0002d5e5 | src/anim/aniui.c:297-298 | 行為相同 | `MOVZX ECX,byte` 讀 `roll_frames[digit]` 存進 `roll_frame`，為 0 就換下一位 |
| 0002d5e7-0002d5f6 | src/anim/aniui.c:303 | 行為相同 | `shown_digits[digit]` 以 `MOVZX` 擴展，`SHL 3` 加原值得 × `MONEY_DIGIT_HEIGHT`（9），加 `roll_frame` 再減 1 後推入為第 3 個參數 `sprite_idx`；數字已在比對時減過 1，`roll_frame` 由 9 到 1，起始列由新數字的第 8 列往上到第 0 列；最大 9 × 9 + 9 − 1 = 89 |
| 0002d5f7-0002d60a | src/anim/aniui.c:299-302 | 行為相同 | 推入 `SCREEN_PITCH`（0x140）與 `digit * MONEY_DIGIT_WIDTH`（`IMUL` 6）加 0xA7A90（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98)`，0xA0000 + 98 × 320 + 16），`CALL fd2_blit_money_digit_sprite`（0x2D620），`ADD ESP,0xC` 清掉 3 個參數 |
| 0002d60d-0002d611 | src/anim/aniui.c:304 | 行為相同 | `DEC byte` 把 `roll_frames[digit]` 減 1，`JMP 0x2D5D8` 換下一位；9 格畫完時剛好是 0 |
| 0002d613-0002d615 | src/anim/aniui.c:310 | 行為相同 | `TEST EDI,EDI`、`JZ 0x2D57D`：`all_match` 為 0 就回到下一輪重新比對；每輪每個不同的位數後退 1，最多 9 輪加最後一次比對 |
| 0002d61b-0002d61b | src/anim/aniui.c:311 | 行為相同 | `JMP 0x2D50F` 進入 fd2_animate_money_increment 本體內的共用結尾（`ADD ESP,0x3C`、還原三個暫存器、`RET`）：編譯器合併相同結尾的結果，重建版同樣合併；cdecl，不設回傳值 |
