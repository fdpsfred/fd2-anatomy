# 待命快照重繪量差異的原因與計時用快照

Type: task
Status: resolved
Blocked by: (none)

## Question

[重建版與原版的執行速度差異](18-rebuild-speed-difference.md) 與 [手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 各拍了一張 CH01 戰場待命快照，原版 `fd2_composite_battle_frame(0)` 一格分別約 12 萬條與 267 萬條指令。第 20 張發現一般待命時 `fd2_tile_blit_24x24_remap` 有 64 次以來源指標 0 被呼叫、工作量隨 BIOS tick（`0x46C`）變，推論與此有關但沒有驗證。要做的事（agent 獨力完成）：

- 以兩張快照（或重新拍出同樣狀態的快照）逐函式、逐次呼叫計數，查清兩者差 20 倍的原因，包括 `remap` 在第 18 張的快照裡是否被呼叫、來源指標 0 的呼叫由哪些呼叫端以什麼條件產生。
- 依結果決定正式計時用哪些快照狀態（[三層驗證的最終規格](09-verification-spec.md) 第 5 節暫定為 30 章戰場起點快照並記錄 BIOS tick 與畫面狀態），使時序敏感函式在這些狀態下都被呼叫到。
- 查明的原版行為寫進 `fd2_tile_blit_24x24_remap` 相關的知識庫條目；src/ 註解的更新與 [逐函式處理的執行編排](10-execution-orchestration.md) 已列的「找出傳入這些值的呼叫端」合併處理。

## Answer

兩張快照差 20 倍，是因為第 20 張的快照根本不在戰場：它停在片頭標題畫面。原版在真正的戰場待命時不會呼叫 `fd2_tile_blit_24x24_remap`，「以來源指標 0 呼叫、工作量隨 BIOS tick 變」也不是原版遊戲中的行為。正式計時改用 30 章各兩種狀態的快照，每張使用前都要檢查狀態。

### 1. 差 20 倍的原因

- **第 20 張的快照停在片頭**：那次用依 tick 定時送鍵的模式 0（`+60 esc*6 +36 up +18 enter +300 g*40`，不是 `--stream`），48 鍵在第 1030 tick 前全部送完，那時遊戲還在片頭，讀檔沒有發生。原版與組語版各自的快照（`aa_idle_o`、`aa_idle_a` 的第 027 張）畫面都是標題畫面。和第 18 張的快照逐 byte 比對，`data_fd2_battle_tile_map_ptr`、`data_fd2_battle_scene_tile_gfx_ptr`、`data_fd2_tile_attribute_flags_buffer_ptr`、`data_fd2_current_chapter_text_ptr` 都是 0，頭像快取也是空的。
- **錯誤狀態下的呼叫**：在這個狀態硬叫 `fd2_composite_battle_frame(0)`，`fd2_composite_battle_tile_map` 會把位址 4 起的真實模式中斷向量表當成地圖，再從同樣在低位記憶體的「圖塊表」算出圖塊來源。結果 `remap` 被以來源 0、`0xA0A0000`、`0xEE0070` 呼叫，讀中斷向量表與 BIOS 資料區，工作量隨 `0x46C` 變。這 267 萬條指令是模擬時狀態錯誤造成的。
- **第 18 張的快照是對的**：它用 `--stream` 送鍵，畫面是第 1 章戰場待命。以同樣方法重拍（`ch00.sav`，固定 20000 cycles），一格是 123,619 條指令加 81,344 次字串重複（第 18 張是 123,722 加 81,346，差在 tick 推進的動畫相位），`remap` 0 次、`passthrough` 113 次。

### 2. `remap` 在遊戲中何時被呼叫

- 唯一呼叫端是 `fd2_composite_battle_tile_map`。它依每格的 byte +3 選繪製函式：`0xFF` 走 `fd2_tile_blit_24x24_passthrough`，其他值走 `remap`，並以 tile-anim palette phase 表換色。byte +3 是尋路的移動範圍 marker，開戰時由 `fd2_battle_reset_tile_transient_state` 全部設成 `0xFF`，所以 `remap` 畫的是顯示中的移動範圍。
- 30 章實測（`proto_range_snap.py`，原版，每章讀出章節、play-active、地圖指標與 marker）：
  - 讀檔後待命：30 章的快照都在該章戰場、play-active 為 1，marker 全是 `0xFF`，`remap` 不會被呼叫。
  - 讀檔後按 `Esc`（選下一個單位）、`Enter`：30 章都顯示移動範圍，每章有 19～76 格的 marker 不是 `0xFF`。
  - 第 1 章顯示移動範圍時模擬一格：185,410 條加 67,046 次重複，`remap` 30 次（每次約 2,900 條，來源都是真正的圖塊）、`passthrough` 84 次。
- 已寫進 `program_info/gfx.md`「Tile-map 渲染」一節與 `src/gfx/blittile.c` 的 `fd2_tile_blit_24x24_remap` 註解（只改註解，FD2.EXE sha256 與 baseline 相同）。[逐函式處理的執行編排](10-execution-orchestration.md) 原本列的「找出傳入來源 0 等值的呼叫端」已不需要，已從該票刪除。[手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 依錯誤快照寫下的說法已改正；那裡逐次呼叫計數相同的結論仍成立，因為兩邊快照都停在片頭，輸入相同。

### 3. 正式計時用的快照

- **狀態**：30 章各拍兩張原版快照（重建版同樣各兩張）。
  - 待命：讀檔後等待，涵蓋一般畫格（`passthrough`、精靈、游標與調色盤動畫）。
  - 移動範圍：讀檔後按 `Esc`、`Enter`，另外涵蓋 `remap` 這條路。
  - 都用 `--stream`、固定 cycles。
- **使用前的狀態檢查（關卡）**：每張快照要讀出並記錄章節、play-active、按鍵已讀數、BIOS tick（`0x46C`）、戰場地圖指標與 marker 數，並對照預期狀態：章節正確、play-active 為 1、指標非 0、待命時 marker 數為 0、移動範圍時大於 0。不符就不能用。第 20 張的錯誤就是因為快照停在別的畫面，模擬照樣跑完，算出一個看起來合理的數字。
- **涵蓋確認**：判斷者認定的每個時序敏感函式，都要在逐次呼叫紀錄中確實出現。這兩種狀態都沒呼叫到的函式（例如戰鬥特寫、對話框的畫格迴圈），由判斷者另外補拍狀態快照，同樣要過狀態檢查。腳本只列出每張快照呼叫到哪些函式，當作證據。
- 第 09 張第 5 節已改成這個規格。

### 4. 產出

`tools/src_ghidra_refine/proto_range_snap.py`（新增）。沿用 `proto_keyinj_run.py`、`proto_snapmap.py`、`proto_le_flatten.py`、`proto_speed_emu.java`、`proto_keyinj_grid.py`。輸出在 `workspace/src_ghidra_refine/t23/` 與 `stall/t23_*`。
