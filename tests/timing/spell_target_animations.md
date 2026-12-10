# 法術命中動畫與飄字動畫的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `src/anim/anicombt.c` 的兩個函式：

- `fd2_animate_spell_projectile_paths()` 兩次：第一次佇列是空的（0x1DF78 直接返回）；中間以 `fd2_show_damage_number(123, 0x69, 0)` 照遊戲的做法把 0 號單位的三位數字排進飄字佇列（`fd2_execute_variant_b_heal_cast` 就是這樣接著呼叫的），第二次走完 22 格。
- `fd2_animate_spell_impact_per_target(0, spell_id, target_count, buf2)` 四次：治療術 0x0D 三個目標、咒殺術 0x09 一個目標（27 格，第 0xF、0x13 格另播音效）、行動術 0x19 一個目標（第 3、6 格）、封咒術 0x16 零個目標（內層迴圈 0 次，第 7 格音效）。目標索引陣列是內容全 0 的測試緩衝區 2，也就是每個目標都是 0 號單位；精靈表 `data_fd2_resource_portrait_sheet_ptr` 是遊戲啟動時載入、快照中已經在的那一張（`src/life/main.c`）。

時序敏感的是兩個畫格迴圈：`fd2_animate_spell_projectile_paths` 每格只等 `delay(2)`（0x1DFDA），`fd2_animate_spell_impact_per_target` 每格等 1 個 BIOS tick（0x1C664）。每格的工作是還原工作區（`memmove` 0x25680 byte）、逐目標畫精靈（`fd2_blit_sprite_with_decoded_pixels`）、把戰場視窗拷到畫面（`fd2_blit_rectangle`），都照常執行並計入。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`（`marker`） | 無 | 等待函式：前者以 INT 21h 讀 DOS 時間，後者等 BIOS tick 前進，模擬器中 tick 不會動 |
| `malloc` | 回傳測試緩衝區 0 | 0x1C51F、0x1DF85 配置 0x25680 byte 的工作區備份；快照的 heap 不夠時 CRT 以 INT 31h 要記憶體，模擬器停在那裡。回傳值不是 0 就走正常路徑（0x1C530），位址是哪裡不影響路徑 |
| `free` | 無 | 釋放上一列的區塊（0x1C744、0x1E0C1） |
| `fd2_composite_battle_frame` | 無 | 0x1C517、0x1C74E 在動畫前後各重畫一次戰場，屬於別的單位；工作量隨兩邊快照不同的動畫相位改變，圖塊層的計數由 `composite_battle_frame.md` 負責。動畫的每一格只從備份還原工作區，不依賴這次重畫 |
| `fd2_play_sfx_with_handle` | 無 | 0x1C65C 播放音效，進入 AIL 音效程式庫，屬於別的單位；不寫本函式讀的狀態 |

`fd2_animate_spell_projectile_paths` 套用共用結尾紀錄（0x1E0D6 的 `JMP 0x11452`，只在走完動畫的那次執行）；`fd2_animate_spell_impact_per_target` 套用暫存器搬移紀錄（0x1C5C1）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_animate_spell_projectile_paths()` | 第幾個驅動呼叫、飄字佇列長度 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx` | 沒有參數；0x1DF78 與 0x1E00A 讀佇列長度決定是否返回與內層迴圈次數。佇列的內容由同一個驅動序列排入，兩邊相同 |
| `fd2_animate_spell_impact_per_target(caster_idx, spell_id, target_count, target_idx_array)` | 法術編號、目標數 | 法術編號決定畫格數與音效分支（0x1C66F、0x1C6B0-0x1C73B），目標數是內層迴圈次數（0x1C55D）；第 1 個參數不讀，陣列內容固定 |

```timing
snapshots idle 2
call fd2_animate_spell_projectile_paths
call fd2_show_damage_number 123 0x69 0
call fd2_animate_spell_projectile_paths
call fd2_animate_spell_impact_per_target 0 0x0D 3 buf2
call fd2_animate_spell_impact_per_target 0 0x09 1 buf2
call fd2_animate_spell_impact_per_target 0 0x19 1 buf2
call fd2_animate_spell_impact_per_target 0 0x16 0 buf2
marker delay
marker fd2_wait_n_bios_ticks
stub malloc eax=buf0
stub free
stub fd2_composite_battle_frame
stub fd2_play_sfx_with_handle
track fd2_animate_spell_projectile_paths drv mem:data_fd2_battle_spell_aoe_count_and_fx_queue_idx+0:4
track fd2_animate_spell_impact_per_target arg1:v arg2:v
epilogue fd2_animate_spell_projectile_paths
allocation fd2_animate_spell_impact_per_target
```
