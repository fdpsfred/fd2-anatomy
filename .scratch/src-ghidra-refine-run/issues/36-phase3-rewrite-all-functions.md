# 36: 逐函式改寫：一般函式（workflow）

Status: ready-for-agent
Blocked by: 35

## What to build

把不是手寫組語、也不是時序敏感的遊戲函式改寫完成（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節）。641 個遊戲函式中，手寫組語 68 個屬於[第 63 張](63-phase3-handwritten-asm.md)，時序敏感的一般 C 函式 79 個屬於[第 64 張](64-phase3-timing-sensitive-c.md)，其餘約 494 個（含計算類）屬於本票；確切的單位清單以[第 61 張](61-phase3-dispatch-and-queues.md)的工具依判斷者紀錄算出的為準。三張票共用同一套派工工具、合併佇列、Ghidra 對齊佇列與里程碑，可以同時進行。

開工條件：[第 35 張](35-phase3-pilot-one-function.md)的推算已交使用者看過，使用者同意以 workflow 開跑。

編排者不經手逐筆清單：每個單位的後續事項、殘留提醒與第 1 階段的 note 由派工工具寫進該單位的工作包，改寫者自己讀；agent 只回傳摘要。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)

## Acceptance criteria

- [ ] 每個函式走完第 35 張確認過的步驟，行為修正與可讀性改寫分開 commit
- [ ] 每個函式依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」：機器碼比對全部相同的可讀性改寫走快速通道，其他走完整路徑；整局差分每個函式在自己的 worktree 各跑一次、通過才排隊合併，不做批次；所有 worktree 合起來同時最多 4 個 DOSBox-X
- [ ] 合併佇列每合併一個單位，就把涵蓋結果寫進涵蓋名單與 golden 函式名單、把主線建置存進共用快取並清掉舊的
- [ ] 「只做靜態 review」的函式隨改寫累積成一份清單，理由「案例集沒有走到」與「原版沒有呼叫者」分開標示，交實作票 37
- [ ] 計算類函式做第 2 層；起始狀態現有快照到不了時，以[第 62 張](62-state-snapshot-capture.md)的工具補拍
- [ ] review 發現的行為差異一律改成原版行為；原版本身的 bug 照樣保留，只在註解與已知 bug 文件標明；playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [ ] 發現第 1 階段紀錄錯誤：只影響該函式內部者在可讀性改寫 commit 修正並註明原因，影響詞彙者走補充請求，修正後重跑點名
- [ ] 詞彙補充請求排成佇列依序審核（每個請求一個審核 agent），提出請求的單位先暫停；審核通過後由審核者在主線改 header，改名由腳本轉錄到 src/、Ghidra 與紀錄；意義被推翻時列出受影響且已改寫的單位重看，給使用者摘要
- [ ] Ghidra 修改走 Ghidra 對齊佇列（與合併佇列分開，一次一個單位），每個單位改完都存檔、匯出快照、commit；中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] 三張改寫票合計每合併滿 100 個單位（策略試跑若砍到第 3 步則為 200 個）跑一次完整案例集：正式建置只跑重建版、原版取共用快取；golden 與單元測試整套跑，golden 函式名單整份重新產生
- [ ] 本票「殘留提醒」一節列的每一處都已處理
- [ ] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異
- [ ] 每個里程碑的 token 與時間記在 Comments；每單位平均超過第 35 張推算的 2 倍時停下交使用者

## 殘留提醒

由實作票 02、04、05 填入，每處附檔案、函式名與位址；處理該函式時一併處理。第 61 張把這一節轉成 `phase3_reminders.tsv` 並分進各單位的工作包；屬於手寫組語或時序敏感函式的項目由第 63、64 張處理，本票的驗收只管屬於本票單位的項目。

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

`data_fd2_battle_ai_post_action_consequence_table`（0x51B91，`src/include/field.h` 宣告、`/pointer[90]`）在 Ghidra 除了 primary 名稱，還有一個非 primary 的 USER_DEFINED 標籤 `ai_post_action_consequence_table`，要刪掉。另外 `src/battle/btl_turn.c` 的 `fd2_fire_chapter_turn_events_for_phase`（0x1A813）的 plate 以 `fix_off32_00051b91` 稱呼這張表；`fix_off32_` 標籤由腳本刪除後，這段 plate 要改用 primary 名稱。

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

### 6. 過時的 stack reference

下列函式從某個位址之後，一般堆疊運算元上 Ghidra 存的 stack reference 缺了；在目前狀態重跑 Ghidra 自己的堆疊分析（`NewFunctionStackAnalysisCmd`）會產生與獨立推算完全相同的位移（實作票 05 的 `tools/frame/`，`frame.tsv` 中 `cause` 為 `stale` 的列，共 87 筆）。處理該函式時對它重跑堆疊分析，之後 `tools/frame/frame.py` 這些列應變成 `match`。

| 函式 | 入口 | 筆數 | 範圍 |
|---|---|---|---|
| `fd2_ai_score_item_use` | 0x1567E | 6 | 0x157CC～0x1586A |
| `fd2_play_dialog_open_animation` | 0x165AC | 4 | 0x16764～0x16836 |
| `fd2_render_status_screen_static_layout` | 0x17EEF | 5 | 0x17F59～0x17FB2 |
| `fd2_inventory_grid_input_step` | 0x1B9DE | 2 | 0x1BA04～0x1BB49 |
| `fd2_play_final_chapter_30_ending` | 0x2C405 | 50 | 0x2C492～0x2C9D2 |
| `fd2_animate_party_addition_with_appear_effect` | 0x32999 | 17 | 0x32A0A～0x32D05 |
| `fd2_chapter_event_handler_4c__ch29_major_cinematic` | 0x35D60 | 3 | 0x35E18～0x35E4C |

### 7. Ghidra 存的清除量是未知

下列函式在 Ghidra 的 stack purge 是未知（重跑堆疊分析也不變）。它們本體內沒有 RET，RET 都在尾端跳入（或落入）的片段裡；依指令推算，可到達的 RET 都是不帶 n 的 `RET`，清除量是 0（實作票 05 的 `report.txt`「game functions whose stored Ghidra purge is unknown」）。處理該函式（與其片段同組）時把清除量設成 0，並以 `watcom_abi.md` 對照呼叫慣例。`fd2_chapter_30_end`（0x25757）不返回，清除量未知是正確的，不改。

