# 34: 完整案例集起點

Status: ready-for-agent
Blocked by: 33, 59

## What to build

在逐函式改寫開始前跑一次完整案例集，分清原有差異與改寫造成的差異（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4、6 節）。同一次順便產生第 3 階段每個函式都要重複使用的保存結果（[第 3 階段的有效率測試策略](../../phase3-test-efficiency/map.md)）：原版那一邊的結果、全部案例的區塊涵蓋名單、golden 函式名單。

前置票：[33：中性寫法轉錄與第 2 階段收尾](33-phase2-transcription-and-close.md)、[59：改寫驗證關卡文件](59-phase3-verification-gate-docs.md)

## Acceptance criteria

- [ ] 完整案例集全部跑完：戰場每章三個、CH01 新遊戲路徑、CH02～CH30 城鎮到戰場、23 個劇情章的城鎮選單巨集
- [ ] 每個不一致都由判斷者追到函式並依原版 asm 判定；src/ 的錯各開一張修正票、排在實作票 35 之前，不算遊戲狀態的寫進例外紀錄；原版本身的 bug 不修正，照樣保留並在註解與已知 bug 文件標明
- [ ] 修正票的 playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [ ] 原版結果存進共用快取：全部案例的整局差分原版結果（實作票 52），以及 `emu`／`timing`／`func_io` 共用的原版 30 章快照（待命與顯示移動範圍共 60 張，實作票 55）；產生時同時不超過 4 個 DOSBox-X、沒有其他重負載
- [ ] 以區塊涵蓋率版跑全部案例，每個通過的案例都寫出區塊涵蓋名單（實作票 54），包括目前沒有名單的 CH02～CH30 戰場案例；名單 commit 進主線
- [ ] 以正式建置只跑重建版、對照保存的原版結果跑一次完整案例集，作為第 3 階段的起點判定
- [ ] golden 函式名單整份產生並 commit（實作票 56）
- [ ] 記下這次完整案例集每種執行的牆鐘時間，供策略試跑（實作票 35）估算里程碑的成本

依據：[spec](../spec.md)。

## Comments

- 第 11 張交接：戰場 90 個案例的案例表、排程與涵蓋名單工具已備好（`tools/wgd/cases.py`，說明見 `tools/wgd/_index.md`、`tests/wgd/_index.md`）。目前只有 CH01 三個案例有涵蓋名單；這次以 `python tools/wgd/cases.py run --all --cov` 跑完整的戰場案例時，其餘 87 個的涵蓋名單會一併寫出。城鎮到戰場、CH01 新遊戲路徑與城鎮選單巨集的案例由第 12～14 張加進 `tests/wgd/cases.tsv`。
- 第 14 張交接：23 個城鎮選單巨集案例 `chNN_town_menu` 已加進案例表，涵蓋名單已寫出（每個執行約 4～8 分鐘）。CH07 的案例用執行時衍生的陣亡存檔，`cases.py run` 會自動產生，不必另外準備。
