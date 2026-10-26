# 手寫組語函式的時序對齊方式

Type: grilling
Status: open
Blocked by: (none)

## Question

[重建版與原版的執行速度差異](18-rebuild-speed-difference.md) 證實：原版的手寫組語函式（`REP STOSB`／`REP MOVSB`／`LOOP`／`LODSB` 等慣用法、沒有 `__CHK` 開頭）在 src/ 中改寫成可攜 C 後，執行的指令數是原版的數倍（`fd2_tile_blit_24x24_passthrough` 一次戰場重繪原版 10.4 萬條指令 + 6.4 萬次字串重複，重建版 48.4 萬條），讓戰場重繪、走路動畫、按鍵反應與片頭 ANI 動畫在固定 cycles 下都變長。這違反 `rebuild_info/equivalence/rules.md`「時序敏感的純 CPU 熱迴圈」的要求。要決定：

- 對齊方式：沿用 `FD2_ASM_PRIMITIVES` 的做法（`#pragma aux` 內嵌與原版迴圈體相同的組語，目前只供 A/B 診斷、預設關閉）並改成預設；或改寫 C 讓 Watcom 9.5a 產生字串指令（例如 `memset`／`memcpy` 的內建展開，須實測產出的指令）；或其他做法。與「可讀性改寫」目標、`rules.md`「手寫組語函數」一節的政策怎麼調和，是否需要 ADR。
- 範圍：第 18 張列出的 54 個對應函式（0x4DB84～0x4EB90 一帶與 0x36AE7～0x36C9E 的 ANI 解碼）哪些落在畫格迴圈或時序相關流程裡、必須對齊，由判斷者依 asm 與呼叫點逐一決定；額外的 `__CHK` 開頭是否也要去掉。
- 驗收：對齊後以 `proto_speed_emu.java` 比對畫格的指令數與字串重複次數（分別相等），以 `proto_speed_timeline.py --stream` 在低 cycles 下確認每鍵處理時間一致；片頭 ANI 解碼因每格有 DOS 讀檔無法整格模擬，要拆開量測，順便確認第 18 張「片頭變慢來自解碼函式」的推論。
