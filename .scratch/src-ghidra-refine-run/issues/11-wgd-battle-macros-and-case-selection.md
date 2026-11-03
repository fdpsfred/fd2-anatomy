# 11: 整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選

Status: resolved
Blocked by: 10

## What to build

補齊戰場案例並能依涵蓋名單挑出最短案例集合（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)

## Acceptance criteria

- [x] 固定種子、不看狀態的戰場隨機選單巨集，每個約 2000 鍵，每個行動後留靜置窗口
- [x] 涵蓋率版建置，能從快照讀出每次執行進入過的遊戲函式
- [x] 每個案例都有涵蓋名單；給一組改動函式，腳本挑出能涵蓋全部、總長度最短的案例集合
- [x] 驗收：重現規劃票 04 的試做結果（第 0 章兩份隨機巨集在兩種 cycles 與涵蓋率版下全部檢查點一致），並產生涵蓋名單
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Answer

工具在 `tools/wgd/`（`macro.py`、`endturn.py`、`covbuild.py`、`covread.py`、`cases.py`），案例與涵蓋名單在 `tests/wgd/`，說明見兩處的 `_index.md`。

- 戰場案例 90 個（`tests/wgd/cases.tsv`）：每章「只按結束回合」一個、種子 1 與 2 的隨機選單巨集各一個（2015 鍵、2047 鍵，所有章共用）。巨集每個行動後靜置 500 tick；試做的 200 tick 在 turbo 下大多只拍到一張或沒拍到快照。結束回合把游標推到地圖角落開系統選單；每章的回合數由原版探測一次決定（14 章到戰敗後的標題為止，16 章 20 回合仍在戰鬥，取上限 20），寫在 `tests/wgd/end_turn.tsv`。
- 涵蓋率版：`build_fd2.py` 抽出 `build()` 供變體使用，正式建置仍與 baseline 逐 byte 相同。633 個遊戲函式入口後 8 byte 都呼叫 `__PRO`，每個位元精確對應一個函式。
- 挑選：`cases.py select` 以 `scipy.optimize.milp` 解加權集合覆蓋，長度取原版讀完全部鍵的 BIOS tick（送鍵 TSR 記在 0040:00F6，可重現）。
- 驗收：CH01 的兩份巨集與結束回合案例，原版（`fixed 20000`、`fixed 50000`）、重建版、涵蓋率版的判定檢查點全部逐 byte 一致；涵蓋名單 198、250、233 個函式。巨集 1 有兩個檢查點在戰敗後重新進入戰場時不穩定、不判定。
- 跑長巨集時發現戰敗回到標題後，runtime_char 指標指向標題 attract 的 `malloc(0xA0)`，人數仍是舊值，工具讀超過配置長度。修正：以堆積區塊大小欄位為上限讀取（新衍生欄位 `RUNCHAR_ALLOC`）；這 0xA0 byte 是堆積殘值，判斷者依 asm 寫成例外紀錄 `rebuild_info/records/exceptions/title-attract-runtime-char.md`，`wgd.py` 讀紀錄的「整局差分」表套用。另新增檢查點狀態 `unsampled`（走過了但沒拍到，不判定）。
- 其餘 87 個案例的涵蓋名單由第 34 張的完整案例集執行寫出（見該票 Comments）。
