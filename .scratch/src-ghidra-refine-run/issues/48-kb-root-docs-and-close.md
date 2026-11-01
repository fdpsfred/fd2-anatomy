# 48: 知識庫：根目錄文件、索引與收尾過目

Status: ready-for-agent
Blocked by: 41, 47

## What to build

知識庫翻新第 6 步與整個第 4 階段的收尾（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 1、5、6、11 節）。

前置票：[41：成長數值網頁：新功能與 headless 驗證](41-growth-page-features.md)、[47：知識庫：重建資訊、工具、測試](47-kb-rebuild-tools-tests.md)

## Acceptance criteria

- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [ ] README.md、GLOSSARY.md、CLAUDE.md 中的事實、`docs/agents/` 已核對；ADR 只核對決定是否仍成立、歷史不改，不成立的照 ADR 慣例加註「已被取代」並連到新決定
- [ ] `open_issues.md` 每筆查證現況，已解的附證據刪除並把結論寫進對應文件
- [ ] `fd2-knowledge` 只改說明檔，標明「攻略本資料、未經驗證，只當參考，不當證據」
- [ ] 專有名詞錯誤寫法零殘留後刪除對照表的「既有寫法」欄
- [ ] 所有 `_index.md` 都已更新
- [ ] 第 4 階段完成條件全部滿足（spec 故事 108）
- [ ] 使用者已過目三樣東西：被推翻或刪除的說法摘要、刪減與未用條目總表、需要使用者本人判斷的事項

依據：[spec](../spec.md)。
