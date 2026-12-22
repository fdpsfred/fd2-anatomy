# 100: `tools/emu` 能執行過場類的計算類函式

Status: resolved

## What to build

第 2 層（函式級模擬差分）目前執行不了過場類的計算類函式：它們讀 DAT 檔、配置記憶體、等 BIOS tick、寫 VGA 埠、播音效，而規格只能以 `patch 函式+0=機器碼` 把 callee 換成直接返回，回傳不了載入的資料，也配置不了記憶體。問題帳本第 37 則的決定（[第 36 張](36-phase3-rewrite-all-functions.md) Comments）是：這類函式的模擬規格由它自己的單位改寫時寫，所以工具要先做得到。

要讓判斷者在規格中寫得出：

- 把一個 callee 換成替身：不執行、直接返回（自己清堆疊的函式由工具依它的 `RET n` 處理），可以指定回傳值。
- 把配置記憶體的函式（`malloc`）換成由工具配置：每次呼叫得到一塊新的、內容為 0 的區塊。
- 把 `fd2_load_dat_resource` 換成由工具載入：依呼叫時的檔名與資源編號，從 `fd2_game_files/` 的真實檔案取出資源內容放進新的區塊並回傳，同時寫入 `data_fd2_resource_last_loaded_resource_size`。
- 兩邊呼叫替身的順序要相同，列入比對。

受影響的計算類函式（28 個計算類函式中還沒有規格的過場類）：`fd2_execute_special_attack_skill`、`fd2_play_spell_cast_sequence`、`fd2_execute_combat_hit_cinematic`、`fd2_process_xp_and_level_up_for_char`、`fd2_roll_stat_gain_and_show_message` 等；各自的規格由它們的單位寫，不屬於這張票。

## Acceptance criteria

- [x] 規格的新寫法有文件（`tools/emu/spec.md`「規格」）與解析測試（含寫錯的規格被拒絕）
- [x] 實跑測試：一個真的呼叫 `malloc`、`free`、`fd2_load_dat_resource` 的遊戲函式在兩邊都跑到返回、比對一致；函式從載入的區塊讀到的 byte 等於測試自己從真實 DAT 檔取出的內容
- [x] 替身的呼叫順序兩邊不同時比對失敗（以手造的執行紀錄檢查）
- [x] 原版輸出的共用快取不因 worktree 的路徑不同而失效，DAT 檔內容改變時失效
- [x] 既有的規格與測試不受影響（`test_emu.py` 整套通過；沒有用到新寫法的規格，工作檔不變）
- [x] 以一個過場類的計算類函式試跑：寫得出讓它在兩邊都跑到返回的規格，或把做不到的原因與還缺的功能寫在 Comments

## Comments

- 完成（2026-12-12）。規格新增 `stub 函式 [eax=值|eax=bufN]`、`stub 函式 alloc`、`stub 函式 dat`（寫法與比對規則在 `tools/emu/spec.md`「規格」「替身」與 `tools/emu/compare.md`「分類與比對」）；`EmuRun.java` 在替身的入口直接返回、從配置區配置區塊、讀真實的 DAT 檔，並輸出每次執行的替身呼叫順序；`ret_pop` 從 `tools/timing` 搬到 `tools/emu` 共用。
- 驗收：`test_emu.py` 整套 21 個、`test_timing.py` 整套 37 個通過。實跑測試用 fd2_load_chapter_background_layers 的 CH18 分支（`malloc`、兩次 `fd2_load_dat_resource`、真的執行的 fd2_rle_blit_sprite、`free`）。原版快取：`dat` 行在指紋中以檔案內容的 sha256 辨識；`tests/emu/` 每份規格「兩邊都跑、產生並存入、取自快取」三次的結果逐 byte 相同。`EmuRun.java` 改了，所以既有規格的原版輸出快取各重新產生一次（工作檔本身不變）。
- 過場函式試跑：`tests/emu/fd2_execute_special_attack_skill.md`（2 施法者 × 2 必殺技，每次約 11 萬步）兩邊都跑到返回、全部一致；放寬到 4 施法者 × 5 必殺技 × 2 種子的 40 次執行同樣全部一致、9 種相異結果。它只是驗收輸入，正式規格由這個函式自己的單位依 asm 寫。
- 沒有做、目前也沒有遇到需要的：受測函式本體內直接讀 BIOS tick 或 I/O 埠的迴圈（現在遇到會以 `maxsteps` 或 `fault` 結束，不會誤判通過）；替身的參數比對（只比呼叫順序）；`fd2_load_dat_resource` 以外的讀檔函式（例如直接用 `fopen`／`fread` 讀 FDICON.B24 的 fd2_load_portrait_to_cache，現在只能整個換成 `stub`）。其他過場類函式的單位寫規格時若需要，再擴充。
