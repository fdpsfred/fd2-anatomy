# fd2_cast_spell_16_dispatch

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022be1-00022be6 | src/spell/spell.c:554-556 | 行為相同 | 編譯器序言 `PUSH 0x18` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_16_dispatch(int, int, uint8 *)` 相符；三個值都只原樣推入，沒有比較或運算，號性不影響結果。唯一的參照是法術處理函式表 `data_fd2_battle_spell_handler_table` 第 0x16 項（0x51D59） |
| 00022beb-00022bfb | src/spell/spell.c:557-561 | 行為相同 | 由右至左推入：`PUSH 0x27`（`offsetof(runtime_char, status_turns) + STATUS_SILENCE`，封咒的回合計數在 `runtime_char` 內的位移）、`PUSH dword [ESP+0x10]` 兩次（每推一次 ESP 減 4，依序取到入口 +0xC 的 `target_indices` 與入口 +8 的 `target_count`）、`PUSH 0x16`（`SPELL_SILENCE`）、0x22BF7 的 `PUSH dword [ESP+0x14]`（四次推入後即入口 +4 的 `caster`），呼叫 0x22CDA fd2_cast_status_inflict_spell_wrapper（cdecl 五個 uint32）。陣列位址以 `(uint32)` 轉型傳出，原版同樣原樣推入那個 dword。0x22BF7 起的尾段同時是 fd2_cast_spell_1a_dispatch（0x22CD5）與 fd2_cast_spell_1b_dispatch（0x22E57）的跳入點 |
| 00022c00-00022c03 | src/spell/spell.c:562 | 行為相同 | `ADD ESP,0x14` 清除五個參數，以不帶位元組數的 `RET` 返回，不設定 EAX，對應 void 回傳 |
