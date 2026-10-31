# 待命快照重繪量差異的原因與計時用快照

Type: task
Status: open
Blocked by: (none)

## Question

[重建版與原版的執行速度差異](18-rebuild-speed-difference.md) 與 [手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 各拍了一張 CH01 戰場待命快照，原版 `fd2_composite_battle_frame(0)` 一格分別約 12 萬條與 267 萬條指令。第 20 張發現一般待命時 `fd2_tile_blit_24x24_remap` 有 64 次以來源指標 0 被呼叫、工作量隨 BIOS tick（`0x46C`）變，推論與此有關但沒有驗證。要做的事（agent 獨力完成）：

- 以兩張快照（或重新拍出同樣狀態的快照）逐函式、逐次呼叫計數，查清兩者差 20 倍的原因，包括 `remap` 在第 18 張的快照裡是否被呼叫、來源指標 0 的呼叫由哪些呼叫端以什麼條件產生。
- 依結果決定正式計時用哪些快照狀態（[三層驗證的最終規格](09-verification-spec.md) 第 5 節暫定為 30 章戰場起點快照並記錄 BIOS tick 與畫面狀態），使時序敏感函式在這些狀態下都被呼叫到。
- 查明的原版行為寫進 `fd2_tile_blit_24x24_remap` 相關的知識庫條目；src/ 註解的更新與 [逐函式處理的執行編排](10-execution-orchestration.md) 已列的「找出傳入這些值的呼叫端」合併處理。
