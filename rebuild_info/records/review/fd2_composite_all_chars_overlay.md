# fd2_composite_all_chars_overlay

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 000127a9-000127b3 | src/gfx/rndscene.c:223-225 | 行為相同 | 編譯器序言 `PUSH 0xC`、`CALL __CHK`（0x36CD7）的堆疊探測，再保存 `EBX`（char_idx）。沒有參數、沒有堆疊框架。整個函式的重建版與原版 20 條指令逐條相同（`fndiff.py` differing 0） |
| 000127b4-000127bf | src/gfx/rndscene.c:230 | 行為相同 | `XOR EBX,EBX` 後跳到 0x127B9 的測試；`INC EBX` 在 0x127B8、排在測試之前，是本體有 `continue` 的 `for` 的排列。`CMP EBX,dword ptr [0x53BEB]`（fixup 指向 data_fd2_battle_runtime_char_count，int32）／`JGE 0x127D9` 是有號比較，每次迭代重讀全域；數量為 0 或負值時一次都不執行，直接到最後的呼叫 |
| 000127c1-000127cc | src/gfx/rndscene.c:231-233 | 行為相同 | 推入 char_idx 呼叫 fd2_check_char_is_dead（0x3453E，cdecl，1 個 dword 參數，`ADD ESP,4` 清除），以 `TEST EAX,EAX` 測整個回傳值；不為 0（死亡）時 `JNZ 0x127B8` 回到遞增，即 `continue` |
| 000127ce-000127d7 | src/gfx/rndscene.c:234-235 | 行為相同 | 存活的單位推入 char_idx 呼叫 fd2_paint_char_sprite_at_world_pos（0x127E0，cdecl，1 個 dword 參數，沒有回傳值），`JMP 0x127B8` 回到遞增 |
| 000127d9-000127df | src/gfx/rndscene.c:236-237 | 行為相同 | 迴圈結束後無條件呼叫一次 fd2_redraw_terrain_tiles_under_chars（0x129EC，沒有參數），還原 `EBX` 後 `RET`，不帶 byte 數、不設回傳值。本函式自己不寫任何全域 |
