# fd2_execute_offensive_targeted_spell_variant_b

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000212b9-000212c6 | src/spell/spelleff.c:658-663 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；四個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），結尾經 0x21190 的共用尾段以不帶位元組數的 `RET` 返回。重建版的探測同為 0x24，沒有堆疊區域變數 |
| 000212c7-000212cb | src/spell/spelleff.c:658-660 | 行為相同 | 入口 +8（`spell_id`）載入 EDI、入口 +0xC（`target_count`）載入 EBP，整個函式中不再改寫；入口 +4 的 `caster_idx` 與入口 +0x10 的 `target_idx_array` 留在堆疊，每次使用時讀取 |
| 000212cf | src/spell/spelleff.c:665 | 行為相同 | 以 dword 把 0 寫進 0x53EC4（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`），清空這次施法的效果佇列 |
| 000212d9-000212e8 | src/spell/spelleff.c:667 | 行為相同 | 由右至左推入 `target_idx_array`（[ESP+0x20]）、`target_count`（EBP）、`spell_id`（EDI）、`caster_idx`（[ESP+0x20]，三個 PUSH 後的入口 +4），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10`；參數順序與原型一致 |
| 000212eb-000212fa | src/spell/spelleff.c:668 | 行為相同 | 同樣四個參數呼叫 fd2_animate_spell_overlay_blink（0x1CD17），`ADD ESP,0x10` |
| 000212fd-00021307 | src/spell/spelleff.c:669 | 行為相同 | 由右至左推入 `spell_id`（EDI）與 `caster_idx`（[ESP+0x18]，一個 PUSH 後的入口 +4），呼叫 fd2_deduct_caster_mp（0x1CA89），`ADD ESP,0x8` |
| 0002130a-0002130c | src/spell/spelleff.c:674 | 行為相同 | 迴圈索引 `i` 放在 ESI、從 0 開始，先跳到 0x2131e 的測試；目標數 ≤ 0 時迴圈 0 次 |
| 0002130e-0002131a | src/spell/spelleff.c:679-680 | 行為相同 | 命中的區塊：重讀 EBX 所指的目標索引（`MOVZX` 零擴展 byte），由右至左推入它、0x5E（`UI_SPRITE_FLOAT_DIGITS_WHITE`）與 EAX（fd2_calc_magic_damage 的回傳值），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC`；src/ 的 `else` 分支寫在後面，所以這一塊排在遞增之前，與原版相同 |
| 0002131d-00021320 | src/spell/spelleff.c:674 | 行為相同 | `INC ESI`，`CMP ESI,EBP`／`JGE` 有號比較，達到目標數時跳進 0x21190 的共用尾段；`int32` 的 `<` 同樣是有號比較 |
| 00021326-00021336 | src/spell/spelleff.c:675 | 行為相同 | 推入 `spell_id`（EDI），從堆疊重新載入 `target_idx_array`（[ESP+0x24]，一個 PUSH 後的入口 +0x10）到 EBX 再加上 ESI，`MOVZX` 零擴展讀出第 i 個目標索引推入，呼叫 fd2_calc_magic_damage（0x1C75E），`ADD ESP,0x8`；callee 計算傷害並扣 HP，回傳值留在 EAX，src/ 以 `int` 接收 |
| 00021339-0002133b | src/spell/spelleff.c:676 | 行為相同 | `TEST EAX,EAX`／`JNZ` 0x2130e：回傳值不為 0 時到命中的區塊；`damage == 0` 的相等比較，號性無關 |
| 0002133d-00021349 | src/spell/spelleff.c:677 | 行為相同 | 回傳 0 時重讀 EBX 所指的目標索引（EBX 是 callee 保存的暫存器），推入後呼叫 fd2_show_miss_indicator（0x1E1DC），`ADD ESP,0x4`，`JMP` 回到 0x2131d 的遞增 |
