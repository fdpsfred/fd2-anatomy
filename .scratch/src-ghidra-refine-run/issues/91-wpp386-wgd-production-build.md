# 91: 改用 WPP386（六）：整局差分——正式建置跑全部案例

Status: resolved
Blocked by: 90

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步、`rebuild_info/verification.md`「里程碑」的第三個指令：

```
python tools/wgd/cases.py run --all
```

以正式建置（不是區塊涵蓋率版）只跑重建版，原版取共用快取：區塊涵蓋率版的 `_BSS` 位移或 0～1 tick 時間差才會顯現的錯誤只有這裡抓得到。不一致時的處理與續做方式同第 90 張；有修正時，受影響的案例要回頭以區塊涵蓋率版重跑並更新名單。

## Acceptance criteria

- [x] 全部案例每個判定的檢查點都與原版一致（結束碼 0）
- [x] 過程中的修正都過了自己的關卡，baseline 與區塊涵蓋名單隨之更新

## Comments

- 完成。`python tools/wgd/cases.py run --all --jobs 4`（同時 4 個 DOSBox-X、沒有其他負載，獨立的 process）結束碼 0：143 個案例的原版都取自共用快取，正式建置每個都讀完全部按鍵（兩邊都以 `done` 結束、沒有只有一邊有的檢查點），3533 個檢查點中判定的 3530 個全部與原版一致。沒判定的 3 個與區塊涵蓋率版相同（`ch01_macro_1` 2 個、`ch05_macro_2` 1 個）。
- 沒有不一致的案例，所以沒有行為修正，src/ 沒有改動；這次建置的 FD2.EXE sha256 `d8e66c11…` 等於 baseline，baseline 與區塊涵蓋名單都不變。
