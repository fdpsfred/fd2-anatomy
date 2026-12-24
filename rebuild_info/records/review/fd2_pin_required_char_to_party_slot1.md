# fd2_pin_required_char_to_party_slot1

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000321c8-000321d4 | src/util/misc.c:319-325 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX`、`PUSH ESI` 保存兩個暫存器，`SUB ESP,0x8` 配置 match_idx（框架 −0x10）與 out_slot（−0x0C）兩個 uint8 區域變數；cdecl 從堆疊取 1 個參數（呼叫者 0x31D28-0x31D39 推入、`ADD ESP,0x4` 清除），沒有回傳值 |
| 000321d7 | src/util/misc.c:319 | 行為相同 | 以 byte 讀參數的低位元組到 CL，與 src/ 宣告成 `uint8` 的 char_id 相同；呼叫者推入的是 dword，值都在一個 byte 內（0x9、0x10、0x12、0x15、0x18、0x1D） |
| 000321db-000321df | src/util/misc.c:327-328 | 行為相同 | match_idx 寫 byte 0、out_slot 寫 byte 2，寬度與 uint8 相同 |
| 000321e4-00032213 | src/util/misc.c:329-333 | 行為相同 | EBX 從 1 起，`CMP EBX,[0x53BFB]`（`data_fd2_shared_menu_party_member_count`，int32）加 `JGE` 是有號比較，與 src/ 的 `int < int32` 相同；成員數 ≤ 1 時迴圈 0 次。EBX × 0x50（SHL 2、ADD、SHL 4）加 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）的 +0x08 以 `MOVZX` 讀 `char_id`，與 CL 零擴展後相等比較（無號、只比相等）；相等時把 BL 存進 match_idx，不中斷迴圈，與 src/ 沒有 break 相同，最後一筆相符者勝出 |
| 00032215-00032224 | src/util/misc.c:335 | 行為相同 | `malloc(0xA00)`（0x36D16），0xA00 ＝ `ROSTER_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`；回傳值存在 EBX 與 ESI，不檢查 NULL，與 src/ 相同 |
| 00032226-00032237 | src/util/misc.c:336-337 | 行為相同 | `memmove(snapshot, [0x53BF7], 0xA00)`（0x373C4），參數由右到左推入，第 2 個參數是 `data_fd2_shared_menu_party_roster_buffer_ptr` 的值 |
| 0003223a-0003225c | src/util/misc.c:346-347 | 行為相同 | `memmove([0x53BF7] + 0x50, snapshot + match_idx × 0x50, 0x50)`：來源以 `MOVZX` 讀 match_idx、乘 0x50 加到 EBX（快照），目的是名冊指標載入 EAX 後加 0x50（第 1 格）；src/ 的 `&snapshot[match_idx]` 與 `*(uint8 **)&ptr + RUNTIME_CHAR_SIZE` 位址相同 |
| 0003225f-000322a9 | src/util/misc.c:348-355 | 行為相同 | EBX 從 1 起有號比較成員數（`JGE`），`MOVZX` 讀 match_idx 與 EBX 相等時跳過（0x32275），與 src/ `iter != match_idx` 相同；其餘的以 `memmove([0x53BF7] + out_slot × 0x50, ESI + EBX × 0x50, 0x50)` 複製，out_slot 以 `MOVZX` 讀出（無號擴展，與 uint8 相同）；`INC byte ptr [ESP+4]` 是 uint8 的 out_slot++，只在複製後執行 |
| 000322ab-000322b1 | src/util/misc.c:357 | 行為相同 | `free(ESI)`（0x37416）釋放快照 |
| 000322b4-000322bf | src/util/misc.c:359 | 行為相同 | `free([0x53A61])`（`data_fd2_map_sprite_cache`），推入的是全域的值 |
| 000322c2-000322d4 | src/util/misc.c:360 | 行為相同 | `fopen(0x502BA "FDICON.B24", 0x502B7 "rb")`（0x36FCC），回傳值存在 ESI，不檢查 NULL，與 src/ 相同 |
| 000322d6 | src/util/misc.c:361 | 行為相同 | `data_fd2_resource_map_sprite_cache_count`（0x53BDF，int32）以 dword 寫 0 |
| 000322e0-0003230a | src/util/misc.c:366-371 | 行為相同 | EBX 從 0 起，`CMP EBX,[0x53BFB]` 加 `JL` 有號比較，成員數 ≤ 0 時 0 次；每次先推入 ESI（fp）作第 2 個參數，再以 `[0x53BF7] + EBX × 0x50 + 7` 的 `MOVZX` 讀 `runtime_char.form_id` 推入作第 1 個參數，呼叫 `fd2_load_map_sprites_to_cache`（0x11019），`ADD ESP,0x8` 清除，回傳值不用；src/ 的 `offsetof(runtime_char, form_id)` 是 7 |
| 0003230c-00032312 | src/util/misc.c:372 | 行為相同 | `fclose(ESI)`（0x37244） |
| 00032315-0003231a | src/util/misc.c:373 | 行為相同 | 釋放 8 byte 區域變數、還原 ESI、EBX，一般 `RET`，不清除參數，與 cdecl 相同 |
