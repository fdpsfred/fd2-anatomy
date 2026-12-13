# fd2_settings_menu_input_step

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000177fc-00017806 | src/ui_menu/menucfg.c:311-313 | 行為相同 | 編譯器序言 `PUSH 0x10`、`CALL __CHK`（0x36CD7）的堆疊探測，重建版同為 0x10；`PUSH EBX` 保存 EBX，沒有框架。兩個參數是 cdecl 堆疊參數（入口 +4 `sprite_groups`、+8 `disabled_flags`），五個呼叫者推入兩個 dword 後自己清堆疊，本函式以不帶位元組數的 `RET` 返回；`scancode` 放在 EAX，不佔堆疊 |
| 00017807-00017815 | src/ui_menu/menucfg.c:315-316 | 行為相同 | `MOV EBX,[ESP+0xC]`（PUSH EBX 後的入口 +8，`disabled_flags`）保存在 EBX 供之後讀旗標；由右而左推入 `disabled_flags`（EBX）與 `[ESP+0xC]`（兩次 PUSH 後的入口 +4，`sprite_groups`），`CALL 0x17898`（`fd2_wait_input_with_dialog_repaint`，cdecl 兩個 `uint32` 參數），`ADD ESP,0x8` 由呼叫者清除；兩個指標原樣傳入，`(uint32)` 轉型不產生指令。回傳 EAX 是掃描碼（`enum bios_scancode`，callee 已把 Delete 併入 Esc、Insert 與數字鍵盤 Enter 併入 Enter） |
| 00017818-00017823 | src/ui_menu/menucfg.c:318-320 | 行為相同 | `CMP EAX,0x1`（`SCANCODE_ESC`）／`JNZ 0x17824` 只比相等，號性不影響；相等時 `MOV EAX,0xFFFFFFFF`（`MENU_SELECT_CANCELLED`，−1）、`POP EBX`、`RET` |
| 00017824-00017834 | src/ui_menu/menucfg.c:321-323 | 行為相同 | `CMP EAX,0x39`（`SCANCODE_SPACE`）／`JZ 0x1782E`，否則 `CMP EAX,0x1C`（`SCANCODE_ENTER`）／`JNZ 0x17835`：`\|\|` 的短路順序與 src/ 相同，都只比相等；任一成立時 `MOV EAX,0x1`（`MENU_SELECT_CONFIRMED`）、`POP EBX`、`RET`。確認時不寫游標，選中的槽是之前留在 `data_fd2_ui_menu_cursor_idx` 的值 |
| 00017835-0001784c | src/ui_menu/menucfg.c:325-328, 342-343 | 行為相同 | `CMP EAX,0x48`（`SCANCODE_UP`）／`JNZ 0x1784D`；`CMP dword [EBX],0x0` 讀 `disabled_flags[MENU_SLOT_UP]`（第 0 項，`int32`），非 0 時 `JNZ 0x17894` 跳到共用尾段回傳 0、不寫游標；為 0 時 `MOV dword [0x53C57],0x0` 把 `MENU_SLOT_UP` 寫進 `data_fd2_ui_menu_cursor_idx`（`int32`），`XOR EAX,EAX`（`MENU_SELECT_PENDING`）、`POP EBX`、`RET`。重建版同樣在每個分支各自回傳或跳到共用尾段，回傳值相同 |
| 0001784d-00017865 | src/ui_menu/menucfg.c:329-332, 342-343 | 行為相同 | `CMP EAX,0x50`（`SCANCODE_DOWN`）／`JNZ 0x17866`；`CMP dword [EBX+0xC],0x0` 讀 `disabled_flags[MENU_SLOT_DOWN]`（第 3 項），非 0 時跳到 0x17894；為 0 時 `MOV dword [0x53C57],0x3`（`MENU_SLOT_DOWN`）後回傳 0。比較順序是 ↑、↓、←、→，與 src/ 的 `else if` 順序相同；四個掃描碼互不相同，順序不影響結果 |
| 00017866-0001787e | src/ui_menu/menucfg.c:333-336, 342-343 | 行為相同 | `CMP EAX,0x4B`（`SCANCODE_LEFT`）／`JNZ 0x1787F`；`CMP dword [EBX+0x4],0x0` 讀 `disabled_flags[MENU_SLOT_LEFT]`（第 1 項），非 0 時跳到 0x17894；為 0 時 `MOV dword [0x53C57],0x1`（`MENU_SLOT_LEFT`）後回傳 0 |
| 0001787f-00017897 | src/ui_menu/menucfg.c:337-343 | 行為相同 | `CMP EAX,0x4D`（`SCANCODE_RIGHT`）／`JNZ 0x17894`（其他鍵直接到尾段）；`CMP dword [EBX+0x8],0x0` 讀 `disabled_flags[MENU_SLOT_RIGHT]`（第 2 項），非 0 時跳到 0x17894；為 0 時 `MOV dword [0x53C57],0x2`（`MENU_SLOT_RIGHT`）後落入尾段。尾段 `XOR EAX,EAX`（`MENU_SELECT_PENDING`）、`POP EBX`、`RET`。全域寫入只有游標一處，本體沒有 I/O 或亂數抽取；`sprite_groups` 只傳給 callee、本體不讀 |
