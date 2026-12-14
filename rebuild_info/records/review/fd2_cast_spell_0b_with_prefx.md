# fd2_cast_spell_0b_with_prefx

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002185f-00021864 | src/spell/spell.c:136-138 | 行為相同 | 編譯器序言 `PUSH 0x14` 加 `CALL __CHK`（0x36CD7）是堆疊探測，`__CHK` 以 `RET 4` 清掉推入的值，ESP 回到入口；不保存暫存器、不配置框架。三個參數都是 32 位元堆疊參數（入口 +4、+8、+0xC），由呼叫者清除，與原型 `void fd2_cast_spell_0b_with_prefx(int, int, uint8 *)` 及 `data_fd2_battle_spell_handler_table` 第 0xB 項（0x51D2D）的呼叫方式相符；三個值都只原樣推入，號性不影響結果 |
| 00021869-00021878 | src/spell/spell.c:139-140 | 行為相同 | 推入 1（播放次數）、2（音效索引）與 `[0x53B13]` 的 32 位元值（`data_fd2_audio_status_effect_sfx_handle_ptr`，src/ 轉成 `uint32` 傳值），呼叫 0x25A96 fd2_play_sfx_with_handle（cdecl `(uint32, int, int)`），`ADD ESP,0xC` 清除 |
| 0002187b-00021888 | src/spell/spell.c:141 | 行為相同 | 推入 0xA（每畫格的半徑增量）、0xF（第 0 畫格的半徑）與入口 +4 的 `caster`（兩次推入後在 ESP+0xC），呼叫 0x2189A fd2_play_rising_pre_cast_effect（cdecl `(int caster_idx, int radius, int radius_step)`），`ADD ESP,0xC` 清除 |
| 0002188b-00021895 | src/spell/spell.c:142-144 | 行為相同 | 推入入口 +0xC 的 `target_indices`、入口 +8 的 `target_count`（兩次 `PUSH dword [ESP+0xC]`）與 `PUSH 0xB`（`SPELL_EARTHQUAKE`），`JMP 0x2153B` 進 fd2_cast_spell_0a_basic 的共用尾段：在那裡推入 `[ESP+0x10]`（這時同樣是本函式入口 +4 的 `caster`）、呼叫 0x21548 fd2_cast_earthquake_spell_with_screen_shake、`ADD ESP,0x10` 清除後以不帶位元組數的 `RET` 返回，EAX 是 callee 的殘值。重建版直接呼叫 fd2_cast_earthquake_spell_with_screen_shake(caster, SPELL_EARTHQUAKE, target_count, target_indices) 後返回，參數順序、清除與 void 回傳相同 |
