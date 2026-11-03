# 10: 整局差分：送鍵 TSR 與對稱比對

Status: resolved
Blocked by: 02

## What to build

讓原版與重建版吃同一份按鍵排程、在檢查點比對狀態，作為整局差分的骨幹（[規劃票 04](../../src-ghidra-refine/issues/04-whole-game-differential-prototype.md)、[規劃票 13](../../src-ghidra-refine/issues/13-original-unhandled-key-stall.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[02：舊資料整理與存檔改章號](02-legacy-cleanup-and-save-names.md)

## Acceptance criteria

- [x] 客體內送鍵 TSR 支援邏輯按鍵流（被讀走才送下一鍵、被清掉就重送）；兩邊都跑未修改的 FD2.EXE、固定 cycles，DOSBox-X 一律 silent
- [x] 原版的執行腳本改用 TSR 送鍵，不再用 autotype
- [x] 兩邊快照都能讀出亂數種子、章節、結束碼、全部 runtime_char、狀態純量與已配置長度的堆積區塊，檢查點以已讀鍵數對齊
- [x] 比對腳本回報第一個不一致的檢查點與欄位後停下
- [x] 快照保存規則：只存要比的資料，失敗時保留第一個不一致點前後兩張
- [x] 驗收：重現規劃票 04、13 的試做結果（只按結束回合的回合比對兩邊逐 byte 一致、結果可重現）
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Answer

正式工具在 `tools/wgd/`（說明見該資料夾 `_index.md`），長期留存的排程在 `tests/wgd/`。

- 送鍵 TSR `keyinj.S` 只保留邏輯按鍵流；排程文法必須寫明 `gap=` 與 `rest=`，檢查點以已讀鍵數表示。`tools/wgd/test_wgd.py` 以 TSR 自己的緩衝區紀錄驗證每次送鍵的 tick 都恰好等於排程延遲推出的值。
- 兩邊的快照讀法相同：從跑的那支 EXE 解析 LE 物件、以初始內容的簽章投票定位，符號位置原版依 `globals.h`、重建版依 wlink map。
- `tools/fd2_diff/run_original.py` 改用同一套 TSR 與執行器；`verify_battle_saves.py` 30 章全部通過，結果與 `tests/saves/_index.md` 的表逐章相同。畫面 PNG 改由 `snapshot.write_png` 產生，不依賴 Pillow。
- 驗收（`tests/wgd/ch01_end_turn.sched`，CH01 只按結束回合四回合）：原版與重建版五個檢查點全部欄位逐 byte 一致，第 1～4 回合開始時的種子 0x5885、0x44CF、0x3690、0xCE7C 與規劃票 04、13 相同，第 5 回合開始時為 0x0482；原版以 `fixed 50000` turbo、`fixed 20000` 一般速度，重建版以 `fixed 50000` turbo 再跑，結果都相同。
- 試做的 `proto_snapshot.py` 與新介面不相容的部分交給第 15 張（見該票 Comments）。
