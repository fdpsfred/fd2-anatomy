# 12: 整局差分：城鎮到戰場（CH02～CH30）

Status: resolved
Blocked by: 10

## What to build

從城鎮存檔走到戰場的差分案例（[規劃票 11](../../src-ghidra-refine/issues/11-town-to-battle-differential-prototype.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)

## Acceptance criteria

- [x] 排程為城鎮與編成段的精確按鍵，加上開場段的 `enter×K`，K 由一邊探測一次定出
- [x] 檢查點只設在不抽亂數的等待上；堆積區塊只比已配置長度，地圖事件表用該章資源的長度
- [x] 驗收：重現規劃票 11 的試做結果（第 1、16、22 章的戰場檢查點全部欄位逐 byte 一致）
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 11 張交接：案例表 `tests/wgd/cases.tsv`（案例名、存檔、排程）與 `tools/wgd/cases.py`（執行、涵蓋名單、挑選最短案例集合）已建好；這張的案例要加進案例表，`cases.py run --cov` 才會替它們寫涵蓋名單、`select` 才會考慮它們。靜置窗口 500 tick 才拍得到兩張快照，戰敗後的標題主選單上 runtime_char 區塊依例外紀錄不比對（`rebuild_info/verification.md`）。

## Answer

工具是 `tools/wgd/town.py`（`info`、`probe`、`write`）與 `test_town.py`，案例與每章的值在 `tests/wgd/town.tsv`、`tests/wgd/town/`，說明見 `tools/wgd/schedules.md`「城鎮到戰場案例」與 `tests/wgd/_index.md`「城鎮到戰場」。

- 規劃票 11 的「第 1、16、22 章」是 chapter_id，也就是 CH02、CH17、CH23（城鎮存檔欄位 0、3、1 與試做的排程相符）。
- 排程：讀城鎮欄位 → 劇情章在地點選單靜置後走到出口並回答「是」，戰鬥章以 Esc 取消「存檔嗎」→ 有編成畫面時在編成畫面靜置並右移 J 格 → `enter×K` → 戰場靜置。是否有編成畫面與 J 由判斷者依 src/ 的轉場與必帶成員規則寫進 `town.tsv`（CH16 起都有編成畫面；CH17、19、21、22、26 要右移），K 由原版探測一次定出（每 150 tick 一個 Enter，抵達點同 replay harness 的 `at_battlefield`）。
- 城鎮地點選單與編成畫面上的事件已觸發旗標區塊是 `main` 配置後未初始化的堆積殘值，判斷者依 asm 寫成例外紀錄 `rebuild_info/records/exceptions/town-consumed-flags.md`（條件 `RUNCHAR_ALLOC=0` 或 `0xA00`）。
- 驗收：29 個案例在原版、重建版、涵蓋率版之間每個檢查點都判定且逐 byte 一致；CH02、CH17、CH23 的抵達點（38、64、68 鍵）與涵蓋函式數（117、127、136）和試做相同。29 份涵蓋名單已寫進 `tests/wgd/coverage/`。
- 探測時 C 槽空間用完：每次執行在 `game/` 留下 29 MB 的遊戲檔複本。`wgd.run_side` 改成解碼後刪除 `game/`，29 章探測在清出空間後全部重跑，每章都讀完全部按鍵、沒有讀不出的快照。
