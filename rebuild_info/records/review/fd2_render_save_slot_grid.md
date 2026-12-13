# fd2_render_save_slot_grid

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00030437-00030447 | src/gfx/rndmenu.c:619-629 | 行為相同 | `PUSH 0x38`／`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有配置堆疊區域。`XOR EBX,EBX` 是 `slot_iter = 0`，`JMP 0x304C9` 先做迴圈條件。三個參數都在堆疊（cdecl，呼叫者清除），重建版同樣以 [ESP+0x14]／[ESP+0x18]／[ESP+0x1C] 讀取 |
| 0003044c-0003044c | src/gfx/rndmenu.c:633-637 | 行為相同 | `slot_iter != highlight_slot` 時 `MOV EDI,0xCD`（`DIALOG_TEXT_FILL_COLOR`）。`fill_color` 是 uint32，重建版同樣整個 32 位元載入 EDI、之後以 `PUSH EDI` 傳出，沒有截成 byte |
| 00030451-00030457 | src/gfx/rndmenu.c:638-639 | 行為相同 | `IMUL EAX,EBX,0x13` 是 `slot_row_off = slot_iter * 0x13`；`LEA EDX,[EBX+1]`、`MOV [0x53AE1],EDX` 寫 `data_fd2_dialog_last_action_value_param = slot_iter + 1`，第 0x225 頁以 `DIALOG_OP_EMBED_NUMBER` 把它印成 1 起算的 slot 編號。乘法先於寫入是原版的順序，src/ 以先寫 `slot_row_off` 的敘述重現，重建版同為 IMUL、LEA EDX、MOV。這是唯一的全域寫入 |
| 0003045d-00030492 | src/gfx/rndmenu.c:641-646 | 行為相同 | 由右至左推入 0（眨眼旗標）、0（行高）、`DIALOG_TEXT_BG_NONE`、`DIALOG_TEXT_SHADOW_COLOR`（0x4C）、EDI、`SCREEN_PITCH`；之後才算 `row_pos` = 第 2 個參數 + (`slot_row_off` + 0x77) × 0x140（×5 再 SHL 6），存在 EBP，推入 `row_pos + 0xA`、`GAME_TEXT_SAVE_SLOT_NUMBER`（0x225）與 `[0x53A7D]`（`data_fd2_all_game_text_ptr`），`CALL 0x15F84`（`fd2_display_dialog_scene`，cdecl 9 個參數）後 `ADD ESP,0x24`。src/ 把 `row_pos` 的賦值寫在引數中，重建版的推入順序與算式和原版逐條相同；列號運算是無號乘加，slot_iter 只有 0～3，不溢位 |
| 00030495-000304a1 | src/gfx/rndmenu.c:648-649 | 行為相同 | `MOVZX EAX,byte [ESI+0xA00]` 讀 `slot->chapter_id`（無號擴展的 u8），`CMP EAX,0xFF`／`JNZ 0x30503`：等於 `SAVE_SLOT_EMPTY` 時走空 slot。相等比較，號性不影響 |
| 000304a3-000304c5 | src/gfx/rndmenu.c:650-652 | 行為相同 | 空 slot：推入同樣的 6 個尾端參數，`ADD EBP,0x58` 後推入 `row_pos + 0x58` 與 `GAME_TEXT_NO_SAVE_RECORD`（0x202，「〈無儲存記錄〉」），0x304BA 推入文字資源、`CALL fd2_display_dialog_scene`、`ADD ESP,0x24`。0x304BA 起的三條也是章節路徑地名呼叫的共用尾端（0x3054B JMP 進來）；重建版的兩個呼叫同樣被編譯器合併成一份尾端 |
| 000304c8-000304cc | src/gfx/rndmenu.c:629 | 行為相同 | `INC EBX`、`CMP EBX,4`／`JGE`：`(int32)slot_iter < (int)SAVE_SLOT_COUNT` 的有號比較，迴圈跑 4 次，不會是 0 次。結束時 JGE 到 fd2_run_buy_item_menu 本體內的共用尾段 0x2F4C1（POP EBP、EDI、ESI、EBX、RET）；那個函式在別的檔，重建版跳到同檔前一個函式的共用尾段，四個 POP 與 RET 相同。回傳值 EAX 是最後一次呼叫的回傳值，函式是 void，呼叫者不讀 |
| 000304d2-000304ed | src/gfx/rndmenu.c:630-631 | 行為相同 | EAX = EBX×5×8，ESI = EAX，EAX×64 再加 ESI 得 `slot_iter * SAVE_SLOT_SIZE`（0xA28）；ESI = 第 3 個參數 + `SAVE_SLOT_AREA_OFFSET`（0x312B）+ 該值，是 `slot` 指標。src/ 的加法順序（緩衝區 + 位移 + slot 偏移）與原版的 ADD 順序一致，重建版逐條相同 |
| 000304ef-000304fe | src/gfx/rndmenu.c:633-637 | 行為相同 | `CMP EBX,[ESP+0x14]`／`JNZ 0x3044C`：與第 1 個參數做相等比較；相等時 `MOV EDI,0xC9`（`DIALOG_TEXT_SELECTED_FILL_COLOR`）、`JMP 0x30451` 跳過 0xCD 的載入 |
| 00030503-00030526 | src/gfx/rndmenu.c:654-657 | 行為相同 | 章節路徑：推入 6 個尾端參數、`LEA EDX,[EBP+0x28]` 推入 `row_pos + 0x28`；EAX 仍是 0x30495 讀出的章節 ID（CMP 不改 EAX），`ADD EAX,0x202` 推入 `chapter_id + GAME_TEXT_CHAPTER_TITLE_BASE`（章名頁），推入文字資源後呼叫、`ADD ESP,0x24` |
| 00030529-0003054b | src/gfx/rndmenu.c:658-664 | 行為相同 | 推入 6 個尾端參數，`ADD EBP,0x82` 推入 `row_pos + 0x82`；`MOVZX EAX,byte [ESI+0xA00]` 在呼叫之後重讀章節 byte（src/ 寫成 `slot->chapter_id` 而不重用 `chapter_id`，重建版同樣重讀），`ADD EAX,0x226` 推入 `chapter_id + GAME_TEXT_CHAPTER_SUBTITLE_BASE`（地名頁），`JMP 0x304BA` 共用推入文字資源、呼叫與清除堆疊的尾端，之後 `INC EBX` 進下一個 slot |
