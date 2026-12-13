# fd2_apply_attack_spell_damage

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002111a-00021127 | src/spell/spelleff.c:223-228 | 行為相同 | 編譯器序言 `PUSH 0x24`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX、ESI、EDI、EBP；四個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），結尾經 0x21190 的共用尾段以不帶位元組數的 `RET` 返回。重建版的探測同為 0x24，沒有堆疊區域變數 |
| 00021128-0002112c | src/spell/spelleff.c:223-225 | 行為相同 | 入口 +0xC（`target_idx_array`）載入 EDI、入口 +0x10（`spell_id`）載入 EBP，整個函式中不再改寫；入口 +4 的 `caster_idx` 與入口 +8 的 `target_count` 留在堆疊，每次使用時讀取 |
| 00021130-0002113f | src/spell/spelleff.c:230 | 行為相同 | 由右至左推入 `target_idx_array`（EDI）、`target_count`（[ESP+0x1C]，一個 PUSH 後的入口 +8）、`spell_id`（EBP）、`caster_idx`（[ESP+0x20]，三個 PUSH 後的入口 +4），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10`；參數順序與原型（caster_idx、spell_id、target_count、target_idx_array）一致 |
| 00021142-00021151 | src/spell/spelleff.c:231 | 行為相同 | 同樣四個參數呼叫 fd2_animate_spell_full_screen_flash（0x1CAC7），`ADD ESP,0x10` |
| 00021154-00021156 | src/spell/spelleff.c:236 | 行為相同 | 迴圈索引 `i` 放在 ESI、從 0 開始，先跳到 0x21168 的測試；`for` 的第一次測試在迴圈頂，目標數 ≤ 0 時迴圈 0 次 |
| 00021158-00021164 | src/spell/spelleff.c:240-242 | 行為相同 | 命中的區塊：重讀 EBX 所指的目標索引（`MOVZX` 零擴展 byte），由右至左推入目標索引、0x5E（`UI_SPRITE_FLOAT_DIGITS_WHITE`）與 EAX（fd2_calc_magic_damage 的回傳值），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC`；src/ 的 `else` 分支寫在後面，所以這一塊排在遞增之前，與原版相同 |
| 00021167-0002116c | src/spell/spelleff.c:236 | 行為相同 | `INC ESI`，與入口 +8 的 `target_count`（[ESP+0x18]）做 `CMP`／`JGE` 有號比較，達到時跳進 0x21190 的共用尾段；`int32` 的 `<` 同樣是有號比較 |
| 0002116e-0002117b | src/spell/spelleff.c:237 | 行為相同 | 推入 `spell_id`（EBP），以 `LEA EBX,[EDI+ESI]` 取得第 i 項的位址，`MOVZX` 零擴展讀出目標索引推入，呼叫 fd2_calc_magic_damage（0x1C75E），`ADD ESP,0x8`；callee 計算傷害並扣 HP，回傳值留在 EAX。src/ 以 `int` 接收並直接傳給 fd2_show_damage_number 的 `uint32` 參數，32 位元值不變 |
| 0002117e-00021180 | src/spell/spelleff.c:238 | 行為相同 | `TEST EAX,EAX`／`JNZ` 0x21158：回傳值不為 0 時到命中的區塊；`damage == 0` 的相等比較，號性無關 |
| 00021182-0002118e | src/spell/spelleff.c:239 | 行為相同 | 回傳 0 時重讀 EBX 所指的目標索引（EBX 是 callee 保存的暫存器），推入後呼叫 fd2_show_miss_indicator（0x1E1DC），`ADD ESP,0x4`，`JMP` 回到 0x21167 的遞增 |
