# 64: 逐函式改寫：時序敏感的一般 C 函式（workflow）

Status: ready-for-agent
Blocked by: 35

## What to build

第 1 階段判為時序敏感、但不是手寫組語的函式有 79 個（時序敏感共 113 個，其中 34 個同時是手寫組語，屬於[第 63 張](63-phase3-handwritten-asm.md)）。它們比一般函式多一道關卡：逐次呼叫計數與原版相同（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。現有的計數規格只有 5 份，而且只能用戰場的兩種快照；這 79 個函式中許多是過場、對話、設定視窗、轉職動畫與章節結局，要用[第 62 張](62-state-snapshot-capture.md)的工具補拍快照。單位清單、派工與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具，本票處理種類是「時序敏感」的單位。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)（它試跑過一個要補拍快照的時序敏感函式，並放行全量）

做法：

- 依第 62 張第 1 步的清單，把單位分成「現有快照呼叫得到」與「要補拍」兩批，先做前一批。
- 要補拍的函式中，同一個情境（同一段過場、同一個選單）的函式共用一份補拍規格，由第一個用到它的改寫者寫，之後的沿用；規格放在 `tests/timing/`。
- 原版沒有呼叫者的函式（第 62 張標出的）只做第 1 層。其餘函式由改寫者依 asm 找出會呼叫到它的情境並補拍；試過仍到不了時，把試過的情境與到不了的原因寫進靜態 review 對照紀錄，列進「只做靜態 review」清單。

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

