# fd2_cast_group_hp_heal_spell

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000211a4-000211b1 | src/spell/spelleff.c:512-516 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；四個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），結尾經 0x21190 的共用尾段以不帶位元組數的 `RET` 返回。重建版的探測同為 0x24，沒有堆疊區域變數 |
| 000211b2-000211b6 | src/spell/spelleff.c:512-513 | 行為相同 | 入口 +8（`target_count`）載入 EDI、入口 +0xC（`target_idx_array`）載入 EBP，整個函式中不再改寫；入口 +4 的 `caster_idx` 與入口 +0x10 的 `base_heal` 留在堆疊 |
| 000211ba-000211c7 | src/spell/spelleff.c:518 | 行為相同 | 由右至左推入 `target_idx_array`（EBP）、`target_count`（EDI）、0xD（`SPELL_HEAL`）、`caster_idx`（[ESP+0x20]，三個 PUSH 後的入口 +4），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10` |
| 000211ca-000211d7 | src/spell/spelleff.c:519-520 | 行為相同 | 同樣四個參數呼叫 fd2_animate_status_effect_overlay_flicker（0x1C2DA），`ADD ESP,0x10`；第 2 個參數同為法術編號 `SPELL_HEAL` |
| 000211da-000211dc | src/spell/spelleff.c:523 | 行為相同 | 迴圈索引 `i` 放在 ESI、從 0 開始，先跳到 0x21200 的測試；目標數 ≤ 0 時迴圈 0 次 |
| 000211de-000211ec | src/spell/spelleff.c:524 | 行為相同 | 推入 `base_heal`（[ESP+0x20]，迴圈頂的入口 +0x10），以 `MOVZX EAX,byte [ESI+EBP]` 零擴展讀出第 i 個目標索引推入，呼叫 fd2_apply_hp_heal_and_award_xp（0x1C916），`ADD ESP,0x8`；回傳的治療量留在 EAX，src/ 以 `int` 接收 |
| 000211ef-000211fc | src/spell/spelleff.c:525-526 | 行為相同 | 重讀第 i 個目標索引到 EBX，由右至左推入它、0x69（`UI_SPRITE_FLOAT_DIGITS_GREEN`）與 EAX（治療量），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC`；EAX 在兩次呼叫之間沒有被改寫 |
| 000211ff-00021202 | src/spell/spelleff.c:523 | 行為相同 | `INC ESI`，`CMP ESI,EDI`／`JL` 有號比較，小於目標數時回到 0x211DE；`int32` 的 `<` 同樣是有號比較 |
| 00021204 | src/spell/spelleff.c:529-531 | 行為相同 | `JMP` 0x21190 的共用尾段（fd2_composite_battle_frame(0)、fd2_animate_spell_projectile_paths、還原四個暫存器、`RET`）；src/ 寫成函式自己的兩個呼叫，重建版跳進同一個檔中共用的結尾，序列相同 |
