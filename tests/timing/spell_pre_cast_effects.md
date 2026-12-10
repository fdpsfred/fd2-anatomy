# 兩個施法前效果的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `src/spell/spellcin.c` 的兩個施法前效果，各兩次，引數取呼叫者實際傳的值（`src/spell/spell.c`）：`fd2_play_variant_b_slide_pre_effect(1, 2)`、`(8, 4)`，`fd2_play_rising_pre_cast_effect(0, 0xF, 10)`、`(0, 0x1E, 0x10)`（施法者是 0 號單位）。

時序敏感的是兩個函式的畫格迴圈：`fd2_play_rising_pre_cast_effect` 的 10 格之間沒有等待（0x21920-0x21996），速度完全由指令數決定；`fd2_play_variant_b_slide_pre_effect` 的 9 格與 7 格之間各只有 `delay(5)`（0x21F84、0x22014）。每格都把備份的背景搬回工作區（`memmove` 0x25680 byte）、畫圓、把戰場視窗拷到畫面（`fd2_blit_rectangle`）；`memmove` 與 `fd2_blit_rectangle` 照常執行並計入。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`（`marker`） | 無 | CRT 的 `delay` 以 INT 21h 讀 DOS 時間忙等，模擬器不能執行 INT；它只等待，不寫本函式讀的狀態 |
| `malloc` | 回傳測試緩衝區 0 | 0x218EA、0x21EDE 配置 0x25680 byte 的背景備份；CRT 在快照的 heap 不夠時以 INT 31h 向 DPMI 要記憶體，模擬器停在那裡。函式只把回傳的區塊當成 0x25680 byte 的備份區，位址是哪裡不影響走的路徑 |
| `free` | 無 | 釋放上一列的區塊（0x21999、0x22025） |
| `fd2_composite_battle_tile_map`、`fd2_composite_all_chars_overlay`、`fd2_composite_battle_frame` | 無 | 戰場重畫，屬於別的單位；工作量隨 BIOS tick 推進的動畫相位改變（兩邊快照的 tick 不同），圖塊層的計數由 `composite_battle_frame.md` 以指紋比對。它們只寫工作區與畫面的像素，本函式不讀回 |
| `fd2_render_circle_anim_row`、`fd2_render_filled_circle_band_anim` | 無 | 畫圓的函式，屬於別的單位、尚未改寫（重建版的 `fd2_render_circle_anim_row` 帶著原版沒有的對齊堆疊框架，`rebuild_info/original_compiler.md`），計數由它們自己的單位負責。只寫工作區的像素 |

`fd2_play_rising_pre_cast_effect` 套用共用結尾紀錄（0x219A8 的 `JMP 0x10B43`）。`fd2_play_variant_b_slide_pre_effect` 不套用：重建版的它同樣以一條 `JMP` 進入同一個檔中 `fd2_play_rising_pre_cast_effect` 的相同結尾，兩邊的條數本來就相等。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_play_variant_b_slide_pre_effect(radius, radius_step)` | 兩個參數的值 | 函式只把它們傳給畫圓的函式（0x21F46、0x21F80），迴圈次數固定是 9 與 7，不讀其他輸入 |
| `fd2_play_rising_pre_cast_effect(caster_idx, radius, radius_step)` | 三個參數的值 | 施法者索引只用來算圓心（0x218AF-0x218E6），迴圈次數固定是 10 |

```timing
snapshots idle 2
call fd2_play_variant_b_slide_pre_effect 1 2
call fd2_play_variant_b_slide_pre_effect 8 4
call fd2_play_rising_pre_cast_effect 0 0xf 10
call fd2_play_rising_pre_cast_effect 0 0x1e 0x10
marker delay
stub malloc eax=buf0
stub free
stub fd2_composite_battle_tile_map
stub fd2_composite_all_chars_overlay
stub fd2_composite_battle_frame
stub fd2_render_circle_anim_row
stub fd2_render_filled_circle_band_anim
track fd2_play_variant_b_slide_pre_effect arg0:v arg1:v
track fd2_play_rising_pre_cast_effect arg0:v arg1:v arg2:v
epilogue fd2_play_rising_pre_cast_effect
```
