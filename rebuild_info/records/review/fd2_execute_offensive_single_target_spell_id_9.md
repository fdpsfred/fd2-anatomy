# fd2_execute_offensive_single_target_spell_id_9

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000214ad-000214b7 | src/spell/spelleff.c:639-641 | 行為相同 | 編譯器序言 `PUSH 0x18`、`CALL __CHK`（0x36CD7）的堆疊探測，接著保存 EBX；三個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），以不帶位元組數的 `RET` 返回，與法術處理表 `data_fd2_battle_spell_handler_table` 的元素型別 `(uint32, uint32, uint8 *)` 相同。重建版的探測同為 0x18，沒有堆疊區域變數 |
| 000214b8 | src/spell/spelleff.c:641 | 行為相同 | 入口 +0xC 的 `target_idx_array` 載入 EBX，之後的讀取都經 EBX（EBX 是 callee 保存的暫存器，跨呼叫不變） |
| 000214bc | src/spell/spelleff.c:644 | 行為相同 | 以 dword 把 0 寫進 0x53EC4（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`），清空這次施法的效果佇列 |
| 000214c6-000214d6 | src/spell/spelleff.c:646-647 | 行為相同 | 由右至左推入 `target_idx_array`（EBX）、`target_count`（[ESP+0x10]，一個 PUSH 後的入口 +8）、9（`SPELL_DEATH_CURSE`）、`caster_idx`（[ESP+0x14]，三個 PUSH 後的入口 +4），呼叫 fd2_animate_spell_impact_per_target（0x1C4CC），`ADD ESP,0x10`；目標數原樣轉傳，不做比較 |
| 000214d9-000214e4 | src/spell/spelleff.c:648 | 行為相同 | 由右至左推入 9（`SPELL_DEATH_CURSE`）與 `caster_idx`（[ESP+0xC]，一個 PUSH 後的入口 +4），呼叫 fd2_deduct_caster_mp（0x1CA89），`ADD ESP,0x8` |
| 000214e7-000214f2 | src/spell/spelleff.c:652 | 行為相同 | 推入 9（`SPELL_DEATH_CURSE`），以 `MOVZX` 零擴展讀出 EBX 所指的第 0 個目標索引推入，呼叫 fd2_calc_magic_damage（0x1C75E），`ADD ESP,0x8`；callee 計算傷害並扣 HP，回傳值留在 EAX，src/ 以 `int` 接收。只處理第 0 個目標，沒有迴圈 |
| 000214f5-000214f7 | src/spell/spelleff.c:653 | 行為相同 | `TEST EAX,EAX`／`JNZ` 0x21507：回傳值不為 0 時到命中的區塊；`damage == 0` 的相等比較，號性無關 |
| 000214f9-00021505 | src/spell/spelleff.c:654 | 行為相同 | 回傳 0 時重讀 EBX 所指的目標索引（`MOVZX` 零擴展），推入後呼叫 fd2_show_miss_indicator（0x1E1DC），`ADD ESP,0x4`，`JMP` 到 0x21516 的結尾 |
| 00021507-00021513 | src/spell/spelleff.c:656 | 行為相同 | 命中的區塊：重讀 EBX 所指的目標索引（`MOVZX` 零擴展到 EBX），由右至左推入它、0x5E（`UI_SPRITE_FLOAT_DIGITS_WHITE`）與 EAX（fd2_calc_magic_damage 的回傳值，0x214F5 到此之間沒有改寫 EAX），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC` |
| 00021516-0002151d | src/spell/spelleff.c:659 | 行為相同 | 推入 0，呼叫 fd2_composite_battle_frame（0x11CAC），`ADD ESP,0x4` |
| 00021520-00021526 | src/spell/spelleff.c:660-661 | 行為相同 | 呼叫 fd2_animate_spell_projectile_paths（0x1DF58），還原 EBX，以不帶位元組數的 `RET` 返回；沒有設定 EAX，函式沒有回傳值 |
