# fd2_load_chapter_portraits_and_dump_tmp

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010b4e-00010b5b | src/rsrc/rsrc.c:453-457 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI；`MOV EDI,[ESP+0x10]`：參數（入口 +4，出場群組值）放 EDI。cdecl，呼叫者清除 |
| 00010b5f-00010b75 | src/rsrc/rsrc.c:459-460 | 行為相同 | 推入 0x500A9（"rb"）、0x500AC（"FDICON.B24"）呼叫 fopen（0x36FCC），結果放 ESI；`TEST EAX,EAX`、`JNZ 0x10B9E` |
| 00010b77-00010b99 | src/rsrc/rsrc.c:461-465 | 行為相同 | 開檔失敗：`MOV word [0x53A8D],3`（`data_fd2_input_int16_regs` 的 AX = `VIDEO_MODE_TEXT_80X25`），推入兩次 0x53A8D 與 0x10（`INT_BIOS_VIDEO`）呼叫 int386（0x36D98）；`PUSH 0x500B7`（"File 'FDICON.B24' error !!\n"）後 `JMP 0x10056`：fd2_load_save_and_init_engine 結尾的 printf、`PUSH 1`、`JMP exit`，印出訊息後以 1 結束程式、不返回。src/ 直接寫 printf 與 `exit(1)`，同樣不返回 |
| 00010b9e-00010bc2 | src/rsrc/rsrc.c:468-471 | 行為相同 | 0x53C03 `data_fd2_chapter_current_chapter_id` 以 `SHL 2`、`SUB` 乘 3（`FDFIELD_RESOURCES_PER_CHAPTER`）再 `ADD 2`（`FDFIELD_SPAWN_POS_TABLE`）；與 0x53A59 `data_fd2_chapter_char_spawn_pos_table` 的值、0x51A59 `data_fd2_string_resource_filename_fdfield_dat` 推入，呼叫 fd2_load_dat_resource（0x111BA），結果寫入 0x53A59 |
| 00010bc7-00010bd2 | src/rsrc/rsrc.c:473 | 行為相同 | `XOR EBX,EBX` 後 `JMP 0x10BCC` 先到測試；0x10BCB `INC EBX`；`CMP EBX,[0x53BE3]`、`JGE 0x10BF8`：索引與 `data_fd2_resource_field_char_record_count` 有號比較（src/ 是 int 與 int32），筆數是 0 時本體 0 次 |
| 00010bd4-00010bea | src/rsrc/rsrc.c:477-482 | 行為相同 | `IMUL EAX,EBX,0x1A`（`sizeof(char_spawn_record)`）加上 0x53A55 `data_fd2_tile_event_data_table_ptr` 的值，`ADD EAX,0x83`（`spawn_records` 的位移），`MOVZX EAX,byte [EAX+0x15]`（`spawn_group`）零延伸後 `CMP EAX,EDI`、`JNE 0x10BCB`：與參數的 32 位元值比較，參數大於 0xFF 時沒有任何紀錄相符。src/ 的 uint8 欄位與 uint32 參數比較相同 |
| 00010bec-00010bf6 | src/rsrc/rsrc.c:483 | 行為相同 | 相符時推入 ESI（FILE *）、EBX（索引）呼叫 fd2_init_runtime_char_for_battle（0x10C50，cdecl 兩個參數），`JMP 0x10BCB` 回到遞增 |
| 00010bf8-00010bfe | src/rsrc/rsrc.c:487 | 行為相同 | 以 ESI 呼叫 fclose（0x37244） |
| 00010c01-00010c0f | src/rsrc/rsrc.c:488-489 | 行為相同 | 以 0x53A59 的值呼叫 free（0x37416），寫入 0 |
| 00010c19-00010c2a | src/rsrc/rsrc.c:491 | 行為相同 | 推入 0x500D3（"wb"）、0x500D6（"FD2.TMP"）呼叫 fopen，結果放 EBX；不檢查是否為 0，src/ 也不檢查 |
| 00010c2d-00010c40 | src/rsrc/rsrc.c:492 | 行為相同 | 推入 EAX（FILE *）、0x32A00（`PORTRAIT_CACHE_SIZE`）、1、0x53A61 `data_fd2_portrait_sprite_cache` 的值呼叫 fwrite（0x3744B，cdecl 四個參數）：0x32A00 個 1 byte 的元素 |
| 00010c43-00010c44 | src/rsrc/rsrc.c:493-494 | 行為相同 | 以 EBX 呼叫 fclose；之後落入共用結尾 fd2_noop_stub_c49（0x10C49）清除參數、還原暫存器並返回。重建版與原版的指令逐條相同，只有結尾跳到同一個目的檔中另一個函式相同的結尾 |
