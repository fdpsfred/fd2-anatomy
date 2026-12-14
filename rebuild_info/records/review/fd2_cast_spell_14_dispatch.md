# fd2_cast_spell_14_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022a85-00022a8a | src/spell/spell.c:523-525 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_14_dispatch(uint32, uint32, uint8 *)` 及法術處理函式表 `data_fd2_battle_spell_handler_table` 的元素型別相同；唯一的引用是表的第 0x14 項（0x51D51）。三個值都只原樣推入，沒有比較或運算，號性不影響結果 |
| 00022a8f-00022a9f | src/spell/spell.c:526-530 | 行為相同 | 由右至左推入：`PUSH 0x25`（`offsetof(runtime_char, status_turns) + STATUS_POISON`，中毒狀態 byte 的位移）、入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0x10]`，每推一次 ESP 減 4，所以依序取到 +0xC、+8）、`PUSH 0x14`（`SPELL_CURE_POISON`）、入口 +4 的 `caster`（0x22A9B `PUSH dword [ESP+0x14]`，四次推入後 ESP 為入口 −0x10），再 `CALL 0x22AA8` fd2_apply_status_effect_with_anim（cdecl 五個參數，順序為施法者、法術編號、目標數、目標索引陣列位址、狀態 byte 位移）。callee 的原型把第 4 個參數宣告成 `uint32`，src/ 的 `(uint32)target_indices` 是同一個 32 位元值，不產生指令。0x22A9B 起的尾段也是 fd2_cast_spell_15_dispatch 以 0x22BDC 的 JMP 進入的共用尾段，那條路徑的對照見它自己的紀錄 |
| 00022aa4-00022aa7 | src/spell/spell.c:531 | 行為相同 | `ADD ESP,0x14` 清除五個參數，再以不帶位元組數的 `RET` 返回（呼叫者清除本函式的參數）；不設定 EAX，對應 void 回傳 |
