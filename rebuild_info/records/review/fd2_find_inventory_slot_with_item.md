# fd2_find_inventory_slot_with_item

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00031860-0003186d | src/ui_menu/status.c:1124-1128 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI`、`PUSH EDI`、`PUSH EBP` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `char_idx`（EDI）、`item_id`（EBP）、`occupied_count`（ESI）、`slot`（EBX）都在暫存器，沒有堆疊上的區域變數 |
| 0003186e-00031872 | src/ui_menu/status.c:1124 | 行為相同 | 四次 PUSH 後 `[ESP+0x14]`、`[ESP+0x18]` 即入口 ESP+4、+8：以 32 位元讀第 1 個堆疊參數進 EDI（`char_idx`，uint32）、第 2 個進 EBP（`item_id`，uint32），cdecl，由呼叫者清除。兩者都只讀一次、之後不改寫 |
| 00031876-0003187f | src/ui_menu/status.c:1129 | 行為相同 | `PUSH EDI`、`CALL 0x1B8A6`（fd2_count_occupied_inventory_slots，cdecl）、`ADD ESP,0x4` 由呼叫者清除 1 個參數；回傳的 int（0～8）`MOV ESI,EAX` 存成 `occupied_count`。這是全函式唯一一次呼叫它 |
| 00031881-00031883 | src/ui_menu/status.c:1130 | 行為相同 | `TEST EAX,EAX`、`JZ 0x318A3`：非空格數為 0 就直接回傳找不到，不進迴圈；是 `if (occupied_count != 0)`。這個判斷與後面的迴圈條件重複（0 次時迴圈條件也不成立），原版仍有這兩條指令，src/ 保留外層 `if` 才是相同的指令 |
| 00031885-0003188c | src/ui_menu/status.c:1131 | 行為相同 | `XOR EBX,EBX` 是 `slot = 0`；`JMP 0x3188A` 第一次直接到條件，不經遞增；`INC EBX`（0x31889）是 `slot++`，只有比對不相符（0x3189A）跳來。`CMP EBX,ESI`、`JGE 0x318A3` 是有號比較：src/ 的 `slot` 與 `occupied_count` 都是 int，`slot < occupied_count` 編成有號的 `JGE`。迴圈最多 `occupied_count` 次（0～8），走完沒有相符就到回傳找不到 |
| 0003188e-0003189a | src/ui_menu/status.c:1132 | 行為相同 | `PUSH EBX`、`PUSH EDI` 依 cdecl 由右往左推入 `slot`、`char_idx`，`CALL 0x1B722`（fd2_get_inventory_slot_item_id）、`ADD ESP,0x8` 清除 2 個參數。回傳值是 MOVZX 零延伸的道具 ID byte，`CMP EAX,EBP` 以 32 位元與 `item_id` 比較，`JNZ 0x31889` 不相符就遞增：src/ 是 int 回傳值與 uint32 的 `==`，等值比較不分號性。不讀該格的 `SLOT_EMPTY` 旗標，所以前 count 格中的空格也以它殘留的 ID 比對（標頭註解已寫明） |
| 0003189c-000318a2 | src/ui_menu/status.c:1133 | 行為相同 | 相符時 `MOV EAX,EBX` 回傳 `slot`（int，0～7），`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`）；是迴圈內的 `return slot` |
| 000318a3-000318ac | src/ui_menu/status.c:1137 | 行為相同 | `MOV EAX,0xffffffff` 回傳 `INVENTORY_SLOT_NOT_FOUND`（−1，ui_menu.h 的 `enum inventory_slot_search`），非空格數為 0 與走完迴圈兩條路徑共用；恢復四個暫存器後 `RET`。全函式沒有全域寫入、I/O 與亂數抽取，副作用只來自兩個 callee（都只讀） |
