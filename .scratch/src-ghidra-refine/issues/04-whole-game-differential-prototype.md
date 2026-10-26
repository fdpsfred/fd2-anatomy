# 整局差分試做

Type: prototype
Status: open
Blocked by: 13

## Question

原版執行檔與重建版吃同一個戰場存檔與同一串輸入，能否在檢查點穩定比對狀態？先用現有的 `continue_load` 存檔（第一章主戰場）試做，回答：

- 決定論：原版與重建版在相同輸入下是否得到相同的亂數序列與時序？原版無法加 hook，亂數種子、計時器、DOSBox-X cycles 設定要怎麼固定？
- 「只按結束回合」：連續結束我方回合直到戰鬥結束或若干回合，兩邊狀態是否逐回合一致？
- 「固定種子的結構化隨機選單巨集」：巨集文法怎麼定（選單位 → 移動 → 動作 → 目標 → 確認），原版那邊用什麼注入同一串按鍵（`tools/fd2_diff` 的 autotype？），兩邊能否保持同步？
- 檢查點怎麼定（每回合結束？每個巨集後？）、比對哪些狀態（`tools/fd2_diff/extract_state.py` 的全域 + runtime_char + 畫面？），一次跑多久。
- 涵蓋率量測：在只進測試 build 的前提下，怎麼記錄重建版實際執行到哪些函式。

產出試做結果與時間成本，作為整局差分規格的依據。

## 試做結果（草稿）

使用者決定：原版的按鍵注入方式（維持 autotype、或原版副本加輸入 hook）等 [原版的自動按鍵注入：停擺根因與 turbo 加速](13-original-unhandled-key-stall.md) 查清後再定；本票待該票結案後繼續。

起點改用 `tests/saves/battle/ch00.sav`（第 0 章戰場起點，第 03 張產出）。試做腳本：
`tools/src_ghidra_refine/proto_wgd_orig.py`（原版：autotype 驅動 + 逐張快照讀回合、亂數種子、全部 runtime_char）、
`proto_wgd_rebuild.py`（重建版 replay：同存檔同按鍵，每回合擷取並與原版比對；並把實際注入的按鍵轉成原版用的
autotype 序列）、`proto_cov_map.py`（覆蓋率位元圖對回函式名）。輸出在 `workspace/src_ghidra_refine/wgd/`。
附帶修改：`tests/play/replay.c` 新增 `WAITTURN`（輪詢時注入 `G`，直到回合數改變且回到戰場等待指令）與
覆蓋率 `COV.BIN` 輸出；`tools/fd2_play/build_replay.py` 新增 `--cov`；`tools/fd2_diff/run_original.py` 新增
`--cycles` / `--turbo` / `--keep`。

### 1. 決定論與亂數

- **原版進入戰場時的亂數種子是固定的 0x5885。** 暖機用的 `rand()` 未經 `srand`，是決定性的；片頭、選單、讀檔都不消耗亂數（快照中從開機到戰場種子一直是 0x5885）。重建版 replay 把暖機固定為 0，所以以 `SEED 5885` 在戰場等待指令時對齊即可。原版種子在 object3（FAR_DATA）中，以 FD2.LE 的 object3 初始資料當簽章即可每次定位（`extract_state.py` 原本讀不到）。
- **原版自身可重現**：同一串 autotype 跑兩次（cycles=max），第 1、2 回合的種子與全部 runtime_char 逐 byte 相同。
- **依等待時間消耗亂數的只有三個函式**：`fd2_text_dialog_typewriter_loop`（是／否確認）、`fd2_wait_for_input_dialog_with_blink`（對話等待頭像眨眼）、`fd2_wait_input_with_chapter_dialog_blink`（章節開場對話）。其餘等待迴圈（戰場閒置、選單、目標選擇、限時等待）與亂數無關。按鍵若在進入這三個迴圈時已在緩衝區，只消耗入口的 1 步；晚到則依等待時間多消耗（最短約 0.33 秒後開始）。
- **實證時間敏感**：原版在第 3 回合敵方行動中出現劇情對話，沒有按鍵時對話停住，6 分鐘內種子變了上百次；1 秒間隔送「是」，一次落在時間窗內（只耗 1 步）、一次晚到（多耗 1 步，之後兩邊即分歧）。
- **autotype 無法搭配 turbo，客體內送鍵 TSR 可以**：autotype 依真實時間送鍵，按鍵在模擬時間上的落點隨模擬／真實時間比漂移；改用依 BIOS tick 送鍵的 TSR 後，`fixed 50000` turbo 約 2.8 倍速、`fixed 20000` turbo 約 6 倍速，結果與一般速度逐 byte 相同。細節見 [原版的自動按鍵注入：停擺根因與 turbo 加速](13-original-unhandled-key-stall.md)。

