# 36: 逐函式改寫全量（workflow）

Status: ready-for-agent
Blocked by: 35

## What to build

依由葉往根的順序把每個遊戲函式改寫完成（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md)、[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[35：逐函式改寫試跑](35-phase3-pilot-one-function.md)

## Acceptance criteria

- [ ] 每個函式走完試跑確認過的六個步驟，行為修正與可讀性改寫分開 commit
- [ ] 手寫組語函式改成兩份實作，組語版逐條相同、C 版以真實輸入差分；ANI 解碼 11 個函式算一組；兩份共用一份英文標頭，任一份改動兩份都重跑
- [ ] 計算類函式做第 2 層，時序敏感函式做逐次呼叫計數；兩種計時快照都沒呼叫到時，判斷者補拍狀態快照並過狀態檢查
- [ ] review 發現的行為差異一律改成原版行為；原版本身的 bug 照樣保留，只在註解與已知 bug 文件標明；playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [ ] C 版在 ANI 筆數為 0 時是否照原版跑 2^32 次，由判斷者決定並記下理由
- [ ] 發現第 1 階段紀錄錯誤：只影響該函式內部者在可讀性改寫 commit 修正並註明原因，影響詞彙者走補充請求，修正後重跑點名
- [ ] 詞彙補充請求排成佇列由單一審核 agent 處理，提出請求的函式先暫停；審核通過後由審核者在主線改 header，改名由腳本轉錄到 src/、Ghidra 與紀錄；意義被推翻時列出受影響且已改寫的函式重看，給使用者摘要
- [ ] Ghidra 修改併入合併佇列，每個函式改完都存檔、匯出快照、commit；中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] 每合併滿 100 個函式跑一次完整案例集
- [ ] 本票「殘留提醒」一節列的每一處都已處理
- [ ] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異

## 殘留提醒

由實作票 02、04 填入，每處附檔案、函式名與位址；處理該函式時一併處理。

### 1. sleep 註解殘留

runtime_char +0x26 在 src/ 已叫 `status_paralysis_flag`，遊戲的 36 個法術名稱也沒有睡眠或冰凍類（`assets/proper_nouns.md` 法術表）；下列註解仍把這個欄位或狀態稱為 sleep、asleep、睡眠，或沿用舊欄位名 `bStatus_sleep_flag`／`status_sleep_flag`、舊函式名 `fd2_check_all_player_acted_or_asleep`（現名 `fd2_check_all_player_acted_or_incapacitated`）。各處實際指哪個狀態由判斷者依 asm 決定。

src/ 註解：

| 檔案 | 函式或資料 | 位址 | 殘留 |
|---|---|---|---|
| `src/gfx/rndscene.c` | `data_fd2_graphics_char_sprite_shake_jitter_bit` | 0x53A04 | 「sleep shake-jitter」「sleep status」 |
| `src/gfx/rndscene.c` | `data_fd2_graphics_char_sprite_paint_jitter_tick_latch` | 0x53A08 | 「sleep shake jitter bit」 |
| `src/gfx/rndscene.c` | `fd2_paint_char_sprite_at_world_pos` | 0x127E0 | 「sleep-status shake jitter」「when sleeping」「sleeping forces palette 0」；程式讀的是 `status_paralysis_flag` |
| `src/gfx/rndscene.c` | `fd2_paint_char_sprite_at_world_with_mode` | 0x1DA16 | 「NO sleep-status handling」（對照 0x127E0 的麻痹處理） |
| `src/gfx/rndstat.c` | `fd2_render_mini_char_status_panel` | 0x18C6D | 「sleep/status indicator」「(sleep indicator)」「sleep indicator byte」；程式讀的是 `status_flags_block[0]`，`types.h` 標為 level |
| `src/spell/spelleff.c` | `fd2_cast_status_cure_spell` | 0x22AF6 | 「0x26 = bStatus_sleep_flag」 |
| `src/spell/spelleff.c` | `fd2_cast_status_inflict_spell` | 0x22D1B | 「sleep / silence / freeze / paralyze」 |
| `src/gfx/blittile.c` | `fd2_tile_blit_24x24_with_remap_table` | 0x4DD52 | 「sleep purple」 |

Ghidra plate／PRE 註解（快照 `ghidra_snapshot/comments.txt`）：

