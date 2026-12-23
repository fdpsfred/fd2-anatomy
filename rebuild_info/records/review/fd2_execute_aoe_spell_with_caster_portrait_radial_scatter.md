# fd2_execute_aoe_spell_with_caster_portrait_radial_scatter

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021bd0-00021bf2 | src/spell/spellcin.c:386-397 | 行為相同 | 編譯器序言 `PUSH 0x13C` 加 `CALL __CHK`（0x36CD7）是堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x10C`，ESP 為入口 −0x11C。7 個參數都是 32 位元堆疊參數（入口 +4～+0x1C），`origin_x` 載入 ESI、`origin_y` 載入 EDI、`scatter_range_max` 載入 EBP，重建版相同。框架依序是 `sprite_y`（[ESP]，0x64 byte）、`sprite_x`（[ESP+0x64]，0x64 byte）、`sprite_rise_speed`（[ESP+0xC8]，src/ 宣告 50 項，對齊後佔 0x34 byte）、`sprite_mask`（[ESP+0xFC]），兩邊相同；接著的三個 byte 變數原版是 `sprite_count`（+0x100）、`i`（+0x104）、`frame`（+0x108），重建版是 `i`、`frame`、`sprite_count`。整個函式 121 條指令與暫存器都與原版相同，只差這三個變數的堆疊位移。`sprite_rise_speed` 在 `max_sprites` 超過容量時的越界寫入會先碰到 `sprite_mask` 再碰到這三個變數，結果因此不同，但原版沒有呼叫者，不會發生；容量之內行為相同 |
| 00021bf9-00021bf9 | src/spell/spellcin.c:399 | 行為相同 | byte 存 0，`sprite_count = 0` |
| 00021c01-00021c14 | src/spell/spellcin.c:401-405 | 行為相同 | [0x53AD1] 是 `data_fd2_resource_portrait_sheet_ptr`；讀 [起點 + 6 + `sprite_idx`*4] 的 32 位元位移再加回起點，存進 `sprite_mask`。`((int32 *)(起點 + 6))[sprite_idx]` 是同一個位址，索引乘 4 取低 32 位元，指令相同 |
| 00021c1b-00021c23 | src/spell/spellcin.c:407 | 行為相同 | `frame = 0` 後先跳到 0x21C36 的測試，0 次也成立 |
| 00021c25-00021c2c | src/spell/spellcin.c:445 | 行為相同 | `PUSH 0xA`／`CALL` 0x375B2（CRT `delay`），等待 10 毫秒，`ADD ESP,4` 清除參數；每個畫格的最後一步，由移動迴圈的 0x21D66 跳回這裡 |
| 00021c2f-00021c45 | src/spell/spellcin.c:407 | 行為相同 | byte 遞增（255 之後回到 0），`MOVZX` 後與 `frame_count` 比較，`JGE` 有號離開；src/ 的 `uint8` 提升成 int 後與 int 比較，同樣有號，`frame_count` 為 0 或負值時一格都不播 |
| 00021c4b-00021c5a | src/spell/spellcin.c:408 | 行為相同 | `sprite_count` 零擴充後與 `max_sprites` 有號比較，大於等於時跳過 |
| 00021c5c-00021c77 | src/spell/spellcin.c:409-411 | 行為相同 | 呼叫 0x21DB2 `fd2_scatter_sprite_around_origin_with_random_offset`，7 個參數由右到左推入 `origin_y`、`origin_x`、`sprite_rise_speed`、`sprite_y`、`sprite_x`、零擴充的 `sprite_count`、`scatter_range_max`；依推入次數換算 [ESP+0xD0]、[ESP+0xC]、[ESP+0x74] 就是三個陣列的起點。呼叫者 `ADD ESP,0x1C` 清除。被呼叫者抽 3 次亂數，次數與先後相同 |
| 00021c7a-00021c7a | src/spell/spellcin.c:412 | 行為相同 | byte 遞增 `sprite_count` |
| 00021c81-00021c98 | src/spell/spellcin.c:415 | 行為相同 | `memmove`（0x373C4）的 dst 是 [0x53A49] `data_fd2_graphics_work_area_ptr`，src 是入口 +0x1C 的 `backdrop`，長度 0x25680 = `WORK_AREA_SIZE`；呼叫者清除 0xC byte |
| 00021c9b-00021cbe | src/spell/spellcin.c:417 | 行為相同 | `i = 0` 後先跳到測試；`i` 與 `sprite_count` 都零擴充後比較，`JGE` 有號，值在 0～255 內。遞增在 0x21CA5，條件不成立的精靈也跳回這裡 |
| 00021cc0-00021cd1 | src/spell/spellcin.c:419-420 | 行為相同 | `MOVSX` 讀 `sprite_x[i]` 存進 `x`（EBX）；`TEST`／`JLE` 要求大於 0，`CMP EBX,0x136`／`JGE` 要求小於 `AOE_SCATTER_SPRITE_X_END`（0x138 − 2），都是有號 |
| 00021cd3-00021ce1 | src/spell/spellcin.c:421 | 行為相同 | `MOVSX` 讀 `sprite_y[i]`（EDX），X 通過後才讀；大於 0 且小於 0xBE = `AOE_SCATTER_SPRITE_Y_END`（0xC0 − 2），都是有號 |
| 00021ce3-00021cf1 | src/spell/spellcin.c:425-427 | 行為相同 | 由右到左推入：換色表位址是 [0x53A6D] `data_fd2_tile_anim_table_base` 加上它 +0x12 的 32 位元位移，0x12 = 6 + 3*4，是位移表第 3 項；列距 0x1C8 = `WORK_AREA_PITCH`；`sprite_mask`（推入兩個之後的 [ESP+0x104]） |
| 00021cf8-00021d15 | src/spell/spellcin.c:422-424 | 行為相同 | 第 1 個參數是 [0x53A49] + 0x8088（`WORK_AREA_VIEW_OFFSET`）+ y*0x1C8 + x，即 `PIXEL_ADDR` 的展開；此時 x、y 都是正數，乘積不溢位。呼叫 0x4E445 `fd2_blit_palette_remap_with_sprite_mask`，4 個參數由呼叫者清除，再跳回迴圈的遞增 |
| 00021d17-00021d40 | src/spell/spellcin.c:431-433 | 行為相同 | 呼叫 0x11EB0 `fd2_blit_rectangle`：目的 0xA0504 = `SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`、列距 0x140 = `SCREEN_PITCH`、來源 [0x53A49] + 0x8088、列距 0x1C8、每列 0x138 = `BATTLE_VIEW_WIDTH`、0xC0 列 = `BATTLE_VIEW_HEIGHT`；呼叫者清除 0x18 byte |
| 00021d43-00021d66 | src/spell/spellcin.c:435 | 行為相同 | `i` 歸零後先測試；兩個 byte 零擴充後比較，`JGE` 離開時跳到 0x21C25 的 `delay` |
| 00021d6c-00021d7b | src/spell/spellcin.c:437 | 行為相同 | `sprite_rise_speed[i]` 零擴充成 16 位元，從 `sprite_y[i]` 減去，只存回低 16 位元；src/ 以 int 相減再轉成 `int16`，低 16 位元相同 |
| 00021d7f-00021d85 | src/spell/spellcin.c:438 | 行為相同 | 存回的值 `MOVSX` 後與 −10（`AOE_SCATTER_RESCATTER_Y`）比較，`JGE` 有號跳回遞增，所以小於 −10 才重新散布；src/ 的 `int16` 提升成 int，同為有號比較 |
| 00021d87-00021da5 | src/spell/spellcin.c:439-441 | 行為相同 | 再呼叫 0x21DB2 `fd2_scatter_sprite_around_origin_with_random_offset`，參數與 0x21C5C 那次相同，只有槽索引換成零擴充的 `i`（EDX）；呼叫者清除 0x1C byte，跳回迴圈的遞增 |
| 00021da7-00021db1 | src/spell/spellcin.c:446-447 | 行為相同 | 釋放框架、取回四個暫存器後 `RET`，沒有回傳值，參數由呼叫者清除。0x21DAD 起的四個 POP 與 `RET` 另由 `fd2_render_filled_circle_band_anim` 的 0x220FF 跳入共用，是編譯器合併相同的結尾，不影響本函式 |
