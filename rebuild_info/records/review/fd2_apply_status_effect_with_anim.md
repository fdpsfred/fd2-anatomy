# fd2_apply_status_effect_with_anim

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022aa8-00022aad | src/spell/spelleff.c:356-359 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，沒有配置框架。五個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC、+0x10、+0x14），cdecl、由呼叫者清除（`watcom_abi.md`），與原型 `void fd2_apply_status_effect_with_anim(uint32, uint32 /* enum spell_id */, uint32, uint32, uint32)` 相符；五個值都只原樣推入，沒有任何比較或運算，號性不影響結果 |
| 00022ab2-00022ab2 | src/spell/spelleff.c:360 | 行為相同 | 以 32 位元 `MOV dword` 把 0 寫進 0x53EC4，fixup 指向 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx`，src/ 對同一個全域寫 0 |
| 00022abc-00022ac9 | src/spell/spelleff.c:361 | 行為相同 | 先推入口 +8（法術編號）再推入口 +4（施法者索引），`CALL 0x1CA89`（`fd2_deduct_caster_mp`）後 `ADD ESP,0x8` 由呼叫者清除；參數順序與 src/ 的 `fd2_deduct_caster_mp(caster_idx, spell_id)` 相同，回傳值不使用 |
| 00022acc-00022ae5 | src/spell/spelleff.c:362-363 | 行為相同 | 五次 `PUSH [ESP+0x14]` 隨 ESP 每次減 4 依序推入口 +0x14、+0x10、+0xC、+8、+4，`CALL 0x22AF6`（`fd2_cast_status_cure_spell`）後 `ADD ESP,0x14`；參數順序與 src/ 的 (caster_idx, spell_id, target_count, target_idx_array, status_byte_offset) 相同，回傳 void |
| 00022ae8-00022af5 | src/spell/spelleff.c:364-367 | 行為相同 | 以 32 位元 `CMP dword [0x53EC4],0`（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`）判斷不為 0 時，ESP 已回到入口值，`JNZ 0x1DF58` 尾跳到 `fd2_animate_spell_projectile_paths` 入口，由它直接返回本函式的呼叫者；為 0 時 `RET`。src/ 寫成條件呼叫後返回，呼叫次數與副作用相同；兩條路徑都不設定回傳值，與 void 相符 |