| 函式或資料 | 位址 | 殘留 |
|---|---|---|
| `fd2_save_runtime_char_to_template` | 0x11506 | 「poison/sleep/etc.」 |
| `fd2_game_main_loop` | 0x117E7 | 「asleep」兩處、舊函式名；區域變數 `sleep_flag_zero` |
| `fd2_paint_char_sprite_at_world_pos` | 0x127E0 | 「sleep shake」「Sleep status shake」「bStatus_sleep_flag」兩處、「sleeping-char visual」 |
| `fd2_check_all_player_acted_or_incapacitated` | 0x13565 | 「the earlier "asleep" name was a misnomer」（改名流水帳） |
| `fd2_score_spell_candidate` | 0x15B77 | 「bStatus_sleep_flag」兩處、「paralysis/sleep flag」 |
| `fd2_render_mini_char_status_panel` | 0x18C6D | 與 src/ 同三處 |
| `fd2_run_full_turn_cycle` | 0x1A30B | 舊函式名、「bStatus_sleep_flag」 |
| `fd2_calc_magic_damage` | 0x1C75E | 「sleep / silence / freeze, id 10..12」 |
| `fd2_npc_turn_phase_team1` | 0x1D80B | 「bStatus_sleep_flag」「asleep/disabled」 |
| `fd2_check_can_default_attack_target` | 0x1DEBE | 「bStatus_sleep_flag」「睡眠中」「睡眠」 |
| `fd2_check_can_counter_attack` | 0x1F0DC | 「bStatus_sleep_flag」「睡眠不可反擊」 |
| `fd2_check_char_status_immunity` | 0x1F183 | 「睡眠/沉默/中毒/凍結」 |
| `fd2_cast_status_cure_spell` | 0x22AF6 | 「De-Sleep type spells」 |
| `fd2_cast_status_inflict_spell` | 0x22D1B | 「sleep / silence / freeze / paralyze」 |
| `fd2_chapter_09_end` | 0x235BC | 「asleep/disabled」 |
| `fd2_chapter_10_end` | 0x235F9 | 「asleep/disabled」「status_sleep_flag」兩處、「sleep flag」「asleep」 |
| `fd2_chapter_10_init` | 0x3332B | 「to sleep at full sleep counter」「status_sleep_flag」兩處、「sleep-locked」 |
| `fd2_tile_blit_24x24_with_remap_table` | 0x4DD52 | 「sleep purple」 |
| `data_fd2_battle_anim_phase` | 0x51A83 | 舊函式名 |
| `data_fd2_ui_play_active_flag` | 0x51AAC | 舊函式名（PRE 與 PLATE 各一） |
| `data_fd2_animation_status_overlay_flicker_color_template` | 0x51F15 | 「poison/curse/sleep」 |
| `data_fd2_graphics_char_sprite_shake_jitter_bit` | 0x53A04 | 「sleep shake-jitter」「sleep status」「status_sleep_flag」 |
| `data_fd2_graphics_char_sprite_paint_jitter_tick_latch` | 0x53A08 | 「sleep shake-jitter bit」 |
| `data_fd2_battle_runtime_char_array_ptr` | 0x53A45 | 舊函式名 |

不算殘留：`src/battle/btl_aitg.c` 與 `src/battle/btl_turn.c` 說明「沒有 sleep」的句子、0x13FD4 plate 的同類說明，以及 `src/gfx/palette.c` 與 0x25052 plate 指延遲的 sleeps。

### 2. 0x2CF71 的 plate

`src/gfx/rndmenu.c` 的 `fd2_render_chapter_intro_overlay`（0x2CF71）：兩張 pose 表的名稱在 src/ 與 Ghidra 都已改正（0x52635 = `data_fd2_chapter_intro_portrait_pose_x_column_table`，直接相加、X；0x52647 = `data_fd2_chapter_intro_portrait_pose_y_row_table`，乘 0x1C8 行距、Y），但 Ghidra plate 的「Globals touched」段仍把 0x52635 寫成 `..._pose_y_row_table`、0x52647 寫成 `..._pose_x_column_table`，結尾 NOTE 段也還在說「名稱與用途相反」。改成現在的 primary 名稱，並刪掉 NOTE 段。

### 3. 0x344C2 的 plate

`src/field/chevt1.c` 的 `fd2_chapter_event_handler_09__ch3_char_cond`（0x344C2）：Ghidra plate 的 Effect 段結尾「The name 沃斯 used in an earlier note is unverified and not in the 32-char roster.」是過去修正的流水帳，要刪掉。

### 4. 0x51B91 多餘的標籤

`data_fd2_battle_ai_post_action_consequence_table`（0x51B91，`src/include/globals.h` 宣告、`/pointer[90]`）在 Ghidra 除了 primary 名稱，還有一個非 primary 的 USER_DEFINED 標籤 `ai_post_action_consequence_table`，要刪掉。另外 `src/battle/btl_turn.c` 的 `fd2_fire_chapter_turn_events_for_phase`（0x1A813）的 plate 以 `fix_off32_00051b91` 稱呼這張表；`fix_off32_` 標籤由腳本刪除後，這段 plate 要改用 primary 名稱。

### 5. 沒有 fixup 的誤建參考

Ghidra 分析時把下列指令的數值當成位址，建了指向程式碼物件的 DATA 參考；這些指令都沒有 LE fixup 存著該目標，所以運算元不是位址（實作票 04 的涵蓋率報告「references of game functions into the code objects that no fixup backs」一節）。刪掉這些參考。

| 函式 | 指令位址 | 指令 | 誤建參考 | 數值的實際意義 |
|---|---|---|---|---|
| `fd2_wait_n_bios_ticks` | 0x17AD6 | `ADD EAX,0x10000` | 0x10000 | BIOS 計時（0x46C 的 16 位元值）倒轉時補上 65536 |
| `fd2_tick_summon_spell_setup_pre_animation_8slot` | 0x26178 | `MOVSD ES:EDI,ESI` | 0x10000 | 從 0x523E1 複製的資料值 0x10000；0x523E1 沒有 fixup |
| `fd2_load_save_and_init_engine` | 0x103BE | `PUSH 0x32a00` | 0x32A00 | `fwrite` 的筆數，207360 byte = `FD2.TMP` 的大小 |
| `fd2_load_portrait_to_cache` | 0x110A3 | `PUSH 0x32a00` | 0x32A00 | `malloc` 的大小（同上） |
| `fd2_restore_portrait_cache_from_tmp` | 0x29136 | `PUSH 0x32a00` | 0x32A00 | `malloc` 的大小（同上） |
| `fd2_restore_portrait_cache_from_tmp` | 0x29149 | `PUSH 0x32a00` | 0x32A00 | `fread` 的筆數（同上） |
| `fd2_play_final_chapter_30_ending` | 0x2C449 | `PUSH 0x36b00` | 0x36B00 | `malloc` 的大小，224000 byte |
| `fd2_play_final_chapter_30_ending` | 0x2C45A | `PUSH 0x36b00` | 0x36B00 | `memset` 的長度（同上） |

依據：[spec](../spec.md)。
