# fd2_wait_for_input_with_idle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011aa8-00011aad | src/input/input.c:523-524 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（`watcom_abi.md`），重建版的探測大小同為 0x14 |
| 00011ab2 | src/input/input.c:523-524 | 行為相同 | 保存 EBX（0x11B46 還原），函式本體沒有用到 EBX；沒有記憶體寫入 |
| 00011ab3-00011aba | src/input/input.c:525 | 行為相同 | 呼叫 fd2_check_keyboard_buffer_nonempty（0x10620，無參數），`TEST EAX,EAX`／`JNZ` 以整個 EAX 判斷：回傳非 0 時離開迴圈到 0x11AF7，等於 0 時進入迴圈本體；src/ 的 `while (f() == 0)` 以 int 回傳值比較，條件相同，進入時鍵盤緩衝區已有按鍵則本體 0 次 |
| 00011abc | src/input/input.c:526 | 行為相同 | 每輪呼叫一次 fd2_update_palette_cycle_anim（0x4DFCC，無參數、回傳值不用） |
| 00011ac1-00011adb | src/input/input.c:531-532 | 原本不同、已由行為修正 commit「src/input/input.c: 行為修正——fd2_wait_for_input_with_idle 每輪只讀一次 BIOS tick 來存檔與比較（0x11AC6-0x11ADB）」修正 | 0x11AC6 以 word 讀一次 0x46C（`BIOS_TICK_WORD`），同一個 AX 在 0x11AC9 以 word 存進 0x539F0（`data_fd2_input_idle_current_bios_tick_word`），0x11ACF 以 `MOVSX` 有號擴展成 EDX，與 0x11AD2 以 `MOVSX` 讀出的 0x539F2（`data_fd2_input_idle_last_rendered_tick_word`）做 32 位元相等比較，相等時 `JZ` 回 0x11AB3 不重畫。src/ 原本讀兩次 tick（一次存檔、一次比較），改成指定運算式的值直接比較後只讀一次；兩個全域都是 int16，比較前有號擴展，重建版的指令與原版逐條相同 |
| 00011add-00011ae4 | src/input/input.c:533 | 行為相同 | tick 不同時推入 0 呼叫 fd2_composite_battle_frame（0x11CAC），`ADD ESP,0x4` 由呼叫者清除一個參數（cdecl）；參數 0 表示不略過調色盤循環動畫，回傳值不用 |
| 00011ae7-00011aef | src/input/input.c:536 | 行為相同 | 重畫返回後再以 word 讀一次 0x46C，原樣存進 0x539F2；不沿用 0x11AC6 讀到的值，src/ 同樣在呼叫之後重讀 `BIOS_TICK_WORD` 再存 |
| 00011af5 | src/input/input.c:537-538 | 行為相同 | 無條件跳回 0x11AB3 重新輪詢鍵盤，對應 `if` 與 `while` 本體的結尾；迴圈次數由按鍵到達決定，沒有上限 |
| 00011af7 | src/input/input.c:540 | 行為相同 | 以 byte 把 0x10（`BIOS_KBD_READ_EXTENDED_KEY`）寫進 0x53A8E，即 `data_fd2_input_int16_regs` 的 AH（`data_fd2_input_key_input_mode`） |
| 00011afe-00011b0f | src/input/input.c:541-542 | 行為相同 | 由右至左推入 out_regs、in_regs（都是 0x53A8D，`data_fd2_input_int16_regs` 的位址）與中斷號 0x16（`INT_BIOS_KEYBOARD`），呼叫 int386（0x36D98），`ADD ESP,0xC` 清除三個參數；回傳值不用。src/ 直接取 `data_fd2_input_int16_regs` 的位址，fixup 指向同一個符號、位移 0 |
| 00011b12-00011b25 | src/input/input.c:545-548 | 行為相同 | `MOVZX` 零擴展讀回 0x53A8E 的 1 byte 掃描碼，等於 0xE0（`SCANCODE_KEYPAD_ENTER`）或等於 0x52（`SCANCODE_INSERT`）時以 byte 寫入 0x1C（`SCANCODE_ENTER`），兩個都是相等比較，都不等時跳到 0x11B2C 不寫入 |
| 00011b2c-00011b38 | src/input/input.c:549-551 | 行為相同 | 重新以 `MOVZX` 讀回 0x53A8E（可能已被改寫成 0x1C），等於 0x53（`SCANCODE_DELETE`）時以 byte 寫入 0x01（`SCANCODE_ESC`），不等時跳到 0x11B3F |
| 00011b3f-00011b47 | src/input/input.c:552-553 | 行為相同 | `MOVZX` 讀回最終的掃描碼零擴展成 EAX 當回傳值（src/ 的 `(int)(uint32)` 轉型即零擴展），還原 EBX 後 `RET`，沒有要清除的參數 |
