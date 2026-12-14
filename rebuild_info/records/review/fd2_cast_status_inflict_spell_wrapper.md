# fd2_cast_status_inflict_spell_wrapper

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022cda-00022cdf | src/spell/spelleff.c:1039-1042 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測；不保存暫存器、沒有區域堆疊槽。五個參數都是 32 位元堆疊參數（入口 +4～+0x14），由呼叫者清除，以不帶位元組數的 `RET` 返回，與原型 `void fd2_cast_status_inflict_spell_wrapper(uint32, uint32, uint32, uint32, uint32)` 相符；唯一的呼叫者 fd2_cast_spell_16_dispatch 在 0x22BFB 推入五個 dword 後呼叫、`ADD ESP,0x14` 清除（fd2_cast_spell_1a_dispatch、fd2_cast_spell_1b_dispatch 推入自己的法術編號與位移後跳到 0x22BF7 共用這個呼叫）。參數一律原樣轉傳，沒有比較或運算，所以宣告成 `uint32` 與號性無關 |
| 00022ce4-00022ce4 | src/spell/spelleff.c:1043 | 行為相同 | `MOV dword [0x53EC4],0` 是 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx = 0`（fixup 指向該全域，32 位元寫入） |
| 00022cee-00022cfb | src/spell/spelleff.c:1044 | 行為相同 | 由右至左推入入口 +8 的法術編號與入口 +4 的施法者索引（推一次後 `[ESP+8]` 即入口 +4），呼叫 0x1CA89 fd2_deduct_caster_mp（cdecl 兩個 uint32），`ADD ESP,8` 清除；回傳值不使用 |
| 00022cfe-00022d1a | src/spell/spelleff.c:1045-1047 | 行為相同 | 每推一次後 `[ESP+0x14]` 指向下一個較低的參數槽，依序推入入口 +0x14 的狀態位移、+0x10 的目標陣列位址、+0xC 的目標數、+8 的法術編號、+4 的施法者索引，呼叫 0x22D1B fd2_cast_status_inflict_spell（cdecl 五個 uint32），`ADD ESP,0x14` 清除；之後直接 `RET`，不設定 EAX，對應 void 回傳。與 fd2_apply_status_effect_with_anim 不同，呼叫之後沒有播放效果佇列的尾段：fd2_cast_status_inflict_spell 自己在結尾播放 |
