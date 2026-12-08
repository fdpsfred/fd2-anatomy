# 90: 改用 WPP386（五）：整局差分——區塊涵蓋率版跑全部案例並重產區塊涵蓋名單

Status: resolved
Blocked by: 89, 98

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步、`rebuild_info/verification.md`「里程碑」的前兩個指令：

```
python tools/wgd/cases.py run --all --cov
python tools/wgd/cases.py merge-lists
```

區塊涵蓋率版跑 `tests/wgd/cases.tsv` 的全部案例（原版取共用快取），每個一致的案例寫進 `tests/wgd/blocks/`。有案例不一致時依 `verification.md`「發現差異時」追到函式、讀原版 asm 判定並修正（行為修正獨立一個 commit，附原版 asm 位址），不放寬比對。

context 不夠用時：把已經一致的案例與還沒處理的差異記在本票 Comments 後停下，下一個 session 續做同一張票。

## Acceptance criteria

- [x] 全部案例在區塊涵蓋率版下每個判定的檢查點都與原版一致（結束碼 0）
- [x] `tests/wgd/blocks/` 已整份重產並 commit
- [x] 過程中的修正都過了自己的關卡，baseline 隨之更新

## Comments

- 完成。`python tools/wgd/cases.py run --all --cov`（同時 4 個 DOSBox-X、沒有其他負載，獨立的 process）結束碼 0：143 個案例的原版都取自共用快取，區塊涵蓋率版每個都讀完全部按鍵，3533 個檢查點中判定的 3530 個全部與原版一致，每個案例都寫出區塊涵蓋名單。沒判定的 3 個與換編譯器前相同（`ch01_macro_1` 2 個、`ch05_macro_2` 1 個）。沒有不一致的案例，所以沒有行為修正，src/ 沒有改動；區塊涵蓋率版的參考建置 sha256 `d8e66c11…` 等於 baseline，baseline 不變。
- `merge-lists` 寫入全部 143 份名單。執行前把結果目錄中 12 月 3 日留下的 37 份舊結果移開（`workspace/wgd/block_results_before_t90`），沒有被寫進名單。`tools/wgd/test_cases.py -k Selection -k BlockLists -k CaseTable` 12 個通過。
- 與重產前的名單比：案例長度、鍵數都沒變；進入的函式只有 `fd2_portrait_blink_animation_step` 在 25 個案例不同（13 個由沒進入變成進入、12 個相反），其他函式在全部案例都沒變。它在對話逐字輸出時只在鍵盤緩衝區是空的時候被呼叫，進不進入取決於字形畫在下一個鍵送到之前或之後（依程式碼的推論，沒有另做實驗）。已寫進 `tools/wgd/_index.md`「案例集與挑選」的「過期的記錄」。
- `tests/wgd/_index.md` 的數字依新名單更新：143 份合計進入 484 個遊戲函式（全部 624 個）、執行 8,739 個區塊（全部 11,405 個）。各節的函式數原本停在較早的名單（每個數字都比現在的名單多 7），一併改成現在的值。
- code review（規範與票面各一份）之後的修正：`tools/wgd/_index.md` 那一段改成不帶事件前後數字的寫法、「推論」標在被推論的句子前、呼叫條件與函式寫入的東西寫精確；`rebuild_info/verification.md`「不經合併佇列的改動」中同一句話加上指向這個例外的引用。票面的 review 獨立重算了名單與 `tests/wgd/_index.md` 的全部數字，都相符。
