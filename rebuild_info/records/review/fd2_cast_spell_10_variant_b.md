# fd2_cast_spell_10_variant_b

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022153-00022158 | src/spell/spell.c:227-229 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；不保存任何暫存器，也沒有配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_10_variant_b(int, int, uint8 *)` 相符；三個值都只原樣推入，沒有任何比較或運算，號性不影響結果 |
| 0002215d-0002216c | src/spell/spell.c:230-231 | 行為相同 | `PUSH 1`（播放次數）、`PUSH 0xb`（樣本索引）、`PUSH dword [0x53B13]`（`data_fd2_audio_status_effect_sfx_handle_ptr`，法術音效庫的 32 位元指標），呼叫 0x25A96 fd2_play_sfx_with_handle（cdecl 三個參數：音效庫、樣本索引、播放次數），`ADD ESP,0xC` 清除。src/ 以 `(uint32)` 轉型傳指標值，樣本索引依 param_fd2_play_sfx_with_handle 的設計保留字面值 0xb |
| 0002216f-00022178 | src/spell/spell.c:232 | 行為相同 | 由右至左推入 6（每畫格的半徑增量 `radius_step`）與 6（起始半徑 `radius`），呼叫 0x21EB1 fd2_play_variant_b_slide_pre_effect（cdecl 兩個參數），`ADD ESP,8` 清除；src/ 的引數順序 `(6, 6)` 與推入順序相符 |
| 0002217b-00022185 | src/spell/spell.c:233-235 | 行為相同 | 推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0xC]`，依序取到 +0xC、+8）與 `PUSH 0x10`（`SPELL_DIVINE_GRACE`），在 0x22185 以 `JMP 0x21B0B` 進入 fd2_cast_spell_0d_variant_b 的共用尾段：那裡推入入口 +4 的 `caster`（此時 ESP 同樣是本函式入口 −0xC）、呼叫 0x21B18 fd2_execute_variant_b_heal_cast（cdecl 四個參數）、`ADD ESP,0x10` 清除並以不帶位元組數的 `RET` 返回，不設定 EAX。src/ 寫成本函式自己的呼叫與返回，參數、順序與呼叫目標相同，對應 void 回傳；差別只有那一條 JMP，本函式不是時序敏感函式。陣列位址以 `(uint32)` 轉型傳給 uint32 參數，不產生指令 |
