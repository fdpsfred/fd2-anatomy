# fd2_animate_money_increment

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d3ff-0002d40c | src/anim/aniui.c:160-168 | 行為相同 | 編譯器序言 `PUSH 0x58`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存被呼叫者保存的暫存器，`SUB ESP,0x3C` 配置三個 20 byte 的陣列：[ESP] 是 `target_digits`、[ESP+0x14] 是 `shown_digits`、[ESP+0x28] 是 `roll_frames`。ESI 是 `i`、EBX 是 `digit`、EDI 是 `all_match`、ECX 是 `roll_frame`。一個 `uint32` 參數、無回傳值。整個函式與原版逐條相同（`fndiff.py` 0 處不同） |
| 0002d40f-0002d424 | src/anim/aniui.c:170 | 行為相同 | 由右往左推入 `data_fd2_shared_party_total_gold`（0x53BF3，dword）、格式字串 0x50254 `"%0.8d"`、`shown_digits` 的位址（兩次 PUSH 後 [ESP+0x1C]），`CALL sprintf`（0x377D9）、`ADD ESP,0xC`：加總前的金額以有號十進位補 0 到 8 位 |
| 0002d427-0002d434 | src/anim/aniui.c:171-173 | 行為相同 | `i` 從 0 起先跳到條件，`CMP ESI,8`／`JL` 是有號的 `i < GOLD_DISPLAY_DIGITS`，固定 8 次；`SUB byte ptr [ESP+ESI+0x14],0x30` 把字元減 `'0'` 寫回同一個 byte |
| 0002d436-0002d43a | src/anim/aniui.c:175 | 行為相同 | [ESP+0x4C]（0x3C 的框架加三次 PUSH 與返回位址）是參數 `delta`，`ADD dword ptr [0x53BF3],EAX` 一次加上；32 位元加法，不檢查溢位 |
| 0002d440-0002d455 | src/anim/aniui.c:177 | 行為相同 | 再讀一次加總後的金額，格式字串 0x5025A（內容相同的另一份），目的是 `target_digits`（兩次 PUSH 後 [ESP+8]）；`ADD ESP,0xC` 清掉 3 個參數 |
| 0002d458-0002d464 | src/anim/aniui.c:178-180 | 行為相同 | 同 0x2D427 的迴圈，對象是 `target_digits`，有號 `JL`，固定 8 次 |
| 0002d466-0002d46d | src/anim/aniui.c:183-184 | 行為相同 | 外層迴圈每一輪開頭 `MOV EDI,1` 設 `all_match`，`XOR ESI,ESI` 後跳到比對迴圈的條件；外層是後測式，至少執行一輪 |
| 0002d46f-0002d46f | src/anim/aniui.c:189 | 行為相同 | 兩位相同（0x2D485 的 `JE`）時 `roll_frames[i]` 寫 0：這一位不捲動 |
| 0002d474-0002d478 | src/anim/aniui.c:184 | 行為相同 | `INC ESI` 後 `CMP ESI,8`／`JGE 0x2D490` 是有號的迴圈條件，固定比對 8 位 |
| 0002d47a-0002d485 | src/anim/aniui.c:185 | 行為相同 | `shown_digits[i]` 與 `target_digits[i]` 各以 `MOVZX` 擴展後比較，相等跳到 0x2D46F，不等往下 |
| 0002d487-0002d48e | src/anim/aniui.c:186-187 | 行為相同 | `roll_frames[i]` 寫 1（從第 1 格開始捲動），`XOR EDI,EDI` 清 `all_match`，跳回遞增 |
| 0002d490-0002d492 | src/anim/aniui.c:193 | 行為相同 | `TEST EDI,EDI`、`JNZ 0x2D507`：全部相同時略過畫格迴圈，不畫也不等待 |
| 0002d498-0002d49a | src/anim/aniui.c:196 | 行為相同 | `XOR ESI,ESI` 把 `i` 歸 0 當畫格計數，先跳到條件 |
| 0002d49c-0002d4a3 | src/anim/aniui.c:215 | 行為相同 | 位數迴圈結束（0x2D4B4）後 `PUSH 0xA`、`CALL delay`（0x375B2）、`ADD ESP,4`：每個畫格等 10 毫秒，沒有位數要畫的情形不會發生（這一輪至少有一位不同） |
| 0002d4a6-0002d4aa | src/anim/aniui.c:196 | 行為相同 | `INC ESI`、`CMP ESI,9`、`JGE 0x2D507` 是有號的 `i < MONEY_DIGIT_HEIGHT`，固定 9 格 |
| 0002d4ac-0002d4b4 | src/anim/aniui.c:197 | 行為相同 | `digit` 從 0 起，`INC EBX`、`CMP EBX,8`、`JGE 0x2D49C` 是有號的 `digit < GOLD_DISPLAY_DIGITS`，每格走訪 8 位 |
| 0002d4b6-0002d4bd | src/anim/aniui.c:198-199 | 行為相同 | `MOVZX ECX,byte` 讀 `roll_frames[digit]` 存進 `roll_frame`，為 0 就換下一位 |
| 0002d4bf-0002d4cd | src/anim/aniui.c:204 | 行為相同 | `shown_digits[digit]` 以 `MOVZX` 擴展，`SHL 3` 加原值得 × `MONEY_DIGIT_HEIGHT`（9），加 `roll_frame` 後推入為第 3 個參數 `sprite_idx`；最大 9 × 9 + 9 = 90 |
| 0002d4ce-0002d4e1 | src/anim/aniui.c:200-203 | 行為相同 | 推入 `SCREEN_PITCH`（0x140）與 `digit * MONEY_DIGIT_WIDTH`（`IMUL` 6）加 0xA7A90（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 16, 98)`，0xA0000 + 98 × 320 + 16），`CALL fd2_blit_money_digit_sprite`（0x2D620），`ADD ESP,0xC` 清掉 3 個參數 |
| 0002d4e4-0002d4f0 | src/anim/aniui.c:205-206 | 行為相同 | `INC byte` 後以 `MOVZX` 重讀 `roll_frames[digit]`，不等於 `MONEY_DIGIT_HEIGHT + 1`（10）就換下一位；從 1 起每格加 1，只在第 9 格畫完時相等 |
| 0002d4f2-0002d4fe | src/anim/aniui.c:208-209 | 行為相同 | `INC byte` 推進 `shown_digits[digit]`，以 `MOVZX` 重讀，不等於 10 就換下一位 |
| 0002d500-0002d505 | src/anim/aniui.c:210 | 行為相同 | 數字由 9 進到 10 時寫回 0，不進位到前一位；`JMP 0x2D4B0` 換下一位 |
| 0002d507-0002d509 | src/anim/aniui.c:218 | 行為相同 | `TEST EDI,EDI`、`JZ 0x2D466`：`all_match` 為 0 就回到下一輪重新比對；每輪每個不同的位數推進 1，最多 9 輪加最後一次比對 |
| 0002d50f-0002d515 | src/anim/aniui.c:219 | 行為相同 | `ADD ESP,0x3C`、還原三個暫存器、`RET`：cdecl，不設回傳值。原版的 fd2_animate_money_decrement 在 0x2D61B 跳進這段共用結尾，是編譯器合併相同結尾的結果 |
