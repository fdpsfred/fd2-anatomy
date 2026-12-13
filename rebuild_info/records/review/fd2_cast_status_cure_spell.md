# fd2_cast_status_cure_spell

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022af6-00022b03 | src/spell/spelleff.c:385-393 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；沒有區域框架。五個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`）；重建版的探測同為 0x24 |
| 00022b04-00022b19 | src/spell/spelleff.c:395-396 | 行為相同 | 四次 `PUSH [ESP+0x20]`（每推一次位移跟著前進，依序是入口 +0x10 `target_idx_array`、+0xC `target_count`、+8 `spell_id`、+4 `caster_idx`），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10`；四個參數原樣轉傳 |
| 00022b1c-00022b31 | src/spell/spelleff.c:397-398 | 行為相同 | 同樣的四個參數原樣推入，呼叫 fd2_animate_status_effect_overlay_flicker（0x1C2DA），`ADD ESP,0x10` |
| 00022b34-00022b36 | src/spell/spelleff.c:402 | 行為相同 | `XOR EDI,EDI` 把迴圈計數 `i` 設為 0，`JMP` 到 0x22B45 的測試：`target_count` 為 0 時迴圈 0 次 |
| 00022b38-00022b44 | src/spell/spelleff.c:420、402 | 行為相同 | 未命中的分支（排在遞增之前，0x22B8A 的 `JZ` 跳來）：EBX 是 0x22B86 算好的 `target_idx_array + i`，`MOVZX` 零擴展重讀目標索引推入，呼叫 fd2_show_miss_indicator（0x1E1DC），`ADD ESP,0x4`；接著 `INC EDI` 是 `i++`，治癒的分支在 0x22BB5 也跳回這裡 |
| 00022b45-00022b49 | src/spell/spelleff.c:402 | 行為相同 | `CMP EDI,[ESP+0x1C]`（入口 +0xC 的 `target_count`）後 `JGE` 0x22BB7 離開迴圈：有號比較，src/ 寫 `i < (int)target_count`，`i` 是 `int`。離開時進入的 0x22BB7 是本函式自己的結尾，Ghidra 把它另立成 fd2_composite_battle_frame_zero（見該函式的紀錄） |
| 00022b4b-00022b62 | src/spell/spelleff.c:403-404 | 行為相同 | 讀入口 +0x10 的陣列位址，`MOVZX ESI,byte [EDI+EBX]` 零擴展讀第 `i` 個目標索引，`SHL 2`、`ADD`、`SHL 4` 乘上 0x50（`sizeof(runtime_char)`），加上 0x53A45（`data_fd2_battle_runtime_char_array_ptr`）的值得到目標紀錄位址 EBX |
| 00022b64-00022b76 | src/spell/spelleff.c:405-408 | 行為相同 | `MOVZX EBP,byte [EBX+0x21]`（`level`）存進 `exp_level`；`MOVZX EAX,byte [EBX+0x20]`（`job_id`）與 8（`JOB_BASIC_LAST`）比 `JLE`、與 0x19（`JOB_ADVANCED_END`）比 `JGE`，兩者都不成立才 `ADD EBP,0x1E`（`ADVANCED_JOB_LEVEL_BONUS`）。`job_id` 零擴展到 32 位元後做有號比較，enum 常數不轉型時的號性相同（`src_conventions.md`）。重建版把 `job_id` 讀進 ESI（原版是 EAX），指令數與運算相同，只有暫存器配置不同；試過 `exp_level` 宣告成 `int`、`heal` 宣告成 `uint32`、區域變數的宣告順序、巢狀 `if`、指標加法取目標紀錄、`exp_level = exp_level + …`、`(uint32)` 轉型與狀態 byte 以陣列索引取位址，都不改變這一處。不論狀態 byte 為何都在測試之前計算 |
| 00022b79-00022b8a | src/spell/spelleff.c:409-412 | 行為相同 | 入口 +0x14 的 `status_byte_offset` 加上目標紀錄位址得到 ESI（`status_byte`），`MOVZX EAX,byte [ESI]` 讀出；EBX 改成 `target_idx_array + i` 供之後重讀目標索引；`TEST EAX,EAX` 為 0 時 `JZ` 到未命中的分支：src/ 把治癒寫在 `if (*status_byte != 0)`、未命中寫在 `else`，原版的排列（後寫的那一邊被跳到、排在遞增之前）由這個寫法產生 |
| 00022b8c-00022b97 | src/spell/spelleff.c:413-414 | 行為相同 | 推入 0xA（`STATUS_CURE_HEAL_BASE`），`MOVZX` 重讀目標索引推入，呼叫 fd2_apply_hp_heal_and_award_xp（0x1C916），`ADD ESP,0x8`；回傳值留在 EAX，src/ 以 `int heal` 接收 |
| 00022b9a-00022ba6 | src/spell/spelleff.c:415-416 | 行為相同 | `MOVZX EBX,byte [EBX]` 重讀目標索引（寫 EBX，不動 EAX），由右至左推入它、0x69（`UI_SPRITE_FLOAT_DIGITS_GREEN`）與 EAX（治療量），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC` |
| 00022ba9 | src/spell/spelleff.c:417 | 行為相同 | `MOV byte [ESI],0` 清除狀態 byte |
| 00022bac-00022bb5 | src/spell/spelleff.c:418、402 | 行為相同 | `SHL EBP,2` 乘 4 後 `ADD [0x53EC8],EBP`（`data_fd2_battle_pending_xp_credit`，`int32`；`exp_level` 是 `uint32`，加法的 32 位元結果相同），`JMP` 0x22B44 回到遞增 |
