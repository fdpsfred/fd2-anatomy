# fd2_chapter_20_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020957-00020962 | src/field/chpost.c:362-369 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX，`SUB ESP,0x4` 配置唯一的堆疊區域變數 `any_alive`（[ESP]，入口 −8）；src/ 宣告成 `uint8`，與 asm 只以 byte 存取相符（宣告成 int 時編譯器改放 ESI）；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 00020965 | src/field/chpost.c:371-372 | 行為相同 | 以 byte 把 `any_alive` 設為 0，在呼叫預設判定之前，與 src/ 的敘述順序相同；這個變數只在本函式內使用，寫入時點不影響其他狀態 |
| 00020969 | src/field/chpost.c:374 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值 |
| 0002096e-0002098f | src/field/chpost.c:376-381 | 行為相同 | for 迴圈：EBX 從 0x26 起，`CMP EBX,0x2E`／`JGE` 是有號比較，與 `int i`、`i < 0x2E` 相符，跑 8 次（索引 0x26～0x2D，不會是 0 次）；`LEA EAX,[EBX+0xF]` 推入為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除；`TEST EAX,EAX`／`JNZ` 在回傳非 0（死亡）時跳回 `INC EBX`，回傳 0 時以 byte 寫 1 到 `any_alive` 再跳回，迴圈不提前結束，與 `== 0` 條件相同；檢查的 runtime_char 陣列索引是 0x35～0x3C（8 名精靈） |
| 00020991-000209c7 | src/field/chpost.c:382-386 | 行為相同 | `MOVZX EAX,byte [ESP]`／`TEST EAX,EAX`／`JNZ 0x209CA` 是 uint8 的 `== 0`，只比零；成立時以 dword 寫 `data_fd2_battle_end_code`（0x53ECC，宣告為 uint32）立即數 1（`BATTLE_END_DEFEAT`），之後才呼叫對話，順序與 src/ 相同；`fd2_display_dialog_scene`（0x15F84）的 9 個 cdecl 參數由右往左推入：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、0xA（頁 10）、`data_fd2_current_chapter_text_ptr`（0x53A79 的 dword 值），`ADD ESP,0x24` 清除 9 個參數，回傳值不用 |
| 000209ca-000209e4 | src/field/chpost.c:388-390 | 行為相同 | 推入 0 呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；`TEST EAX,EAX`／`JNZ 0x209E6` 在回傳非 0 時直接跳到寫入，是 `\|\|` 左項成立時的短路；否則推入 0x34 再呼叫，`TEST EAX,EAX`／`JZ 0x209F0` 在回傳 0 時跳過寫入，與 `!= 0` 相同；0 是索爾、0x34 是謝多的 runtime_char 陣列索引 |
| 000209e6 | src/field/chpost.c:391 | 行為相同 | 兩條路徑（0x209D6 跳入、0x209E4 不跳）都到這裡：以 dword 寫 `data_fd2_battle_end_code` 立即數 1（`BATTLE_END_DEFEAT`），寫前不讀原值 |
| 000209f0 | src/field/chpost.c:394 | 行為相同 | 以 byte 把 `any_alive` 重設為 0；兩條進入路徑（0x209E4 跳入、0x209E6 落下）的 ESP 都是入口 −8，[ESP] 是同一個變數 |
| 000209f4-00020a15 | src/field/chpost.c:395-400 | 行為相同 | for 迴圈：EBX 從 0x15 起，`CMP EBX,0x25`／`JGE` 有號比較，跑 16 次；`LEA EAX,[EBX+0xF]` 推入呼叫 `fd2_check_char_is_dead`，`ADD ESP,0x4` 清除；回傳 0 時以 byte 寫 1 到 `any_alive`，迴圈不提前結束；檢查的索引是 0x24～0x33 |
| 00020a17-00020a38 | src/field/chpost.c:401-406 | 行為相同 | 第二個迴圈結束後接著執行，`any_alive` 不重設，與 src/ 兩個迴圈共用一個旗標相同；EBX 從 0x2E 起，`CMP EBX,0x44`／`JGE` 有號比較，跑 22 次；同樣以 `LEA EAX,[EBX+0xF]` 推入呼叫、`ADD ESP,0x4` 清除，回傳 0 時寫 1；檢查的索引是 0x3D～0x52 |
| 00020a3a-00020a42 | src/field/chpost.c:407-409 | 行為相同 | `MOVZX EAX,byte [ESP]`／`TEST EAX,EAX`／`JNZ 0x20A4C` 是 uint8 的 `== 0`；成立時以 dword 寫 `data_fd2_battle_end_code` 立即數 2（`BATTLE_END_VICTORY`），在前兩次寫入之後，所以同一次呼叫兩者都成立時留下 2 |
| 00020a4c-00020a50 | src/field/chpost.c:410 | 行為相同 | `ADD ESP,0x4` 釋放區域變數、`POP EBX` 還原、一般 `RET` 不清除參數，與 cdecl 相同 |
