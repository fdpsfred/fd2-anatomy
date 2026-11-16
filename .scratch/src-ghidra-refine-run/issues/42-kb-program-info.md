# 42: 知識庫：程式資訊

Status: ready-for-agent
Blocked by: 39

## What to build

知識庫翻新第 2 步：逐句核對機制文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。

前置票：[39：知識庫：資源資訊與素材](39-kb-resource-and-assets.md)

## Acceptance criteria

- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] 第 3 階段標明的原版 bug 都已寫進已知 bug 文件，與 src/ 註解一致

依據：[spec](../spec.md)。

## Comments

- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 42 的 33 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。疑似原版 bug 或怪異行為要先以 runtime 確認再寫進機制文件；確認後若改寫也必須保留，與第 36 張的同一則一起看。
- 第 32 張交接（`runtime_char` 設計）：`program_info/overview.md` 的 runtime_char 版面要依 `rebuild_info/records/data/runtime_char.md` 重寫，包括 +0x07 目前形態編號、+0x1F 種族、+0x22 六項狀態剩餘回合、+0x31 掉落紀錄、+0x34 AI 類別、+0x3C 經驗值、+0x3D 格事件編號。
