# fd2_game_options_menu_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001728c-00017299 | src/ui_menu/menucfg.c:33-34 | 行為相同 | 編譯器序言 `PUSH 0x3c`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX`／`ESI`／`EDI` 保存 callee-saved 暫存器（ESI、EDI 是 REP MOVSD 用的），`SUB ESP,0x20` 配置兩個 16 byte 區域陣列；沒有參數，入口暫存器都不讀 |
| 0001729c-000172aa | src/ui_menu/menucfg.c:35-38 | 行為相同 | `MOV ECX,4`、`LEA EDI,[ESP+0x10]`、`MOV ESI,0x51EAF`、`REP MOVSD`：區域陣列 `sprite_groups`（框架 −0x1C）的初值，4 個 dword 從 0x51EAF 的 16 byte 整段複製；ECX 是 `MENU_SLOT_COUNT` 個 int32；0x51EAF 的內容 0x12、0x14、0x16、0x18 就是四個 `OPTIONS_SPRITE_GROUP_*` 初值，建置把它放進本模組的 `_DATA`，fixup 指向該段 |
| 000172ac-000172b8 | src/ui_menu/menucfg.c:39 | 行為相同 | `MOV ECX,4`、`MOV EDI,ESP`、`MOV ESI,0x53F02`、`REP MOVSD`：區域陣列 `slot_disabled`（框架 −0x2C）的初值，4 個 dword 從全 0 的 0x53F02 複製；建置把全 0 的初值放進本模組的 `_BSS`（與原版相鄰的全 0 範本同一種擺放），複製的方向與次數相同 |
| 000172ba-000172ba | src/ui_menu/menucfg.c:43 | 行為相同 | `MOV dword ptr [0x53C57],0`：`data_fd2_ui_menu_cursor_idx`（int32）設為 0，游標從上槽開始；複製都在這之前，沒有呼叫穿插 |
| 000172c4-000172d6 | src/ui_menu/menucfg.c:45-50 | 行為相同 | 迴圈開頭（0x1738E、0x173AC、0x173C1、0x173D6、0x173E2 都跳回這裡）。`MOVZX EAX,byte [0x51E61]`、`TEST`、`SETZ`、`MOVZX` 得 `data_fd2_audio_bgm_enabled_flag == 0`（uint8 零擴展），`ADD EAX,0x12`（`OPTIONS_SPRITE_GROUP_BGM_ON`）存入 `sprite_groups[MENU_SLOT_UP]`（`[ESP+0x10]`）；經區域變數 `bgm_group` 只影響暫存器配置，值相同 |
| 000172da-000172ec | src/ui_menu/menucfg.c:51-52 | 行為相同 | 同樣的形狀讀 `data_fd2_audio_sfx_enabled_flag`（0x51E62），`SETZ` 加 0x14（`OPTIONS_SPRITE_GROUP_SFX_ON`）存入 `sprite_groups[MENU_SLOT_LEFT]`（`[ESP+0x14]`） |
| 000172f0-00017302 | src/ui_menu/menucfg.c:53-54 | 行為相同 | 讀 `data_fd2_ui_game_speed_flag`（0x53AF9），這一槽是 `SETNZ`：`!= 0` 加 0x16（`OPTIONS_SPRITE_GROUP_SPEED_NORMAL`），旗標為 1（快）時是 0x17；存入 `sprite_groups[MENU_SLOT_RIGHT]`（`[ESP+0x18]`） |
| 00017306-00017318 | src/ui_menu/menucfg.c:55-56 | 行為相同 | 讀 `data_fd2_ui_terrain_hud_user_enabled`（0x51AAB），`SETZ` 加 0x18（`OPTIONS_SPRITE_GROUP_TERRAIN_HUD_ON`）存入 `sprite_groups[MENU_SLOT_DOWN]`（`[ESP+0x1C]`） |
| 0001731c-00017329 | src/ui_menu/menucfg.c:58 | 行為相同 | cdecl 由右到左推入 `slot_disabled`（`MOV EAX,ESP`）與 `sprite_groups`（推入一個參數後 `LEA EAX,[ESP+0x14]`，仍是框架 −0x1C），`CALL fd2_open_settings_dialog_with_slide`（0x1741C），`ADD ESP,8` 由呼叫者清除 |
| 0001732c-00017340 | src/ui_menu/menucfg.c:59-62 | 行為相同 | 同樣推入兩個陣列位址後 `CALL fd2_settings_menu_input_step`（0x177FC），回傳值存進 EBX（`input_result`，跨越之後的呼叫保留），`TEST EAX,EAX`／`JZ 0x1732C`：結果為 0（`MENU_SELECT_PENDING`）就再呼叫一次，迴圈至少執行一次 |
| 00017342-0001734f | src/ui_menu/menucfg.c:63 | 行為相同 | 推入同樣兩個位址，`CALL fd2_close_settings_dialog_with_slide`（0x176B4），`ADD ESP,8` |
| 00017352-00017355 | src/ui_menu/menucfg.c:65-67 | 行為相同 | `CMP EBX,-1`（`MENU_SELECT_CANCELLED`，int 相等比較）／`JZ 0x16FDD`：原版跳進 `fd2_field_command_menu_loop` 的共用尾段（`ADD ESP,0x20`、`POP EDI`／`ESI`／`EBX`、`RET`），框架與保存的暫存器相同；重建版的 `return` 產生自己的同樣五條指令，兩個函式在 src/ 不同檔所以不會合併，行為相同 |
| 0001735b-00017362 | src/ui_menu/menucfg.c:69 | 行為相同 | `CMP dword [0x53C57],0`／`JNZ 0x1739C`：游標是 0（上槽）才進 BGM 分支 |
| 00017364-0001736e | src/ui_menu/menucfg.c:70 | 行為相同 | `CMP byte [0x51E61],0`、`SETZ AL`、`MOV [0x51E61],AL`：`data_fd2_audio_bgm_enabled_flag = !flag`，寫回 0 或 1 |
| 00017373-0001739a | src/ui_menu/menucfg.c:73-79 | 行為相同 | `MOVZX EAX,AL`、`TEST`／`JNZ 0x17393`：新旗標為 0 時推入 1000、`EAX`（此時為 0）與 `data_fd2_audio_bgm_sequence_handle`（`[0x53ED0]`），`CALL AIL_set_sequence_volume`（0x3ADD4），`ADD ESP,0xC` 後跳回迴圈開頭；非 0 時推入 1000、0x7F（`BGM_VOLUME_FULL`）再 `JMP 0x17380` 共用推入序列柄、呼叫與清除。兩個呼叫各三個參數、目標音量 0 或 0x7F、時間 1000 毫秒，與 src/ 的兩個呼叫相同；重建版同樣以 EAX 推入 0 |
| 0001739c-000173ac | src/ui_menu/menucfg.c:80-81 | 行為相同 | `CMP dword [0x53C57],2`（`MENU_SLOT_RIGHT`）／`JNZ`；相等時 `XOR byte [0x53AF9],1`：`data_fd2_ui_game_speed_flag ^= 1`，`JMP 0x172C4` |
| 000173b1-000173c1 | src/ui_menu/menucfg.c:82-83 | 行為相同 | `CMP dword [0x53C57],3`（`MENU_SLOT_DOWN`）／`JNZ`；相等時 `XOR byte [0x51AAB],1`：`data_fd2_ui_terrain_hud_user_enabled ^= 1`，跳回迴圈開頭 |
| 000173c6-000173e2 | src/ui_menu/menucfg.c:84-88 | 行為相同 | 其餘游標值（1 與任何其他值）：`CMP byte [0x51E62],0`／`JZ 0x173DB`；非 0 時 `MOV byte [0x51E62],0`、為 0 時寫 1，各自 `JMP 0x172C4`。只有取消會離開迴圈 |
