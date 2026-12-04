# 91: 改用 WPP386（六）：整局差分——正式建置跑全部案例

Status: ready-for-agent
Blocked by: 90

## What to build

[第 80 張](80-build-with-wpp386.md) Comments「規劃」 第 5 項第 3 步、`rebuild_info/verification.md`「里程碑」的第三個指令：

```
python tools/wgd/cases.py run --all
```

以正式建置（不是區塊涵蓋率版）只跑重建版，原版取共用快取：區塊涵蓋率版的 `_BSS` 位移或 0～1 tick 時間差才會顯現的錯誤只有這裡抓得到。不一致時的處理與續做方式同第 90 張；有修正時，受影響的案例要回頭以區塊涵蓋率版重跑並更新名單。

## Acceptance criteria

- [ ] 全部案例每個判定的檢查點都與原版一致（結束碼 0）
- [ ] 過程中的修正都過了自己的關卡，baseline 與區塊涵蓋名單隨之更新
