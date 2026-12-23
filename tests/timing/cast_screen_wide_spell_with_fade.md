# 全畫面光柱與漸白的逐次呼叫計數

`fd2_cast_screen_wide_spell_with_fade(epicenter_tile_x, epicenter_tile_y, starting_radius, radius_increment)`（`src/spell/spellcin.c`，原版 0x24618）是時序敏感的一般 C 函式：9 個畫格之間只有 `delay(5)`（0x246FF-0x24701），之後 32 步加亮之間只有 `delay(4)`（0x24738-0x2473A），所以每格的長度是繪製時間加上固定的毫秒數。每格把工作區從快照還原（`memmove` 0x25680 byte）、以 `fd2_render_filled_circle_band_anim` 換色、把戰場視窗拷到畫面（`fd2_blit_rectangle`）；除了重畫單位都照常執行並計入，`fd2_set_vga_palette_range_with_add` 也是。

驅動：從 CH27 待命快照直接呼叫。第 3、4 個參數取呼叫者實際傳的三組值：10 與 8（0x245BB-0x245BD、0x336CF-0x336D1）、10 與 10（`fd2_chapter_27_end`）、2 與 2（`fd2_chapter_27_init`）。

| 呼叫 | 涵蓋 |
| --- | --- |
| 格（6, 3），10、8 | 視窗中間的格子，光柱逐格變寬 |
| 格（6, 3），10、10 | 同一格，另一種增量，最後一格的半徑 90 |
| 格（6, 3），2、2 | 小半徑 |
| 格（0, 0），10、8 | 視窗左上角的格子，左端與上端裁切 |
| 格（12, 7），10、8 | 視窗右下角的格子，右端與下端裁切 |

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `malloc` | 回傳測試緩衝區 0 | 0x24649 配置 0x25680 byte 的快照；快照的 heap 不夠時 CRT 以 INT 31h 要記憶體，模擬器停在那裡。回傳值沒有檢查，位址是哪裡不影響路徑 |
| `free` | 無 | 釋放上一列的區塊（0x2470F） |
| `fd2_load_status_effect_sfx` | 無 | 從 FDOTHER.DAT 讀音效庫（0x2462D、0x2474A），檔案 I/O 以 INT 進行；指標只傳給下一列的函式 |
| `fd2_play_sfx_with_handle` | 無 | 進入 AIL 音效程式庫（0x24685），沒有回傳值 |
| `fd2_composite_battle_tile_map` | 無 | 只寫快照的像素（0x24673）；工作量隨 tick 推進的動畫相位改變，它的計數由 `composite_battle_tile_map.md` 負責 |
| `fd2_composite_all_chars_overlay` | 無 | 每格重畫全部單位（由 `fd2_render_filled_circle_band_anim` 呼叫），工作量隨兩邊快照不同的動畫相位改變；它的計數由 `composite_all_chars_overlay.md` 負責 |

不套用共用結尾紀錄：原版以 0x2474F 的 `JMP 0x10B46` 進入共用結尾，重建版的它也以一條 `JMP` 進入同一個檔中的相同結尾，兩邊的條數相等。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_cast_screen_wide_spell_with_fade` | 四個參數的值 | 本體的條件跳躍只有固定 9 次與 32 次的迴圈（0x2470C、0x24748）；圓的列範圍與裁切取決於圓心與半徑，換色表與快照只當資料讀 |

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
stub fd2_load_status_effect_sfx
stub fd2_play_sfx_with_handle
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
track fd2_cast_screen_wide_spell_with_fade arg0:v arg1:v arg2:v arg3:v
```
