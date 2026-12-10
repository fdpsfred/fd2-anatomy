# fd2_cast_spell_11_ap_boost

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000226ea-000226ef | src/spell/spell.c:197-199 | 行為相同 | 編譯器序言 `PUSH 0x10` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_11_ap_boost(int, int, uint8 *)` 相符；三個值都只原樣推入，沒有任何比較或運算，號性不影響結果 |
| 000226f4-000226f4 | src/spell/spell.c:200 | 行為相同 | `MOV dword [0x53EC4],0` 把 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx`（浮動數字佇列的已用格數）寫成 0，32 位元寫入，在兩次呼叫之前 |
| 000226fe-00022709 | src/spell/spell.c:201-202 | 行為相同 | `PUSH 0x12`（`SPELL_MAGIC_ARMOR`，不是本函式處理的 0x11）與入口 +4 的 `caster`（一次推入後位於 ESP+8），呼叫 0x1CA89 fd2_deduct_caster_mp（cdecl 兩個參數：施法者索引、法術編號），`ADD ESP,8` 清除。src/ 照原版寫 `SPELL_MAGIC_ARMOR`；法術效果表第 0x11、0x12 項（0x61A74、0x61A7B）的 +5 `mp_cost` 都是 5。呼叫前沒有比較施法者的 MP |
| 0002270c-0002271d | src/spell/spell.c:203 | 行為相同 | 由右至左推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`、入口 +4 的 `caster`（三次都是 `PUSH dword [ESP+0xC]`，每推一次 ESP 減 4，所以依序取到 +0xC、+8、+4），呼叫 0x22721 fd2_cast_ap_boost_spell（cdecl 三個參數，順序與本函式相同），`ADD ESP,0xC` 清除。三個值都是呼叫者傳入的原值，沒有重讀或改動 |
| 00022720-00022720 | src/spell/spell.c:204 | 行為相同 | 不帶位元組數的 `RET`（呼叫者清除參數），不設定 EAX，對應 void 回傳 |
