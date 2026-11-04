# 16: 逐次呼叫計數與計時快照

Status: resolved
Blocked by: 15

## What to build

為手寫組語函式與時序敏感函式提供逐次呼叫的計數驗收（[規劃票 20](../../src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md) 第 3 節、[規劃票 23](../../src-ghidra-refine/issues/23-idle-frame-cost-discrepancy.md)）。

前置票：[15：函式級模擬差分](15-function-emulation-differential.md)

## Acceptance criteria

- [x] 30 章各拍「讀檔後待命」與「讀檔後 `Esc`、`Enter` 顯示移動範圍」兩種快照
- [x] 每張快照使用前檢查章節、play-active、指標與 marker 數，記錄 BIOS tick；不符就失敗
- [x] 從快照模擬並逐指令計數，同一函式、同一輸入指紋的呼叫比較指令數與字串重複次數
- [x] 能列出某個函式在哪些等 tick 的畫格迴圈中被呼叫，當時序敏感判斷的證據
- [x] 驗收：重現規劃票 20 的試做結果（16 個手寫組語函式在組語版建置上，相同輸入的每次呼叫計數等於原版）；組語版建置以試做的建置腳本從目前的 src/ 重新產生
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 15 張交接：快照轉模擬器輸入與重定位驗證可直接用 `tools/emu/layout.py`（`locate`），兩邊的符號表用 `tools/emu/symbols.py`（原版取自 `EmuSymbols.java`、重建版取自 map）；`tools/emu/EmuRun.java` 示範了不匯入重建版、在 FD2.LE 上灌整份 RAM 模擬的做法。「讀檔後待命」快照與 `emu.py snap` 拍的是同一個檢查點（`tools/wgd/macro.py` 的 `LOAD` 加靜置）；組語版建置要另外拍。
- 完成：正式版是 `tools/timing/`（`timing.py` 的 `snap`／`count`／`loops`、`CallCount.java`、`FrameLoops.java`）。一次執行拍兩種狀態（`LOAD` 後待命、`Esc`＋`Enter` 後顯示移動範圍），拍攝時與每次使用前都檢查章節、回合、play-active、已讀鍵數、地圖與圖塊指標、marker 數並記錄 BIOS tick；30 章 × 原版／組語版／重建版 × 兩種狀態共 180 張全部通過（顯示範圍時每章 19～76 格）。組語版以 `proto_asmalign_build.py asm` 從目前的 src/ 產生。四份驗收規格（`tests/timing/`）原版對組語版全部相等：`passthrough` 5742、`remap` 888、`rle_blit_sprite` 494、ANI 分派函式 289 格與 6 個區塊處理函式、存檔校驗 30、`fd2_apply_palette_remap_run` 300 次。16 個函式中 4 個 ANI 區塊處理函式（`palette_fill_byte`、`palette_load_rle`、`palette_load_run_pairs`、`row_copy_literal`）只能經分派表進入，ANI.DAT 289 格都沒用到，遊戲中不會執行，沒有真實輸入可比對（引用鏈以 Ghidra 引用與 EXE fixup 交叉確認，寫在 `tests/timing/ani_decode.md`）。`remap` 的指紋依原版 asm 不含換色表；`passthrough` 只在一邊出現的指紋都來自兩邊快照的圖塊動畫狀態不同。REP 計數：Ghidra 對 `ECX = n` 的 REP 字串指令執行 n＋1 步，`rep` 等於反覆次數。畫格迴圈證據找出讀 BIOS tick 與 DOS 取時間（CRT `delay()`）的函式，只把迴圈中讀時間的算等待，跟著 tail-call `JMP` 與呼叫表走。`test_timing.py` 21 項全過。
- 交給第 27 張：`tools/timing/timing.py` 的 `asm` 邊目前呼叫試做的 `tools/src_ghidra_refine/proto_asmalign_build.py asm` 並讀它的輸出；新巨集讓正式建置預設就是組語版後，`asm` 邊要改成正式建置（或直接以 `rebuild` 邊取代），並同步 `tools/timing/_index.md`。
- 交給第 25 張：「時序敏感熱迴圈以 wdis 比對指令數」改寫時，計數方法與快照狀態檢查以 `tools/timing/_index.md` 為準。
