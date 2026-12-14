# fd2_spell_select_input_loop

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d51d-0001d52a | src/spell/spellsel.c:212-219 | 行為相同 | 編譯器序言 `PUSH 0x28`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生，src/ 沒有對應的敘述；`PUSH EBX`、`ESI`、`EDI` 保存 callee-saved 暫存器（watcom_abi.md），`SUB ESP,0xC` 配置 `spell_ids[12]`（[ESP]，每項 `uint8`），其餘區域變數都在暫存器 |
| 0001d52d-0001d541 | src/spell/spellsel.c:221-222 | 行為相同 | 由右往左推入 `SCREEN_BASE`（0xA0000）、`[0x53C57]`（`data_fd2_ui_menu_cursor_idx`，依原型轉成 `uint32`，32 位元原值推入）、`[ESP+0x24]`（推入 2 個 dword 後即入口 +4 的 `caster_idx`），`CALL fd2_draw_spell_selection_list`（0x1CEED）、`ADD ESP,0xC` 清除 3 個參數 |
| 0001d544-0001d558 | src/spell/spellsel.c:223 | 行為相同 | `caster_idx`（[ESP+0x1C]，入口 +4）載入 EBX；`SHL EAX,2`、`ADD EAX,EBX`、`SHL EAX,4` 得 ×0x50（`sizeof(runtime_char)`），加上 `[0x53A45]`（`data_fd2_battle_runtime_char_array_ptr`）得 `caster`，留在 ESI。32 位元乘以正常數與加法，號性無關 |
| 0001d55a-0001d564 | src/spell/spellsel.c:224 | 行為相同 | 推入 0（不寫輸出緩衝區、只計數）與 EBX 的 `caster_idx`，`CALL fd2_build_usable_spell_list`（0x1C269），回傳的已學法術數存進 EBX（`spell_count`，`int`），`ADD ESP,8` |
| 0001d567-0001d56e | src/spell/spellsel.c:225 | 行為相同 | 推入 0（不畫提示箭頭），`CALL fd2_wait_for_input_dialog_with_blink`（0x16C57）、`ADD ESP,4`；回傳的 `int` 掃描碼留在 EAX 直接比較，不截斷（callee 回傳 `uint8` 全域的值，0～0xFF） |
| 0001d571-0001d571 | src/spell/spellsel.c:235,243 | 行為相同 | `LEA EDI,[EBX−1]` 是兩處共用的 `spell_count - 1`，由編譯器提到第一個比較之前 |
| 0001d574-0001d577 | src/spell/spellsel.c:231 | 行為相同 | `CMP EAX,0x48`（`SCANCODE_UP`）／`JNZ` 跳到下一個掃描碼；等值比較，號性無關 |
| 0001d579-0001d59a | src/spell/spellsel.c:232-236 | 行為相同 | `CMP dword [0x53C57],0`／`JNZ 0x1D59F`：游標為 0 時落入繞回：推入播放次數 1、`COMMON_SFX_CURSOR_MOVE`（0）、`[0x53EEC]`（`data_fd2_audio_fdother_sfx_bank_buf_ptr`），`CALL fd2_play_sfx_with_handle`（0x25A96）、`ADD ESP,0xC`，`MOV [0x53C57],EDI` 寫入 `spell_count - 1`，`JMP 0x1D6C1` 到共用的 `XOR EAX,EAX` 回傳 `SPELL_SELECT_PENDING`。繞回寫在前面、各自 `return` 才是這個區塊順序 |
| 0001d59f-0001d5b9 | src/spell/spellsel.c:238-241 | 行為相同 | 游標不為 0：同一組參數播放音效，`XOR EAX,EAX`（`SPELL_SELECT_PENDING`）、`DEC dword [0x53C57]`，`JMP 0x16F04` 進入 fd2_scroll_portrait_dialog_text_up_one_line（0x16E24）本體末端的相同結尾（`ADD ESP,0xC`、POP EDI/ESI/EBX、RET）；重建版是自己相同內容的結尾 |
| 0001d5be-0001d5c1 | src/spell/spellsel.c:242 | 行為相同 | `CMP EAX,0x50`（`SCANCODE_DOWN`）／`JNZ` |
| 0001d5c3-0001d5e7 | src/spell/spellsel.c:243-247 | 行為相同 | `CMP EDI,[0x53C57]`／`JNZ 0x1D5EC`：游標等於 `spell_count - 1` 時播放音效、`MOV dword [0x53C57],0` 繞回第一格，`JMP 0x1D6C1` 回傳 `SPELL_SELECT_PENDING`；等值比較，號性無關 |
| 0001d5ec-0001d606 | src/spell/spellsel.c:249-252 | 行為相同 | 播放音效，`XOR EAX,EAX`、`INC dword [0x53C57]`，`JMP 0x16F04` 共用結尾 |
| 0001d60b-0001d60e | src/spell/spellsel.c:253 | 行為相同 | `CMP EAX,0x4B`（`SCANCODE_LEFT`）／`JNZ` |
| 0001d610-0001d638 | src/spell/spellsel.c:254-259 | 行為相同 | `CMP dword [0x53C57],4`／`JL 0x1D6C1`：`int32` 全域與 4 的有號比較，`>= 4` 編成 `CMP 4`／`JL`（original_compiler.md 的 `x >= N` 一列）；小於 4 時跳到共用的回傳 0。否則播放音效、`XOR EAX,EAX`、`SUB dword [0x53C57],4`、`JMP 0x16F04` |
| 0001d63d-0001d640 | src/spell/spellsel.c:260 | 行為相同 | `CMP EAX,0x4D`（`SCANCODE_RIGHT`）／`JNZ` |
| 0001d642-0001d66c | src/spell/spellsel.c:261-266 | 行為相同 | `SUB EBX,4` 得 `spell_count - 4`，`CMP EBX,[0x53C57]`／`JLE 0x1D6C1`：兩邊都是 `int`，有號比較，`spell_count - 4` 不大於游標時不移動、回傳 0。否則播放音效、`XOR EAX,EAX`、`ADD dword [0x53C57],4`、`JMP 0x16F04` |
| 0001d671-0001d679 | src/spell/spellsel.c:267 | 行為相同 | `CMP EAX,0x1C`（`SCANCODE_ENTER`）／`JZ 0x1D67B`，`CMP EAX,0x39`（`SCANCODE_SPACE`）／`JNZ 0x1D6B2`：`\|\|` 的短路，兩個等值比較 |
| 0001d67b-0001d687 | src/spell/spellsel.c:268 | 行為相同 | `MOV EAX,ESP`／`PUSH EAX` 推入 `spell_ids` 的位址，`PUSH [ESP+0x20]`（推入 1 個 dword 後即入口 +4 的 `caster_idx`），`CALL fd2_build_usable_spell_list`、`ADD ESP,8`，回傳值不用。callee 寫入的筆數不受限，陣列只有 12 byte，重建版的框架配置相同 |
| 0001d68a-0001d68a | src/spell/spellsel.c:271 | 行為相同 | `MOVZX ESI,word [ESI+0x44]`：`caster->mp_current`（`uint16`）零擴展存進 `caster_mp`（`int`），在呼叫 fd2_get_spell_effect_entry 之前讀，覆蓋 `caster` 指標 |
| 0001d68e-0001d69d | src/spell/spellsel.c:272-273 | 行為相同 | `MOV EAX,[0x53C57]`、`MOVZX EAX,byte [ESP+EAX]` 以游標讀 `spell_ids` 的一項（零擴展，沒有範圍檢查）推入，`CALL fd2_get_spell_effect_entry`（0x4E516）、`ADD ESP,4`，回傳的項目位址在 EAX 即 `effect` |
| 0001d6a0-0001d6ad | src/spell/spellsel.c:274-276 | 行為相同 | `MOVZX EAX,byte [EAX+5]`（`effect->mp_cost`，零擴展）、`CMP ESI,EAX`／`JL 0x1D6C1`：兩個 `int` 的有號比較，MP 小於消耗時回傳 0；否則 `MOV EAX,1`（`SPELL_SELECT_CONFIRMED`）、`JMP 0x16F04` |
| 0001d6b2-0001d6bc | src/spell/spellsel.c:277-279 | 行為相同 | `CMP EAX,1`（`SCANCODE_ESC`）／`JNZ 0x1D6C1`；相等時 `MOV EAX,0xFFFFFFFF`（`SPELL_SELECT_CANCELLED`）、`JMP 0x16F04` |
| 0001d6c1-0001d6c3 | src/spell/spellsel.c:281-282 | 行為相同 | 其餘掃描碼、←→不能移動、MP 不足與兩個繞回的共用終點：`XOR EAX,EAX`（`SPELL_SELECT_PENDING`）、`JMP 0x16F04` 共用結尾 |
