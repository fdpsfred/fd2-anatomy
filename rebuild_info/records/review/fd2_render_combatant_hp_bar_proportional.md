# fd2_render_combatant_hp_bar_proportional

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001e7f6-0001e805 | src/gfx/rndscene.c:910-918 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX，沒有堆疊框架。cdecl 堆疊參數：`MOV EBX,[ESP+0x14]` 載入入口 +0x10 的 `panel_pos_ptr`（整個函式留在 EBX），`MOV EDX,[ESP+0x10]` 載入入口 +0xC 的 `char_idx`（uint32，整個 dword）。重建版的探測量與指令相同 |
| 0001e809-0001e819 | src/gfx/rndscene.c:919 | 行為相同 | `char_idx` 乘 0x50（`MOV EAX,EDX`、`SHL EAX,2`、`ADD EAX,EDX`、`SHL EAX,4`，`sizeof(runtime_char)` 的乘法分解）後加上 `[0x53A45]`（fixup 指向 data_fd2_battle_runtime_char_array_ptr，dword），得 `pchar = &data_fd2_battle_runtime_char_array_ptr[char_idx]`；無號 32 位元運算，沒有邊界檢查。重建版相同 |
| 0001e81b-0001e825 | src/gfx/rndscene.c:920-922 | 行為相同 | `MOVZX EDX,word [EAX+0x40]` 讀 `hp_current`、`MOVZX ECX,word [EAX+0x42]` 讀 `hp_max`（兩者 uint16 零擴展；後者在測試前就讀，沒有副作用）。`TEST EDX,EDX`／`JLE 0x1E854` 是有號 ≤ 0，零擴展的值只有 0 會成立，等於 src/ 的 `hp_current == 0`；成立時跳到 `POP EBX`／`RET`，不呼叫 callee。重建版相同 |
| 0001e827-0001e831 | src/gfx/rndscene.c:924-926 | 行為相同 | `IMUL EDX,EDX,0x45` 是 `(int32)hp_current * (HP_BAR_FULL_SEGMENTS - 1)`（0x45，乘法的 enum 運算式不必轉型）；`MOV EAX,EDX`、`SAR EDX,0x1F`、`IDIV ECX` 是 int32 除以 `(int32)hp_max` 的有號除法（被除數最大 0xFFFF×0x45，不會溢位；`hp_max` 為 0 時兩邊同樣 #DE），`INC EAX` 是 `+ 1`，結果 `filled_segments` 在 EAX。`panel_pos` 的指定只是型別轉換，不產生指令。重建版相同 |
| 0001e832-0001e84b | src/gfx/rndscene.c:928-929 | 行為相同 | 由右而左推入引數：`PUSH EAX` 是 `(uint32)filled_segments`，`PUSH [ESP+0x10]` 是入口 +8 的 `stride`；`MOV EAX,[EBX+4]` 讀 `panel_pos->y`（int32），`ADD EAX,6` 是 `+ COMBAT_PANEL_HP_BAR_Y`，`IMUL EAX,[ESP+0x14]` 乘入口 +8 的 `(int32)stride`（32 位元乘積，有號無號低 32 位元相同），`ADD EAX,[ESP+0x10]` 加入口 +4 的 `dst_origin`，`ADD EAX,[EBX]` 加 `panel_pos->x`，`ADD EAX,7` 加 `COMBAT_PANEL_HP_BAR_X`，`PUSH EAX` 推入 `bar_addr`。加法都是 32 位元環繞，順序不影響結果。重建版相同 |
| 0001e84c-0001e855 | src/gfx/rndscene.c:931-932 | 行為相同 | `CALL 0x1E739` 呼叫 fd2_render_combat_hp_bar_segments（cdecl 3 個 dword 參數：`bar_addr`、`stride`、`filled_segments`），`ADD ESP,0xC` 由呼叫者清除，回傳值不用；`POP EBX`、`RET`（不帶 byte 數），沒有回傳值，沒有全域寫入。重建版相同 |
