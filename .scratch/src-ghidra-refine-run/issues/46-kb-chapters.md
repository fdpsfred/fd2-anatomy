# 46: 知識庫：章節

Status: ready-for-agent
Blocked by: 43, 45

## What to build

知識庫翻新第 4 步：逐句核對章節文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。

前置票：[43：刪減與未用：條目調查與驗證](43-cut-content-entries.md)（正本先定案）、[45：對話說話者改成人名](45-dialog-speaker-names.md)

規模：31 份 15,178 行，最大的是 `chapters/chapter_23.md` 916 行，共 292 個對話頁。內容行中 9,326 行是對話全文區塊，由比對工具核對；agent 核對的是每章的敘述與約 56 個位址。一章一個 agent。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

## Acceptance criteria

- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] 對話說話者全部是人名

依據：[spec](../spec.md)。
- 第 60 張第三批交接：`rebuild_info/records/data/object3_00062980.md`「## 重大翻案」「## 交出的事項」：第 24 號過場（第 5 章，0x34707）把角色 1 的面向設成 5（0x13727-0x1373F，畫面效果待查證）；第 27 章結束的第 84 號過場最後一個群組不會執行（0x2520F、0x25379）。

## Comments

- 第 36 張交接：逐函式改寫時 agent 發現、屬於知識庫的過時或與 asm 不符的說法列在 [`phase3_kb_followups.tsv`](../phase3_kb_followups.tsv)（`n time unit role text`，由 `python tools/rewrite_run/problems.py kb` 在每次執行結束後接續寫入，說明見 `tools/rewrite_run/problems.md`「problems.py」）。每則所指的文件屬於本票範圍的由本票處理；每則都只是線索，處理前要依 asm 核對。
