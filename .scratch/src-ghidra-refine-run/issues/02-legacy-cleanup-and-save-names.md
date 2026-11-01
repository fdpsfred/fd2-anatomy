# 02: 舊資料整理與存檔改章號

Status: ready-for-agent
Blocked by: (none)

## What to build

清掉已全部 closeout 的舊議題檔，並把測試存檔的檔名從 0 起算改成章號，讓章號在整個 repo 一致（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 7、10 節）。

## Acceptance criteria

- [ ] `src_issues.json` 已刪除，所屬工具資料夾的 `_index.md` 已更新
- [ ] 4 處殘留（`spelleff.c` 等的 sleep 註解殘留、0x2CF71 與 0x344C2 的 plate、0x51B91 多餘的標籤）寫進實作票 36 的「殘留提醒」一節，每處附檔案、函式名與位址
- [ ] `tests/saves/` 的檔名改成 `ch01`～`ch30`；讀這些檔的工具、測試與文件同步修改
- [ ] 改名後讀存檔的工具與既有回歸測試都實際跑過、結果與改名前相同

依據：[spec](../spec.md)。
