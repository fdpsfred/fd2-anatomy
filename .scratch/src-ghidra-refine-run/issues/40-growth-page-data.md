# 40: 成長數值網頁：改讀原版遊戲檔與單元測試

Status: ready-for-agent
Blocked by: 39

## What to build

成長數值網頁的數值改成直接讀原版遊戲檔，位址即時從 Ghidra 或執行檔取得，名稱從名稱表讀出（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 9 節）。

前置票：[39：知識庫：資源資訊與素材](39-kb-resource-and-assets.md)

## Acceptance criteria

- [ ] 網頁維持原版數值，重新產生後與改版前的數值相同（差異由判斷者逐筆查證）
- [ ] `build_page.py --check` 通過
- [ ] 單元測試以 `fd2-knowledge` 的排名與成長資料當獨立期望值，對不上的交判斷者
- [ ] 需要的規則（法術習得、戰場加入者的等級等）已在素材文件查證

依據：[spec](../spec.md)。
