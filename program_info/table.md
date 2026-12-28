# 資料表模組 (table)

`src/table/` 收錄編譯進執行檔的資料表、字串與函式指標表，大部分是唯讀的，另有少數執行時才寫入的陣列。本檔是索引：哪張表
放在哪個檔案、位於哪個位址、由哪個函式取用。欄位意義、數值與讀取端以 [`assets/tables/`](../assets/tables/_index.md)
為準，用法見各模組的文件。

## 檔案總覽

共 14 個檔案。`table.c` 只有函式，其餘 13 個只有資料。「代表」是從該檔挑出的一項，方便在 Ghidra 中定位。

| 檔案 | 內容 | 代表 | 引用它的 `src/` 子資料夾 |
|---|---|---|---|
| `table.c` | 13 個存取函式，見下節 | `fd2_get_item_effect_entry` @ 0x4E56C | `anim`、`battle`、`field`、`gfx`、`input`、`save`、`spell`、`ui_menu` |
| `btltab.c` | 地形的攻防修正、戰場視窗的寬高、章節事件與法術的處理函式表、各職業暴擊率、施法演出的處理函式表 | `data_fd2_battle_job_crit_rate_table` @ 0x5239B | `anim`、`battle`、`gfx`、`spell`、`ui_menu` |
| `btltab2.c` | 雷系法術演出的水平位移與畫格計數、快速攻擊面板的位置、浮動傷害數字的佇列 | `data_fd2_battle_floating_damage_sprite_id_queue` @ 0x53C6C | `anim` |
| `btltab3.c` | 道具、轉職、移動力消耗、可裝備類型、攻擊動畫、法術、敵人、角色、成長、學法術這 10 張表；另有雷系法術演出的狀態與尋路用的堆疊 | `data_fd2_battle_item_effect_table` @ 0x602AD | `anim`、`table`、`util` |
| `chtab.c` | 各章初始化、結束與行動後檢查的處理函式表，標題畫面捲動動畫的閃光列號，第 3、5、7、8、10 章與第 12 章（部分）結束場景的站位 | `data_fd2_animation_title_attract_flash_trigger_rows` @ 0x5204E | `anim`、`battle`、`field`、`life`、`ui_menu` |
| `chtab2.c` | 第 12 章（其餘部分）與第 14、16、17、18 章結束場景的站位、各章戰鬥演出的預設地形、城鎮設施的位置 | `data_fd2_chapter_combat_cinematic_default_terrain_table` @ 0x52363 | `anim`、`battle`、`field`、`gfx`、`ui_menu` |
| `chtab3.c` | 城鎮設施說話者的頭像、各章有沒有城鎮、各章城鎮的資料、過場走位腳本 | `data_fd2_chapter_town_metadata_table` @ 0x6238D | `field`、`save`、`table`、`ui_menu` |
| `gfxtab.c` | 可到達格子的亮度變化順序 | `data_fd2_graphics_range_mark_remap_table_idx_lookup` @ 0x51A97 | `gfx` |
| `anitab.c` | 施法閃光的顏色、ANI.DAT 區塊的處理函式表、循環變色的調色盤 | `data_fd2_animation_palette_cycle_rgb_table` @ 0x60003 | `anim`、`gfx`、`spell` |
| `audtab.c` | 各章我方回合與敵方回合的背景音樂 | `data_fd2_audio_per_chapter_player_turn_bgm_track` @ 0x51E63 | `battle`、`life` |
| `dlgtab.c` | 是／否選項框的圖號、商店對話的文字頁 | `data_fd2_dialog_shop_inventory_full_dialog_text_id_table` @ 0x5265F | `dialog`、`ui_menu` |
| `strtab.c` | 記憶體不足與找不到檔案的訊息、資源檔名、數字格式字串 | `data_fd2_string_resource_filename_fdtxt_dat` @ 0x51A43 | `anim`、`audio`、`dialog`、`field`、`gfx`、`life`、`rsrc`、`spell`、`ui_menu` |
| `uitab.c` | 復活費用、第二種轉職所需的道具、城鎮設施選單的選項位置 | `data_fd2_ui_per_job_revive_cost_table` @ 0x5266B | `anim`、`gfx`、`input`、`ui_menu` |
| `orphan.c` | 沒有程式使用的表，見「沒有用到的存取函式」 | `data_fd2_ui_password_answer_table` @ 0x60181 | `table` |

