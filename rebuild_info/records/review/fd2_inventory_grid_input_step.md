# fd2_inventory_grid_input_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001b9de-0001b9eb | src/ui_menu/status.c:837-845 | 行為相同 | 入口 `PUSH 0x1C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI，沒有區域變數的框架；`XOR EBX,EBX`：有道具的格數從 0 開始。cdecl、兩個堆疊參數在入口 +4、+8，呼叫者清除 |
| 0001b9ed-0001ba01 | src/ui_menu/status.c:846-847 | 行為相同 | 推入 0xA0000（`SCREEN_BASE`）、0x53C57 `data_fd2_ui_menu_cursor_idx` 的值、第 1 個參數（`[ESP+0x18]`）呼叫 fd2_render_inventory_item_grid（0x184C0，cdecl 三個參數）：直接畫在畫面上 |
| 0001ba04-0001ba18 | src/ui_menu/status.c:849 | 行為相同 | 第 1 個參數以 `SHL 2`、`ADD`、`SHL 4` 乘 0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值放 ESI；不檢查索引 |
| 0001ba1a-0001ba2e | src/ui_menu/status.c:850-855 | 行為相同 | `XOR EAX,EAX` 後 `JMP` 先到測試，遞增排在測試之前；`CMP EAX,8`（`INVENTORY_SLOT_COUNT`）、`JGE`：有號，8 次。本體 `TEST byte [ESI+EDX*2+0xA],0x80`（`inventory[slot].flags` 的 `SLOT_EMPTY`）、`JNE` 回到遞增，否則 `INC EBX`。src/ 以 `(int)SLOT_EMPTY` 遮罩（`TEST byte`）、空格 `continue` |
| 0001ba30-0001ba3a | src/ui_menu/status.c:857-858 | 行為相同 | `PUSH 0` 呼叫 fd2_wait_for_input_dialog_with_blink（0x16C57，cdecl 一個參數），掃描碼在 EAX；`LEA EDI,[EBX-1]`：格數 − 1 |
| 0001ba3d-0001ba63 | src/ui_menu/status.c:860-866 | 行為相同 | `CMP EAX,0x48`（`SCANCODE_UP`）、`JNE 0x1BA86`；`CMP dword [0x53C57],0`、`JNE 0x1BA68`：游標是 0 時推入 1、0（`COMMON_SFX_CURSOR_MOVE`）、0x53EEC `data_fd2_audio_fdother_sfx_bank_buf_ptr` 的值呼叫 fd2_play_sfx_with_handle（0x25A96，cdecl 三個參數），游標寫入 EDI（格數 − 1，沒有道具時是 −1），`JMP 0x1BB86` 回傳 0 |
| 0001ba68-0001ba85 | src/ui_menu/status.c:867-870 | 行為相同 | 游標不是 0：同樣播放音效，`XOR EAX,EAX`、`DEC dword [0x53C57]`，三條 `POP`、`RET`：回傳 0（`INVENTORY_SELECT_PENDING`） |
| 0001ba86-0001baaf | src/ui_menu/status.c:871-877 | 行為相同 | `CMP EAX,0x50`（`SCANCODE_DOWN`）、`JNE 0x1BAD2`；`CMP EDI,[0x53C57]`、`JNE 0x1BAB4`：游標等於格數 − 1 時播放音效、游標寫入 0，`JMP 0x1BB86` |
| 0001bab4-0001bad1 | src/ui_menu/status.c:878-881 | 行為相同 | 否則播放音效，`XOR EAX,EAX`、`INC dword [0x53C57]`，返回 0 |
| 0001bad2-0001bb02 | src/ui_menu/status.c:882-888 | 原本不同、已由行為修正 commit 修正 | `CMP EAX,0x4B`（`SCANCODE_LEFT`）、`JNE 0x1BB03`；`CMP dword [0x53C57],4`、`JL 0x1BB86`：有號，游標小於 4 時不動、回傳 0；否則播放音效，`XOR EAX,EAX`、`SUB dword [0x53C57],4`，返回 0。src/ 原本把游標轉成 uint32 比較（重建版是 `JBE`），游標為負時結果不同；行為修正「fd2_inventory_grid_input_step 左右鍵的游標比較改成有號」改成 int32 的游標直接比較 |
| 0001bb03-0001bb3e | src/ui_menu/status.c:889-896 | 原本不同、已由行為修正 commit 修正 | `CMP EAX,0x4D`（`SCANCODE_RIGHT`）、`JNE 0x1BB3F`；`CMP dword [0x53C57],3`、`JG 0x1BB86`；`SUB EBX,4`、`CMP EBX,[0x53C57]`、`JLE 0x1BB86`：兩個比較都是有號，游標不大於 3 而且小於格數 − 4 時播放音效，`XOR EAX,EAX`、`ADD dword [0x53C57],4`，返回 0。src/ 原本的第一個比較是無號（重建版 `JAE`），由同一個行為修正 commit 改成有號 |
| 0001bb3f-0001bb58 | src/ui_menu/status.c:897-900 | 行為相同 | `CMP EAX,0x1C`（`SCANCODE_ENTER`）、`JE`；`CMP EAX,0x39`（`SCANCODE_SPACE`）、`JNE 0x1BB78`；`CMP dword [ESP+0x14],0`（第 2 個參數）、`JNE 0x1BB59`：參數是 0 時 `MOV EAX,1`（`INVENTORY_SELECT_CONFIRMED`）返回 |
| 0001bb59-0001bb77 | src/ui_menu/status.c:901-905 | 行為相同 | `MOVZX EAX,byte [ESI+EAX*2+0xB]`（EAX = 游標）：`inventory[游標].item_id` 零延伸，呼叫 fd2_get_item_effect_entry（0x4E56C，cdecl 一個參數）；`MOVZX EAX,byte [EAX+0xD]`（`use_effect`）、`TEST EAX,EAX`、`JNE 0x1BB50`：不是 0 時回傳 1；是 0 時直接返回，EAX 就是剛讀到的 0。游標當格索引不檢查範圍（負數或大於 7 時讀到紀錄的其他 byte），src/ 相同 |
| 0001bb78-0001bb85 | src/ui_menu/status.c:906-908 | 行為相同 | `CMP EAX,1`（`SCANCODE_ESC`）、`JNE 0x1BB86`；`MOV EAX,0xFFFFFFFF`（`INVENTORY_SELECT_CANCELLED`）返回 |
| 0001bb86-0001bb8b | src/ui_menu/status.c:909-910 | 行為相同 | `XOR EAX,EAX`、三條 `POP`、`RET` 不清除參數：其他按鍵與沒有移動的方向鍵回傳 0。重建版與原版 144 條指令逐條相同 |
