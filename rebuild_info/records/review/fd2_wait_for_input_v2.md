# fd2_wait_for_input_v2

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00012dac-00012db1 | src/input/input.c:567-568 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式沒有參數（`watcom_abi.md`），重建版的探測大小同為 0x18 |
| 00012db6-00012db7 | src/input/input.c:567-569 | 原本不同、已由行為修正 commit「src/input/input.c: 行為修正——fd2_wait_for_input_v2 第一輪以呼叫者留下的 ESI 當上次重畫的 tick（0x12DB7、0x12DCE、0x12DE1）」修正 | 保存 EBX、ESI（0x12E36、0x12E35 還原）；EBX 在本體沒有用到。ESI 是 `last_tick`，保存後沒有寫入就進入迴圈，所以第一次比較用的是呼叫者留下的 ESI（唯一的呼叫者 fd2_wait_for_action_target_input 在兩邊都把選項索引放在 ESI）。src/ 的 `last_tick` 在迴圈前不指定，重建版同樣不寫 ESI；修正前多一條 `XOR ESI,ESI` |
| 00012db8-00012dbf | src/input/input.c:571 | 行為相同 | 呼叫 fd2_check_keyboard_buffer_nonempty（0x10620，無參數），`TEST EAX,EAX`／`JNZ` 以整個 EAX 判斷：回傳非 0 時離開迴圈到 0x12DE6，等於 0 時進入本體；src/ 的 `while (f() == 0)` 以 int 回傳值比較，進入時已有按鍵則本體 0 次 |
| 00012dc1 | src/input/input.c:572 | 行為相同 | 每輪呼叫一次 fd2_update_palette_cycle_anim（0x4DFCC，無參數、回傳值不用） |
| 00012dc6-00012dd0 | src/input/input.c:573 | 行為相同 | 以 `MOVSX` 讀 0x46C（`BIOS_TICK_WORD`）的 word 有號擴展成 EAX，與 ESI（`last_tick`）做 32 位元相等比較，相等時 `JZ` 回 0x12DB8 不重畫；src/ 的 `(int)(int16)` 是同樣的有號擴展 |
| 00012dd2-00012dd9 | src/input/input.c:574 | 行為相同 | tick 不同時推入 0 呼叫 fd2_composite_battle_frame（0x11CAC），`ADD ESP,0x4` 由呼叫者清除一個參數（cdecl）；參數 0 表示不略過調色盤循環動畫，回傳值不用 |
| 00012ddc-00012de1 | src/input/input.c:575-577 | 行為相同 | 重畫返回後再以 `MOVSX` 讀一次 0x46C 存進 ESI；不沿用 0x12DCB 讀到的值，src/ 同樣在呼叫之後重讀 `BIOS_TICK_WORD` |
| 00012de4 | src/input/input.c:578-579 | 行為相同 | 無條件跳回 0x12DB8 重新輪詢鍵盤，對應 `if` 與 `while` 本體的結尾；迴圈次數由按鍵到達決定，沒有上限 |
| 00012de6 | src/input/input.c:581 | 行為相同 | 以 byte 把 0x10（`BIOS_KBD_READ_EXTENDED_KEY`）寫進 0x53A8E，即 `data_fd2_input_int16_regs` 的 AH（`data_fd2_input_key_input_mode`） |
| 00012ded-00012dfe | src/input/input.c:582-583 | 行為相同 | 由右至左推入 out_regs、in_regs（都是 0x53A8D，`data_fd2_input_int16_regs` 的位址）與中斷號 0x16（`INT_BIOS_KEYBOARD`），呼叫 int386（0x36D98），`ADD ESP,0xC` 清除三個參數；回傳值不用。src/ 直接取 `data_fd2_input_int16_regs` 的位址，fixup 指向同一個符號、位移 0 |
| 00012e01-00012e14 | src/input/input.c:585-589 | 行為相同 | `MOVZX` 零擴展讀回 0x53A8E 的 1 byte 掃描碼，等於 0xE0（`SCANCODE_KEYPAD_ENTER`）或等於 0x52（`SCANCODE_INSERT`）時以 byte 寫入 0x1C（`SCANCODE_ENTER`），兩個都是相等比較，都不等時跳到 0x12E1B 不寫入 |
| 00012e1b-00012e27 | src/input/input.c:590-592 | 行為相同 | 重新以 `MOVZX` 讀回 0x53A8E（可能已被改寫成 0x1C），等於 0x53（`SCANCODE_DELETE`）時以 byte 寫入 0x01（`SCANCODE_ESC`），不等時跳到 0x12E2E |
| 00012e2e-00012e37 | src/input/input.c:593-594 | 行為相同 | `MOVZX` 讀回最終的掃描碼零擴展成 EAX 當回傳值（src/ 的 `(int)(uint32)` 轉型即零擴展），還原 ESI、EBX 後 `RET`，沒有要清除的參數 |
