# fd2_cast_spell_0d_variant_b

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021ad9-00021ade | src/spell/spell.c:144-146 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_0d_variant_b(int, int, uint8 *)` 相符；三個值都只原樣推入，沒有任何比較或運算，號性不影響結果 |
| 00021ae3-00021af2 | src/spell/spell.c:147-148 | 行為相同 | `PUSH 1`（播放次數）、`PUSH 0xb`（樣本索引）、`PUSH dword [0x53B13]`（`data_fd2_audio_status_effect_sfx_handle_ptr`，法術音效庫的 32 位元指標），呼叫 0x25A96 fd2_play_sfx_with_handle（cdecl 三個參數：音效庫、樣本索引、播放次數），`ADD ESP,0xC` 清除。src/ 以 `(uint32)` 轉型傳指標值，樣本索引依 param_fd2_play_sfx_with_handle 的設計保留字面值 0xb |
| 00021af5-00021afe | src/spell/spell.c:149 | 行為相同 | 由右至左推入 2（每畫格的半徑增量 `radius_step`）與 1（起始半徑 `radius`），呼叫 0x21EB1 fd2_play_variant_b_slide_pre_effect（cdecl 兩個參數），`ADD ESP,8` 清除；src/ 的引數順序 `(1, 2)` 與推入順序相符 |
| 00021b01-00021b14 | src/spell/spell.c:150-151 | 行為相同 | 由右至左推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次都是 `PUSH dword [ESP+0xC]`，第一次推入後 ESP 減 4，所以依序取到 +0xC、+8）、`PUSH 0xd`（`SPELL_HEAL`）、入口 +4 的 `caster`（三次推入後 ESP 為入口 −0xC，`[ESP+0x10]` 即入口 +4），呼叫 0x21B18 fd2_execute_variant_b_heal_cast（cdecl 四個參數：施法者、法術編號、目標數、目標索引陣列位址），`ADD ESP,0x10` 清除。陣列位址以 `(uint32)` 轉型傳給 uint32 參數，指標轉整數不產生指令。0x21B0B 起的這一段也是 0xE、0xF、0x10 三個處理函式以 JMP 共用的尾段；重建版各自呼叫，計數差別只是那一條 JMP，三者都不是時序敏感函式 |
| 00021b17-00021b17 | src/spell/spell.c:152 | 行為相同 | 不帶位元組數的 `RET`（呼叫者清除參數），不設定 EAX，對應 void 回傳 |
