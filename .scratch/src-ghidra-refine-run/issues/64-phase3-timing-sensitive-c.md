# 64: 逐函式改寫：時序敏感的一般 C 函式（workflow）

Status: ready-for-agent
Blocked by: 35

## What to build

第 1 階段判為時序敏感、但不是手寫組語的函式有 79 個（時序敏感共 113 個，其中 34 個同時是手寫組語，屬於[第 63 張](63-phase3-handwritten-asm.md)）。它們比一般函式多一道關卡：逐次呼叫計數與原版相同（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。這 79 個函式中許多是過場、對話、設定視窗、轉職動畫與章節結局，戰場的兩種快照呼叫不到，要用[第 62 張](62-state-snapshot-capture.md)的工具補拍快照。單位清單、派工與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具，本票處理種類是「時序敏感」的單位。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)（它試跑過一個要補拍快照的時序敏感函式，並放行全量）

做法：

- 依下面 Comments「現有快照呼叫得到的函式」，把單位分成「現有快照呼叫得到」與「要補拍」兩批，先做前一批。
- 要補拍的函式中，同一個情境（同一段過場、同一個選單）的函式共用一份補拍規格，由第一個用到它的改寫者寫，之後的沿用；規格放在 `tests/timing/`。
- 原版沒有呼叫者的函式（`fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`）只做第 1 層。其餘函式由改寫者依 asm 找出會呼叫到它的情境並補拍；試過仍到不了時，把試過的情境與到不了的原因寫進靜態 review 對照紀錄，列進「只做靜態 review」清單。

## Acceptance criteria

- [ ] 每個函式走完第 35 張確認過的步驟，行為修正與可讀性改寫分開 commit；關卡依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」
- [ ] 每個時序敏感函式的逐次呼叫計數與原版相同，計數規格在 `tests/timing/`（加進它的 `_index.md`）；用補拍快照的，快照通過判斷者寫的狀態檢查
- [ ] 同時是計算類的函式另做第 2 層
- [ ] 沒有計數結果的函式都在「只做靜態 review」清單上，各有理由（原版沒有呼叫者，或試過的情境與到不了的原因）
- [ ] 第 36 張列的共同條件同樣適用於本票的單位：屬於本票單位的殘留提醒與後續事項都已處理；發現第 1 階段紀錄錯誤時只影響該函式的在可讀性改寫 commit 修正、影響詞彙的走補充請求；原版本身的 bug 照樣保留並標明；playthrough golden 只在行為修正的差分通過後重新凍結；改變的區塊沒有被執行到的函式寫進「只做靜態 review」清單
- [ ] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異
- [ ] 每批與每個里程碑的 token 與時間記在 Comments；明顯偏高的單位由編排者查 transcript 並寫明原因（不設停下的門檻）

依據：[spec](../spec.md)。

## Comments

開跑方式與每批的步驟見 [`RUNBOOK.md`](../RUNBOOK.md)。以下是做這張票要知道的事。

### 範圍與先後

- 本票 64 個單位，2026-12-23 第 4 批停下時已合併並對齊 47 個，剩 17 個，另有 `fd2_load_save_and_init_engine` 待重看；它們依賴的第 63 張單位都已合併。`fd2_load_save_and_init_engine`（32 個成員）的六份計數規格是多成員單位的範例。
- 現有戰場快照呼叫得到的 10 個函式（2026-12-01 以原版 60 張快照實跑）都已完成。其餘 69 個函式現有快照呼叫不到，其中原版到不了的只有 `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`。
- 第 35 張普查時，本票有 6 個單位的成員完全沒有被整局差分案例進入。
- 耗用參考：第 35 張估每單位 240 萬～2,400 萬 token、平均 1,500 萬（不是停下的門檻）。

### 停在 worktree 的單位（第 4 批之後）

- `fd2_animate_warp_out_collapse`（函式現名 `fd2_animate_warp_light_rise`）：改寫已送件，合併時 `shared_epilogue.tsv` 衝突，兩邊的列都保留；接上主線、重跑關卡後再送件。
- `fd2_tick_summon_spell_minor_animation_state`：改寫已送件，主線同時改了 `anim.h`，重跑關卡 3～6 後以 `--gates-rerun` 送件。

### 指定要處理的單位

- `fd2_load_save_and_init_engine`、`fd2_chapter_24_end` 待重看（帳本第 82 則）：CH24 捲動的是森林背景圖，不是文字，方向往下。
- 帳本第 87、88 則（TAI.DAT 的圖是地形底座 `platform`；傳送動畫是光柱升起與淡出）要重看的單位多半屬於第 36 張，本票一併處理，啟動時 `tickets` 要含 36、63。清單以 `problems.py check` 為準。
- `fd2_play_class_promotion_cinematic` 待重看（帳本第 74 則）：轉職目標是轉職後的形態 `form_id`，不是類別編號。`src/anim/anispell.c` 的標頭註解與參數名、`src/include/anim.h` 的原型參數名、它的函式紀錄都還是舊說法，工作包會列出各處。
- `fd2_play_spell_cast_sequence` 待補第 2 層（它也是計算類函式，在 `layer2_pending.tsv` 上）：規格與執行由它自己的單位完成，之後合併佇列會把它移出清單。
- 以上各項與停在 worktree 的 `fd2_animate_warp_out_collapse`（也在第 88 則）是目前 `problems.py check` 結束碼 1 的全部原因，本票結案時要是 0。
- 結案時要重跑整套測試的工具：`tools/timing`、`tools/emu`（重建版 map 的存放，帳本第 89 則）、`tools/rewrite_run/test_ghidra_sync.py`。
- 殘留提醒還有 1 列沒處理（`phase3_reminders.tsv`）：第 50 列屬於 `fd2_animate_party_addition_with_appear_effect`。`ghidra_sync.py apply` 列成 `REMINDER`，由對齊者逐則處理。
- src/ 中帶型別前綴的名稱（`pBuf`、`pChar`）由各單位改掉，否則送件被拒。

