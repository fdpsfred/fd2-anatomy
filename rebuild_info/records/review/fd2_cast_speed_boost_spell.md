# fd2_cast_speed_boost_spell

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022997-000229a5 | src/spell/spelleff.c:926-932 | 行為相同 | 編譯器序言 `PUSH 0x28` 加 `CALL __CHK`（0x36CD7）是堆疊探測；保存 EBX、ESI、EDI、EBP，`SUB ESP,4` 配置唯一的區域槽（入口 −0x14，`xp_level`）。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_speed_boost_spell(uint32, uint32, uint32)` 相符；三個呼叫者（0x20E65、0x2298E、0x28643）都推三個 dword，返回後以 `ADD ESP,0xC` 自己清堆疊（0x20E65 經 `JMP 0x21043` 的共用清除） |
| 000229a8-000229bb | src/spell/spelleff.c:934-935 | 行為相同 | 由右至左推入入口 +0xC 的目標索引陣列位址、入口 +8 的目標數、立即數 0x13（`SPELL_HASTE`）、入口 +4 的施法者索引（每推一次 ESP 減 4，所以 `[ESP+0x20]`、`[ESP+0x20]`、`[ESP+0x24]` 依序取到 +0xC、+8、+4），呼叫 0x1C4CC fd2_animate_spell_impact_per_target（cdecl 四個 uint32），`ADD ESP,0x10` 清除。參數順序與型別和 anim.h 的原型相符 |
| 000229be-000229d1 | src/spell/spelleff.c:936-937 | 行為相同 | 同一組四個值（0x13 仍是 `SPELL_HASTE`）推給 0x1C2DA fd2_animate_status_effect_overlay_flicker，`ADD ESP,0x10` 清除 |
| 000229d4-000229d6 | src/spell/spelleff.c:939 | 行為相同 | `XOR EBP,EBP` 是 `i = 0`，`JMP` 先到 0x229E5 的條件判斷，所以目標數 ≤ 0 時迴圈零次 |
| 000229d8-000229e1 | src/spell/spelleff.c:957-958 | 行為相同 | 已有增益的分支：`MOVZX EDX,byte [EDI]`（EDI = 陣列基底 + i，0x22A26-0x22A2A）讀回目前目標索引並零擴展，當 fd2_show_miss_indicator（0x1E1DC，cdecl 一個參數）的參數，`ADD ESP,4` 清除；src/ 的 `(uint32)target_idx` 是同一個 byte 零擴展。這個分支不抽亂數、不寫任何欄位 |
| 000229e4-000229e9 | src/spell/spelleff.c:939 | 行為相同 | `INC EBP` 是 `i++`；`CMP EBP,[ESP+0x1C]`（入口 +8 的目標數）加 `JGE`，有號比較，對應 `i < (int)target_count`：目標數 ≥ 0x80000000 時當負數、迴圈零次 |
| 000229ef-00022a07 | src/spell/spelleff.c:940-941 | 行為相同 | 讀入口 +0xC 的陣列位址，`MOVZX` 讀第 i 個 byte（零擴展的 `target_idx`），`SHL 2`、加回、`SHL 4` 得 ×0x50（`sizeof(runtime_char)`），加上 `[0x53A45]` `data_fd2_battle_runtime_char_array_ptr` 得 `target`（ESI） |
| 00022a09-00022a0d | src/spell/spelleff.c:942 | 行為相同 | `MOVZX` 讀 +0x21 `level` 零擴展，存進入口 −0x14 的 `xp_level`（32 位元） |
| 00022a10-00022a1e | src/spell/spelleff.c:943-946 | 行為相同 | `MOVZX` 讀 +0x20 `job_id` 零擴展，`CMP 8`／`JLE` 與 `CMP 0x19`／`JGE` 都是有號比較，對應 `job_id > (int)JOB_BASIC_LAST && job_id < (int)JOB_ADVANCED_END`（`(int)` 讓 uint8 提升後的比較維持有號，值 0～0xFF 時與無號相同）；成立時 `ADD dword [ESP],0x1E`（`ADVANCED_JOB_LEVEL_BONUS`）加到 `xp_level` |
| 00022a22-00022a2e | src/spell/spelleff.c:947 | 行為相同 | `MOVZX` 讀 +0x24（`status_turns[STATUS_DX_UP]`，`status_turns` 在 +0x22、`STATUS_DX_UP` = 2）；先把 EDI 設成陣列基底 + i（兩個分支都由它讀目標索引），`TEST`／`JNZ` 不為 0 時跳到 0x229D8 的未命中分支 |
| 00022a30-00022a44 | src/spell/spelleff.c:948-949 | 行為相同 | 呼叫 0x4E893 fd2_advance_rng_state（每個計時為 0 的目標抽一次），回傳值 `MOV EDX,EAX`、`SAR EDX,31`、`MOV EBX,4`、`IDIV EBX` 是有號除以 4，餘數加 2 後以低 byte 寫進 +0x24；對應 `(uint8)((int)fd2_advance_rng_state() % 4 + 2)`。回傳值是 16 位元種子零擴展，餘數 0～3，計時 2～5 |
| 00022a47-00022a4c | src/spell/spelleff.c:950-951 | 行為相同 | `ADD word [ESI+0x4C],0xF` 與 `ADD word [ESI+0x4E],0xF`：`hit`、`evade` 各加 `STATUS_DX_UP_BONUS`，16 位元讀改寫、環繞、沒有上限檢查；順序先 `hit` 後 `evade`，在顯示數字之前，與 src/ 相同 |
| 00022a51-00022a5e | src/spell/spelleff.c:952-954 | 行為相同 | 由右至左推入 `[EDI]` 零擴展的目標索引、0x69（`UI_SPRITE_FLOAT_DIGITS_GREEN`，數字 0 的精靈編號）、0xF（`STATUS_DX_UP_BONUS`，顯示的增益量），呼叫 0x1E0DB fd2_show_damage_number（cdecl 三個 uint32），`ADD ESP,0xC` 清除 |
| 00022a61-00022a6c | src/spell/spelleff.c:955-956 | 行為相同 | 讀 `xp_level`，`ADD EDX,EDX` 乘 2，`ADD dword [0x53EC8]` 加到 `data_fd2_battle_pending_xp_credit`（32 位元讀改寫、環繞）；`JMP 0x229E4` 回到 `i++` |
| 00022a71-00022a78 | src/spell/spelleff.c:962 | 行為相同 | 迴圈結束（0x229E9 的 `JGE`）：`PUSH 0` 呼叫 0x11CAC fd2_composite_battle_frame（`skip_palette_cycle` = 0，要推進調色盤循環），`ADD ESP,4` 清除 |
| 00022a7b-00022a80 | src/spell/spelleff.c:963-964 | 行為相同 | 呼叫 0x1DF58 fd2_animate_spell_projectile_paths（無參數），`JMP 0x22BBE` 進入 fd2_composite_battle_frame_zero 本體內的共用尾段：`ADD ESP,4` 釋放區域槽、POP EBP/EDI/ESI/EBX、不帶位元組數的 `RET`，與本函式的序言對稱，不設定 EAX，對應 void 回傳。fd2_cast_status_inflict_spell 在 0x22E3C 以 `JMP` 進入 0x22A7B，那是它自己的路徑，在它的 src/ 寫成自己的呼叫 |
