# 16: 逐次呼叫計數與計時快照

Status: ready-for-agent
Blocked by: 15

## What to build

為手寫組語函式與時序敏感函式提供逐次呼叫的計數驗收（[規劃票 20](../../src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md) 第 3 節、[規劃票 23](../../src-ghidra-refine/issues/23-idle-frame-cost-discrepancy.md)）。

前置票：[15：函式級模擬差分](15-function-emulation-differential.md)

## Acceptance criteria

- [ ] 30 章各拍「讀檔後待命」與「讀檔後 `Esc`、`Enter` 顯示移動範圍」兩種快照
- [ ] 每張快照使用前檢查章節、play-active、指標與 marker 數，記錄 BIOS tick；不符就失敗
- [ ] 從快照模擬並逐指令計數，同一函式、同一輸入指紋的呼叫比較指令數與字串重複次數
- [ ] 能列出某個函式在哪些等 tick 的畫格迴圈中被呼叫，當時序敏感判斷的證據
- [ ] 驗收：重現規劃票 20 的試做結果（16 個手寫組語函式在組語版建置上，相同輸入的每次呼叫計數等於原版）；組語版建置以試做的建置腳本從目前的 src/ 重新產生
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 15 張交接：快照轉模擬器輸入與重定位驗證可直接用 `tools/emu/layout.py`（`locate`），兩邊的符號表用 `tools/emu/symbols.py`（原版取自 `EmuSymbols.java`、重建版取自 map）；`tools/emu/EmuRun.java` 示範了不匯入重建版、在 FD2.LE 上灌整份 RAM 模擬的做法。「讀檔後待命」快照與 `emu.py snap` 拍的是同一個檢查點（`tools/wgd/macro.py` 的 `LOAD` 加靜置）；組語版建置要另外拍。