### 2. 只按結束回合

- 結束回合 = 游標移到空地 → Enter（系統選單）→ 下（角落 3）→ Enter → Enter（確認「是」）。原版寫死「往右一格」在第 5 回合失效（敵人走到那格），重建版改用閉環的 `TOEMPTY`，原版改吃重建版實際注入的按鍵（KEYLOG 轉 autotype）。
- **重建版與原版逐回合一致**：重建版以 `SEED 5885` 起跑，第 1、2、3 回合開始時種子（0x5885 / 0x44CF / 0x3690）與全部 runtime_char 逐 byte 等於原版（兩次獨立原版執行皆同）。第 0 章只按結束回合會在第 5 回合敵方行動後全滅、回到標題（自然終點）。
- **回合中的劇情對話與升級訊息需要按鍵**。`G`（0x22）在戰場等待指令時明確無作用（`fd2_game_main_loop` 直接回傳 0），在任何對話都能翻頁；打字機效果遇到待處理按鍵只跳過頭像動畫與音效，不改狀態。重建版 `WAITTURN` 每次輪詢注入 `G`，第 1～3 回合分別吃掉 1、7、27 個，狀態仍與原版一致。

### 3. 原版注入的問題

- **連打停擺是 DOSBox-X autotype 的跨執行緒資料競爭**（autotype 執行緒不加鎖改寫 PIC 事件串列），與 FD2 無關、重建版同樣會停，不是原版與重建版的行為差異。送鍵越多越容易卡死或讓鍵盤失效，所以 autotype 不能用來連打 `G` 推進對話。細節見 [原版的自動按鍵注入：停擺根因與 turbo 加速](13-original-unhandled-key-stall.md)。
- 客體內送鍵 TSR 沒有這個問題：第 0 章 3 回合 744 鍵（每 9 tick 一個 `G` 推進對話）零停擺，四次執行（一般速度兩次、turbo 兩種 cycles）在各回合起點逐 byte 相同，且與 autotype 驅動的原版結果一致。原版那側改用 TSR、維持 autotype 或原版副本加輸入 hook，由本票決定；`tools/fd2_diff/run_original.py` 與 30 章戰場存檔驗證目前仍用 autotype，是否一併改用也在本票與 [三層驗證的最終規格](09-verification-spec.md) 決定。

### 4. 檢查點與比對狀態

- 檢查點：每回合開始時的第一個戰場等待指令（原版以快照中 `play_active_flag == 1` 且回合數改變後的第一張判定；之後的快照可能已含下一次選單的亂數）。
- 比對：亂數種子 + 全部 runtime_char 已足以偵測分歧（分歧時種子先偏）；回合數、章節、結束碼一併讀取。畫面因閒置動畫只做場景確認。
- 時間成本（第 0 章）：原版每回合約 60～130 秒真實時間（含等待餘裕），讀快照另需每張約 1～2 秒；重建版 replay 5 回合 + 戰敗約 30 秒。

### 5. 涵蓋率

- 可行：`build_replay.py --cov` 以 Watcom `-ep` 讓每個函式入口呼叫 `__PRO`（`tools/fd2_diff/make_pro_obj.py` 產生）設位元，replay 結束時寫 `COV.BIN`，再以 link map 對回函式名。加了儀器後狀態仍與原版一致。
- src/ 沒有 `static` 函式，map 檔涵蓋全部 633 個遊戲函式（`fd2_` + `main`）。Ghidra 有 641 個，多出的 8 個是共用尾碼片段（`fd2_noop_stub_*`、`fd2_score_item_candidate_tail_15983`）與 src/ 未獨立成函式的 `fd2_set_runtime_char_evade`、`fd2_wrapper_clear_keyboard_buffer`。
- 第 0 章只按結束回合到戰敗：進入 197 / 633 個遊戲函式。
