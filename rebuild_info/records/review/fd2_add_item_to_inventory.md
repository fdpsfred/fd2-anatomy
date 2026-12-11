# fd2_add_item_to_inventory

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001bb8c-0001bb96 | src/ui_menu/status.c:164-168 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `unit`（EBX）、`slot`（EAX）、`i`（EDX）都在暫存器，沒有堆疊上的區域變數。重建版的探測量同為 8 |
| 0001bb97-0001bbab | src/ui_menu/status.c:164,170 | 行為相同 | `MOV EDX,[ESP+0x8]` 以 32 位元讀第 1 個堆疊參數 `char_idx`（`PUSH EBX` 後的 +8 即入口 ESP+4，cdecl，由呼叫者清除）；`MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EAX,EDX`、`SHL EAX,0x4` 把它乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），乘法是 32 位元、溢位時截斷，src/ 的 `uint32` 索引相同；`MOV EBX,[0x53A45]` 以 32 位元讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45）一次，`ADD EBX,EAX` 得 `unit = &data_fd2_battle_runtime_char_array_ptr[char_idx]`。不檢查索引有沒有超過角色總數，也不檢查指標是不是 0，src/ 也不檢查；迴圈中不再重讀全域 |
| 0001bbad-0001bbaf | src/ui_menu/status.c:171 | 行為相同 | `XOR EDX,EDX` 是 `i = 0`（EDX 的參數值已用完）；`JMP 0x1BBB2` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001bbb1-0001bbb1 | src/ui_menu/status.c:171 | 行為相同 | `INC EDX` 是 `i++`；只有 0x1BBC2 這一格不是空格時跳來這裡，每格只前進一次 |
| 0001bbb2-0001bbb5 | src/ui_menu/status.c:171 | 行為相同 | `CMP EDX,0x8`、`JGE 0x1BBD5` 是有號比較，i 不小於 `INVENTORY_SLOT_COUNT`（8）就離開到回傳背包已滿的那一段；src/ 的 `i` 是 int、常數轉成 int，`i < (int)INVENTORY_SLOT_COUNT` 同為有號。i 從 0 起只會遞增到 8，迴圈最多 8 次、至少進入本體 1 次 |
| 0001bbb7-0001bbbc | src/ui_menu/status.c:172-175 | 行為相同 | `LEA EAX,[EDX+EDX*1]` 是格索引乘 2（`sizeof(inventory_slot)`，`ASSERT_SIZE` 固定），`ADD EAX,EBX` 加上角色紀錄位址，`ADD EAX,0xa` 最後才加 `offsetof(runtime_char, inventory)`（0x0A），得第 i 格的位址 `slot`。先加索引、最後加成員位移的順序由 src/ 的 `(uint8 *)unit + i * sizeof(inventory_slot) + offsetof(runtime_char, inventory)` 重現（`original_compiler.md`「在個別函式上實測的寫法」；寫成 `&unit->inventory[i]` 時編成先 `LEA EBX,[ECX+0xa]` 再加索引）。i 在 0～7，位址落在該角色 `inventory` 的 16 byte 內 |
| 0001bbbf-0001bbc2 | src/ui_menu/status.c:176-177 | 行為相同 | `TEST byte ptr [EAX],0x80` 以 byte 讀 `slot->flags`、只看 `SLOT_EMPTY`（0x80）位元，不改寫；`JZ 0x1BBB1` 在位元為 0（這一格有道具，不論有沒有 `SLOT_EQUIPPED`）時回到遞增看下一格。src/ 寫成 `slot->flags & (int)SLOT_EMPTY`，`(int)` 轉型才編成直接測試記憶體中的 byte（`src_conventions.md`「列舉、旗標與常數」），不轉型是 `MOVZX` 後測試、行為相同 |
| 0001bbc4-0001bbcb | src/ui_menu/status.c:178-179 | 行為相同 | `MOV byte ptr [EAX],0x0` 把這一格的旗標整個 byte 寫成 0（有道具、未裝備），不是只清除一個位元；`MOV DL,[ESP+0xc]` 以 byte 讀第 2 個堆疊參數 `item_id` 的低 8 bit（入口 ESP+8），`MOV [EAX+0x1],DL` 寫進 `slot->item_id`（格內第 1 byte），是 `(uint8)item_id`。寫入的先後是旗標、道具 ID，src/ 相同；不檢查道具 ID 的範圍。全函式的副作用只有這兩個 byte，不寫全域、沒有呼叫、I/O 與亂數抽取 |
| 0001bbce-0001bbd4 | src/ui_menu/status.c:180 | 行為相同 | `MOV EAX,0x1` 是回傳 `INVENTORY_ADD_DONE`（1），以完整 32 位元回傳，所以回傳型別是 `int /* enum inventory_add_result */`（原型與定義相同；這組值只用在這個回傳值，依 `src_conventions.md`「一個 enum 只註明在一種寬度上」以 4 byte 註明）；`POP EBX`、`RET` 不帶清除量（cdecl，`watcom_abi.md`）。找到第一個空格就返回，後面的格不看 |
| 0001bbd5-0001bbdb | src/ui_menu/status.c:183-184 | 行為相同 | 8 格都不是空格時從 0x1BBB5 跳來：`MOV EAX,0xffffffff` 是回傳 `INVENTORY_ADD_FULL`（−1），沒有任何寫入；`POP EBX`、`RET` 同上。呼叫者以 `CMP EAX,-0x1` 判斷這個值（0x1C261、0x1BF3B、0x1ACD4） |