| 函式 | 入口 | 走到的 RET |
|---|---|---|
| `fd2_load_save_and_init_engine` | 0x10010 | 0x22BC5 |
| `fd2_load_chapter_portraits_and_dump_tmp` | 0x10B4E | 0x10C4F |
| `fd2_init_runtime_char_for_battle` | 0x10C50 | 0x11018 |
| `fd2_init_runtime_char_from_base_growth` | 0x112A5 | 0x11459 |
| `fd2_recompute_runtime_char_total_stats` | 0x1145A | 0x11505 |
| `fd2_cutscene_event_trigger` | 0x1366A | 0x1399B |
| `fd2_assemble_dialog_frame_layered` | 0x168B6 | 0x11459 |
| `fd2_execute_offensive_targeted_spell` | 0x21227 | 0x211A3 |
| `fd2_execute_offensive_full_screen_flash_spell` | 0x213B7 | 0x211A3 |

依據：[spec](../spec.md)。

## Comments
- 下面第 17、20、25 張的交接中，關於手寫組語函式與計數規格的部分由第 63、64 張處理（那兩張的 Comments 與驗收條件有同樣的內容）。
- 第 17 張交接：每改一個手寫組語函式，都要在 `tests/asm_align/functions.tsv` 加 `asm` 列，否則建置的點名失敗；版面差異寫進 `tests/asm_align/flow_exceptions.tsv`。ANI RLE 那一對留在 `anim/anidec.c` 時的尾段合併紀錄，寫法可參考 `tools/asm_align/testdata/flow_exceptions_merge.tsv`。
- 第 20 張交接：手寫組語函式 C 版的「以真實輸入差分」用 `tools/func_io/`：每個函式（ANI 解碼一組）寫一份 ` ```funcio ` 規格，參數處理、回傳值位元數、指標欄位由判斷者依 asm 決定，寫法可參考 `tests/func_io/`。兩種計時快照都沒呼叫到的函式，以 `case` 的檔案或快照資料給真實輸入。
- 第 21 張交接：每個函式改完 Ghidra 後跑 `tools/ghidra_align/ghidra_align.py --only <函式>` 到零差異。保留的 flow override 寫進 `rebuild_info/records/ghidra/flow_overrides.tsv`（附理由），確定沒有 src/ 定義的片段寫進 `no_src.tsv`。現況基準與各 kind 的筆數記在第 21 張。
- 第 24 張交接：處理每個函式時，跑 `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，從 `workspace/proper_noun_occurrences/occurrences.tsv` 篩出 `side` 為 src 而位置在該函式內、或 `side` 為 ghidra 而 where 是該函式入口、本體內位址或其變數的列，逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 列是對照表的正確識別字）。header 與資料的部分由第 2 階段處理。
- 第 25 張交接：每個函式的關卡照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第三級走。時序敏感一般 C 函式的計數規格與手寫組語函式的 C 版差分規格分別寫在 `tests/timing/`、`tests/func_io/`（加進各自 `_index.md` 的表）。全部手寫組語函式改寫完成時，刪掉 `rebuild_info/equivalence/rules.md`「手寫組語函式」一節中「src/ 目前還沒有依這個規則改寫」那段現況描述，並把其後量測可攜 C 的段落改寫成「為什麼不能只用可攜 C」的依據。
- 第 28 張交接：第 1 階段判斷者在紀錄的 `note` 中記下的 src/ 問題由改寫該函式時處理。已知一項：`fd2_blit_sprite_raw_with_header`（`M:0004e9cd:R` 的 note）的迴圈尾是 `DEC DX`／`JNZ` 的後測迴圈，高度 0 時複製 65536 列，但 `src/gfx/blitspr.c` 的註解寫高度 0 仍畫一列；C 版的 uint16 do/while 行為相同，只有註解要改。
- 第 28 張交接（判斷者回報、改寫時依 asm 核對）：
  - `fd2_blit_sprite_raw_with_header`：`src/gfx/blitspr.c` 以 `memmove` 對應 0x4E9D8 的 `REP MOVSB`。來源與目的區重疊時，原版是由前往後逐 byte 複製，與 `memmove` 的語意不同；要確認呼叫端不會重疊，否則改成與 `REP MOVSB` 一致的前向複製。
  - `fd2_tile_blit_24x24_with_remap_table`（0x4DD52）：`src/gfx/blittile.c` 的註解說它用於屬性色調與狀態效果疊色，唯一呼叫者是游標疊加路徑。但唯一呼叫點 0x12C00（`fd2_blit_animated_tile_at_pos`）在 0x12B80～0x12B98 取的轉換表，是 [0x53A6D] 表中以 byte [[0x53C1F]+0x51A97] 為索引的項目，條件是 0x12BD6 讀到的地圖格 +7 byte 不是 0xFF。
  - `fd2_check_char_status_immunity`：`src/battle/battle.c` 的註解說回傳「對狀態效果或地形加成免疫」，但 0x1F183～0x1F1CB 只檢查頭像 +0x07 不是 0x1C，以及職業 +0x20 是 0x13 或種族 +0x1F 是 4／5。17 個呼叫者中也有 0x2CA0E（`fd2_tick_walk_step_footstep_sfx`）與 0x2A8CC（`fd2_play_spell_cast_sequence`），函式名稱與註解要依呼叫者的用途核對。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 36 的 489 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。依函式逐一處理（`unit` 欄是回報的單位，內容寫明涉及的函式與 asm 位址）；同一處重複回報的（例如第 100 與 181 則）合併處理。
