# 72: 整局計時的逐鍵比對工具

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 38 張](38-phase3-timing-attribution.md)要以 7800 cycles 跑邏輯按鍵流的整局計時，把每個處理時間不同的鍵歸因到函式。現在只有試做腳本 `tools/src_ghidra_refine/proto_speed_timeline.py`，正式工具（`tools/wgd/`、`tools/timing/`）與 `rebuild_info/verification.md` 都沒有這個功能。這張票把它正式化，並先量出現況的規模，讓第 38 張的範圍有依據（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節、[規劃票 18](../../src-ghidra-refine/issues/18-rebuild-speed-difference.md)）。

- **工具**：同一個存檔與按鍵排程，原版與重建版各以 7800 cycles 執行，記下每個鍵從送出到被讀走的時間，逐鍵比對並列出不同的鍵。放在 `tools/key_timing/`，同時數經過實作票 58 的名額機制（該票完成後接上）。
- **決定性**：原版自己跑兩次，逐鍵時間是否相同；不相同時要找出造成不同的原因並從量測方法上消除它（例如固定啟動時點）；不能把這些鍵濾掉了事。消除不了時停下，把證據寫進 Comments 交使用者。
- **先量現況**：以現行重建版在三個案例上各跑一次（一個戰場只按結束回合、一個戰場隨機選單巨集、一個城鎮選單巨集），記下總鍵數、時間不同的鍵數，以及這些鍵依「當時正在執行的遊戲流程」分成幾類。重建版現在整體慢約 7.4%（`rebuild_info/equivalence/rules.md`），所以現況的數字是上限。

## Acceptance criteria

- [ ] 工具的測試：同一邊跑兩次的結果相同；在暫存複本上故意讓一個函式變慢（例如多跑一個空迴圈），工具列出的鍵正好是會經過該函式的鍵
- [ ] 原版對原版的決定性量測與結論寫進 Comments
- [ ] 三個案例的現況數字（總鍵數、不同的鍵數、分類）寫進 Comments，並據此在本票 Comments 寫出建議第 38 張使用的案例範圍
- [ ] `_index.md` 寫明做法、輸出格式與決定性的條件；`rebuild_info/verification.md` 的時序驗收一段連到它

依據：[spec](../spec.md)。

## Comments
