# 10: 整局差分：送鍵 TSR 與對稱比對

Status: ready-for-agent
Blocked by: 02

## What to build

讓原版與重建版吃同一份按鍵排程、在檢查點比對狀態，作為整局差分的骨幹（[規劃票 04](../../src-ghidra-refine/issues/04-whole-game-differential-prototype.md)、[規劃票 13](../../src-ghidra-refine/issues/13-original-unhandled-key-stall.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[02：舊資料整理與存檔改章號](02-legacy-cleanup-and-save-names.md)

## Acceptance criteria

- [ ] 客體內送鍵 TSR 支援邏輯按鍵流（被讀走才送下一鍵、被清掉就重送）；兩邊都跑未修改的 FD2.EXE、固定 cycles，DOSBox-X 一律 silent
- [ ] 原版的執行腳本改用 TSR 送鍵，不再用 autotype
- [ ] 兩邊快照都能讀出亂數種子、章節、結束碼、全部 runtime_char、狀態純量與已配置長度的堆積區塊，檢查點以已讀鍵數對齊
- [ ] 比對腳本回報第一個不一致的檢查點與欄位後停下
- [ ] 快照保存規則：只存要比的資料，失敗時保留第一個不一致點前後兩張
- [ ] 驗收：重現規劃票 04、13 的試做結果（只按結束回合的回合比對兩邊逐 byte 一致、結果可重現）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
