# fd2_apply_item_stat_modifier_with_anim

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021082-0002108c | src/spell/spelleff.c:184-190 | 行為相同 | `PUSH 0x18`／`CALL` 0x36CD7 __CHK 是編譯器的堆疊探測，回來時推入的值已清掉；`PUSH EBX` 保存被呼叫端保存的暫存器，不配置框架。七個參數都由堆疊傳入（cdecl，呼叫者 fd2_apply_use_effect_dispatch 以 `ADD ESP,0x1C` 清除），與 src/ 的七個 `uint32` 參數相符 |
| 0002108d-000210a3 | src/spell/spelleff.c:192-193 | 行為相同 | `MOV EBX,[ESP+0x1C]` 取入口 +0x18 的第 6 個參數 `p_target_array` 留在 EBX；由右到左推入 `p_target_array`、入口 +0x14 的 `target_count`、入口 +0x1C 的 `spell_id`、入口 +4 的 `caster_idx`，呼叫 0x1C4CC fd2_animate_spell_impact_per_target（cdecl 四個參數），`ADD ESP,0x10` 清除，不使用回傳值 |
| 000210a6-000210b8 | src/spell/spelleff.c:194-195 | 行為相同 | 同樣的四個參數依同一順序推入（EBX、入口 +0x14、入口 +0x1C、入口 +4），呼叫 0x1C2DA fd2_animate_status_effect_overlay_flicker，`ADD ESP,0x10` 清除；該函式不讀第 1 個參數，第 2 個參數只選出它的 callee 不讀的顏色 byte，與 src/ 標頭的說明相符 |
| 000210bb-000210d8 | src/spell/spelleff.c:197-204 | 行為相同 | `MOVZX EDX,byte [EBX]` 零擴展讀目標陣列第 0 項（src/ 的 `uint8 target_id` 轉 `uint32`）；`SHL 2`、`ADD`、`SHL 4` 得索引 ×0x50（`runtime_char` 的大小），加上 `[0x53A45]` 即 `data_fd2_battle_runtime_char_array_ptr` 的值，再加入口 +0xC 的 `field_offset`；`ADD word ptr [EAX],DX` 把入口 +8 的 `stat_delta` 低 16 bit 加到該 word，先讀後寫、無上限、16 bit 迴繞，與 src/ 的 `int16` 讀出加 `(int16)stat_delta` 再寫回相同（加法的低 16 bit 與號性無關）。只處理第一個目標 |
| 000210db-000210ea | src/spell/spelleff.c:206-207 | 行為相同 | `MOVZX EAX,byte [EBX]` 重新讀目標陣列第 0 項並零擴展；推入它、0x5E `UI_SPRITE_FLOAT_DIGITS_WHITE`、入口 +8 的整個 `stat_delta` dword，呼叫 0x1E0DB fd2_show_damage_number，`ADD ESP,0xC` 清除。src/ 用 0x210BB 讀到的 `target_id`；兩次讀之間只有 0x210D8 寫 `runtime_char` 陣列的一個 word，呼叫者的目標陣列是另外的緩衝區，所以讀到同一值 |
| 000210ed-000210f4 | src/spell/spelleff.c:208 | 行為相同 | 推入 0，呼叫 0x11CAC fd2_composite_battle_frame，`ADD ESP,4` 清除 |
| 000210f7-000210f7 | src/spell/spelleff.c:209 | 行為相同 | 呼叫 0x1DF58 fd2_animate_spell_projectile_paths，沒有參數 |
| 000210fc-00021105 | src/spell/spelleff.c:210 | 行為相同 | 推入入口 +4 的 `caster_idx`（不是第一個目標），呼叫 0x1B750 fd2_recalculate_combat_stats，`ADD ESP,4` 清除；src/ 同樣傳 `caster_idx`，標頭記下重算對象是使用者 |
| 00021108-00021115 | src/spell/spelleff.c:211 | 行為相同 | 推入入口 +0x10 的 `inv_slot`、入口 +4 的 `caster_idx`，呼叫 0x1B8E7 fd2_remove_inventory_slot_at，`ADD ESP,8` 清除，不使用回傳值 |
| 00021118-00021119 | src/spell/spelleff.c:212 | 行為相同 | `POP EBX` 還原、`RET`，沒有回傳值，與 `void` 相符 |
