# fd2_restore_all_chars_full_hp_mp

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00025089-0002508e | src/battle/btl_init.c:376-377 | 行為相同 | 編譯器序言 `PUSH 0x8`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式沒有參數、沒有回傳值 |
| 00025093 | src/battle/btl_init.c:376-380 | 行為相同 | 保存 EBX：迴圈計數 i 放在 BL；重建版同樣 `PUSH EBX`，計數也在 BL |
| 00025094-00025096 | src/battle/btl_init.c:382 | 行為相同 | i = 0（`XOR BL,BL`）後跳到迴圈條件 0x250BF，先測試再執行本體，筆數為 0 時本體一次都不執行 |
| 00025098-000250a7 | src/battle/btl_init.c:386-388 | 行為相同 | 條件處 `MOVZX` 擴展的 i 乘 0x50（左移 2、加回、左移 4，`RUNTIME_CHAR_SIZE`）得 record_offset，再讀 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7）相加得第 i 筆 runtime_char；每一圈都重讀指標，src/ 也在迴圈內讀。重建版的指令相同，只是 i 擴展在 EDX、`MOV EAX,EDX` 起算（原版在 EAX、`MOV EDX,EAX` 起算），兩邊的位移都留在 EDX、指標都在 EAX；指標加索引，不檢查範圍 |
| 000250a9 | src/battle/btl_init.c:389 | 行為相同 | `member->flags`（+0x05）整個 byte 寫 0，清掉全部 char_flag 位元（死亡、已行動等） |
| 000250ad-000250b1 | src/battle/btl_init.c:390 | 行為相同 | 讀 `member->hp_max`（+0x42，word）寫到 `member->hp_current`（+0x40，word），16 位元搬移、沒有擴展 |
| 000250b5-000250b9 | src/battle/btl_init.c:391 | 行為相同 | 讀 `member->mp_max`（+0x46，word）寫到 `member->mp_current`（+0x44，word），16 位元搬移 |
| 000250bd-000250c8 | src/battle/btl_init.c:382 | 行為相同 | `INC BL` 是 8 位元遞增（i 是 uint8，255 之後回繞成 0）；`MOVZX` 零擴展後與 `data_fd2_shared_menu_party_member_count`（0x53BFB，int32）以 `CMP`／`JL` 做有號比較，src/ 的 uint8 提升成 int 與 int32 比較同為有號；筆數 ≤ 0 時不執行，否則執行 count 次（count ≤ 0xFF 時） |
| 000250ca-000250cb | src/battle/btl_init.c:393 | 行為相同 | 還原 EBX 後 `RET`，cdecl、沒有參數要清除 |
