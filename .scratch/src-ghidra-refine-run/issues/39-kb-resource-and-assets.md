# 39: 知識庫：資源資訊與素材

Status: ready-for-agent
Blocked by: 37, 38

## What to build

知識庫翻新第 1 步：逐句核對資源格式與數值、名稱的文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。這一步也建立第 4 階段共用的點名腳本。

前置票：[37：完整案例集收尾與「只做靜態 review」清單](37-phase3-close-full-cases.md)、[38：7800 cycles 整局計時逐鍵歸因](38-phase3-timing-attribution.md)

## Acceptance criteria

- [ ] 第 4 階段的點名腳本已建好並通過測試
- [ ] 大型資料表由判斷者定「表格欄 ↔ 資料欄位」對應，腳本逐格比對，差異都已處理
- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結；專有名詞錯誤寫法與以 0 起算的章號逐處改正

依據：[spec](../spec.md)。

## Comments

- 第 24 張交接：核對每份文件時，從 `tools/proper_noun_occurrences/` 的 `occurrences.tsv` 篩出 `side` 為 kb、位置在該文件的列，逐處決定改或不改並寫進核對紀錄（同一個字串可能是另一列的正確中文名，例如互換的單位名；`ident` 列是對照表的正確識別字；kind 為 `adr` 的是 ADR，歷史不改）。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 39 的 8 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 第 32 張交接（`runtime_char` 設計）：`resource_info/fdfield.md` 出場紀錄 +0x12／+0x13 的 AI 參數說法與 asm 不符：AI 類別 3／9 是目標角色編號（0x13B7D、0x13DA5），類別 4／7／10 是目的格（0x13BF6、0x13D43）。
