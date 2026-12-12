# fd2_build_dead_chars_list_for_revive

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000309ff-00030a0b | src/ui_menu/promote.c:28-31 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生；`PUSH EBX`、`PUSH ESI` 保存被呼叫者保存的暫存器（src/ 的 `slot` 在 EBX、`out_list_buf` 在 ESI）；`SUB ESP,0x4` 配置框架 −0xC 的 4 byte，只用最低 1 byte 放 src/ 的 `count`（uint8） |
| 00030a0e-00030a18 | src/ui_menu/promote.c:28,33-34 | 行為相同 | `MOV ESI,[ESP+0x10]` 以 32 位元讀第 1 個堆疊參數 `out_list_buf`（兩個 PUSH 與 SUB 後 +0x10 即入口 ESP+4，cdecl，由呼叫者清除）；`MOV byte ptr [ESP],0x0` 以 byte 寫入 `count = 0`；`XOR EBX,EBX` 是 `slot = 0`；`JMP 0x30A1B` 直接到迴圈條件，第一次進入不經過遞增 |
| 00030a1a-00030a21 | src/ui_menu/promote.c:34 | 行為相同 | `INC EBX` 是 `slot++`；`CMP EBX,[0x53BFB]` 每次迴圈都以 32 位元重讀 data_fd2_shared_menu_party_member_count（fixup 指向 0x53BFB，src/ 宣告為 int32），`JGE 0x30A3D` 是有號比較，`slot` 是 int、全域是 int32，`slot < data_fd2_shared_menu_party_member_count` 同為有號；人數 ≤ 0 時迴圈 0 次，直接回傳 0 |
| 00030a23-00030a2f | src/ui_menu/promote.c:35-36 | 行為相同 | `PUSH EBX`、`CALL 0x3453E`（fd2_check_char_is_dead，cdecl 1 個 32 位元堆疊參數）、`ADD ESP,0x4` 由呼叫者清除，src/ 的 `(uint32)slot` 傳入同一個 32 位元值；`CMP EAX,0x1`、`JNZ 0x30A1A` 只有回傳值正好是 1 才進入本體，否則回到遞增；src/ 的 `== 1` 相同（寫成 `!= 0` 會編成 TEST，callee 只回傳 0 或 1，但照原版的比較寫） |
| 00030a31-00030a3b | src/ui_menu/promote.c:37-38 | 行為相同 | `MOVZX EAX,byte ptr [ESP]` 把 `count` 零擴展成索引，`MOV byte ptr [ESI+EAX],BL` 把 `slot` 的低 byte 寫進 `out_list_buf[count]`（src/ 的 `(uint8)slot`）；不檢查緩衝區上限，src/ 也不檢查；`INC byte ptr [ESP]` 以 byte 遞增 `count`（滿 256 回繞，src/ 的 uint8 相同）；`JMP 0x30A1A` 回到遞增 |
| 00030a3d-00030a46 | src/ui_menu/promote.c:41-42 | 行為相同 | `MOVZX EAX,byte ptr [ESP]` 把 `count` 零擴展到 EAX 作為回傳值（src/ 的 `(int)count`）；`ADD ESP,0x4`、`POP ESI`、`POP EBX`、`RET` 釋放框架並還原暫存器，參數由呼叫者清除；沒有其他全域寫入或 I/O |
