# 手寫組語函式的時序對齊方式

Type: grilling
Status: resolved
Blocked by: (none)

## Question

[重建版與原版的執行速度差異](18-rebuild-speed-difference.md) 證實：原版的手寫組語函式（`REP STOSB`／`REP MOVSB`／`LOOP`／`LODSB` 等慣用法、沒有 `__CHK` 開頭）在 src/ 中改寫成可攜 C 後，執行的指令數是原版的數倍（`fd2_tile_blit_24x24_passthrough` 一次戰場重繪原版 10.4 萬條指令 + 6.4 萬次字串重複，重建版 48.4 萬條），讓戰場重繪、走路動畫、按鍵反應與片頭 ANI 動畫在固定 cycles 下都變長。這違反 `rebuild_info/equivalence/rules.md`「時序敏感的純 CPU 熱迴圈」的要求。要決定：

- 對齊方式：沿用 `FD2_ASM_PRIMITIVES` 的做法（`#pragma aux` 內嵌與原版迴圈體相同的組語，目前只供 A/B 診斷、預設關閉）並改成預設；或改寫 C 讓 Watcom 9.5a 產生字串指令（例如 `memset`／`memcpy` 的內建展開，須實測產出的指令）；或其他做法。與「可讀性改寫」目標、`rules.md`「手寫組語函數」一節的政策怎麼調和，是否需要 ADR。
- 範圍：第 18 張列出的 54 個對應函式（0x4DB84～0x4EB90 一帶與 0x36AE7～0x36C9E 的 ANI 解碼）哪些落在畫格迴圈或時序相關流程裡、必須對齊，由判斷者依 asm 與呼叫點逐一決定；額外的 `__CHK` 開頭是否也要去掉。
- 驗收：對齊後以 `proto_speed_emu.java` 比對畫格的指令數與字串重複次數（分別相等），以 `proto_speed_timeline.py --stream` 在低 cycles 下確認每鍵處理時間一致；片頭 ANI 解碼因每格有 DOS 讀檔無法整格模擬，要拆開量測，順便確認第 18 張「片頭變慢來自解碼函式」的推論。

## Answer

**每個手寫組語函式保留兩份實作：預設編譯的是整個本體寫成 `#pragma aux` 的內嵌組語，指令與原版逐條相同、沒有 `__CHK`；可攜 C 版加 `FD2_PORTABLE_C` 才編。** 決定與取捨記在 `docs/adr/0001-handwritten-asm-functions-as-inline-asm.md`，`GLOSSARY.md` 新增「手寫組語函式」。可行性由 [手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 驗證。

### 1. 對齊方式

- **整個本體寫成 aux**：C 函式本體只呼叫一個不帶參數的 aux，aux 裡是原版完整本體（含 `push ebp`／`mov ebp,esp`、以 `[ebp+n]` 讀參數、`pop ebp`），外面加 `#pragma off (check_stack)`；編譯器只補最後的 `RET`。實測 palette remap（0x4DB9C）、存檔校驗（0x4DBB9）、存檔加解密（0x4DBD8）、`fd2_tile_blit_24x24_passthrough`（0x4DEDA）都做到指令逐條相同；`jmp` 要寫 `jmp short`，標籤不能和 `db` 同一行（`tools/src_ghidra_refine/proto_asmalign_probe.py`，輸出在 `workspace/src_ghidra_refine/asmalign/dis/`）。
- **用助記碼，不追求逐 byte 相同**：Watcom inline assembler 對 reg,reg 指令選用 `89`／`31` 一組編碼，原版是 `8B`／`33` 一組；長度與指令相同，對指令數與行為沒有影響。
- **不採用 `memset`／`memcpy` 內建展開**：要加 `#pragma intrinsic` 才展開（`-oi` 對 memset 無效，`STRING.H` 把它包在 `#ifndef __386__` 內）；展開後是 `REP STOSW` + `ADC` 補奇數 byte、`REP MOVSD` + `REP MOVSB` 收尾，另有 ES 存取還原與額外 PUSH／POP，REP 前綴是 `F2`，指令數與字串重複次數都不可能等於原版。
- **改寫 callee-saved 暫存器的函式**：原版存檔校驗直接改寫 EBX 不保存。本體照原版不保存，改在宣告端加 `#pragma aux <函式> modify [...]` 讓重建版呼叫端知道；每個函式改寫哪些暫存器由判斷者讀 asm 逐一決定，原版呼叫端在呼叫前後是否保存可當佐證。9.5a 上的效果由試做票驗證。

### 2. 範圍

原版沒有 `__CHK` 開頭的遊戲函式，經判斷者讀 asm 確認是手寫組語的一律對齊，不要求使用字串指令、`LOOP` 或 `ROL` 慣用法（範圍依 [長手寫組語本體的寫法](21-long-asm-body-encoding.md) 第 1 節），也不另做時序敏感度判斷（「不敏感」難以證明，例如存檔校驗與加解密在讀檔流程裡，而讀檔流程也量到變慢）。判斷者逐一確認每個函式確實是手寫組語，以及它在 src/ 的對應函式。這些函式的 `__CHK` 一律拿掉；一般 C 函式的 `__CHK` 不變。

### 3. 兩份實作與可讀性

- 預設編組語版，正式建置與 replay build 都一樣；`FD2_PORTABLE_C` 改選 C 版，兩支 build script 同開同關；`FD2_ASM_PRIMITIVES` 刪除。
- 兩份共用一份英文標頭，說明為什麼保留組語；組語本體不加逐段註解，閱讀靠並列的 C 版。
- 驗證：組語版以逐函式、逐次呼叫的指令數與字串重複次數分別等於原版驗收（`REP` 指令算 1 條，額外重複另計；DOSBox-X 對每次重複的計費無法判定，所以不換算成單一成本）；C 版以函式級模擬差分驗證功能等價（回傳值、暫存器、寫入的記憶體），不要求指令數。任一份改動，兩份都重跑。
- 一般 C 函式的 codegen 差異（雙向、量小）不在這張處理；整格畫格只用 `proto_speed_timeline.py --stream` 的每鍵處理時間差分當偵測器，不要求相等。

### 4. 片頭 ANI 解碼的量測

每格都有 DOS 讀檔、無法整格模擬，改為在 DOSBox-X 片頭取解碼前的快照（該格資料已讀入緩衝區），在 Ghidra 只模擬 `fd2_ani_decoder_chunk_*` 比較兩邊的計數；結果寫回 [重建版與原版的執行速度差異](18-rebuild-speed-difference.md) 中「片頭變慢來自解碼函式」的推論。

### 5. 交給其他票

- 實際改寫 src/（全部手寫組語函式、巨集改名、`build_fd2.py`／`build_replay.py` 的註解、`rebuild_info/link/wlink_settings.md` 與 `rules.md`「手寫組語函數」一節的改寫）屬於逐函式處理，排進 [逐函式處理的執行編排](10-execution-orchestration.md)。
- 驗收方法併入 [三層驗證的最終規格](09-verification-spec.md) 的「時序」一項。
