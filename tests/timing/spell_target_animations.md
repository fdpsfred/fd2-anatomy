# 法術命中動畫與飄字動畫的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `src/anim/anicombt.c` 的兩個函式：

- `fd2_animate_floating_damage_queue()`（0x1DF58）兩次。快照中的飄字佇列是空的，所以第一次在 0x1DF7F 直接返回；接著以 `fd2_show_damage_number(123, 0x69, 0)` 把 0 號單位的三位數字排進佇列，佔 4 筆，其中第一筆是不畫的空位（0x1E01B）；第二次走完 22 格。遊戲也是先排進佇列再播放，例如 `fd2_execute_variant_b_heal_cast` 對每個目標排入數字（0x21B87），重畫一次戰場後呼叫本函式（0x2119A）。
- `fd2_animate_spell_impact_per_target(0, spell_id, target_count, buf2)`（0x1C4CC）十一次，畫格從 0 起算。前七次用快照的視窗原點，0 號單位在視窗內：

| 法術 | 目標數 | 畫格數 | 第 0 格以外播放音效的畫格 |
| --- | --- | --- | --- |
| 治療術 0x0D | 3 | 7 | 無 |
| 咒殺術 0x09 | 1 | 27 | 0xF、0x13 |
| 行動術 0x19 | 1 | 13 | 3、6 |
| 封咒術 0x16 | 0（內層迴圈 0 次） | 13 | 7 |
| 聖光彈 0x08 | 1 | 11 | 3、6 |
| 魔鎧術 0x12 | 1 | 12 | 4 |
| 風行術 0x13 | 1 | 11 | 3、6 |

後四次都是治療術 0x0D、目標數 1，每次先以 `set` 改視窗原點，讓 0 號單位依序落在視窗的左、右、上、下邊緣之外而不畫：

| 視窗原點 (X, Y) | 不畫的判斷 |
| --- | --- |
| (0x16, 13) | 0x1C596（左邊） |
| (6, 13) | 0x1C5A5（右邊） |
| (0x0A, 0x10) | 0x1C5AF（上邊） |
| (0x0A, 4) | 0x1C5BF（下邊） |

X = 0x16 與 Y = 0x10 超過這張地圖視窗能捲到的最遠位置 (14, 13)，是刻意取的邊界值，遊戲不會出現。

目標索引陣列是內容全 0 的測試緩衝區 2，也就是每個目標都是 0 號單位。精靈表 `data_fd2_resource_effect_sheet_ptr` 是 `main`（`src/life/main.c`）在遊戲啟動時載入、快照中已經在的那一張。

沒有走到的路徑：

- `malloc` 失敗而結束程式（0x1C534）。
- 第 0 格沒有音效（0x1C64C）：遊戲不會走到，第 0 格音效編號是 0 的法術（0x0A～0x0C、0x17、0x18、0x1C～0x1F）都不會傳給這個函式。

