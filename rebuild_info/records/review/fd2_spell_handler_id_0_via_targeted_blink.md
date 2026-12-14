# fd2_spell_handler_id_0_via_targeted_blink

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021206-0002120b | src/spell/spell.c:39-40 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7，fixup 指向堆疊探測）是編譯器依堆疊探測旗標產生的序言，重建版同一個建置旗標產生相同的序言；參數照原型（`uint32`、`int32`、`uint8 *`）全部經堆疊傳入（`-3s`，cdecl），本函式不讀暫存器參數 |
| 00021210-0002121a | src/spell/spell.c:41-43 | 行為相同 | 依 cdecl 由右往左推入 fd2_execute_offensive_targeted_spell 的四個引數：`[ESP+0xC]`（入口 +0xC，`target_idx_array`，以 `(uint32)` 轉型傳成 callee 的 `uint32 target_idx_array`，值不變）、`[ESP+0xC]`（推入一次後是入口 +8，`target_count`）、`PUSH 0x0`（`SPELL_FIRE`，當引數的 enum 常數與字面值指令相同）、`[ESP+0x10]`（三次推入後是入口 +4，`caster_idx`）。沒有運算、比較與全域存取，參數的號性不影響指令 |
| 0002121e-00021226 | src/spell/spell.c:42-44 | 行為相同 | `CALL 0x21227`（fd2_execute_offensive_targeted_spell，cdecl，沒有回傳值）、`ADD ESP,0x10` 由呼叫者清除四個引數、`RET` 不帶位元組數（cdecl，呼叫者清除本函式的三個參數，spellsel.c 經 data_fd2_battle_spell_handler_table 呼叫）。0x2121A 起這一段也是 id 1、2、3、8 四個處理函式以 `JMP` 進入的共用尾段，進入時 ESP 同為入口 −0xC，各自讀到自己的入口 +4；重建版的這四個函式各自編出完整的呼叫與結尾（組語逐條比對以版面差異處理），行為相同 |
