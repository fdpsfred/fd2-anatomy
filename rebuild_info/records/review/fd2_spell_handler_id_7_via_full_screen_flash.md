# fd2_spell_handler_id_7_via_full_screen_flash

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002147b-00021480 | src/spell/spell.c:98-100 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，`__CHK` 以 `RET 4` 清掉推入的值；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_spell_handler_id_7_via_full_screen_flash(int, int, uint8 *)` 相符；三個值都只原樣推入，號性不影響結果 |
| 00021485-0002148d | src/spell/spell.c:101-102 | 行為相同 | 由右至左推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次都是 `PUSH dword [ESP+0xC]`）與 `PUSH 7`（`SPELL_DIVINE_THUNDER`，法術編號 7）；`(uint32)target_indices` 不產生指令 |
| 0002148f-0002148f | src/spell/spell.c:101-103 | 行為相同 | `JMP` 0x213AA，進入 fd2_spell_handler_id_4_via_full_screen_flash 的共用尾段：此時 ESP 是入口 −0xC，0x213AA 的 `PUSH dword [ESP+0x10]` 讀到本函式入口 +4 的 `caster`，接著呼叫 0x213B7 fd2_execute_offensive_full_screen_flash_spell（cdecl 四個參數，順序與 src/ 相同）、`ADD ESP,0x10`、以不帶位元組數的 `RET` 返回，不設定 EAX，對應 void 回傳。共用尾段是編譯器合併相同結尾的結果，src/ 寫出完整的呼叫 |
