# fd2_execute_reactivate_spell_id_25

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022c04-00022c15 | src/spell/spelleff.c:988-994 | 行為相同 | 編譯器序言 `PUSH 0x20` 加 `CALL __CHK`（0x36CD7）是堆疊探測；保存 EBX、ESI、EDI，沒有區域堆疊槽。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，以不帶位元組數的 `RET` 返回，與原型 `void fd2_execute_reactivate_spell_id_25(int, int, uint8 *)` 相符；唯一的進入點是法術處理函式表第 `SPELL_REACTIVATE` 項（0x51D65 的資料 xref），表項型別 `void (*)(uint32, uint32, uint8 *)` 同樣是三個 dword。`[ESP+0x14]` 的目標數放進 EDI、`[ESP+0x18]` 的陣列位址放進 ESI；重建版兩者對調（ESI 放目標數、EDI 放陣列位址），只是暫存器配置，讀的參數相同 |
| 00022c19-00022c2e | src/spell/spelleff.c:996-997 | 行為相同 | `MOV dword [0x53EC4],0` 是 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0`（fixup 指向該全域，32 位元寫入）；推入 0x19（`SPELL_REACTIVATE`）與入口 +4 的施法者索引（推一次後 `[ESP+0x14]` 即入口 +4），呼叫 0x1CA89 fd2_deduct_caster_mp（cdecl 兩個 uint32），`ADD ESP,8` 清除 |
| 00022c31-00022c3e | src/spell/spelleff.c:998-1000 | 行為相同 | 由右至左推入陣列位址、目標數、0x19（`SPELL_REACTIVATE`）、入口 +4 的施法者索引（推三次後 `[ESP+0x1C]` 即入口 +4），呼叫 0x1C4CC fd2_animate_spell_impact_per_target（cdecl 四個 uint32），`ADD ESP,0x10` 清除 |
| 00022c41-00022c4e | src/spell/spelleff.c:1001-1003 | 行為相同 | 同一組四個值推給 0x1C2DA fd2_animate_status_effect_overlay_flicker，`ADD ESP,0x10` 清除 |
| 00022c51-00022c53 | src/spell/spelleff.c:1008 | 行為相同 | `XOR EBX,EBX` 是 `i = 0`，`JMP` 先到 0x22C5F 的條件判斷，目標數 ≤ 0 時迴圈零次 |
| 00022c55-00022c5b | src/spell/spelleff.c:1020-1021 | 行為相同 | 未行動的分支（0x22C7D 的 `JZ` 跳來）：推入 ECX（0x22C63 零擴展的目標索引，中間沒有改寫）呼叫 0x1E1DC fd2_show_miss_indicator（cdecl 一個參數），`ADD ESP,4` 清除；不寫任何欄位、不加經驗值。原版把這個分支放在迴圈遞增之前、條件跳躍跳去的位置，src/ 把它寫在 `else`（`original_compiler.md` 的 `if`／`else` 區塊順序列），重建版的區塊順序與跳躍方向與原版相同 |
| 00022c5e-00022c61 | src/spell/spelleff.c:1008 | 行為相同 | `INC EBX` 是 `i++`；`CMP EBX,EDI`（目標數）加 `JGE`，有號比較，對應 `int` 的 `i < target_count`：目標數 ≥ 0x80000000 時當負數、迴圈零次 |
| 00022c63-00022c77 | src/spell/spelleff.c:1009-1010 | 行為相同 | `MOVZX ECX,byte [ESI+EBX]` 讀第 i 個目標索引並零擴展（src/ 的 `uint32 target_idx`；寫成 `uint8` 區域變數會變成 `MOV AL`／`MOVZX ECX,AL`）；×0x50（`sizeof(runtime_char)`）後加上 `[0x53A45]` `data_fd2_battle_runtime_char_array_ptr` 得 `target`（EAX）。原版是 `MOV EAX,ECX`、`SHL EAX,2`、`LEA EDX,[ECX+EAX]`、`SHL EDX,4`、`MOV EAX,[指標]`、`ADD EAX,EDX`，重建版是 `MOV EAX,ECX`、`SHL EAX,2`、`ADD EAX,ECX`、`SHL EAX,4`、`MOV EDX,[指標]`、`ADD EAX,EDX`：條數相同，只差乘積放在哪個暫存器，算出的位址相同。試過而不能消除這個差別與上一段 ESI／EDI 對調的寫法：索引區域變數宣告成 `int`、`uint32`、`uint8`（`uint8` 時參數暫存器與原版相同，但讀索引多一條 `MOV AL`）、宣告順序、不用索引區域變數（直接以 `target_idx_array[i]` 索引）、`ptr + target_idx` 的指標相加、未行動分支寫成 `continue` |
| 00022c79-00022c7d | src/spell/spelleff.c:1011 | 行為相同 | `TEST byte [EAX+5],0x80`：`runtime_char.flags`（+0x05，uint8）的 `CHARFLAG_ACTED` 位元；src/ 寫成 `(int)CHARFLAG_ACTED` 才產生 `TEST byte [mem], imm`（不轉型時是 `MOVZX` 加 `TEST r8`）。為 0 時 `JZ 0x22C55` 走未行動分支 |
| 00022c7f-00022c95 | src/spell/spelleff.c:1012-1017 | 行為相同 | `AND byte [EAX+5],0x7F` 是 `flags &= ~CHARFLAG_ACTED`（byte 讀改寫，其他位元保留）；`MOVZX EDX,byte [EAX+0x21]` 讀 `level` 零擴展成 `xp_level`；`MOVZX EAX,byte [EAX+0x20]` 讀 `job_id`，`CMP 8`／`JLE` 與 `CMP 0x19`／`JGE` 都是有號比較，對應 `job_id > (int)JOB_BASIC_LAST && job_id < (int)JOB_ADVANCED_END`（uint8 提升後的值 0～0xFF，有號與無號結果相同）；成立時 `ADD EDX,0x1E`（`ADVANCED_JOB_LEVEL_BONUS`） |
| 00022c98-00022ca1 | src/spell/spelleff.c:1018-1019 | 行為相同 | `SHL EDX,3` 是 `xp_level * 8`，`ADD dword [0x53EC8],EDX` 加到 `data_fd2_battle_pending_xp_credit`（32 位元讀改寫、環繞，沒有上限）；`JMP 0x22C5E` 回到 `i++`。這個分支不抽亂數 |
| 00022ca3-00022caa | src/spell/spelleff.c:1025 | 行為相同 | 迴圈結束：`PUSH 0` 呼叫 0x11CAC fd2_composite_battle_frame（`skip_palette_cycle` = 0），`ADD ESP,4` 清除 |
| 00022cad-00022cbe | src/spell/spelleff.c:1026-1029 | 行為相同 | `CMP dword [0x53EC4],0`／`JZ` 在 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx` 為 0 時略過，否則呼叫 0x1DF58 fd2_animate_spell_projectile_paths（無參數）；POP EDI/ESI/EBX、不帶位元組數的 `RET`，不設定 EAX，對應 void 回傳 |
