# fd2_select_first_enabled_menu_slot

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000173e7-000173ec | src/ui_menu/menucfg.c:270-271 | 行為相同 | 編譯器序言 `PUSH 0x4`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項與編譯器產生，src/ 沒有對應的敘述；重建版的探測量同為 4，呼叫目標在 map 中同為 `__CHK`。函式沒有保存任何暫存器（只用 EAX 與 EDX）。唯一的參數由呼叫者推入堆疊、呼叫者清除（結尾是不帶數值的 `RET`），原型在 `ui_menu.h` 沒有另外的呼叫慣例宣告，與三個呼叫點一致：`fd2_player_inline_action_menu_dispatch` 的 0x18E53、0x18ED6 與 `fd2_item_command_menu_dispatch` 的 0x1BC65 |
| 000173f1-000173f1 | src/ui_menu/menucfg.c:270 | 行為相同 | `__CHK` 不改 ESP，`MOV EDX,[ESP+0x4]` 是第 1 個參數 `menu_state`（`int32 *`，32 位元讀取）；參數在函式內沒有被改寫，載入暫存器一次與每次讀堆疊結果相同 |
| 000173f5-000173ff | src/ui_menu/menucfg.c:273 | 行為相同 | `MOV dword ptr [0x53C57],0x0` 是 `data_fd2_ui_menu_cursor_idx = 0`（32 位元寫入，重建版的位址在 map 中是同名符號）；`JMP 0x17407` 直接到迴圈條件，第一次進入不經過遞增 |
| 00017401-00017401 | src/ui_menu/menucfg.c:275 | 行為相同 | `INC dword ptr [0x53C57]` 是 `data_fd2_ui_menu_cursor_idx++`：直接在全域上遞增（32 位元的讀改寫），每經過一個停用的槽寫一次全域，重建版同一條指令 |
| 00017407-0001740e | src/ui_menu/menucfg.c:274 | 行為相同 | `CMP dword ptr [0x53C57],0x4`、`JGE 0x1741B` 是有號比較，游標 ≥ 4 時離開迴圈，游標留在 4。src/ 的 `data_fd2_ui_menu_cursor_idx` 是 `int32`，與 enum 常數 `MENU_SLOT_COUNT`（4）以 `<` 比較，同為有號的 `JGE`；比較的常數就是寫的 4。迴圈最多 4 次；第一個元素為 0 時遞增 0 次 |
| 00017410-00017419 | src/ui_menu/menucfg.c:276-278 | 行為相同 | `MOV EAX,[0x53C57]` 重新讀游標，`CMP dword ptr [EDX+EAX*4],0x0` 以 32 位元讀 `menu_state` 的第 游標 個元素（元素大小 4，src/ 由 `int32 *` 的索引產生）並與 0 比較，只讀不寫；`JNZ 0x17401` 元素非 0（該槽停用）時回到遞增，為 0 時落到結尾，游標停在第一個可選的槽。src/ 寫成「元素為 0 就 `break`」，其餘情形經迴圈的遞增再回到條件，分支的方向與落點相同，重建版同為 `CMP`／`JNE` 回到遞增 |
| 0001741b-0001741b | src/ui_menu/menucfg.c:280 | 行為相同 | `RET` 不清除參數（呼叫者清除）；函式是 `void`，沒有設定回傳值，EAX 留著最後一次載入的游標或 `__CHK` 留下的值，三個呼叫點都不讀它。整個函式的副作用只有對 `data_fd2_ui_menu_cursor_idx` 的寫入，沒有呼叫（`__CHK` 除外）、沒有 I/O |
