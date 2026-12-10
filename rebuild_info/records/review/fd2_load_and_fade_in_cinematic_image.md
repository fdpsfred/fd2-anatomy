# fd2_load_and_fade_in_cinematic_image

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f503-0001f524 | src/gfx/palette.c:405-409 | 行為相同 | Ghidra 把這一段算在本函式的本體，但從本函式的入口走不到它前面，它只由 fd2_play_palette_fade_to_black 的 `JMP 0x1F51E` 進入，是那個函式的迴圈：推入 EBX、0xFF（`VGA_DAC_LAST_INDEX`）、0 呼叫 fd2_set_vga_palette_range（0x11D40，cdecl 三個參數），`PUSH 2` 呼叫 delay（0x375B2，毫秒），`INC EBX`；`CMP EBX,0x40`（`VGA_DAC_LEVEL_COUNT`）、`JL`：有號，EBX 從 0 起共 0x40 次；`POP EBX`、`RET`。src/ 是 fd2_play_palette_fade_to_black 自己的 `for` 迴圈，`subtract` 是 int、上限轉成 int，同為有號比較；重建版的迴圈指令逐條相同 |
| 0001f81e-0001f82d | src/rsrc/rsrc.c:593-596 | 行為相同 | 入口 `PUSH 0x10`、`CALL __CHK` 是編譯器的堆疊探測，不保存暫存器、沒有區域變數；`CMP dword [ESP+0xC],-1`、`JE 0x1F85F`：第 3 個參數（入口 +0xC）等於 −1（`CINEMATIC_PALETTE_KEEP`）時跳過清畫面與載入。相等比較，src/ 把常數轉成 uint32 後比較相同 |
| 0001f82f-0001f840 | src/rsrc/rsrc.c:597 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）、0、0xA0000（`SCREEN_BASE`）呼叫 memset（0x375C0）：畫面清成索引 0 |
| 0001f843-0001f85a | src/rsrc/rsrc.c:598-600 | 行為相同 | 推入第 3 個參數、0x53A65 `data_fd2_vga_palette_data_ptr` 的值、0x51A4D `data_fd2_string_resource_filename_fdother_dat`，呼叫 fd2_load_dat_resource（0x111BA），結果寫入 0x53A65 |
| 0001f85f-0001f86d | src/rsrc/rsrc.c:603 | 行為相同 | 推入 0、0xFF（`VGA_DAC_LAST_INDEX`）、0 呼叫 fd2_set_vga_palette_range：整個調色盤、亮度減量 0 |
| 0001f870-0001f87f | src/rsrc/rsrc.c:604-606 | 行為相同 | 推入 0、第 2 個參數、第 1 個參數（各是 `[ESP+0xC]`，隨 PUSH 移動）呼叫 fd2_play_ani_file_animation_sequence（0x20421，cdecl 三個參數），`ADD ESP,0xC`。之後沒有 RET，直接落入緊接在後的 fd2_play_palette_fade_to_black（0x1F882），由它的 RET 返回本函式的呼叫者。src/ 寫成呼叫 fd2_play_palette_fade_to_black，重建版編成 `JMP` 到該函式的入口（尾端呼叫），多這一條指令，執行的內容與返回的對象相同 |