時序敏感的是兩個畫格迴圈：`fd2_animate_floating_damage_queue` 每格只等 `delay(2)`（0x1DFDC），`fd2_animate_spell_impact_per_target` 每格等 1 個 BIOS tick（0x1C666）。每格的工作是還原工作區（`memmove` 0x25680 bytes）、逐目標或逐筆畫精靈（`fd2_blit_sprite_with_decoded_pixels`）、把戰場視窗拷到畫面（`fd2_blit_rectangle`），都照常執行並計入。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`（`marker`） | 無 | 等待函式：前者以 INT 21h 讀 DOS 時間（0x3DCFD），後者等 BIOS tick 前進，模擬器中 tick 不會動 |
| `malloc` | 回傳測試緩衝區 0 | 0x1C524、0x1DF8A 配置 0x25680 bytes 的工作區備份；原版快照的 heap 中最大的空閒區塊不到這個大小，CRT 要以 INT 31h 要記憶體，模擬器會停在那裡。`fd2_animate_spell_impact_per_target` 在回傳值不是 0 時走正常路徑（0x1C532），`fd2_animate_floating_damage_queue` 不檢查。備份在工作區之前或之後會影響 `memmove` 執行的指令（0x373D8-0x373DD），兩邊的測試緩衝區 0 都在工作區之後，所以走同一條路徑 |
| `free` | 無 | 釋放 `malloc` 那一列的備份（0x1C744、0x1E0C1）；測試緩衝區不是 heap 的區塊 |
| `fd2_composite_battle_frame` | 無 | 0x1C517、0x1C74E 在動畫前後各重畫一次戰場；工作量隨動畫相位改變，兩邊快照的相位不一定相同，圖塊層的計數由 [`composite_battle_frame.md`](composite_battle_frame.md) 負責。它只改變工作區與畫面的像素和動畫狀態，本單位的執行路徑不看這些內容 |
| `fd2_play_sfx_with_handle` | 無 | 0x1C65C 播放音效，音效開啟時進入 AIL 音效程式庫，不在這份規格的計數範圍；它沒有回傳值，也不寫本函式讀的狀態 |

`fd2_animate_floating_damage_queue` 套用共用結尾紀錄（0x1E0D6 的 `JMP 0x11452`，只在走完動畫的那次執行）；`fd2_animate_spell_impact_per_target` 套用暫存器搬移紀錄（0x1C5C1，每畫一個目標執行一次，目標在視窗外時不執行）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_floating_damage_queue()` | 第幾個驅動呼叫、飄字佇列長度 `data_fd2_battle_floating_damage_queue_count` | 沒有參數；0x1DF78 與 0x1E00A 讀佇列長度決定是否返回與內層迴圈次數。佇列的內容決定哪幾筆不畫與畫哪一張精靈，它由同一個驅動序列排入，兩邊相同 |
| `fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array)` | 法術編號、目標數、視窗原點 `data_fd2_battle_view_window_origin_x`、`data_fd2_battle_view_window_origin_y` | 法術編號決定畫格數、精靈與音效分支（0x1C66F、0x1C67B、0x1C647、0x1C6B0-0x1C73B），目標數是內層迴圈次數（0x1C55D）；視窗原點與目標的位置決定畫不畫（0x1C596-0x1C5BF）；第 1 個參數不讀，陣列內容固定。目標的位置在堆積上的單位陣列中，指紋寫不出來，但兩邊的快照來自同一份存檔，位置相同 |

```timing
snapshots idle 2
call fd2_animate_floating_damage_queue
call fd2_show_damage_number 123 0x69 0
call fd2_animate_floating_damage_queue
call fd2_animate_spell_impact_per_target 0 0x0D 3 buf2
call fd2_animate_spell_impact_per_target 0 0x09 1 buf2
call fd2_animate_spell_impact_per_target 0 0x19 1 buf2
call fd2_animate_spell_impact_per_target 0 0x16 0 buf2
call fd2_animate_spell_impact_per_target 0 0x08 1 buf2
call fd2_animate_spell_impact_per_target 0 0x12 1 buf2
call fd2_animate_spell_impact_per_target 0 0x13 1 buf2
# the target beyond the left, right, top and bottom edge of the view
set data_fd2_battle_view_window_origin_x 0x16 0x00 0x00 0x00
call fd2_animate_spell_impact_per_target 0 0x0D 1 buf2
set data_fd2_battle_view_window_origin_x 0x06 0x00 0x00 0x00
call fd2_animate_spell_impact_per_target 0 0x0D 1 buf2
set data_fd2_battle_view_window_origin_x 0x0A 0x00 0x00 0x00
set data_fd2_battle_view_window_origin_y 0x10 0x00 0x00 0x00
call fd2_animate_spell_impact_per_target 0 0x0D 1 buf2
set data_fd2_battle_view_window_origin_y 0x04 0x00 0x00 0x00
call fd2_animate_spell_impact_per_target 0 0x0D 1 buf2
marker delay
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
stub fd2_composite_battle_frame
stub fd2_play_sfx_with_handle
track fd2_animate_floating_damage_queue drv mem:data_fd2_battle_floating_damage_queue_count+0:4
track fd2_animate_spell_impact_per_target arg1:v arg2:v mem:data_fd2_battle_view_window_origin_x+0:4 mem:data_fd2_battle_view_window_origin_y+0:4
epilogue fd2_animate_floating_damage_queue
allocation fd2_animate_spell_impact_per_target
```
