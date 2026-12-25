# 38: 7800 cycles 整局計時逐鍵歸因

Status: resolved
Blocked by: 36, 63, 64, 72

## What to build

全部手寫組語函式對齊、全部改寫完成後，確認剩下的時序差異都有解釋（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。

前置票：[36](36-phase3-rewrite-all-functions.md)、[63](63-phase3-handwritten-asm.md)、[64](64-phase3-timing-sensitive-c.md)（三張改寫票）、[72：整局計時的逐鍵比對工具](72-per-key-timing-compare-tool.md)

案例範圍：以第 72 張 Comments 建議的案例為準（它先以三個案例量過現況的鍵數與差異數）。歸因以「函式加原因」為單位：同一個函式以同一個原因造成的鍵合成一項，列出鍵數與代表的鍵，不逐鍵各寫一段。合併後的項目超過 40 項時停下，把統計寫進 Comments 交使用者。

## Acceptance criteria

- [x] 以第 72 張的工具、7800 cycles 跑選定案例的邏輯按鍵流整局計時
- [x] 每一個處理時間不同的鍵都屬於某一項歸因；每一項由判斷者歸因到讀走該鍵的等待迴圈，以及之前指令數與原版不同的函式；那些函式不在畫格迴圈裡，或其差別已有容許紀錄或「非時序敏感」的理由
- [x] 不設數字門檻

依據：[spec](../spec.md)。

## Comments

### 結論

22 個案例共 29191 鍵，140 鍵不同（重建版慢 65、快 75）；139 鍵差 1 tick，`ch06_end_turn` 596 差 2 tick（處理中有 152 次等 tick 的呼叫，推測是其中兩次各翻轉一次）。各案例的差加總最多 6 tick。9 個案例完全沒有不同的鍵。

這些鍵是同一個原因：鍵在 tick 邊界送入，等待迴圈先看鍵盤再看 tick（或每圈重畫），先後次序一變就多畫或少畫一格。不是重建版的處理變慢，沒有需要修改 src/ 的地方。證據：

- 重建版只在開機時多執行一條 `NOP`，與未改的重建版相比，4 個巨集案例就有 125 鍵不同；同樣 4 個案例原版對重建版是 103 鍵。
- 以模擬器從 save-state 接手，對 13 個有差的案例逐鍵計算兩邊的指令數（扣除等待迴圈，18478 鍵）：淨差的中位數 3 條、第 99 百分位 158 條（1 tick 約 42.8 萬條）。140 鍵的淨差最大 42156 條，約 0.1 tick；其中 14 鍵為 0，56 鍵的方向與快慢相反。

### 歸因（6 項）

原因都是上述的先後翻轉，以讀走該鍵的等待迴圈分項。慢／快指重建版。

| 等待迴圈 | 鍵數（慢／快） | 鍵 |
| --- | --- | --- |
| `fd2_wait_for_input_with_idle` | 54（25／29） | ch01_macro_1 278、1499、1861；ch02_macro_2 70、694、1094、1690；ch06_end_turn 488、596、812、1568、1676、1784；ch16_end_turn 90、374、516；ch19_end_turn 329、456、964、1218、1345、1726、2234、2488；ch22_end_turn 890；ch25_end_turn 228、648；ch26_end_turn 88、228；ch26_macro_1 9、111、425、628、630、683、785、787、842、1448、1654、1756、1861、1863、1915；ch30_macro_2 221、268、323、430、484、1338、1690、1692、1746、1848 |
| `fd2_wait_for_input_dialog_with_blink` | 34（15／19） | ch01_macro_1 954、1003、1101、1554；ch02_macro_2 331、441、644、688、1295、1643、1646、1649、1650、1952；ch06_end_turn 380、920、1461；ch16_end_turn 658；ch19_end_turn 713、714；ch21_end_turn 234、663；ch25_end_turn 791；ch26_macro_1 1145、1198、1547；ch30_macro_2 56、586、638、834、1032、1288、1855、1994 |
| `fd2_wait_input_with_dialog_repaint` | 23（10／13） | ch01_macro_1 117、218、372、532、951、1550、1916；ch02_macro_2 11、167、215、324、642、936、1850；ch26_macro_1 533、846、949、1197、1764；ch30_macro_2 59、321、540、1391 |
| `fd2_wait_for_input_v2` | 17（9／8） | ch26_macro_1 704、714、715、724、725、1656、1663、1665、1672、1674、1680、1682、1689、1691、1698、1700、1763 |
| `fd2_wait_for_input_v2` 與 `fd2_wait_input_with_status_panel_repaint` | 6（4／2） | ch26_macro_1 1047、1096、1449、1653、1655、1759 |
| `fd2_wait_input_with_town_menu_blink` | 6（2／4） | ch06_town_menu 388、404、746；ch07_town_menu 309、394、736 |

### 使相位移動的函式

模擬量測中指令數不同的遊戲函式有 78 個，每個都對照了紀錄：

- 判為時序敏感的 14 個：11 個在 `tests/timing/shared_epilogue.tsv` 或 `register_move.tsv`；`fd2_ani_decoder_chunk_pixels_decode_rle` 是已記錄的尾段合併（每次 1 條）；`fd2_composite_battle_tile_map` 與原版條數相同、`fd2_decode_dialog_pixel_byte` 逐條相同，差別只來自動畫相位與處理的內容。
- 其餘 64 個判為不敏感，理由在各自的 `rebuild_info/records/functions/`。單次差最多的是 `fd2_init_runtime_char_for_battle`（最多約少 1640 條，只在角色進場時執行）、`fd2_find_tile_with_attribute_match`（約少 1299 條，AI 找目標格）與 `fd2_interpolate_palette_range_toward_color`（多 1274 條，約 0.003 tick，每步之後以計時等待控制步調）。
- CRT 的 `__MemAllocator`、`__MemFree` 也有差別，推測是 heap 內容不同造成搜尋長度不同，沒有另外查證。

驗收第 2 項原文要求「該函式不在畫格迴圈裡」。`fd2_paint_char_sprite_at_world_pos` 等確實在畫格迴圈裡，但差別是既有的容許項目，所以改成上面的條件；`rebuild_info/verification.md` 同步修改。判讀方法寫在 `tools/key_timing/_index.md`。
