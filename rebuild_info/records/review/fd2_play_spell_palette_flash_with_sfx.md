# fd2_play_spell_palette_flash_with_sfx

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001d6c8-0001d6d4 | src/spell/spellsel.c:502-504 | 行為相同 | 入口 `PUSH 0x18`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測；保存 EBX、ESI，沒有堆疊框架，ESP 為入口 −8，`MOV EBX,[ESP+0xC]` 讀唯一的 cdecl 堆疊參數 spell_id（入口 +4），整個函式不再改寫 EBX；回傳 void，呼叫者清除參數。src/ 的參數是 `int`，重建版序言逐條相同（堆疊探測同為 0x18） |
| 0001d6d8-0001d6e7 | src/spell/spellsel.c:508-509 | 行為相同 | 依 cdecl 由右往左推入播放次數 1、樣本索引 0 與 `[0x53B13]`（`data_fd2_audio_status_effect_sfx_handle_ptr`，fixup 指向這個全域），`CALL fd2_play_sfx_with_handle`（0x25A96），`ADD ESP,0xC` 由呼叫者清除；回傳值不使用。只在迴圈之前呼叫一次。src/ 的三個引數與原型 `(uint32, int, int)` 一致，索引依資料物件設計保留字面 0 |
| 0001d6ea-0001d6ec | src/spell/spellsel.c:510 | 行為相同 | `XOR ESI,ESI` 把 flash_iter 設成 0，`JMP 0x1D790` 先跳到條件判斷（Watcom 的 for 迴圈版面）。src/ 的 flash_iter 是 `int`，重建版逐條相同 |
| 0001d6f1-0001d6fd | src/spell/spellsel.c:512 | 行為相同 | 推入 0 與 0x3C8，`CALL outp`（0x37795，cdecl）、`ADD ESP,8`：把 VGA DAC 寫入索引設成色盤項目 0。src/ `outp(VGA_DAC_WRITE_INDEX_PORT, 0)` 的引數順序相同 |
| 0001d700-0001d712 | src/spell/spellsel.c:513-514 | 行為相同 | `MOVZX EAX,byte ptr [EBX+0x51AAD]` 以 spell_id 為索引讀 `data_fd2_animation_spell_palette_flash_r_table` 的 byte（零延伸，不檢查範圍），與 0x3C9 一起推入呼叫 outp、`ADD ESP,8`。src/ 的表是 `const uint8[]`、索引是 int，升成 int 後傳給 outp，重建版逐條相同 |
| 0001d715-0001d727 | src/spell/spellsel.c:515-516 | 行為相同 | 同上，讀 `data_fd2_animation_spell_palette_flash_g_table`（0x51AD1）的第 spell_id 個 byte，零延伸後寫到 0x3C9（G 分量） |
| 0001d72a-0001d73c | src/spell/spellsel.c:517-518 | 行為相同 | 同上，讀 `data_fd2_animation_spell_palette_flash_b_table`（0x51AF5）的第 spell_id 個 byte，零延伸後寫到 0x3C9（B 分量）；三次 0x3C9 寫入的順序是 R、G、B，與 src/ 相同 |
| 0001d73f-0001d746 | src/spell/spellsel.c:519 | 行為相同 | 推入 1，`CALL fd2_wait_n_bios_ticks`（0x17AA9，cdecl）、`ADD ESP,4`：閃光色停留一個 BIOS tick。src/ 引數 1，原型參數是 uint32，同為推入 32 位元的 1 |
| 0001d749-0001d755 | src/spell/spellsel.c:521 | 行為相同 | 推入 0 與 0x3C8 呼叫 outp，再次選定色盤項目 0 |
| 0001d758-0001d782 | src/spell/spellsel.c:522-524 | 行為相同 | 三次推入 0 與 0x3C9 呼叫 outp（各自 `ADD ESP,8`），把色盤項目 0 改回 RGB(0,0,0)。src/ 三行 `outp(VGA_DAC_DATA_PORT, 0)` 相同 |
| 0001d785-0001d78c | src/spell/spellsel.c:525 | 行為相同 | 推入 1 呼叫 fd2_wait_n_bios_ticks，黑色停留一個 BIOS tick |
| 0001d78f-0001d79b | src/spell/spellsel.c:510, 526-527 | 行為相同 | `INC ESI` 後 `CMP ESI,4`／`JL 0x1D6F1` 是有號比較，flash_iter 0～3 共 4 輪，不會 0 輪；src/ 寫成 `flash_iter < (int)SPELL_PALETTE_FLASH_COUNT`（int 對 int，有號）。離開迴圈 `POP ESI`、`POP EBX`、`RET`，EAX 不帶回傳值 |
