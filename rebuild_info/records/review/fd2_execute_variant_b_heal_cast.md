# fd2_execute_variant_b_heal_cast

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021b18-00021b25 | src/spell/spellcin.c:239-243 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；四個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），結尾經 0x21190 的共用尾段以不帶位元組數的 `RET` 返回。重建版的探測同為 0x24，沒有堆疊區域變數 |
| 00021b26-00021b2a | src/spell/spellcin.c:239-240 | 行為相同 | 入口 +8（`spell_id`）載入 EDI、入口 +0xC（`target_count`）載入 EBP，整個函式中不再改寫；入口 +4 的 `caster_idx` 與入口 +0x10 的 `target_idx_array` 留在堆疊 |
| 00021b2e | src/spell/spellcin.c:245 | 行為相同 | 以 dword 把 0 寫進 0x53EC4（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`），清空這次施法的效果佇列 |
| 00021b38-00021b47 | src/spell/spellcin.c:247 | 行為相同 | 由右至左推入 `target_idx_array`（[ESP+0x20]）、`target_count`（EBP）、`spell_id`（EDI）、`caster_idx`（[ESP+0x20]，三個 PUSH 後的入口 +4），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10` |
| 00021b4a-00021b59 | src/spell/spellcin.c:248-249 | 行為相同 | 同樣四個參數呼叫 fd2_animate_status_effect_overlay_flicker（0x1C2DA），`ADD ESP,0x10` |
| 00021b5c-00021b66 | src/spell/spellcin.c:250 | 行為相同 | 由右至左推入 `spell_id`（EDI）與 `caster_idx`（[ESP+0x18]），呼叫 fd2_deduct_caster_mp（0x1CA89），`ADD ESP,0x8` |
| 00021b69-00021b6b | src/spell/spellcin.c:253 | 行為相同 | 迴圈索引 `i` 放在 ESI、從 0 開始，先跳到 0x21B90 的測試；目標數 ≤ 0 時迴圈 0 次 |
| 00021b6d-00021b7c | src/spell/spellcin.c:254 | 行為相同 | 推入 `spell_id`（EDI），從堆疊重新載入 `target_idx_array`（[ESP+0x24]，一個 PUSH 後的入口 +0x10）到 EBX，以 `MOVZX EAX,byte [ESI+EBX]` 零擴展讀出第 i 個目標索引推入，呼叫 fd2_apply_heal_spell_to_target（0x1C8ED），`ADD ESP,0x8`；回傳的治療量留在 EAX，src/ 以 `int` 接收 |
| 00021b7f-00021b8c | src/spell/spellcin.c:255-256 | 行為相同 | 重讀第 i 個目標索引到 EBX（EBX 是 callee 保存的暫存器，仍是陣列起點），由右至左推入它、0x69（`UI_SPRITE_FLOAT_DIGITS_GREEN`）與 EAX（治療量），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC` |
| 00021b8f-00021b92 | src/spell/spellcin.c:253 | 行為相同 | `INC ESI`，`CMP ESI,EBP`／`JL` 有號比較，小於目標數時回到 0x21B6D；`int32` 的 `<` 同樣是有號比較 |
| 00021b94 | src/spell/spellcin.c:259-261 | 行為相同 | `JMP` 0x21190 的共用尾段（fd2_composite_battle_frame(0)、fd2_animate_spell_projectile_paths、還原四個暫存器、`RET`）；src/ 寫成函式自己的兩個呼叫，重建版這個函式在另一個檔，產生自己的 `PUSH 0`、兩個 `CALL`、四個 `POP` 與 `RET`，呼叫、參數與還原的暫存器相同，只是沒有共用 |
