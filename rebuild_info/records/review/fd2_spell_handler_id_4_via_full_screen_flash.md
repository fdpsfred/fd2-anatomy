# fd2_spell_handler_id_4_via_full_screen_flash

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021396-0002139b | src/spell/spell.c:77-79 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，`__CHK` 以 `RET 4` 清掉推入的值；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_spell_handler_id_4_via_full_screen_flash(int, int, uint8 *)` 相符；三個值都只原樣推入，沒有任何比較或運算，號性不影響結果 |
| 000213a0-000213a8 | src/spell/spell.c:80-81 | 行為相同 | 由右至左推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次都是 `PUSH dword [ESP+0xC]`，每推一次 ESP 減 4）與 `PUSH 4`（`SPELL_SHOCK`，法術編號 4）；`(uint32)target_indices` 只是把指標以 32 位元值傳給 callee 的 `uint32 target_idx_array`，不產生指令 |
| 000213aa-000213b3 | src/spell/spell.c:80-81 | 行為相同 | `PUSH dword [ESP+0x10]`：三次推入後的入口 +4，即 `caster`；呼叫 0x213B7 fd2_execute_offensive_full_screen_flash_spell（cdecl 四個參數：施法者索引、法術編號、目標數、目標索引陣列位址，順序與 src/ 相同），`ADD ESP,0x10` 清除。0x213AA 起的這段也是 fd2_spell_handler_id_5/6/7_via_full_screen_flash 以 `JMP` 進入的共用尾段（0x2145D、0x21476、0x2148F），進入時 ESP 同樣是入口 −0xC，各自讀到自己的入口 +4；這是編譯器合併相同結尾的結果，src/ 四個函式各寫完整的呼叫 |
| 000213b6-000213b6 | src/spell/spell.c:82 | 行為相同 | 不帶位元組數的 `RET`（呼叫者清除參數），不設定 EAX，對應 void 回傳 |
