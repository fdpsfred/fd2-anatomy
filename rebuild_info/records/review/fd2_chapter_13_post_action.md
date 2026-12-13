# fd2_chapter_13_post_action

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00020765-0002076a | src/field/chpost.c:129-130 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 1 個參數 event_arg，本體不讀它（src/ 以 `(void)event_arg` 表示），沒有回傳值 |
| 0002076f-00020773 | src/field/chpost.c:131-138 | 行為相同 | `PUSH EBX` 保存迴圈索引 i 所用的暫存器；`SUB ESP,0x4` 配置 `any_elf_alive`，`MOV byte ptr [ESP],0x0` 以 byte 寫入初值 0，與 src/ 的 `uint8` 區域變數及其在呼叫前的指定相同 |
| 00020777 | src/field/chpost.c:140 | 行為相同 | 無參數呼叫 `fd2_check_battle_end_condition`（0x205BE），不使用回傳值 |
| 0002077c-0002079a | src/field/chpost.c:142-147 | 行為相同 | `XOR EBX,EBX` 起、`CMP EBX,0xc`／`JGE`（有號、不含）結束、`INC EBX` 遞增，i 從 0 到 0xB 共 12 圈，與 `for (i = 0; i < 0xC; i++)` 相同，i 是 int；每圈 `LEA EAX,[EBX+0xf]`／`PUSH EAX` 以 i + 0xF 為唯一的 cdecl 參數呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除；回傳非 0 時 `JNZ` 回到遞增，回傳 0（存活）時 `MOV byte ptr [ESP],0x1` 設旗標後 `JMP` 回到遞增，迴圈不提前結束，與 src/ 的 `== 0` 條件與指定相同 |
| 0002079c-000207a2 | src/field/chpost.c:149 | 行為相同 | `MOVZX EAX,byte ptr [ESP]`／`TEST EAX,EAX`／`JNZ 0x207D5`：旗標以 byte 讀回、零擴展後比零，非 0 時跳過第一個敗北條件，與 `uint8` 變數的 `any_elf_alive == 0` 相同（只比零，沒有號性之分） |
| 000207a4 | src/field/chpost.c:150 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），宣告為 uint32，寬度相同；寫前不讀原值，覆蓋 `fd2_check_battle_end_condition` 寫入的結束碼 |
| 000207ae-000207d2 | src/field/chpost.c:151-152 | 行為相同 | 由右至左推入 9 個 cdecl 參數：1（眨眼旗標）、0x13（`DIALOG_LINE_HEIGHT`）、0x4A（`DIALOG_TEXT_BG_COLOR`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140（`SCREEN_PITCH`）、0xA0000（`SCREEN_BASE`）、段落編號 0xA（src/ 的 10），最後推入 `data_fd2_current_chapter_text_ptr`（0x53A79）的值，呼叫 `fd2_display_dialog_scene`（0x15F84），`ADD ESP,0x24` 清除 9 個參數，與 src/ 的引數順序與值相同，不使用回傳值 |
| 000207d5-000207ea | src/field/chpost.c:155-156 | 行為相同 | `CMP dword ptr [0x53BEF],0x5`／`JLE 0x2081D`：`data_fd2_battle_turn_counter` 宣告為 int32，有號比較，回合數 ≤ 5 時不呼叫 callee 直接到結尾，與 `&&` 左側 `> 5` 的有號比較及短路相同；否則推入 0x3B 呼叫 `fd2_check_char_is_dead`（0x3453E），`ADD ESP,0x4` 清除，`TEST EAX,EAX`／`JZ 0x2081D` 在回傳 0 時跳到結尾，與 `!= 0` 相同 |
| 000207ec | src/field/chpost.c:157 | 行為相同 | 以 dword 寫入 `data_fd2_battle_end_code`（0x53ECC）立即數 1（`BATTLE_END_DEFEAT`），與 0x207A4 相同；兩個條件互不排除，兩者都成立時兩次寫入與兩次對話都會發生，與 src/ 兩個獨立的 `if` 相同 |
| 000207f6-0002081a | src/field/chpost.c:158-159 | 行為相同 | 與 0x207AE-0x207D2 相同的 9 個參數與呼叫，只有段落編號是 2；`ADD ESP,0x24` 清除 |
| 0002081d-00020821 | src/field/chpost.c:161 | 行為相同 | `ADD ESP,0x4` 釋放旗標的空間、`POP EBX` 還原、一般 `RET` 不清除參數，與 cdecl 相同 |