- 第 25 張交接：時序敏感一般 C 函式的計數規格寫在 `tests/timing/`（加進它的 `_index.md` 的表）。
- 第 62 張交接：第 1 步清單在第 62 張 Comments（79 個中呼叫得到 10 個、呼叫不到 69 個；原版到不了的是 `fd2_execute_aoe_spell_with_caster_portrait_radial_scatter`），明細 `workspace/state_snap/reach/reach.tsv`（`python tools/state_snap/reach.py` 重產）。補拍規格放 `tests/timing/snap/`（`tests/timing/` 本身每份 `.md` 都是計數規格），計數規格以 `snapshot tests/timing/snap/<規格>.md` 引用；已有三份補拍規格與三份計數規格（`fd2_close_settings_dialog_with_slide`、`fd2_animate_dialog_page_advance_collapse`、`fd2_animate_chapter_intro_dialog_wings`），計數目前與原版不相等，等改寫。寫規格前先讀 `tools/state_snap/_index.md` 的限制：會抽亂數的等待要寫 `unsettled`；讀 DAT 檔的過場從入口驅動會停在 INT 21h，要拍在載入之後或只驅動載入後的部分；以 INT 16h 讀鍵的等待迴圈驅動不完。要驅動「看到鍵就以 `fd2_clear_keyboard_buffer` 清掉並離開」的等待迴圈時，可在 `timing` 規格加一個步驟，於驅動呼叫前在快照的 BIOS 鍵盤緩衝區放一個鍵（鍵字寫在 BDA 0x41A 頭端所指的那格、0x41C 尾端前進一格，在 0x480／0x482 記的範圍內繞回）：檢查（`fd2_check_keyboard_buffer_nonempty`，0x10620 比較頭尾）與清除（tail := head）都不經 INT。推論（未實跑）：戰場中被呼叫的函式（例如 `fd2_walk_step_*`、`fd2_open_tactical_overview_zoom`）也許能從戰場快照以 `frame:` 與全域給輸入直接驅動而不必補拍；要以實跑確認驅動呼叫正常結束，且輸入是遊戲真的會給的值。
- 第 35 張交接（開跑方式與流程問題；指令見 `tools/rewrite_run/_index.md`，規則見 `rebuild_info/verification.md`「流程問題與重看」）：分批放量，`limit` 依序 25、50、100；前兩批用 `halt: strict`，之後 `repeat`。workflow 因問題停止派工時，結果的 `stopped`、`problems`、`troubles` 與 `python tools/rewrite_run/problems.py reports` 是線索：確認成立的記進問題帳本（`add`），從根本修正並補測試後記下修正的 commit（`fix`），以 `affected --fix` 列出已合併單位當時所接的主線 commit，由判斷者逐一決定哪些要重看（`revisit`），再重跑 `plan.py` 續跑。停止時標成 `stopped` 的單位由續跑接手。每一批結束都要看過回報，才放下一批。
- 第 35 張交接（普查）：`fd2_cycle_sprite_anim_with_bg_frames` 的 src/ 參數名稱 `iter_count` 已是 Ghidra 函式內區域變數的名稱，`ghidra_sync.py apply` 會把它列為 `LEFT`，對齊時由改寫者依 asm 處理。`fd2_load_save_and_init_engine` 是 32 個成員的單位（工作包 85 KB，其中 4 個成員沒有 src/ 定義），一位改寫者中途停止最多 7 次的上限夠不夠，以第 35 張第二輪試跑的結果為準。本票另有 6 個單位的成員完全沒有被整局差分案例進入。
- 第 93 張交接：改用 WPP386 之後，三份等改寫的計數規格仍不相等，原版／重建版的指令數是 `fd2_close_settings_dialog_with_slide` 90,576／114,066（其中 `fd2_restore_dialog_area_from_buffer` 每次 2,920／2,848）、`fd2_animate_dialog_page_advance_collapse` 198,858／約 603,000（檢查點不穩定，每次重拍略有不同）、`fd2_animate_chapter_intro_dialog_wings` 52,201／75,980。已改寫的 `fd2_blit_animated_tile_at_pos` 在換編譯器後少了 1～2 條指令，已依原版 asm 改回相等；寫法上的兩個教訓：以 enum 常數遮罩 `uint16` 欄位、而原版是在 16 位元上遮罩再擴展時，要加 `(uint16)` 轉型；「起點 + 起點所指表中的位移」這種位址，原版是三條指令時要把起點寫在加號右邊。
- 第 35 張交接（第三輪試跑，WPP386 建置）：實測、推算與開跑方式在第 35 張 Comments（本票 57 個單位，以每單位平均 1,500 萬 token 估，超過 3,000 萬時停下）。時序關卡不分路徑：機器碼沒變的時序敏感函式也要有計數規格並對原版通過，否則送件被拒。只能靠讀鍵離開的函式以 stub 的效果驅動（`tools/timing/_index.md`，範例 `tests/timing/dialog_yes_no_prompt_loop.md`）；stub 的效果是固定值，回傳值隨引數改變的 callee 只能給同一個值。容許的計數差別只有兩種，都要判斷者逐處記錄：與別的函式共用的結尾（`tests/timing/shared_epilogue.tsv`、規格的 `epilogue`）與暫存器配置造成的一條 `MOV`（`tests/timing/register_move.tsv`、規格的 `allocation`，要先依寫法對照表試過）。`fd2_load_save_and_init_engine`（32 個成員）已完成，它的六份計數規格是多成員單位的範例。
- 第 36 張結案交接：`fd2_load_save_and_init_engine` 單位（32 個成員）已經對齊，它的殘留提醒第 39、46～48、52、53、55、58 列在第 36 張結案時處理完。其餘屬於本票的 8 列（第 1～4、11、30、31、50 列）還沒處理；`ghidra_sync.py apply` 會把成員的提醒列成 `REMINDER`，由對齊者逐則處理。送件新增一項檢查：函式的程式碼或 Ghidra 的區域變數有帶型別前綴的名稱（`pBuf`）時拒絕，目前 src/ 中屬於本票的由各單位改掉。
- **使用者決定（2026-12-17）**：取消本票「每單位平均超過 3,000 萬 token 就停下」的規則（與第 36 張 2026-12-15 的決定相同），不因耗用停止續跑。上面第 35 張交接中的門檻不再適用；每批結束時照舊記下耗用（agent 數、token、每單位平均、最高的幾個單位）。
