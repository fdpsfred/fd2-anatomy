# 46: 知識庫：章節

Status: ready-for-agent
Blocked by: 45

## What to build

知識庫翻新第 4 步：逐句核對章節文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。

前置票：[45：對話說話者改成人名](45-dialog-speaker-names.md)

## Acceptance criteria

- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] 對話說話者全部是人名

依據：[spec](../spec.md)。