經存取函式取用的表都在 `.object3`，落在 0x60181～0x634D1。其餘的資料都在 `.object2`，只有循環變色的調色盤（0x60003）與
尋路的堆疊（0x60079）例外，它們也在 `.object3`。

不是所有的表都在 `src/table/`：

- 第 20 章以後的結束場景站位在 `src/field/chend2.c`，畫面閃爍的位移表在 `src/gfx/blitspr.c`。
- 只當作區域陣列初值的資料，寫在使用它的函式裡，`src/table/` 只留註解標明位址範圍。例如 Ghidra 的
  `data_fd2_battle_job_magic_resist_table`（0x51F96）是 `fd2_calc_magic_damage` 的區域陣列 `job_damage_tenths` 的初值，
  函式一開始就把整張表複製到堆疊，之後只讀副本。這張表的內容見
  [`job_magic_resist.md`](../assets/tables/job_magic_resist.md)。

## 存取函式

`table.c` 的 13 個函式各接受一個索引，回傳表中的位址，沒有副作用，也都不檢查索引的範圍。它們在原版是手寫組語函式。每張表
只有自己的存取函式直接引用；其他函式都要經過它取得資料。

### 回傳一筆資料的位址

| 函式 | 表 | 筆數 × 每筆大小 | 索引 | 表的說明 |
|---|---|---|---|---|
| `fd2_get_class_promotion_data_entry` @ 0x4E48D | `data_fd2_battle_class_promotion_data_table` @ 0x615FE | 36 × 2 | 轉職後的 `form_id`（0x20～0x43），函式會減 0x20 | [`class_promotion.md`](../assets/tables/class_promotion.md) |
| `fd2_get_spell_learning_entry` @ 0x4E4A2 | `data_fd2_battle_spell_learning_table` @ 0x626B3 | 20 × 12 | 成長表的 `spell_learning_idx`（0～19） | [`spell_learning.md`](../assets/tables/spell_learning.md) |
| `fd2_get_chapter_town_metadata_entry` @ 0x4E4B9 | `data_fd2_chapter_town_metadata_table` @ 0x6238D | 26 × 31 | 從 0 起算的 `chapter_id`（1～26，即第 2～27 章），函式會減 1 | [`chapter_town_metadata.md`](../assets/tables/chapter_town_metadata.md) |
| `fd2_get_char_growth_entry` @ 0x4E4D1 | `data_fd2_battle_character_growth_table` @ 0x620A1 | 68 × 11 | `form_id`（0x00～0x43）；函式不檢查，敵人升級時會傳入 0x44 以上而讀到表外，見 [`known_bugs.md`](known_bugs.md#13-友軍攻擊使敵人升級) | [`character_growth.md`](../assets/tables/character_growth.md) |
| `fd2_get_char_base_entry` @ 0x4E4E8 | `data_fd2_battle_character_base_table` @ 0x61DA1 | 32 × 24 | `char_id`（0x00～0x1F） | [`character_base.md`](../assets/tables/character_base.md) |
| `fd2_get_enemy_data_entry` @ 0x4E4FF | `data_fd2_battle_enemy_data_table` @ 0x61AF9 | 68 × 10 | 單位編號減 0x44（0x00～0x43），由呼叫者先減 | [`enemy_data.md`](../assets/tables/enemy_data.md) |
| `fd2_get_spell_effect_entry` @ 0x4E516 | `data_fd2_battle_spell_effect_table` @ 0x619FD | 36 × 7 | `spell_id`（0x00～0x23） | [`spell_effect.md`](../assets/tables/spell_effect.md) |
| `fd2_get_job_allowed_items_table_entry` @ 0x4E53E | `data_fd2_battle_job_allowed_items_table` @ 0x6188A | 29 × 7 | `job_id`（0x00～0x1C） | [`job_allowed_items.md`](../assets/tables/job_allowed_items.md) |
| `fd2_get_movement_cost_table_for_job` @ 0x4E555 | `data_fd2_battle_movement_cost_table` @ 0x61646 | 29 × 20 | `job_id`（0x00～0x1C）；有些情形會用別的職業的列 | [`movement_cost.md`](../assets/tables/movement_cost.md) |
| `fd2_get_item_effect_entry` @ 0x4E56C | `data_fd2_battle_item_effect_table` @ 0x602AD | 215 × 23 | `item_id`（0x00～0xD6） | [`item_effect.md`](../assets/tables/item_effect.md) |

每筆大小的單位是 byte。學法術、可裝備類型與移動力消耗的函式在 `src/` 中回傳 `uint8 *`，其餘回傳各自 struct 的 `const` 指標。

道具表的呼叫者最多，有 22 個函式：

- 戰鬥計算（`src/battle/battle.c`）：`fd2_execute_attack_damage_calculation`、`fd2_calculate_combat_hit_outcome`、
  `fd2_check_can_counter_attack`、`fd2_check_can_default_attack_target`、`fd2_recalculate_combat_stats`、
  `fd2_recompute_runtime_char_total_stats`。
- 敵方與友軍的行動：`fd2_ai_score_physical_attack`、`fd2_ai_score_item_use`、`fd2_score_item_candidate`、
  `fd2_execute_ai_item_use`。
- 攻擊的動畫：`fd2_animate_attack_hit_sequence`、`fd2_animate_combat_hit_with_hp_drain`。
- 使用道具的效果：`fd2_apply_use_effect_dispatch`。
- 選單、商店與道具欄：`fd2_player_inline_action_menu_dispatch`、`fd2_item_command_menu_dispatch`、
  `fd2_inventory_grid_input_step`、`fd2_render_inventory_item_grid`、`fd2_render_shop_item_grid`、`fd2_run_buy_item_menu`、
  `fd2_run_sell_item_menu`、`fd2_check_job_can_equip_item`、`fd2_compute_equipped_stats_with_item_preview`。

### 回傳表中存的指標

這兩張表的每一格是一個 4 bytes 的指標，指向長度不固定的腳本，函式回傳的就是腳本的位址。

| 函式 | 指標表 | 格數 | 索引 | 唯一的呼叫者 |
|---|---|---|---|---|
| `fd2_get_attack_anim_pattern_for_weapon` @ 0x4E52D | `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` @ 0x61955 | 21 | 攻擊者武器的道具類型（0～20） | `fd2_animate_attack_hit_sequence` |
| `fd2_get_cutscene_event_script` @ 0x4E7F8 | `data_fd2_chapter_cutscene_event_script_ptr_table_106` @ 0x627D8 | 106 | 過場編號 `event_id`（0～105） | `fd2_cutscene_event_trigger` |

- 攻擊動畫的腳本共 6 段，連續放在 `data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b`（0x619A9），好幾種武器共用同一段。
  每段的第一個 byte 是步數，之後每一步是 2 bytes：圖號與音效編號，音效編號 0xFF 表示不播。
- 過場走位的腳本從 0x62980 起連續放到 0x634D1，在 `src/table/chtab3.c` 是 `cutscene_event_script_data`。

### 沒有用到的存取函式

`fd2_get_password_answer_entry` @ 0x4DB84 回傳 `data_fd2_ui_password_answer_table`（0x60181～0x602AC）的第 `idx` 筆，每筆
3 bytes，共 100 筆。沒有任何程式呼叫這個函式，這張表也只有它引用；推論兩者屬於沒有使用的密碼輸入畫面，見 [cut_content/code.md 的 C001a](../cut_content/code.md#c001a-沒有使用的密碼輸入畫面)。