### 每批的耗用

| 批 | 單位 | agent | token | 每單位平均 | 最高 |
| --- | --- | --- | --- | --- | --- |
| 1（現有快照呼叫得到的） | 7 | 33 | 4,670 萬 | 670 萬 | `fd2_paint_char_sprite_at_world_pos` 1,390 萬、`fd2_composite_battle_tile_map` 1,110 萬、`fd2_blit_24x24_at_window_relative_pos` 960 萬 |
| 2（`limit` 25，因流程問題停下） | 17 完成、3 停在 worktree、1 重看完成 | 72 | 7,790 萬 | 370 萬（以 21 個單位計） | `fd2_paint_char_sprite_at_world_with_mode` 860 萬、`fd2_scroll_text_screen_up_by_lines` 840 萬 |
| 3（`limit` 50，因流程問題停下，帳本第 86 則） | 5 合併（3 個已對齊）、2 停在 worktree | 17 | 2,220 萬 | 320 萬（以 7 個單位計） | `fd2_animate_spell_overlay_blink` 530 萬 |
| 4（`limit` 50，因流程問題停下，帳本第 89、90 則） | 13 完成（其中 2 個只做對齊）、2 停在 worktree | 72 | 1 億 330 萬 | 690 萬（以 15 個單位計） | `fd2_tick_summon_anim_variant_c_5slot_radial` 1,840 萬、`fd2_tick_summon_spell_main_animation_state` 1,590 萬、`fd2_play_char_intro_zoom_anim` 1,150 萬 |

- 第 4 批耗時 4 小時 10 分。最高的幾個都等詞彙補充請求審核，之後又因 `anim.h` 被別的單位先改而重跑關卡 3～6 一到兩次（合併佇列以整個 header 檔判斷交集）；召喚與登場動畫的單位都改 `anim.h`，同時改寫就會這樣。
- 第 2 批耗時 3 小時 52 分。`aniwalk.c` 的滑動面板單位都改 `original_compiler.md` 的寫法對照表與 `params_anim_aniwalk.md`，多次在合併時衝突而交回，這是正常流程。
- 第 1 批耗時 4 小時 50 分，沒有流程問題。`fd2_paint_char_sprite_at_world_pos` 偏高是因為等型別請求審核，之後又因同檔的單位先合併而重跑兩次關卡；同在 `src/gfx/rndscene.c` 的單位同時改寫就會這樣。

### 計數規格

- 計數規格放 `tests/timing/`，補拍規格放 `tests/timing/snap/`，以 `snapshot tests/timing/snap/<規格>.md` 引用。寫之前先讀 `tools/state_snap/spec.md`「選檢查點」的限制（抽亂數的等待、讀 DAT 檔、INT 16h 讀鍵）與 `tools/timing/spec.md`「規格」。
- 時序關卡不分路徑：機器碼沒變的時序敏感函式也要有計數規格並對原版通過，否則送件被拒。
- 不要讓計數模擬器執行沒有真實輸入的函式：`cinematic_playback.md` 拿掉 ANI 解碼器的 stub 後，模擬跑到程式碼之外，耗盡 Ghidra 的記憶體。讀檔或資源不執行時，消費那些資料的函式也要設成 stub。
- 只能靠讀鍵離開的函式以 stub 的效果驅動，範例是 `dialog_yes_no_prompt_loop.md`。stub 的效果是固定值，回傳值隨引數改變的 callee 只能給同一個值。只檢查並清掉鍵盤緩衝區的等待迴圈不經 INT，可以用 `bda` 在 BIOS 鍵盤緩衝區先放一個鍵（0x41A 頭、0x41C 尾；這個用法還沒有實跑過）。
- 戰場中被呼叫的函式也許不必補拍，能從戰場快照直接驅動：`walk_step.md` 已這樣做成。對 `fd2_open_tactical_overview_zoom` 等其他函式仍是推論，要以實跑確認呼叫正常結束，而且輸入是遊戲真的會給的值。
- 手寫組語函式都已有組語版，不要再以「重建版仍是可攜 C」為理由設 stub。
- 容許的計數差別只有與別的函式共用的結尾（`epilogue`）與暫存器配置造成的一條 `MOV`（`allocation`），都要判斷者逐處記錄；後者要先依 `src_conventions.md` 的寫法試過。

### 等使用者回覆的事

- 帳本第 77 則：整局差分原本要求區塊涵蓋率版執行時每個物件的實體位址等於參考建置的，編排者依證據改成檢查 DOS/4GW 的載入機制（`tools/wgd/blockcov.md`「載入的位置」）。這放寬了一項驗證檢查，已告知使用者兩次。沒有回覆就維持現狀，不必再問。使用者不同意時：從各案例的 `blocks.json` 找出 `bases` 與 `reference_bases` 不同的執行，改以正式建置重跑那些案例，並把檢查改回來或另訂規則。
