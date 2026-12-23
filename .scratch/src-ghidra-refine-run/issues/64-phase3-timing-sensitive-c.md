# 64: 逐函式改寫：時序敏感的一般 C 函式（workflow）

Status: resolved
Blocked by: 35

## What to build

第 1 階段判為時序敏感、但不是手寫組語的函式有 79 個（時序敏感共 113 個，其中 34 個同時是手寫組語，屬於[第 63 張](63-phase3-handwritten-asm.md)）。它們比一般函式多一道關卡：逐次呼叫計數與原版相同（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。這 79 個函式中許多是過場、對話、設定視窗、轉職動畫與章節結局，戰場的兩種快照呼叫不到，要用[第 62 張](62-state-snapshot-capture.md)的工具補拍快照。單位清單、派工與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具，本票處理種類是「時序敏感」的單位。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)（它試跑過一個要補拍快照的時序敏感函式，並放行全量）

做法：

- 依下面 Comments「現有快照呼叫得到的函式」，把單位分成「現有快照呼叫得到」與「要補拍」兩批，先做前一批。
- 要補拍的函式中，同一個情境（同一段過場、同一個選單）的函式共用一份補拍規格，由第一個用到它的改寫者寫，之後的沿用；規格放在 `tests/timing/`。
- 原版沒有呼叫者的函式（`fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`）只做第 1 層。其餘函式由改寫者依 asm 找出會呼叫到它的情境並補拍；試過仍到不了時，把試過的情境與到不了的原因寫進靜態 review 對照紀錄，列進「只做靜態 review」清單。

## Acceptance criteria

- [x] 每個函式走完第 35 張確認過的步驟，行為修正與可讀性改寫分開 commit；關卡依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」
- [x] 每個時序敏感函式的逐次呼叫計數與原版相同，計數規格在 `tests/timing/`（加進它的 `_index.md`）；用補拍快照的，快照通過判斷者寫的狀態檢查
- [x] 同時是計算類的函式另做第 2 層
- [x] 沒有計數結果的函式都在「只做靜態 review」清單上，各有理由（原版沒有呼叫者，或試過的情境與到不了的原因）
- [x] 第 36 張列的共同條件同樣適用於本票的單位：屬於本票單位的殘留提醒與後續事項都已處理；發現第 1 階段紀錄錯誤時只影響該函式的在可讀性改寫 commit 修正、影響詞彙的走補充請求；原版本身的 bug 照樣保留並標明；playthrough golden 只在行為修正的差分通過後重新凍結；改變的區塊沒有被執行到的函式寫進「只做靜態 review」清單
- [x] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異
- [x] 每批與每個里程碑的 token 與時間記在 Comments；明顯偏高的單位由編排者查 transcript 並寫明原因（不設停下的門檻）

依據：[spec](../spec.md)。

## Comments

開跑方式與每批的步驟見 [`RUNBOOK.md`](../RUNBOOK.md)。以下是做這張票要知道的事。

### 範圍與先後

- 本票 64 個單位（98 個成員函式）全部合併並對齊；第 3 階段的 496 個單位都已合併並對齊，`problems.py check` 結束碼 0。`fd2_load_save_and_init_engine`（32 個成員）的六份計數規格是多成員單位的範例。
- 現有戰場快照呼叫得到的 10 個函式（2026-12-01 以原版 60 張快照實跑）都已完成。其餘 69 個函式現有快照呼叫不到，其中原版到不了的只有 `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`。
- 第 35 張普查時，本票有 6 個單位的成員完全沒有被整局差分案例進入。
- 耗用參考：第 35 張估每單位 240 萬～2,400 萬 token、平均 1,500 萬（不是停下的門檻）。

### 結案時的狀態

- 79 個時序敏感函式中 78 個有計數規格；`fd2_execute_aoe_spell_with_caster_portrait_radial_scatter` 原版沒有呼叫者，只做靜態 review。計算類的 2 個函式都有第 2 層規格。
- `static_only.tsv` 中有本票的 41 個函式：40 個是改變的區塊沒有案例走到（都有計數規格或靜態 review 對照紀錄），1 個是原版沒有呼叫者。
- 98 個成員的點名、Ghidra 對齊比對與英文檢查零差異；殘留提醒 60 則都已處理。
- **完整案例集還沒有涵蓋本票的多數單位**：上一次里程碑在合併數 403，那之後合併的單位只有各自的整局差分（試跑時先合併過的少數單位除外）。7 個行為修正（`c5f8935a4`、`83d5d2762`、`cb4e8439e`、`a87ee812d`、`750962ed8`、`ee3de5076`、`be014185c`）依 `verification.md` 要在下一個里程碑全部一致才算修好，由[第 37 張](37-phase3-close-full-cases.md)執行。

### 每批的耗用

| 批 | 單位 | agent | token | 每單位平均 | 最高 |
| --- | --- | --- | --- | --- | --- |
| 1（現有快照呼叫得到的） | 7 | 33 | 4,670 萬 | 670 萬 | `fd2_paint_char_sprite_at_world_pos` 1,390 萬、`fd2_composite_battle_tile_map` 1,110 萬、`fd2_blit_24x24_at_window_relative_pos` 960 萬 |
| 2（`limit` 25，因流程問題停下） | 17 完成、3 停在 worktree、1 重看完成 | 72 | 7,790 萬 | 370 萬（以 21 個單位計） | `fd2_paint_char_sprite_at_world_with_mode` 860 萬、`fd2_scroll_text_screen_up_by_lines` 840 萬 |
| 3（`limit` 50，因流程問題停下，帳本第 86 則） | 5 合併（3 個已對齊）、2 停在 worktree | 17 | 2,220 萬 | 320 萬（以 7 個單位計） | `fd2_animate_spell_overlay_blink` 530 萬 |
| 4（`limit` 50，因流程問題停下，帳本第 89、90 則） | 13 完成（其中 2 個只做對齊）、2 停在 worktree | 72 | 1 億 330 萬 | 690 萬（以 15 個單位計） | `fd2_tick_summon_anim_variant_c_5slot_radial` 1,840 萬、`fd2_tick_summon_spell_main_animation_state` 1,590 萬、`fd2_play_char_intro_zoom_anim` 1,150 萬 |
| 5（`limit` 50，跑完，沒有因流程問題停下） | 25（17 個屬本票、8 個重看） | 106 | 1 億 4,290 萬 | 570 萬 | `fd2_play_spell_cast_sequence` 1,860 萬、`fd2_animate_party_addition_with_appear_effect` 1,420 萬、`fd2_animate_bg_zoom_transition_out` 1,150 萬 |
| 6（帳本要求重看的別張票的單位） | 4 | 14 | 1,264 萬 | 316 萬 | `fd2_calc_magic_damage` 652 萬 |

- 本票期間合併數沒有到下一個 100 的倍數，沒有跑里程碑。
- 第 6 批耗時 1 小時 45 分。
- 第 5 批耗時 6 小時 35 分。`fd2_play_spell_cast_sequence`（913 條指令，補了第 2 層與兩份計數規格）因 `anim.h` 被別的單位先改而重接主線三次；`fd2_animate_party_addition_with_appear_effect` 重接一次；`fd2_animate_bg_zoom_transition_out` 等改名審核之後又衝突一次。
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
