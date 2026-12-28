# 全畫面光柱與漸白的逐次呼叫計數

`fd2_cast_screen_wide_spell_with_fade(epicenter_tile_x, epicenter_tile_y, starting_radius, radius_increment)`（`src/spell/spellcin.c`，原版 0x24618）是時序敏感的一般 C 函式：光柱的 9 個畫格各只等 `delay(5)`（0x246FF-0x24701），之後漸白的 32 步各只等 `delay(4)`（0x24738-0x2473A），所以每一格、每一步的長度是執行的時間加上固定的毫秒數。每個畫格把工作區從快照緩衝區還原（`memmove` 0x25680 byte）、以 `fd2_render_filled_circle_band_anim` 換色、把戰場視窗拷到畫面（`fd2_blit_rectangle`）；漸白的每一步以 `fd2_set_vga_palette_range_with_add` 寫整個色盤。除了下面列出的替身，這些函式都照常執行並計入。

驅動：計時快照不在這個演出中，所以從 CH27 待命快照直接呼叫。CH27 是使用這個函式的章之一；本函式只把視窗原點傳給不執行的 `fd2_composite_battle_tile_map`，所以選哪一章不影響路徑。第 3、4 個參數取呼叫者實際傳的三組值：

- 10 與 8：`fd2_chapter_22_end`（0x245BB-0x245BD）、`fd2_chapter_23_init`（0x336CF-0x336D1）、`fd2_chapter_28_init`（0x33CCC-0x33CCE）、`fd2_chapter_30_end`（0x25836-0x25838）；
- 10 與 10：`fd2_chapter_27_end`（0x252DD-0x252DF）；
- 2 與 2：`fd2_chapter_27_init` 的三次呼叫（0x33BA6-0x33BA8、0x33BF9-0x33BFB、0x33C53-0x33C55）。

前兩個參數是戰場視窗中的格子，視窗是 13 欄 × 8 列。

| 呼叫 | 涵蓋 |
| --- | --- |
| 格（6, 3），10、8 | 視窗中間的格子，光柱逐格變寬，沒有裁切 |
| 格（6, 3），10、10 | 同一格，另一種增量；最後一格的半徑是 90，圓的最上面一列超出視窗 |
| 格（6, 3），2、2 | 小半徑（2～18），沒有裁切 |
| 格（0, 0），10、8 | 視窗左上角的格子，左端與上端裁切 |
| 格（12, 7），10、8 | 視窗右下角的格子，右端與下端裁切 |

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `malloc` | 回傳測試緩衝區 0 | 0x2464E 配置 0x25680 byte 的快照緩衝區；兩邊計時快照的 heap 都沒有這麼大的空閒區塊，CRT 會以 INT 31h 要記憶體，模擬器停在那裡。本函式不檢查回傳值。`memmove` 依來源與目的位址的先後選擇路徑（0x373D2-0x373DD），測試緩衝區在兩邊都位於工作區之後，所以走同一條路徑；遊戲中的緩衝區若在工作區之前，每次還原會多執行 3 條指令 |
| `free` | 無 | 釋放 `malloc` 配置的緩衝區（0x2470F），測試緩衝區不在 heap 中 |
| `fd2_load_spell_sfx_bank` | 無 | 從 FDOTHER.DAT 讀音效庫（0x2462D、0x2474A），檔案 I/O 以 INT 進行；本函式只把音效庫的指標傳給 `fd2_play_sfx_with_handle` |
| `fd2_play_sfx_with_handle` | 無 | 音效開啟時會進入 AIL 音效程式庫（呼叫在 0x24685）；它沒有回傳值 |
| `fd2_composite_battle_tile_map` | 無 | 寫快照緩衝區的像素與圖塊、背景動畫的狀態（呼叫在 0x24673），本函式的路徑都不看它們；工作量隨 tick 推進的動畫相位改變，它的計數由 [`composite_battle_tile_map.md`](composite_battle_tile_map.md) 負責 |
| `fd2_composite_all_chars_overlay` | 無 | 每個畫格由 `fd2_render_filled_circle_band_anim` 呼叫一次，重畫全部存活的單位；工作量隨動畫相位改變，兩邊快照的相位不同。它的計數由 [`composite_all_chars_overlay.md`](composite_all_chars_overlay.md) 負責 |

不套用共用結尾紀錄：原版以 0x2474F 的 `JMP 0x10B46` 進入共用結尾，重建版的它也以一條 `JMP` 進入同一個檔中的相同結尾，兩邊的條數相等。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_cast_screen_wide_spell_with_fade` | 四個參數的值 | 本體的條件跳躍只有固定 9 次與 32 次的迴圈（0x2470C、0x24748）；圓的列範圍、寬度與裁切取決於圓心與半徑；換色表與快照緩衝區的像素只當資料讀。`fd2_set_vga_palette_range_with_add` 對加亮後超過 0x3F 的分量多執行一或兩條指令（0x11E48-0x11E4A、0x11E74-0x11E76、0x11EA0-0x11EAB），取決於基本色盤；戰場的基本色盤是 FDOTHER.DAT 第 0 筆，兩邊相同，所以不列入 |

```timing
snapshots idle 27
call fd2_cast_screen_wide_spell_with_fade 6 3 10 8
call fd2_cast_screen_wide_spell_with_fade 6 3 10 10
call fd2_cast_screen_wide_spell_with_fade 6 3 2 2
call fd2_cast_screen_wide_spell_with_fade 0 0 10 8
call fd2_cast_screen_wide_spell_with_fade 12 7 10 8
marker delay
stub malloc eax=buf0
stub free
stub fd2_load_spell_sfx_bank
stub fd2_play_sfx_with_handle
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
track fd2_cast_screen_wide_spell_with_fade arg0:v arg1:v arg2:v arg3:v
```
