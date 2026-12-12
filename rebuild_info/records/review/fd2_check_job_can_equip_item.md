# fd2_check_job_can_equip_item

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c1c3-0001c1ce | src/ui_menu/status.c:93-97 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器，沒有 `SUB ESP`：src/ 的 `item_type`（EBX）、`allowed_types`（ESI）、`slot`（EAX）都在暫存器，沒有堆疊上的區域變數 |
| 0001c1cf-0001c1e2 | src/ui_menu/status.c:99-100 | 行為相同 | `MOV EDX,[ESP+0xc]` 以 32 位元讀第 1 個堆疊參數 `char_idx`（兩個 PUSH 後的 +0xC 即入口 ESP+4，cdecl）；`MOV EAX,EDX`、`SHL EAX,0x2`、`ADD EDX,EAX`、`SHL EDX,0x4` 把它乘上 0x50（`sizeof(runtime_char)`，`ASSERT_SIZE` 固定），32 位元乘法、溢位截斷，src/ 的 `uint32` 索引相同；`MOV EAX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr（fixup 指向 0x53A45）；`MOVZX EAX,byte ptr [EDX+EAX+0x20]` 以 byte 零擴展讀 `runtime_char.job_id`（+0x20），src/ 的 `uint8` 欄位轉 `int` 同為零擴展。不檢查索引範圍或指標是否為 0，src/ 也不檢查 |
| 0001c1e7-0001c1f0 | src/ui_menu/status.c:99-100 | 行為相同 | `PUSH EAX`、`CALL 0x4E53E`（fd2_get_job_allowed_items_table_entry）、`ADD ESP,0x4` 是 cdecl 呼叫、呼叫者清除（`watcom_abi.md`）；回傳的職業列位址 `MOV ESI,EAX` 存進 `allowed_types`。這個呼叫在取道具紀錄之前，src/ 的敘述順序相同；兩個 callee 都只算位址、沒有副作用 |
| 0001c1f2-0001c1fe | src/ui_menu/status.c:101 | 行為相同 | `PUSH dword ptr [ESP+0x10]` 以整個 dword 傳第 2 個堆疊參數 `item_id`（入口 ESP+8）給 `CALL 0x4E56C`（fd2_get_item_effect_entry，參數型別 int，uint32 原值照傳），`ADD ESP,0x4` 清除；`MOVZX EBX,byte ptr [EAX]` 以 byte 零擴展讀回傳的 `item_effect` 的 `type`（+0），src/ 的 `uint8 item_type` 相同。不檢查道具編號範圍 |
| 0001c201-0001c203 | src/ui_menu/status.c:103 | 行為相同 | `XOR EAX,EAX` 是 `slot = 0`；`JMP 0x1C206` 直接到迴圈條件，第一次進入不經過遞增 |
| 0001c205-0001c205 | src/ui_menu/status.c:103 | 行為相同 | `INC EAX` 是 `slot++`，只在 0x1C211 不相等時跳來 |
| 0001c206-0001c209 | src/ui_menu/status.c:103 | 行為相同 | `CMP EAX,0x6`、`JGE 0x1C21B` 是有號比較，slot 不小於 `JOB_ALLOWED_ITEM_TYPE_SLOTS`（6）就離開到回 0 的那段；src/ 的 `slot` 是 int、常數轉成 int，同為有號。slot 從 0 只遞增到 6，迴圈本體最多 6 次、至少 1 次；職業列位移 6 的 `reserved_06` 不讀 |
| 0001c20b-0001c211 | src/ui_menu/status.c:104 | 行為相同 | `MOVZX EDX,byte ptr [ESI+EAX]` 以 byte 零擴展讀 `allowed_types[slot]`，`CMP EBX,EDX` 與零擴展的道具類別比較 32 位元值，兩邊都是 0～0xFF，相等判斷與 src/ 的兩個 `uint8` 比較相同；`JNZ 0x1C205` 不相等就看下一槽。空槽 0xFF 不是任何道具類別，不會相等 |
| 0001c213-0001c21a | src/ui_menu/status.c:105 | 行為相同 | `MOV EAX,0x1` 回傳 1（找到第一個相符的槽就返回，後面的槽不看）；`POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl） |
| 0001c21b-0001c21f | src/ui_menu/status.c:108 | 行為相同 | 6 槽都不相符時從 0x1C209 跳來：`XOR EAX,EAX` 回傳 0；`POP ESI`、`POP EBX`、`RET` 同上。全函式不寫記憶體、沒有 I/O 與亂數抽取，除了兩個查表 callee 沒有其他呼叫 |
