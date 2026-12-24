# fd2_load_map_sprites_to_cache

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011019-0001101e | src/rsrc/rsrc.c:226-227 | 行為相同 | 編譯器序言 `PUSH 0x5C`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；重建版推入的也是 0x5C（區域變數同為 0x38 byte） |
| 00011023-00011027 | src/rsrc/rsrc.c:226-236 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x38`：13 個 int32 的 sprite_file_offsets 在 ESP+0～+0x30，sprite_data_size 在 ESP+0x34；其餘區域變數都在暫存器 |
| 0001102a-0001102a | src/rsrc/rsrc.c:226 | 行為相同 | `MOV ESI,[ESP+0x4C]`：入口 +4 的 portrait_id（cdecl 第 1 個堆疊參數，`watcom_abi.md`），整個函式留在 ESI，只讀 |
| 0001102e-0001102e | src/rsrc/rsrc.c:234 | 行為相同 | `MOV EDI,0x780`：first_slot_data_start = `MAP_SPRITE_CACHE_OFFSET_TABLE_SIZE`（0x780），之後三處都以暫存器相加，所以寫成區域變數 |
| 00011033-00011040 | src/rsrc/rsrc.c:238 | 行為相同 | 依序推入 0（`SEEK_SET`）、6（`MAP_SPRITE_FILE_HEADER_SIZE`）、入口 +8 的 fp（兩次 PUSH 後在 `[ESP+0x58]`），呼叫 fseek（0x375F0），`ADD ESP,0xC` 由呼叫者清除；回傳值不用 |
| 00011043-00011050 | src/rsrc/rsrc.c:239 | 行為相同 | `malloc(0x1A40)`（0x36D16，`MAP_SPRITE_FILE_OFFSET_TABLE_SIZE`），回傳值存進 EBP（file_offset_table）；不檢查是否為 0，src/ 也不檢查 |
| 00011052-00011063 | src/rsrc/rsrc.c:240 | 行為相同 | 依序推入 fp（`[ESP+0x50]`）、0x1A40、1、EAX（剛配置的緩衝區），呼叫 fread（0x37072），參數順序是 `fread(buf, 1, 0x1A40, fp)`；回傳值不用 |
| 00011066-0001107a | src/rsrc/rsrc.c:241-244 | 行為相同 | `i = 0` 後先跳到測試；本體 `IMUL EDX,ESI,0xC`、`ADD EDX,EAX`、`MOV EDX,[EBP+EDX*4]`、`MOV [ESP+EAX*4],EDX`：sprite_file_offsets[i] = file_offset_table[portrait_id × 12 + i]，32 位元讀寫；乘法與加法只取低 32 位元，號性不影響；`CMP EAX,0xD`、`JL` 是有號比較（i 是 int，常數寫 `(int)MAP_SPRITE_CACHE_SLOT_FRAME_COUNT + 1`），固定 13 次 |
| 0001107c-00011083 | src/rsrc/rsrc.c:245 | 行為相同 | `[ESP+0x30]`（第 12 項）減 `[ESP]`（第 0 項），存進 `[ESP+0x34]`：sprite_data_size，32 位元減法 |
| 00011087-0001108d | src/rsrc/rsrc.c:246 | 行為相同 | `free(EBP)`（0x37416）釋放暫存的位移表 |
| 00011090-00011097 | src/rsrc/rsrc.c:248 | 行為相同 | `CMP dword [0x53BDF],0`、`JNZ 0x11117`：`data_fd2_resource_map_sprite_cache_count` 不是 0 就走搜尋與附加的路徑，相等比較與號性無關 |
| 0001109d-0001109d | src/rsrc/rsrc.c:249 | 行為相同 | `MOV [0x53B17],ESI`：`data_fd2_resource_map_sprite_cache_form_id_list[0] = portrait_id`，32 位元寫入 |
| 000110a3-000110b0 | src/rsrc/rsrc.c:250 | 行為相同 | `malloc(0x32A00)`（`MAP_SPRITE_CACHE_SIZE`），回傳值寫進 `[0x53A61]`（`data_fd2_map_sprite_cache`）；不檢查是否為 0，舊指標不釋放，src/ 相同 |
| 000110b5-000110c4 | src/rsrc/rsrc.c:251 | 行為相同 | 依序推入 0、`[ESP+4]`（一次 PUSH 後的 sprite_file_offsets[0]）、fp，呼叫 fseek：`fseek(fp, sprite_file_offsets[0], SEEK_SET)` |
| 000110c7-000110de | src/rsrc/rsrc.c:256-257 | 行為相同 | 依序推入 fp、`[ESP+0x38]`（一次 PUSH 後的 sprite_data_size）、1、`[0x53A61] + EDI`，呼叫 fread：資料讀到快取起點 +0x780；src/ 以整數相加寫成同一個位址 |
| 000110e1-000110fd | src/rsrc/rsrc.c:258-261 | 行為相同 | `i = 0` 後先跳到測試；本體把 `[ESP+EAX*4] − [ESP] + EDI` 寫進 `[快取起點 + i×4]`（`MOV EBX,[0x53A61]`、`MOV [EBX+EDX*4],ECX`，EDX = i），32 位元；快取指標每圈重新讀取，src/ 也是每圈讀全域；`CMP EAX,0xC`、`JL` 有號，固定 12 次。重建版這一段的 6 條指令與原版只差暫存器與順序（相對位移算在 EBX 而不是 EDX、`MOV EDX,EAX` 排在最前面），讀寫的位置與值相同 |
| 000110ff-000110ff | src/rsrc/rsrc.c:262 | 行為相同 | `INC dword [0x53BDF]`：快取數加 1（由 0 變 1） |
| 00011105-0001110b | src/rsrc/rsrc.c:263 | 行為相同 | `[ESP+0x34] + EDI` 寫進 `[0x539EC]`：`data_fd2_resource_map_sprite_cache_buffer_used` = sprite_data_size + 0x780 |
| 00011110-00011112 | src/rsrc/rsrc.c:264 | 行為相同 | `XOR EDX,EDX`、`JMP 0x111B0`：回傳 0（0x111B0 把 EDX 搬進 EAX） |
| 00011117-0001112f | src/rsrc/rsrc.c:267-268,270-271 | 行為相同 | `i = 0` 後跳到測試；`CMP EAX,[0x53BDF]`、`JGE 0x11138` 是有號比較（i 是 int、快取數是 int32，src/ 的比較為有號），快取數 ≤ 0 時 0 次；`CMP ESI,[EDX+0x53B17]`（EDX = i×4）、`JNZ 0x1111B` 不相等就 `INC EAX` 再測試；只讀編號表，沒有寫入 |
| 00011131-00011133 | src/rsrc/rsrc.c:269 | 行為相同 | 找到時 `MOV EDX,EAX`、`JMP 0x111B0`：回傳 i；不做任何檔案讀取，也不改全域 |
| 00011138-00011138 | src/rsrc/rsrc.c:272 | 行為相同 | `MOV [EDX+0x53B17],ESI`：EDX 是離開迴圈時的 i×4，寫進編號表第 i 項（i 等於快取數；快取數為負時 i 是 0，src/ 用同一個 i 所以相同） |
| 0001113e-0001114d | src/rsrc/rsrc.c:273 | 行為相同 | `fseek(fp, sprite_file_offsets[0], SEEK_SET)`，參數與 0x110B5 那一次相同 |
| 00011150-0001116b | src/rsrc/rsrc.c:274-276 | 行為相同 | 依序推入 fp、sprite_data_size、1、`[0x53A61] + [0x539EC]`，呼叫 fread：資料讀到快取起點 + 已用長度 |
| 0001116e-00011196 | src/rsrc/rsrc.c:277-289 | 行為相同 | `i = 0` 後先跳到測試；本體 `[ESP+EAX*4] − [ESP]` 加 `[0x539EC]` 得 EBX，`IMUL EDX,[0x53BDF],0xC`、`ADD EDX,EAX`，`MOV ECX,[0x53A61]`、`MOV [ECX+EDX*4],EBX`：把已用長度 + 相對位移寫進快取位移表第（快取數 × 12 + i）項；三個全域每圈重新讀取，src/ 相同；`CMP EAX,0xC`、`JL` 有號，固定 12 次 |
| 00011198-0001119c | src/rsrc/rsrc.c:290 | 行為相同 | `ADD [0x539EC],EAX`（EAX = sprite_data_size）：已用長度加上這筆資料的長度，排在迴圈之後，所以迴圈內讀到的是加之前的值 |
| 000111a2-000111ab | src/rsrc/rsrc.c:293-294 | 行為相同 | `MOV EDX,[0x53BDF]`、`LEA EAX,[EDX+1]`、`MOV [0x53BDF],EAX`：slot = 快取數，快取數 = slot + 1 |
| 000111b0-000111b9 | src/rsrc/rsrc.c:264,269,295-296 | 行為相同 | 三條路徑共用的結尾：`MOV EAX,EDX` 把槽編號放進 EAX 回傳，`ADD ESP,0x38`、還原 EBP、EDI、ESI、EBX，`RET` 不帶清除位元組數（cdecl，呼叫者清除兩個參數）。0x111B2 起另由 fd2_execute_attack_damage_calculation 在 0x1F045 以 `JMP` 共用，是編譯器的尾段合併，與本函式的行為無關 |
