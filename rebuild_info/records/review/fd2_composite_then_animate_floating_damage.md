# fd2_composite_then_animate_floating_damage

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021190-000211a3 | src/spell/spelleff.c:246-248、src/spell/spelleff.c:307-309、src/spell/spelleff.c:529-531、src/spell/spelleff.c:590-592、src/spell/spelleff.c:684-686、src/spell/spellcin.c:259-261 | 行為相同 | 推入 0 呼叫 fd2_composite_battle_frame（0x11CAC，0 = 推進調色盤循環動畫）、`ADD ESP,0x4`，呼叫 fd2_animate_floating_damage_queue（0x1DF58），`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`，`RET` 不清除參數（cdecl）。這是保存 EBX、ESI、EDI、EBP 而沒有區域變數的六個法術函式共用的結尾：fd2_apply_attack_spell_damage（0x2116C）、fd2_execute_offensive_targeted_spell（0x2128E）、fd2_execute_offensive_targeted_spell_variant_b（0x21320）、fd2_execute_offensive_full_screen_flash_spell（0x2141E）以 `JGE` 進入，fd2_cast_group_hp_heal_spell（0x21204）、fd2_execute_variant_b_heal_cast（0x21B94）以 `JMP` 進入；EAX 是 fd2_animate_floating_damage_queue 的殘值，六個進入者都沒有回傳值。沒有 CALL 指向它，進入時沿用進入者的框架，不是可以獨立呼叫的函式，src/ 沒有定義（`records/ghidra/no_src.tsv`）；重建版由每個進入者自己的兩個呼叫與結尾產生，還原的暫存器與順序相同 |
