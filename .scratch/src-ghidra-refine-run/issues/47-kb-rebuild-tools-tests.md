# 47: 知識庫：重建資訊、工具、測試

Status: ready-for-agent
Blocked by: 46

## What to build

知識庫翻新第 5 步：逐句核對重建資訊、工具與測試文件，並實際跑過文件上的指令（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節）。

前置票：[46：知識庫：章節](46-kb-chapters.md)

## Acceptance criteria

- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] 工具與測試文件上的每個指令都實際跑過，需要 DOSBox-X 的照跑；長時間的完整案例集引用實作票 37 的執行紀錄
- [ ] 跑不起來的由判斷者決定修腳本或修文件

依據：[spec](../spec.md)。

## Comments

- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 47 的 1 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 第 32 張交接（`runtime_char` 設計）：工具與測試的註解仍用舊欄位名：`tools/fd2_play/expect.py`（`dx_current`、`stat4_current`，+0x4C／+0x4E 現在是 `hit`、`evade`）、`tools/growth_table/gen_growth.py`、`tools/program_analysis/realfile_groundtruth/dump_real.py`（`portrait_id`，+0x07 現在是 `form_id`）、`tests/include/minipfix.h`（`status_flags_block`）、`tests/testglob.c`（`sprite_state`）。核對這些文件時一併改成現名。
