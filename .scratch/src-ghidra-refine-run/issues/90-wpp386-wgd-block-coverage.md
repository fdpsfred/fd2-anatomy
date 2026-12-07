# 90: 改用 WPP386（五）：整局差分——區塊涵蓋率版跑全部案例並重產區塊涵蓋名單

Status: ready-for-agent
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

- [ ] 全部案例在區塊涵蓋率版下每個判定的檢查點都與原版一致（結束碼 0）
- [ ] `tests/wgd/blocks/` 已整份重產並 commit
- [ ] 過程中的修正都過了自己的關卡，baseline 隨之更新
