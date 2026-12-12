# fd2_render_full_char_stat_panel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00017fc0-00017fce | src/gfx/rndstat.c:182-191 | 行為相同 | 入口 `PUSH 0x40`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,8`（HP 與 MP 現值兩個 dword）。cdecl、兩個堆疊參數在入口 +4（單位索引）、+8（目的緩衝區），呼叫者清除 |
| 00017fd1-00017fe9 | src/gfx/rndstat.c:193 | 行為相同 | 第 2 個參數放 EDI；第 1 個參數 ×0x50 加 `[0x53a45]` `data_fd2_battle_runtime_char_array_ptr` 放 EBX |
| 00017feb-00017ffe | src/gfx/rndstat.c:195-198 | 行為相同 | 四條 `MOVSX r32,word`：+0x40 `hp_current` 存 `[ESP+4]`、+0x42 `hp_max` 放 ESI、+0x44 `mp_current` 存 `[ESP]`、+0x46 `mp_max` 放 EBP；有號延伸，src/ 的 `(int16)` 轉型相同 |
| 00018002-0001801a | src/gfx/rndstat.c:200-201 | 行為相同 | 推入 ESI（HP 上限）、HP 現值、0x17（`UI_SPRITE_HP_BAR_START`）、0x140、EDI + 0x2A06 呼叫 fd2_render_hp_or_mp_bar_proportional（0x18795，cdecl 五個參數） |
| 0001801d-00018035 | src/gfx/rndstat.c:202-203 | 行為相同 | 推入 EBP（MP 上限）、MP 現值、0x1A（`UI_SPRITE_MP_BAR_START`）、0x140、EDI + 0x41C6 呼叫同一個函式 |
| 00018038-00018050 | src/gfx/rndstat.c:206-207 | 行為相同 | 推入 3、ESI、HP 現值、0x140、EDI + 0x344B 呼叫 fd2_render_number_white_when_full（0x1875D，cdecl 五個參數） |
| 00018053-00018068 | src/gfx/rndstat.c:208-209 | 行為相同 | 推入 3、ESI、ESI（上限與自己比）、0x140、EDI + 0x3465 |
| 0001806b-00018083 | src/gfx/rndstat.c:210-211 | 行為相同 | 推入 3、EBP、MP 現值、0x140、EDI + 0x4ACB |
| 00018086-0001809b | src/gfx/rndstat.c:212-213 | 行為相同 | 推入 3、EBP、EBP、0x140、EDI + 0x4AE5 |
| 0001809e-000180b8 | src/gfx/rndstat.c:215-216 | 行為相同 | 推入 2、0x2A（`UI_SPRITE_DIGITS_GREEN`）、`MOVZX EAX,byte [EBX+0x21]`（`level`，零延伸）、0x140、EDI + 0x29DD 呼叫 fd2_render_decimal_number_to_buffer（0x187D6，cdecl 五個參數） |
| 000180bb-000180d5 | src/gfx/rndstat.c:217-218 | 行為相同 | 同上，`byte [EBX+0x3C]`（`exp`），EDI + 0x379D |
| 000180d8-000180f2 | src/gfx/rndstat.c:219-220 | 行為相同 | 同上，`byte [EBX+0x3B]`（`move_range`），EDI + 0x455D |
| 000180f5-0001811f | src/gfx/rndstat.c:223-225 | 行為相同 | `MOVZX EAX,byte [EBX+0x22]`（`status_turns[STATUS_AP_UP]`）、`TEST EAX,EAX`、`JNE`：是 0 時 `MOV AL,0x2a`，否則 `MOV AL,0x77`（`UI_SPRITE_DIGITS_YELLOW`）；顏色在 AL 產生，推入 3 之後才 `MOVZX EAX,AL` 推入，src/ 的 `uint8 digits`（數字精靈組的第一張）相同。`MOVSX EAX,word [EBX+0x48]`（`ap`，有號延伸）、0x140、EDI + 0x545D，呼叫 fd2_render_decimal_number_to_buffer |
| 00018122-0001814c | src/gfx/rndstat.c:226-228 | 行為相同 | 同上：`byte [EBX+0x23]`（`status_turns[STATUS_DP_UP]`）、`MOVSX EAX,word [EBX+0x4A]`（`dp`）、EDI + 0x635D |
| 0001814f-00018169 | src/gfx/rndstat.c:230-231 | 行為相同 | 推入 3、0x2A、`MOVSX EAX,word [EBX+0x3E]`（`base_dx`，int16）、0x140、EDI + 0x4535 |
| 0001816c-00018196 | src/gfx/rndstat.c:234-236 | 行為相同 | `byte [EBX+0x24]`（`status_turns[STATUS_DX_UP]`）是 0 時 AL = 0x2A，否則 0x77；`MOVZX ESI,AL` 後推入 ESI（之後的呼叫沿用）；`MOVSX EAX,word [EBX+0x4C]`（`hit`）、EDI + 0x5435 |
| 00018199-000181b2 | src/gfx/rndstat.c:237-238 | 行為相同 | 推入 3、ESI（同一個顏色）、`MOVSX EAX,word [EBX+0x4E]`（`evade`）、0x140、EDI + 0x6335 |
| 000181b5-000181df | src/gfx/rndstat.c:241-243 | 行為相同 | 推入 0、0、0（`DIALOG_TEXT_BG_NONE`）、0x4C（`DIALOG_TEXT_SHADOW_COLOR`）、0xCD（`DIALOG_TEXT_FILL_COLOR`）、0x140、EDI + 0x10A3、`MOVZX EAX,byte [EBX+8]`／`INC EAX`（`char_id` + 1）、`[0x53a7d]` `data_fd2_all_game_text_ptr` 呼叫 fd2_display_dialog_scene（0x15F84，cdecl 九個參數）；回傳值不用 |
| 000181e2-00018210 | src/gfx/rndstat.c:244-247 | 行為相同 | 同上，頁碼是 `byte [EBX+0x1F]`（`race_id`）+ 0x8C（`GAME_TEXT_RACE_NAME_BASE`），EDI + 0x1113 |
| 00018213-00018241 | src/gfx/rndstat.c:248-250 | 行為相同 | 同上，頁碼是 `byte [EBX+0x20]`（`job_id`）+ 0x96（`GAME_TEXT_JOB_NAME_BASE`），EDI + 0x113B |
| 00018244-0001826e | src/gfx/rndstat.c:252-257 | 行為相同 | `MOV ESI,0x35`（`UI_SPRITE_TEAM_FLAG_ALLY`）；`MOVZX EAX,byte [EBX+6]`（`team`）、`TEST EAX,EAX`、`JNE`：是 0（`TEAM_ENEMY`）時 `MOV ESI,0x36`；推入 ESI、`[0x53a81]` `data_fd2_ui_anim_sprite_sheet_ptr`、0x140、EDI + 0x25E5 呼叫 fd2_blit_sheet_sprite_at_offset（0x1685C，cdecl 四個參數）。重建版把旗標放 EAX、隊伍放 EDX，條數相同 |
| 00018271-000182ab | src/gfx/rndstat.c:260-268 | 行為相同 | `XOR ESI,ESI` 後先到測試：`CMP ESI,3`、`JGE 0x10B46`（有號，3 次）；本體 `MOVZX EAX,byte [ESI+EBX+0x25]`（`status_turns[i + STATUS_POISON]`，+0x25～+0x27 都在 `status_turns` 的 6 項內）、`TEST`、`JE` 到遞增；不是 0 時推入 ESI + 0x37（`UI_SPRITE_STATUS_ICON_FIRST`）、精靈表、0x140、`IMUL EDX,ESI,0x23` 加 EDI + 0x55C2，呼叫 fd2_blit_sheet_sprite_at_offset 後 `JMP` 回遞增。迴圈結束跳到 0x10B46：另一個函式本體內相同的結尾（`ADD ESP,8`、`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`），重建版是自己的同一組指令 |
