# fd2_cast_spell_15_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022bc6-00022bcb | src/spell/spell.c:552-554 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_15_dispatch(uint32, uint32, uint8 *)` 及法術處理函式表 `data_fd2_battle_spell_handler_table` 的元素型別相同；唯一的引用是表的第 0x15 項（0x51D55）。三個值都只原樣推入，沒有比較或運算，號性不影響結果 |
| 00022bd0-00022bdc | src/spell/spell.c:555-559 | 行為相同 | 由右至左推入：`PUSH 0x26`（`offsetof(runtime_char, status_turns) + STATUS_PARALYSIS`，麻痺狀態 byte 的位移）、入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0x10]`）、`PUSH 0x15`（`SPELL_CURE_PARALYSIS`），再 `JMP 0x22A9B` 進入 fd2_cast_spell_14_dispatch 的共用尾段：那裡 `PUSH dword [ESP+0x14]` 取到本函式入口 +4 的 `caster`（四次推入後 ESP 為入口 −0x10），`CALL 0x22AA8` fd2_apply_status_effect_with_anim（cdecl 五個參數，順序同 0x14），`ADD ESP,0x14` 清除後以不帶位元組數的 `RET` 返回，不設定 EAX，對應 void 回傳。重建版的這一句有自己的推入施法者、呼叫與結尾，不經 `JMP`；推入的值與順序、呼叫目標、清除與返回都與原版相同（本函式不是時序敏感函式，不比指令數）。`(uint32)target_indices` 不產生指令 |
