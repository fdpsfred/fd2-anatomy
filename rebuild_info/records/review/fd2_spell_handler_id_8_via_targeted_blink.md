# fd2_spell_handler_id_8_via_targeted_blink

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021494-00021499 | src/spell/spell.c:105-106 | 行為相同 | `PUSH 0x14`、`CALL __CHK`（0x36CD7，fixup 指向堆疊探測）是編譯器依堆疊探測旗標產生的序言，重建版同一個建置旗標產生相同的序言；參數照原型（`uint32`、`int32`、`uint8 *`）全部經堆疊傳入（`-3s`，cdecl），本函式不讀暫存器參數 |
| 0002149e-000214a6 | src/spell/spell.c:107-109 | 行為相同 | 依 cdecl 由右往左推入 fd2_execute_offensive_targeted_spell 的後三個引數：`[ESP+0xC]`（入口 +0xC，`target_idx_array`，以 `(uint32)` 轉型傳成 callee 的 `uint32 target_idx_array`，值不變）、`[ESP+0xC]`（推入一次後是入口 +8，`target_count`）、`PUSH 0x8`（`SPELL_HOLY_BOLT`，當引數的 enum 常數與字面值指令相同）。沒有運算、比較與全域存取 |
| 000214a8 | src/spell/spell.c:108-110 | 行為相同 | `JMP 0x2121A` 進 fd2_spell_handler_id_0_via_targeted_blink 的共用尾段：那裡以 `[ESP+0x10]`（此時 ESP 是入口 −0xC，即入口 +4，`caster_idx`）推入第 1 個引數、`CALL 0x21227`（fd2_execute_offensive_targeted_spell，cdecl）、`ADD ESP,0x10`、不帶位元組數的 `RET`（cdecl）。這是編譯器合併相同結尾的結果，原始碼寫成完整的呼叫；重建版本函式自己編出同樣的推入、呼叫、清除與返回，行為相同 |