- 第 32 張交接（`runtime_char` 設計，紀錄 `rebuild_info/records/data/runtime_char.md`）：src/ 程式碼已改用新欄位名，註解中的舊欄位名（`sprite_state`、`portrait_id`、`status_flags_block`、`combat_aux_block`、`exp_carry`、`dx_current`、`stat4_current` 等）留給改寫各函式時更新。另有幾處註解與 asm 不符：(1) `src/field/chevt1.c`、`chevt2.c` 把 AI 行為類別值 0／3 寫成「disarm」或「AI control flag」（0x349C1、0x351D0、0x351DE、0x3569A、0x356A8、0x34E52、0x34F33、0x3509B、0x350AE、0x350C3、0x360CA、0x34ED9、0x34EF2）；(2) `chevt2.c` 的 handler_30 寫成 JMP 到 0x34F02，實際目標是 0x34F39（0x351E4）；(3) `src/spell/spelleff.c` 的 `bStatus_sleep_flag` 實為麻痺（0x22B7F）；(4) `src/battle/btl_aisc.c` 的「heal-boost doubles」（0x15C53）其實是 AI 類別值的最低位元。
- 第 32 張交接（`rest_gfx_palette` 設計）：`fd2_tick_chapter_palette_animation` 的函式標頭寫「Slow cycle: every 4 BIOS ticks」與 asm 不符，實際是 tick 差值大於 4 或為負時才前進（0x12995-0x12998、0x129A8-0x129AA），改寫該函式時改正。`src/gfx/palette.c` 各函式標頭中提到 0x3F、0x40、0x28、0xE0 的說明，改寫時改用 `gfx.h` 的 `enum vga_dac`、`enum palette_blend`、`enum palette_cycle` 的常數名。
- 第 32 張交接（`glyph_blit_state` 設計）：(1) `fd2_blit_sprite_with_stride_setup`（0x4E9E4）、`fd2_blit_sprite_with_stride_loop`（0x4E9FF）、`fd2_blit_glyph_1bpp_with_outline`（0x4EA2A）三個函式在 Ghidra 的 plate 是與 src/ 標頭不同的舊文字，還寫著 `wPitch` 等 7 個舊欄位名，對齊時整份換成 src/ 標頭。(2) `fd2_blit_glyph_1bpp_with_outline` 的 src/ 本體以 `data_fd2_graphics_glyph_blit_state.bg_color` 判斷要不要填背景並取填入值，原版在 0x4EA70-0x4EA7C 直接用暫存器 AL（第 7 個參數的低 byte），+3（0x627A6）寫入後沒有任何讀取；行為相同，改寫時照 asm 改（`phase1_followups.tsv` 第 93 則）。
- 第 60 張交接（`base_screen_buffer` 設計，紀錄 `rebuild_info/records/data/base_screen_buffer.md`）：(1) `src/gfx/rndstat.c` 的 `fd2_dialog_sprite_blit_mirrored(0xa9017, ...)` 在 asm 中推入的是 EBX，也就是 0x16564-0x16569 算出的 0xA0000 加 [0x53C67]（0x165A1）；src/ 應寫成 `data_fd2_dialog_active_portrait_blit_offset + SCREEN_BASE`，這會改變產生的程式碼，改寫該函式時處理。(2) src/ 註解中提到 0xA0000、64000 的文字（約 130 行）在改寫到該函式時改成引用 `SCREEN_BASE`、`SCREEN_SIZE`。(3) ANI 解碼器的第一個設定值（0x52760）是每個區塊要寫出的 byte 數，不是寬度或列距（0x36C80-0x36C84、0x36B96-0x36BAF、0x36BB2-0x36BCB、0x20485）；全域與參數的名稱由第 2 階段的單位決定，`src/anim/anidec.c` 的註解「Row stride in bytes」在改寫時改正。
- 第 60 張第一批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）的「## 交出的事項」中標明「第 36 張」或「逐函式改寫」的項目由本票處理，內容含 asm 位址，改寫到該函式時讀紀錄原文：`base_work_area_geometry`（`fd2_composite_battle_tile_map` 背景路徑寫死 0x1C8、`fd2_tile_blit_24x24_solid_color` 把列距參數的低 byte 當填色值，都是原版行為要保留）、`base_composite_area`（`pWorkbuf_64k` 改名與「128K work buffer」註解）、`base_bios_tick`（`src/life/main.c` 的字面位址 0x46C 改用 `BIOS_TICK_WORD`，重播建置的畫面要重新確認；`fd2_play_class_promotion_cinematic` 少一次沒有作用的 tick 讀取；`phase1_followups.tsv` 第 13 則已完成）、`consts_char_id`（`form_id >= (int)UNIT_ID_BASE` 的寫法、把 +0x07 叫 portrait 的註解與區域變數）、`consts_job_id`、`consts_race_id`（archetype 改成 race 的註解）、`consts_fdtxt_page`、`consts_exp_level_rule`（等級 30 歸零對所有角色成立、`ap_divisor` 等區域變數其實是經驗值除數）、`consts_status_effect_rule`、`consts_promotion`（後續事項 511 的「目標職業」改成形態編號、兩處有號比較的寫法）、`consts_item_use_effect`（0x21024 推入的是暫存器不是立即數；0x05／0x0D 是回復、0x17 是傳送的註解）、`consts_special_attack_multiplier`（法術名稱配錯的標頭註解、`portrait_x3`）、`consts_target_candidate_buffer`（`target_buf[100]` 可改用常數）、`consts_hp_bar_geometry`（滿格 0x46 段的註解）、`consts_ch16_rule`、`consts_spell_data`。
- 第 60 張第二批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）「## 交出的事項」中標明「第 36 張」或「逐函式改寫」的項目由本票處理，改寫到該函式時讀紀錄原文（含 asm 位址）：`enemy_data`（`fd2_init_runtime_char_for_battle` 的有號比較與零擴展讀取、`> (int)UNIT_ID_BASE - 1` 的暫時寫法、`fd2_get_enemy_data_entry` 等標頭）、`inventory_slot`（裝備類別分界對齊原版的 32 位元有號比較、`(int)EQUIP_CLASS_ARMOR_FIRST_ITEM - 1 <` 的暫時寫法、「spellbook」註解）、`consts_figani_resource`（以 `anim_sheet`、`anim_frame` 欄位存取 FIGANI 檔頭與姿勢資料塊的 14 個函式、姿勢表參數與區域變數的名稱）、`object2_00051ee5`（對話框收合／展開範本拆表後的標頭與 `corner_state[4]`、色帶起點色號表的註解）、`object2_000539a0`（抖動位元改成 `uint32` 會改變 FD2.EXE、`fd2_wait_for_input_with_idle` 多讀一次 tick、戰鬥氣泡的防守方／攻擊方）、`object2_00053a49`（標頭中的舊名 `large_game_state_buffer`、繪製函式目的緩衝區參數改成 `uint8 *` 後拿掉 123 處 `(uint32)` 轉型）、`object2_0005202c`（地震抖動參數拆成三個陣列、標題捲動動畫的區域變數 `music_*` 與 `uint8` 寬度）。另外三項沒有寫成「第 36 張」但屬於改寫函式時的事：`character_growth` 給編排者的 `fd2_get_char_growth_entry`（0x4E4D1）標頭與 Ghidra plate（索引是形態編號 0x00–0x43、回傳 `character_growth *`）；`enemy_data` 的 `fd2_get_enemy_data_entry` 標頭；`object2_00051ee5` 給編排者的 `rebuild_info/records/functions/fd2_text_dialog_typewriter_loop.md`「只以位址傳出的堆疊實體」改成 `data_fd2_dialog_prompt_expand_template` 的第 0、1 項（0x19966-0x1996C）。
- 第 60 張第三批交接：下列設計紀錄（都在 `rebuild_info/records/data/`）「## 交出的事項」中標明「第 36 張」或「逐函式改寫」的項目由本票處理，改寫到該函式時讀紀錄原文：`object2_0005202c`（`fd2_title_attract_and_main_menu` 的 `music_*` 區域變數與 0x1F894 的 plate）、`object2_00053a79`、`object2_00053a7d`（`fd2_display_dialog_scene` 的 `text_base` 與 `fd2_load_dat_resource` 的參數改成指標後拿掉轉型）、`param_fd2_blit_24x24_at_window_relative_pos`（`fd2_paint_cursor_overlay_pattern` 標頭引用 `enum cursor_sprite`）、`object2_000514ca`（游標疊圖模式、視窗寬高等舊說法的標頭，`fd2_set_battle_anim_phase_to_1` 的名稱）、`object2_000521b3`（章末函式改成整段陣列複製）、`object2_00053a5d`（圖塊屬性、格事件編號、敵方阻擋標記的標頭與區域變數）、`object2_00052539`（ANI 解碼器的標頭與「row」函式名、`fd2_load_state_from_selected_slot` 第 4 步、21 張表改成區域陣列初值、`fd2_ail_set_alloc_fnptr`／`fd2_ail_set_free_fnptr` 可能是 AIL 函式庫的介面）、`object2_00053a4d`（`terrain_class`、`target_race_id`、`blink_period`、0x19C4B 的比較寫法）、`object2_00053a6d`（色盤轉換表的 `sprite_addr` 等名稱）、`consts_job_id`。
- 第 60 張第四批交接：同上，改寫到該函式時讀紀錄原文：`object2_00052539`（四個事件函式的 `uint8 drop_entry[3]` 改成 `drop_record` 結構指定，`fd2_process_battle_drop_entries` 第 3 個參數是 `drop_record` 陣列）、`object3_00060000`（`src/util/pathfnd.c` 標頭與參數說明的「primary／secondary cost table」、四個函式 plate 的舊全域名，`tm`／`af` 參數可改成指標）、`param_fd2_dialog_sprite_blit_normal`（`fd2_render_chapter_intro_dialog_panels` 的 plate：左右面板其實是上下捲動指示）、`param_fd2_load_chapter_portraits_and_dump_tmp`（呼叫端把出場群組說成 portrait set 或 race 的註解，`fd2_show_chapter_dialog_with_portrait_set_1` 的名稱）、`param_fd2_display_dialog_scene_1`（`fd2_render_save_slot_grid` 標頭把頁 0x202、0x225 說成精靈）、`object2_00053f42`（城鎮選單游標、清單項數與法術演出 color／jitter／phase 的舊名與舊說法，在 src/ 標頭與 Ghidra 函式 plate；繪製與音效函式的緩衝區參數改成指標後拿掉 `(uint32)` 轉型）。
- 第 60 張第五批交接：同上，改寫到該函式時讀紀錄原文：`params_anim_anicombt`（`fd2_show_damage_number` 的 `marker_char`／原型的 `type` 是「數字 0」精靈的索引，標頭的 '^'／'i'／'_' 說法要改；`fd2_animate_status_effect_overlay_flicker` 的 `status_kind` 是法術編號）、`params_anim_aniui`（`fd2_animate_party_addition_with_appear_effect` 的 `target_race_id` 與 aniui.c、chevt1.c 的 race／party slot 說法改成出場群組）、`params_anim_anidec`（`fd2_ani_decoder_set_target_buffer` 標頭的參數對應與「每幀一次」，三個列處理函式的「target_width」與區域變數 `width`）、`params_battle_battle`（`fd2_flash_char_hit_sprite` 標頭的章節與角色槽、`fd2_cast_spell_11_ap_boost` 的「intentional cost-table mapping」、`fd2_cast_status_cure_spell` 的「heal +10 HP」）。
- 第 60 張第六批交接（`object2_00053a81` 的套用者回報）：`src/anim/aniwalk.c` fd2_walk_step_up 的 `scroll_delta_y = -WALK_STEP_PIXELS_PER_FRAME * WORK_AREA_PITCH;`（原本的 `0xFFFFF8E0`）讓 Watcom 多出一個 W106 警告，產生的程式碼不變；改寫這個函式時挑一個不產生警告、指令仍相同的寫法（同一檔 fd2_walk_step_left 的 `-WALK_STEP_PIXELS_PER_FRAME` 沒有警告，可對照）。
- 第 60 張第六批交接：`object2_00053a81`（`8da88353`）的「## 交出的事項」第 3、5 則，改寫到該函式時讀紀錄原文：(1) 全域宣告型別造成的指令差異：dialog.c 1075、menucfg.c 266、status.c 897、904、promote.c 892、938 的 `(uint32)` 轉型拿掉就是原版的有號指令；0x53AA9～0x53AB5 改成 `int32` 時 fd2_cast_earthquake_spell_with_screen_shake、fd2_execute_ai_item_use 與 btl_aitg.c 267-271 的比較會回到原版；0x53BF7 宣告成 `runtime_char *` 時 fd2_chapter_transition_menu 更接近原版但另 6 個函式會改變。第 2 階段的關卡要求 FD2.EXE 不變，所以這類「讓指令回到原版」的型別修正都留給本票。(2) 函式標頭：fd2_tick_chapter_palette_animation 的「every 4 BIOS ticks」是大於 4 個 tick（0x12995）；chevt2.c fd2_chapter_event_handler_52__ch30_major_cinematic 的「downstream scheduler」是事件 0x51（0x35F7E）；fd2_cutscene_event_trigger 與 fd2_set_vga_palette_range 標頭的「淡入」是逐步變暗（0x138DA、0x11D91）。(3) 標頭註解中的舊名：main.c 41、chpost.c 428、aniend.c 335 的 `data_fd2_chapter_event_or_battle_end_code` 已改名 `data_fd2_battle_end_code`。
- 第 60 張第六批 B 交接：同上，改寫到該函式時讀紀錄原文（都在 `rebuild_info/records/data/`）：`param_fd2_composite_battle_tile_map`（`fd2_composite_battle_tile_map` 標頭「22 個呼叫者都傳 13×8」不對，走路與震動畫面多畫一列或一欄；src_stride 可引用 `enum parallax_bg_width`）、`param_fd2_load_dat_resource`（`fd2_load_chapter_background_layers` 標頭「all others -> idx 0x10」與 0x1085A-0x10888 不符；`fd2_play_final_chapter_30_ending` 標頭把 TAI.DAT[3] 稱為 backdrop sprite，其實是空白佔位）、`params_anim_anicine`（`fd2_animate_spell_hit_cinematic` 的 `spell_type_idx` 是 `spell_id`）、`params_anim_anisummn`（九個處理函式的第 5 個參數原版以 `MOVZX byte` 讀，可改成 `uint8` 並一起決定處理函式表元素型別與 Ghidra enum 大小；推論，要以建置核對）、`params_field_chevt1`（`fd2_chapter_event_handler_08__ch13_first_time` 標頭的「the lord (char 0)」是戰場陣列第 0 個角色槽）、`params_battle_btl_init`（chevt1.c `fd2_chapter_event_handler_2e__ch19_reinforcement` 標頭的 0x1B 可寫 `CHAR_BANAROSIA`）、`params_field_chevt2`（`fd2_wrap_cinematic_chapter_portrait_dump_with_white_flash` 的 `chapter_id` 與 `fd2_cinematic_chapter_portrait_dump_with_white_flash` 的 `portrait_set_id` 都是出場群組）、`params_gfx_blittile`（`fd2_tile_blit_24x24_with_dialog_bg_fill` 的 0x49 是城鎮清單面板底色 `MENU_LIST_SCROLL_BG_COLOR`，標頭與函式名的 dialog_bg 說法要改）、`params_battle_btl_turn`（`fd2_fire_chapter_turn_events_for_phase` 的階段值是接下來行動的隊伍、參數可改名 `team`；`fd2_check_tile_event_post_action` 標頭改用 `TILE_EVENT_TRIGGER_*`）、`params_dialog_dialog`（`fd2_display_dialog_scene` 的區域變數 `portrait_flip` 是對話框外框的上緣列號，`fd2_close_dialog_panels_then_slide_out_to_cursor` 的 `slot_offset` 一併核對）、`object2_00052539`（anidec.c 三個標頭與 row 函式名、save.c `fd2_load_state_from_selected_slot` 標頭的「story chapter」說法、21 張全域表在原版是區域陣列初值、四個事件函式的 `drop_entry` 改成 `drop_record`，最後兩項會改變程式碼）、`params_anim_aniwalk`（`fd2_slide_panel_step_right_main` 標頭的來源起點與目的欄說法）、`params_gfx_rndmenu`（招募畫面的 15／19 是必須選滿的人數，`fd2_render_recruitment_select_screen`、`fd2_run_recruitment_or_branch_screen` 標頭；`fd2_render_chapter_intro_dialog_panels` 標頭的 mode 改用 `enum menu_panel_mode`）。
- 第 60 張第七批交接：同上，改寫到該函式時讀紀錄原文（都在 `rebuild_info/records/data/`）：`params_input_input`（`fd2_wait_for_action_target_input` 標頭的模式 4／5／6 改用 `enum target_select_mode` 與 `enum team_filter`，並改正兩點：模式 6 拒絕的是任何存活單位、不分隊伍，模式 4 與 0～3 檢查的是範圍標記、不是可通行；`fd2_wait_input_with_chapter_dialog_blink` 標頭的「mode==0」改用 `MENU_PANEL_CORNER_CURSOR`）、`params_gfx_rndscene`（`fd2_render_summon_aura_sprite_ring` 第 5 個參數的型別與其他九個處理函式一起決定後加 `/* enum spell_cast_phase */`，標頭的 3／4／5 改用 `CAST_PHASE_*`；`fd2_render_combat_combatant_panels` 標頭的 0x37 是隨即被蓋掉的預先畫 HP 條段數；`fd2_paint_char_sprite_at_world_with_mode` 標頭的模式改用 `enum char_sprite_paint_mode`，「sub-pixel x_offset」是每一行走相位 `WALK_STEP_PIXELS_PER_FRAME` 像素的位移）、`params_gfx_rndstat`（`fd2_render_hp_or_mp_bar_proportional` 標頭的滿格段數是 0x66、0x65 是乘數；`fd2_render_chapter_status_panel_segments` 畫的是標題主選單的選項，函式改名並改寫標頭）、`params_util_pathfnd`（`fd2_ai_seek_optimal_position` 不計分數，是在 28 步內找有角色的格再往那裡走，標頭與 plate 一起改）、`rest_anim_anicombt`（`fd2_animate_spell_overlay_blink` 的旋轉量是 8 色色帶的循環、不是淡出；`fd2_play_death_animation_and_mark_dead` 寫的是 `facing`；`fd2_animate_combat_hit_with_hp_drain` 第 3 個參數可改成 `const combat_bubble_pos *`；`fd2_get_attack_anim_pattern_for_weapon` 的回傳與 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 的元素型別可改成 `const attack_anim_script *`，屆時拿掉轉型）。
- 第 60 張第八批交接：同上，改寫到該函式時讀紀錄原文（都在 `rebuild_info/records/data/`）：`rest_anim_anicombt`（`fd2_animate_spell_overlay_blink` 標頭的「fades out」其實是 8 色色帶的循環；`fd2_play_death_animation_and_mark_dead` 標頭的 sprite_state[1] 是 `facing`，陣亡角色輪流轉四個方向；`fd2_animate_combat_hit_with_hp_drain` 第 3 個參數可改成 `const combat_bubble_pos *`；`fd2_animate_attack_hit_sequence` 標頭與 `fd2_get_attack_anim_pattern_for_weapon` 回傳型別、`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 元素型別可改用 `attack_anim_script`）、`rest_anim_anidec`（兩個 RLE 函式的迴圈在原版是 16 bit 計數、相等才停，src/ 寫成 int 的 `<`，行為一致要照原版改寫）、`rest_anim_anisummn`（第 1397 行恆真的 `i != 5`；「8slot」函式與三張表其實是 7 槽；`fd2_tick_sprite_animation_step` 的 `p_tick` 是畫格已保持的次數）、`rest_field_chend1`（章末函式逐 byte 複製場景座標表，原版是整段複製；`dead_exceeds_4` 改用 `CH16_MITTI_RECRUIT_MAX_DEAD` 的說法）、`rest_battle_btl_turn`（`fd2_check_tile_event_post_action` 標頭略過的是寶物格與事件號 0 的格子，區域變數與 `rec_addr + 0x33/0x34` 改用 `step_events[]`；character_growth 交下的兩個函式標頭）、`rest_field_chend2`（第 30 章淡入是 63 步、第 29 章是加亮到全白；第 21 章數的是 (道具, 角色) 的命中次數；第 22、27 章「white-screen flash」；第 26 章 +0xC 的值域要查證）、`rest_anim_aniend`（`fd2_title_attract_and_main_menu` 第 3 個選項的條件是存檔狀態區的章號不是 `SAVE_SLOT_EMPTY`，不是「已通關」；`ATTRACT_SCROLL_START_ROW`）、`rest_battle_btl_ai`（`fd2_execute_ai_offensive_spell` 標頭改用 `target_side`，`aoe_flag` 改成 `team_filter`）、`rest_anim_anispell`（`fd2_play_ani_file_animation_sequence` 的畫格檔頭可訂 8 byte 的 struct）、`rest_battle_battle`（`fd2_read_tile_attribute_at_pos` 約 20 個呼叫者改用 `tile_info`；battle.c 的氣泡面向、`combat_hit_outcome` 欄位、`EQUIP_CLASS_WEAPON`、`MELEE_DISTANCE`、`EQUIPPED_SLOT_NONE` 等標頭說法，`fd2_calculate_combat_hit_outcome` 註解仍寫 `output[2]`，套用者沒改；anicine.c `fd2_execute_combat_hit_cinematic` 標頭）、`rest_anim_aniwalk`（`fd2_slide_panel_step_top_small` 是 0x11 列；`fd2_tick_tile_event_animations` 標頭改成寶箱格）、`rest_dialog_dialog`（`fd2_display_dialog_scene` 標頭的敵方／友方其實是依角色編號／依戰場陣列索引；`fd2_text_dialog_typewriter_loop` 實際是說話者肖像的眨眼，函式名、標頭與區域變數都要改；四個對話框函式標頭的數字改用常數名）、`rest_input_input`（三處眨眼倒數在原版是有號除法，`rng_val` 是 `uint32`；Ghidra `fd2_chapter_transition_menu` plate 的按鍵名稱寫錯）。
- 第 60 張第九批交接：同上，改寫到該函式時讀紀錄原文（都在 `rebuild_info/records/data/`）：`rest_battle_btl_aisc`（`fd2_ai_score_physical_attack` 的 Ghidra 區域變數 `use_smaller_aoe_flag` 改名 `team_filter`；`fd2_score_spell_candidate` 回復法術的除法與比較在原版是有號；標頭與 plate 對齊；**`fd2_ai_score_item_use` 範圍代碼的兩次比較，HEAD 的重建版是 byte 無號比較、原版是 MOVZX 後的有號比較，第 2 階段為了 FD2.EXE 不變沒有對齊，改寫時改成原版的形式並以 asm_align 關卡確認**；`ctx_flag` 推論是行動方的隊伍值，要讀呼叫者確認）、`rest_battle_btl_aitg`（`fd2_find_tile_with_attribute_match` 標頭的輸出 +2 是格事件編號、0x20 是寶箱格；三個函式標頭的「overlay byte +7」是 `battle_tile.range_mark`；`fd2_enemy_turn_action_dispatcher` 0x13C53 的堆疊區塊可宣告成 `tile_pos`）、`rest_field_chevt2`（三個處理函式標頭的頭像說法改成出場群組）、`rest_gfx_blitspr`（四個備份緩衝區函式的參數可改成 `saved_screen_block_header *`，繪製函式的圖像參數可改成 `image_header *`）、`rest_gfx_rndmenu`（`fd2_render_recruitment_select_screen` 的 `+ 6` 位址運算可改以 `CURSOR_SPRITE_BRACKETS` 索引；`fd2_render_battle_scene_with_portrait_grid_layout` 的迴圈計數在原版是 byte；各函式標頭的字面值說法）、`rest_gfx_rndstat`（`fd2_render_terrain_info_hud_panel` 標頭改用 `TERRAIN_HUD_*`）、`rest_rsrc_rsrc`（`fd2_load_chapter_background_layers` 標頭的「all others -> idx 0x10」；`fd2_load_chapter_shop_item_ids` 標頭的舊欄位名）、`rest_spell_spellcin`（`fd2_animate_warp_teleport_char` 第 668 行的 `+ 0x1f6` 可以 `WARP_PORTAL_*` 表達）、`rest_field_chpost`（標頭的 `game_event_flag` 改用 `data_fd2_battle_end_code`）、`rest_gfx_rndscene`（戰鬥者面板的 x − 4、y − 4 是換成戰場視窗座標，相關標頭改用 `BATTLE_VIEW_SCREEN_X`、`COMBAT_PANEL_HP_BAR_*`、`HP_BAR_FULL_SEGMENTS`；它交給已 commit 的 `rest_anim_anicombt` 的 0x1E94B、0x1E95F 兩筆 plain_value 可改寫成 `COMBAT_PANEL_HP_BAR_Y`、`_X`，改寫 `fd2_animate_combat_hit_with_hp_drain` 時處理）、`rest_spell_spellsel`（`fd2_spell_selection_menu_main` 的 `aoe_kind` 是 `spell_effect.cast_range`，標頭與分支註解、`pSpell[n]`、`target_buf[100]`）、`rest_gfx_blittile`（`fd2_blit_animated_tile_at_pos` 標頭與 plate 的每格版面與「0x80 renderable」其實是 `TILE_ATTR_OVER_CHARS`；兩處 `*(int8 *)… == -1` 原版是 MOVZX 後 `CMP 0xff`；縮放函式標頭改用 `SCALED_BLIT_FP_*`）、`params_anim_aniwalk`（`fd2_slide_panel_step_right_main` 標頭的來源起點與目的欄說法）。
- 第 60 張第十批交接：同上，改寫到該函式時讀紀錄原文（都在 `rebuild_info/records/data/`）：`rest_battle_btl_init`（`fd2_init_runtime_char_for_battle` 標頭的「walkable+unoccupied」「tile_event_data_table」其實是 `battle_tile.flags` 的 `BATTLE_TILE_FLAG_UNIT` 與 `chapter_battle_setup.spawn_records`；三處道具編號比較原版是 MOVZX 後 `CMP r32,0xFF`，重建版是 movsx 後 `cmp eax,-1`）、`rest_util_dpmi`（`fd2_dpmi_alloc_dos_memory` 第 3 個參數是 real-mode far pointer，`fd2_dpmi_unlock_region` 的參數是線性位址，參數改名 src/ 與 Ghidra 一起改）、`rest_util_pathfnd`（pathfnd.c 標頭與行內註解的「impassable」「movement sink」等改成角色所在格與鄰格）、`consts_item_id`（`fd2_run_class_promotion_menu_main` 的形態 0x34 是悠妮召喚師；`fd2_chapter_21_end` 標頭改用道具名稱；tests/testglob.c 第 1854-1881 行的假函式是否改用常數）、`rest_field_chtrans`（`fd2_cutscene_event_trigger`、`fd2_chapter_transition_with_intro` 標頭改用本單位的名稱與實際行為）、`consts_spell_id`（`fd2_calc_magic_damage` 標頭的 0x0A～0x0C 是攻擊法術；`fd2_apply_item_stat_modifier_with_anim` 的 `anim_idx` 是法術編號；`spell_id` 參數加 `/* enum spell_id */` 時 Ghidra 端要調整大小）、`rest_save_save`（`fd2_save_runtime_char_to_template` 可改用 `runtime_char *` 欄位存取）、`consts_ui_sprite_index`（數字溢位畫的是問號、三組數字的顏色、部隊總覽的四個面板、戰鬥面板展開動畫等多個標頭；以位移表位移直接取精靈的地方可改用精靈索引常數）。
- 第 60 張第十一次執行交接：`rest_ui_menu_status`（`fd2_item_command_menu_dispatch` 標頭的回傳 0 其實是立刻再開一次道具選單、−1 才回到行動選單；`fd2_inventory_grid_input_step` 的 ←／→ 判斷原版是有號比較，src/ 第 897、904 行轉成 `(uint32)`，改寫時對齊號性），改寫到該函式時讀紀錄原文。
- 第 60 張第十二次執行交接：同上，改寫到該函式時讀紀錄原文：`rest_ui_menu_promote`（`fd2_execute_class_promotion_with_dialog` 標頭的 `portrait_id` 是 `form_id`、`growth+0`～`+8` 改用欄位；`fd2_run_recruitment_or_branch_screen` 標頭「only the first 30 entries」與 0x13／0x0F 改用 `RECRUIT_SELECT_COUNT`；兩個名單迴圈標頭的回傳值改用 `MENU_SELECT_*`）、`rest_life_main`（`fd2_main_menu_dispatcher` 標頭與 Ghidra 0x25EBB plate 的「fallback (engine reload)」其實是主選單第 3 個選項讀回戰場存檔，回傳值改寫成 `enum main_menu_result` 的三個值；`fd2_chapter_transition_menu` 的 0／非 0 回傳值若要具名，與 life.h 的 `enum main_menu_result`／`play_loop_result` 對照）。
- 第 60 張第十四次執行交接：同上，改寫到該函式時讀紀錄原文：`rest_ui_menu_menufld`（`fd2_open_tactical_overview_zoom` 的區域變數 `scroll_origin` 其實是縮放動畫的步長增量，標頭說法要改，標頭的「archetype 0x0A」改成 `RACE_DRAGON`；`fd2_handle_tile_event_interaction` 標頭的 0x60、0x20 改用 `TILE_ATTR_PICKUP_MASK`、`TILE_ATTR_PICKUP_CHEST` 的說法；`fd2_field_menu_status_save_load_quit_dispatch` 標頭的回傳值改用 `enum field_command_result` 的名稱）。
- 第 60 張結案 review 交接（第十三～十六次執行改到的程式，改寫到該函式時一併處理，都要保持 FD2.EXE 不變）：`src/battle/battle.c` fd2_read_tile_attribute_at_pos 前一行已改成 `offsetof(battle_tile_map, tiles)`，下一行的 `tile_meta_addr + 6` 仍是字面值（btl_aitg.c 同一欄位寫成 `offsetof(battle_tile_map, tiles) + offsetof(battle_tile, flags)`）；位移已具名而步距仍是字面值的 `char_field_idx * 6`（btl_init.c，`sizeof(char_spawn_pos)`）、`iter * 0x1a`（rsrc.c）、tile map 的 `* 4`（`sizeof(battle_tile)`）；menufld.c 的 `p_event_entry + 0x54`、`[0x53]` 與戰場總覽的 `/ 7`、`* 0xc00`、`ratio / 8`；menu.c `/* G: no command on the battlefield, returns 0 */` 與 menufld.c QUIT-NO 註解的「return 1」沒跟著改成 `PLAY_LOOP_CONTINUE`、`FIELD_COMMAND_CLOSED`；`fd2_player_action_menu_loop` 回傳 `enum inline_action_result` 的值與字面 1 卻沒有 `/* enum */` 註明；改到的行中仍有匈牙利式名稱 `pField`、`pChar`、`pCharArray`、`pSlot_disable_arr`。
- 第 73 張交接：道具表的 23 個呼叫點（22 個函式）已改成 `const item_effect *` 加欄位名，七張唯讀表已是 const，傳送目的格有初值 0x12；這些函式的機器碼與修改前逐 byte 相同，第 73 張沒有為它們寫第 1 層紀錄、模擬差分規格或計數規格，照本票的一般流程做。整局差分沒有走到的 11 個函式列在第 73 張的結案留言。
- 第 73 張交接（續）：（1）`data_fd2_battle_teleport_dest_world_x`／`_y` 的初值 0x12 只有在「玩家用過傳送之前，敵方 AI 施放法術 0x17」時才會被 fd2_cast_spell_17_teleport 讀到（0x1541F 不經過兩個寫入點）；這條路徑會不會發生是推論，現有案例沒有走到該函式，改寫它時判斷要不要補案例或模擬差分。（2）改寫時一併更正的函式標頭：`src/battle/battle.c` fd2_execute_attack_damage_calculation 把 `special_type` 寫成「1 normal / 2 poison / 4 always-crit」（實際是 2 中毒、3 連擊、4 把 `special_chance` 加進暴擊率）；`src/battle/btl_ai.c` fd2_execute_ai_item_use 把 `target_side` 稱為 small-AOE 欄位（它是隊伍篩選值）。
- 第 74 張交接（命名一致性，以詞彙補充請求排入佇列，由審核者依 asm 決定新名；改名時 src/、Ghidra、知識庫與紀錄一起改）：
  - 函式名稱與行為不符：0x26152、0x262EF、0x26528、0x26795、0x269D3、0x26BFD、0x26E39、0x272B8、0x274B0、0x275D6 十個 `fd2_tick_summon_*`／`fd2_render_summon_aura_sprite_ring` 是法術 0x00～0x09 的施放演出，相關的 13 張表與 0x53F42～0x540FB 全域名稱中的 summon 也不符（`rebuild_info/records/data/object2_000521b3.md`「## 交出的事項」）；`fd2_animate_scroll_up_in_shop_dialog`、`fd2_animate_scroll_down_in_shop_dialog` 也被隊伍名單、轉職、復活等城鎮選單呼叫（0x2DFCF、0x2E7E5、0x2EA08、0x30D94、0x31356 等），是各選單共用的清單捲動區（`param_memmove.md`「## 重大翻案」）；`fd2_animate_combat_speech_bubbles`（0x1EB05）播的是戰鬥面板展開動畫、`fd2_render_chapter_status_panel_segments`（0x1FF79）畫的是標題主選單的選項（0x1EB64、0x1FF83，`consts_ui_sprite_index.md` 第 3 則）；`fd2_chapter_event_handler_3d__ch26_wode_recruit`（0x35790）的 wode 依 `assets/proper_nouns.md` 應為 ward（`param_fd2_load_dat_resource.md`）；`fd2_set_battle_anim_phase_to_1`（0x35C18，只把模式設成 `CURSOR_OVERLAY_CURSOR_ONLY`，`object2_000514ca.md`）。
  - 非遊戲函式的前綴：`fd2_ail_set_alloc_fnptr`（0x3615E）、`fd2_ail_set_free_fnptr`（0x3616E）可能是 AIL 函式庫的介面（推論，`object2_00052539.md`），依 `rebuild_info/link/` 與 `rebuild_info/ail/` 的連結事實判定，屬實時不用 `fd2_` 前綴。
  - 全域名稱與內容不符：0x53A69 `data_fd2_tile_attribute_flags_buffer_ptr`（指向以圖塊編號索引的整筆 `tile_attribute`）；0x53A61 `data_fd2_portrait_sprite_cache` 與 0x539EC、0x53BDF、0x53B17 的 `data_fd2_resource_portrait_cache_*`（快取的是 FDICON.B24 的 24×24 戰場角色精靈，讀者以「槽 × 12 + 面向 × 3 + 畫格」索引，0x1292C-0x12935，不是對話肖像；`rsrc.h` 的 `PORTRAIT_CACHE_*` 常數、`fd2_load_portrait_to_cache`、`fd2_restore_portrait_cache_from_tmp` 等同一組詞彙要一起決定，`object2_00053a5d.md`、`object2_00053a81.md`）；0x53A55 `data_fd2_tile_event_data_table_ptr`（指向整個 `chapter_battle_setup`，`object2_00053a4d.md`）；0x53A6D `data_fd2_tile_anim_table_base`（23 張色盤轉換表，tile 動畫與施法動畫共用，`object2_00053a6d.md`）；0x53EC4 `data_fd2_battle_spell_aoe_count_and_fx_queue_idx`（也當浮動數字佇列長度，0x1E00A、0x1E1D0，`object2_00053a81.md`）。
  - 改名會改變 FD2.EXE 時（未初始化全域的排列），依 `rebuild_info/verification.md` 的關卡判定並更新 baseline。
- 第 33 張交接（逐筆歸類紀錄的現況；改寫每個函式時依改寫後的 src/ 更新該函式的紀錄）：
  - `classify/` 被認領的紀錄已轉錄：`target` 是反引號內的 src/ 寫法，原本的中性寫法在 `note` 最後的「【中性寫法】」之後（`rebuild_info/records/_index.md`）。之後認領的寫法有變動（詞彙補充請求改名）時，改完資料物件紀錄後執行 `python tools/data_design/transcribe.py --write`；`python tools/data_design/renames.py` 要維持結束碼 0（紀錄的反引號中沒有已不存在的識別字）。
  - `note` 與中性寫法中對 src/ 當時寫法的敘述是第 1 階段的觀察，例如「src/ 寫成字面值 N，沒有具名常數」「src/ 的區域變數名 aoe_kind 與此不符」；詞彙設計後多數已不成立（現在有 `ITEM_SPECIAL_*`、`ITEM_TYPE_WEAPON_LAST` 等常數），第 33 張沒有逐筆改。
  - 類別與詞彙設計的裁決不一致、仍是 `plain_value` 的五筆：I:00010f6b:0、I:000113c1:0、I:00010ab5:0、I:0001157e:0（memset 長度 6）與 I:0001a97f:1（迴圈上限 6）是 `status_turns` 的項數（`rebuild_info/records/data/runtime_char.md`「重大翻案」），`note` 已改成指向該紀錄；類別與認領在改寫對應函式時以補充請求處理。
  - 敘述內容待核對的幾筆（判斷的欄位歸屬沒有問題）：`fd2_item_command_menu_dispatch` I:0001bd11:1 寫「area 0～3 對應模式 2～5」，`data/item_effect.md` 的結論是 `area` 實際值為 0、1、2 與 4；`fd2_ai_score_item_use` M:0001578b:R、M:00015854:R 與 `fd2_execute_ai_item_use` M:000150a2:R、M:000150b5:R 的 `target_side` 說明只寫「0 敵方、1 己方」，沒有提到表中的值 5。
- 第 62 張交接：28 個計算類函式在戰場兩種快照停著等待時都不會被呼叫（第 62 張 Comments），這是預期的；第 2 層照 `tests/emu/` 的做法從待命快照以參數範圍直接驅動函式本身。戰場狀態不是有效輸入的（推論，要依 asm 確認：例如城鎮裝備預覽用的 `fd2_compute_equipped_stats_with_item_preview`、章節初始化時的 `fd2_init_runtime_char_from_base_growth`），以 `python tools/state_snap/state_snap.py take <規格> --tool emu` 補拍，emu 規格以 `snapshot <規格>.md` 引用（`tools/emu/_index.md`）。`fd2_scatter_sprite_around_origin_with_random_offset` 原版到不了。
