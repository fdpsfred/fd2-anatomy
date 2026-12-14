# fd2_cast_spell_1a_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022cbf-00022cc4 | src/spell/spell.c:583-585 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測；不保存暫存器、沒有框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除（共用尾段以不帶位元組數的 `RET` 返回），與原型 `void fd2_cast_spell_1a_dispatch(int, int, uint8 *)` 相符；三個值都只原樣推入，號性不影響結果。唯一的參照是 `data_fd2_battle_spell_handler_table` 第 0x1A 項（0x51D69） |
| 00022cc9-00022cd5 | src/spell/spell.c:586-589 | 行為相同 | 由右至左推入 `0x25`（`offsetof(runtime_char, status_turns) + STATUS_POISON`，中毒的回合計數位移）、入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0x10]`）、`0x1A`（`SPELL_POISON_STRIKE`），再 `JMP 0x22BF7` 進 fd2_cast_spell_16_dispatch 的尾段：此時 ESP 同為入口 −0x10，`PUSH dword [ESP+0x14]` 取到本函式入口 +4 的 `caster`，呼叫 0x22CDA fd2_cast_status_inflict_spell_wrapper，`ADD ESP,0x14` 後 `RET`，不設定 EAX。與 src 的一次五參數呼叫相同 |
