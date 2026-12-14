# fd2_cast_spell_0a_basic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021527-0002152c | src/spell/spell.c:108-110 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，`__CHK` 以 `RET 4` 清掉推入的值，ESP 回到入口；不保存暫存器、不配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_0a_basic(int, int, uint8 *)` 及 `data_fd2_battle_spell_handler_table` 第 0xA 項（0x51D29）的呼叫方式相符；三個值都只原樣推入，沒有比較或運算，號性不影響結果 |
| 00021531-00021544 | src/spell/spell.c:111-112 | 行為相同 | 由右至左推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0xC]`，第一次推入後 ESP 減 4，所以依序取到 +0xC、+8）、`PUSH 0xA`（`SPELL_STONE_BREAK`）、入口 +4 的 `caster`（三次推入後在 ESP+0x10），呼叫 0x21548 fd2_cast_earthquake_spell_with_screen_shake（cdecl 四個參數：施法者、法術編號、目標數、目標索引陣列），`ADD ESP,0x10` 清除。0x2153B 起的推入施法者、呼叫與清除也是 fd2_cast_spell_0b_with_prefx（JMP 於 0x21895）與 fd2_cast_spell_0c_with_prefx（JMP 於 0x21AD4）的共用尾段；重建版每個處理函式各自呼叫，結果相同 |
| 00021547-00021547 | src/spell/spell.c:113 | 行為相同 | 不帶位元組數的 `RET`（呼叫者清除參數），EAX 是 callee 的殘值，對應 void 回傳 |
