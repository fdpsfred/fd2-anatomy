# fd2_load_chapter_battle_data

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001088d-0001089b | src/rsrc/rsrc.c:306-317 | 行為相同 | 入口 `PUSH 0x28`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,8` 配置兩個區域變數（框架 −0x18 的 FILE *、−0x14 的已用名冊人數）。cdecl、一個堆疊參數在入口 +4，呼叫者清除 |
| 0001089e-000108a6 | src/rsrc/rsrc.c:319-320 | 行為相同 | `[ESP+4]`（已用名冊人數）寫入 0；呼叫 fd2_load_chapter_background_layers（0x10652，沒有參數） |
| 000108ab-000108c4 | src/rsrc/rsrc.c:322-324 | 行為相同 | 推入參數（`[ESP+0x1C]`）加 1、0x53A79 `data_fd2_current_chapter_text_ptr` 的值、0x51A43 `data_fd2_string_resource_filename_fdtxt_dat`，呼叫 fd2_load_dat_resource（0x111BA，cdecl 三個參數），結果寫入 0x53A79 |
| 000108c9-000108eb | src/rsrc/rsrc.c:326-329 | 行為相同 | `SHL EBX,2`、`SUB EBX,EDX`：參數 × 3（`FDFIELD_RESOURCES_PER_CHAPTER`）放 EBX；`LEA EAX,[EBX+2]`（`FDFIELD_SPAWN_POS_TABLE`）當資源編號，與 0x53A59 `data_fd2_chapter_char_spawn_pos_table` 的值、0x51A59 `data_fd2_string_resource_filename_fdfield_dat` 推入，呼叫 fd2_load_dat_resource，結果寫入 0x53A59。32 位元無號乘法，回捲相同 |
| 000108f0-00010907 | src/rsrc/rsrc.c:330-332 | 行為相同 | 資源編號 EBX + 1（`FDFIELD_BATTLE_SETUP`）、0x53A55 `data_fd2_tile_event_data_table_ptr` 的值、檔名，呼叫 fd2_load_dat_resource，結果寫入 0x53A55 |
| 0001090c-00010920 | src/rsrc/rsrc.c:333-335 | 行為相同 | 資源編號 EBX（`FDFIELD_TILE_MAP` 是 0）、0x53A51 `data_fd2_battle_tile_map_ptr` 的值、檔名，呼叫 fd2_load_dat_resource，結果寫入 0x53A51 |
| 00010925-00010932 | src/rsrc/rsrc.c:337-340 | 行為相同 | `MOVSX EDX,word [EAX]`、`MOVSX EAX,word [EAX+2]`：地圖檔頭的 `width`、`height`（int16）有號延伸，寫入 0x53AC1 `data_fd2_battle_map_width_tiles`、0x53AC5 `data_fd2_battle_map_height_tiles`。src/ 的欄位是 int16，轉 int 同為 `MOVSX` |
| 00010937-00010955 | src/rsrc/rsrc.c:342-345 | 行為相同 | `MOVZX EBX,byte [EAX]`：`chapter_battle_setup.tile_set_id` 零延伸，`ADD EBX,EBX` 乘 2（`FDSHAP_RESOURCES_PER_TILE_SET`）；與 0x53A5D `data_fd2_battle_scene_tile_gfx_ptr` 的值、0x51A65 `data_fd2_string_resource_filename_fdshap_dat` 推入，呼叫 fd2_load_dat_resource，結果寫入 0x53A5D |
| 0001095a-0001096f | src/rsrc/rsrc.c:346-348 | 行為相同 | `INC EBX`（`FDSHAP_TILE_ATTRIBUTES`）當資源編號，與 0x53A69 `data_fd2_tile_attribute_flags_buffer_ptr` 的值、檔名推入，呼叫 fd2_load_dat_resource，結果寫入 0x53A69 |
| 00010974-0001097f | src/rsrc/rsrc.c:350 | 行為相同 | 以 0x53A51 的值呼叫 fd2_battle_reset_tile_transient_state（0x4DBFC，cdecl 一個參數） |
| 00010982-0001099a | src/rsrc/rsrc.c:352-357 | 行為相同 | `MOVZX EDX,byte [EAX+1]`（`party_slot_count`）寫入 0x53BE7 `data_fd2_battle_party_slot_count`；`MOVZX EAX,byte [EAX+2]`（`spawn_record_count`）寫入 0x53BE3 `data_fd2_resource_field_char_record_count`；EDX 再寫入 0x53BEB `data_fd2_battle_runtime_char_count`。兩個欄位都是 uint8，零延伸 |
| 000109a0-000109b4 | src/rsrc/rsrc.c:359-360 | 行為相同 | `CMP dword [0x53A61],0`、`JE`：`data_fd2_portrait_sprite_cache` 不是 0 時以它呼叫 free（0x37416）；指標不清成 0，src/ 也不清 |
| 000109b7-000109cb | src/rsrc/rsrc.c:361-362 | 行為相同 | 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 不是 0 時 free |
| 000109ce-000109e2 | src/rsrc/rsrc.c:364-366 | 行為相同 | `PUSH 0x1E00`（0x60 × 0x50，`BATTLE_CHAR_CAPACITY * RUNTIME_CHAR_SIZE`）呼叫 malloc（0x36D16），結果寫入 0x53A45；`TEST EAX,EAX`、`JNZ 0x10A0B` |
| 000109e4-00010a06 | src/rsrc/rsrc.c:367-371 | 行為相同 | 配置失敗：`MOV word [0x53A8D],3`（`data_fd2_input_int16_regs` 的 AX = `VIDEO_MODE_TEXT_80X25`，AH = 0 設定顯示模式），推入兩次 0x53A8D 與 0x10（`INT_BIOS_VIDEO`）呼叫 int386（0x36D98，cdecl 三個參數）；`PUSH 0x50064`（`data_fd2_string_chapter_battle_oom_msg_runtime_char`）後 `JMP 0x10056`：fd2_load_save_and_init_engine 結尾的 printf、`ADD ESP,4`、`PUSH 1`、`JMP exit`，印出訊息後以 1 結束程式、不返回。src/ 直接寫 printf 與 `exit(1)`，重建版是自己的呼叫（多 3 條指令），同樣不返回 |
| 00010a0b-00010a11 | src/rsrc/rsrc.c:373-375 | 行為相同 | EBX = 0x53A45 的值（從全域重讀，src/ 的 `unit = data_fd2_battle_runtime_char_array_ptr`）；0x53BDF `data_fd2_resource_portrait_cache_count` 寫入 0 |
| 00010a1b-00010a32 | src/rsrc/rsrc.c:376-377 | 行為相同 | 推入 0x50078（"rb"）、0x5007B（"FDICON.B24"）呼叫 fopen（0x36FCC），結果存 `[ESP]`（框架 −0x18）；`TEST EAX,EAX`、`JNZ 0x10A5B` |
| 00010a34-00010a56 | src/rsrc/rsrc.c:378-382 | 行為相同 | 開檔失敗：同樣以 int386 設回文字模式，`PUSH 0x50086`（`data_fd2_string_field_map_fdicon_not_found_err`）後 `JMP 0x10056` 印出並結束程式 |
| 00010a5b-00010a75 | src/rsrc/rsrc.c:388-393 | 行為相同 | `IMUL EAX,[0x53BE3],6`（`sizeof(char_spawn_pos)`）、加上 0x53A59 的值、`LEA ESI,[EAX+2]`（`positions` 的位移）：ESI 指向出場紀錄數之後的第一個位置；EDI = 0x53BF7 `data_fd2_shared_menu_party_roster_buffer_ptr` 的值（名冊）；`XOR EBP,EBP`（格編號 0）後 `JMP 0x10AD9` 先到迴圈測試，所以格數是 0 時本體 0 次 |
| 00010a77-00010a80 | src/rsrc/rsrc.c:400 | 行為相同 | 推入 0x50（`RUNTIME_CHAR_SIZE`）、EDI、EBX 呼叫 memmove（0x373C4）：名冊的一筆整筆複製到戰場陣列 |
| 00010a83-00010a8c | src/rsrc/rsrc.c:401-404 | 行為相同 | `MOVZX EDX,byte [ESI]`、`MOVZX EAX,byte [ESI+2]`：位置的 x、y 各只讀低 byte（`char_spawn_pos` 的兩個 uint16 欄位），寫入 `[EBX]`（`pos_x`）、`[EBX+1]`（`pos_y`）。src/ 以 byte 指標讀位移 0 與 2，兩個讀取都在兩個寫入之前，順序相同 |
| 00010a8f-00010aa2 | src/rsrc/rsrc.c:405-407 | 行為相同 | 推入 `[ESP]` 的 FILE *、`MOVZX EAX,byte [EBX+7]`（`form_id`），`ADD ESI,6` 前進一個位置，呼叫 fd2_load_portrait_to_cache（0x11019，cdecl 兩個參數），回傳值的低 byte 寫入 `[EBX+2]`（`sprite_slot`） |
| 00010aa5-00010ab1 | src/rsrc/rsrc.c:408-411 | 行為相同 | `[EBX+3]`（`facing`）= 0、`[EBX+4]`（`walk_phase`）= 0、`[EBX+6]`（`team`）= 2（`TEAM_PLAYER`）、`[EBX+0x31]`（`drop.kind`）= 0xFF（`DROP_NONE`） |
| 00010ab5-00010ac2 | src/rsrc/rsrc.c:412 | 行為相同 | 推入 6、0、`LEA EAX,[EBX+0x22]` 呼叫 memset（0x375C0）：`status_turns` 的 6 項清 0（`sizeof(unit->status_turns)` 是 6） |
| 00010ac5-00010ad1 | src/rsrc/rsrc.c:413-415 | 行為相同 | 以 EBP（格編號）呼叫 fd2_recalculate_combat_stats（0x1B750，cdecl 一個參數）；`ADD EDI,0x50` 名冊前進一筆；`INC dword [ESP+4]` 已用名冊人數加 1 |
| 00010ad5-00010adf | src/rsrc/rsrc.c:393、417 | 行為相同 | `ADD EBX,0x50`（戰場陣列前進一筆，兩條路徑都經過）、`INC EBP`；`CMP EBP,[0x53BE7]`、`JGE 0x10B19`：格編號與 `data_fd2_battle_party_slot_count` 有號比較，src/ 兩邊都是有號的 int／int32 |
| 00010ae1-00010b00 | src/rsrc/rsrc.c:394-396 | 行為相同 | `CMP dword [ESP+0x1C],0xD`、`JGE`：參數與 `CH14` 有號比較（src/ 兩邊轉成 int）；`CMP EBP,6`、`JNE`（`BATTLE_SLOT_RESERVED_FOR_TINO`）；`MOVZX EAX,byte [EDI+8]`（名冊這一筆的 `char_id`）、`CMP EAX,2`（`CHAR_TINO`）、`JNE 0x10B06`：三項都成立時清空這一格。否則 `MOV EAX,[ESP+4]`、`CMP EAX,[0x53BFB]`、`JL 0x10A77`：已用人數小於 `data_fd2_shared_menu_party_member_count`（有號）時複製，不小於時也清空。src/ 的 `\|\|`／`&&` 求值順序與短路相同；名冊用完之後仍會讀 `member->char_id`（只在第 6 格、13 章以前），與原版相同 |
| 00010b06-00010b17 | src/rsrc/rsrc.c:397-398 | 行為相同 | 推入 0x50、0、EBX 呼叫 memset 清空整筆，`[EBX+5]`（`flags`）= 1（`CHARFLAG_DEAD`），`JMP 0x10AD5` 回到遞增；名冊指標與位置指標不前進 |
| 00010b19-00010b21 | src/rsrc/rsrc.c:420 | 行為相同 | 以 `[ESP]` 的 FILE * 呼叫 fclose（0x37244） |
| 00010b24-00010b32 | src/rsrc/rsrc.c:421-422 | 行為相同 | 以 0x53A59 的值呼叫 free，寫入 0 |
| 00010b3c-00010b3e | src/rsrc/rsrc.c:423-424 | 行為相同 | `PUSH 0`、呼叫 fd2_load_chapter_portraits_and_dump_tmp（0x10B4E，cdecl 一個參數）：出場群組 0。之後落入共用結尾 fd2_noop_stub_b43（0x10B43）清除參數、釋放區域變數並返回。重建版除了兩條錯誤路徑自己的 printf 與 exit（多 3 條指令）以外逐條相同 |
