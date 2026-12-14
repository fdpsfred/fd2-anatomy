# fd2_cinematic_chapter_portrait_dump_with_white_flash

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00035822-00035827 | src/field/chevt2.c:292-294 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；沒有 `PUSH` 保存暫存器、沒有 `SUB ESP`，函式沒有區域變數，三個參數都只從堆疊讀。重建版的探測量同為 0x10。cdecl 堆疊呼叫，參數由呼叫者清除（`watcom_abi.md`） |
| 0003582c-00035839 | src/field/chevt2.c:295 | 行為相同 | `PUSH dword ptr [ESP+0x8]` 先推第 2 個堆疊參數 `target_origin_y`（入口 +8），再以同一個位移推第 1 個參數 `target_origin_x`（前一個 PUSH 使 ESP 少 4，即入口 +4），都是 32 位元原值；`CALL 0x135DD`（fd2_pan_cursor_and_window，cdecl）後 `ADD ESP,0x8` 清除。callee 以有號比較使用兩個值（0x135FC、0x13631 起），src/ 的參數宣告為 `int`，與 callee 原型相同，轉交時沒有轉換指令 |
| 0003583c-00035847 | src/field/chevt2.c:296-298 | 行為相同 | `MOVZX EAX,byte ptr [ESP+0xc]` 只取第 3 個堆疊參數 `spawn_group`（入口 +0xC）的低 byte、零擴展成 32 位元，`PUSH EAX`、`CALL 0x10B4E`（fd2_load_chapter_portraits_and_dump_tmp，cdecl）、`ADD ESP,0x4`。src/ 寫成 `(uint8)spawn_group`，編成同一條 `MOVZX`；寫成 `spawn_group & 0xFF` 時編成 `MOV EAX,[ESP+0xc]`、`AND EAX,0xff`（值相同、指令不同），所以照原版用轉型。callee 以這個值與出場紀錄 +0x15 byte 比較（0x10BE4-0x10BEA），高位元組被捨去，呼叫者傳的值都在 0～8 |
| 0003584a-00035854 | src/field/chevt2.c:299 | 行為相同 | `PUSH 0x12c`、`CALL 0x375B2`（CRT `delay`，cdecl）、`ADD ESP,0x4`：等待 300 毫秒 |
| 00035857-00035868 | src/field/chevt2.c:300-302 | 行為相同 | 依序推入 `0xff`（亮度增量）、`0xff`（`VGA_DAC_LAST_INDEX`）、`0`（第一個索引），`CALL 0x11DF2`（fd2_set_vga_palette_range_with_add）、`ADD ESP,0xc`。整個色盤每個分量加 0xFF 後被 callee 截成 0x3F，畫面全白；亮度增量依資料物件紀錄保留字面 0xFF。兩個 0xFF 都是 5 byte 的 `PUSH 0xff`，enum 常數的值 255 產生同一條指令 |
| 0003586b-00035875 | src/field/chevt2.c:303 | 行為相同 | `PUSH 0xc8`、`CALL 0x375B2`（`delay`）、`ADD ESP,0x4`：全白畫面維持 200 毫秒 |
| 00035878-00035886 | src/field/chevt2.c:304 | 行為相同 | 依序推入 `0`（亮度增量）、`0xff`（`VGA_DAC_LAST_INDEX`）、`0`，`CALL 0x11DF2`、`ADD ESP,0xc`：整個色盤寫回基底顏色，結束白閃 |
| 00035889-00035890 | src/field/chevt2.c:305 | 行為相同 | `PUSH 0x0`、`CALL 0x11CAC`（fd2_composite_battle_frame，cdecl）、`ADD ESP,0x4`：參數 0 表示不略過調色盤循環動畫，重新合成並顯示戰場畫面 |
| 00035893-00035893 | src/field/chevt2.c:306-307 | 行為相同 | `JMP 0x353CC` 在 ESP 回到入口值時跳進 fd2_delay_400ms 的入口，由它等待 400 毫秒後以 `RET` 直接返回本函式的呼叫者；src/ 寫成一般呼叫後返回，重建版同樣把它編成尾端 `JMP`。本函式不設定回傳值，宣告為 `void`；全函式沒有全域寫入、I/O 只經 callee、沒有亂數抽取、沒有迴圈 |
