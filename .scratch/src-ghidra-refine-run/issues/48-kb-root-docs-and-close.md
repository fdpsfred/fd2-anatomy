# 48: 知識庫：根目錄文件、索引與收尾過目

Status: resolved
Blocked by: 41, 47, 70

## What to build

知識庫翻新第 6 步與整個第 4 階段的收尾（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 1、5、6、11 節）。

前置票：[41：成長數值網頁：新功能與 headless 驗證](41-growth-page-features.md)、[47：知識庫：重建資訊、工具、測試](47-kb-rebuild-tools-tests.md)、[70：刪減與未用：素材產生與引用一致](70-cut-content-media-and-references.md)

## Acceptance criteria

- [x] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正
- [x] README.md、GLOSSARY.md、CLAUDE.md 中的事實、`docs/agents/` 已核對；ADR 只核對決定是否仍成立、歷史不改，不成立的照 ADR 慣例加註「已被取代」並連到新決定
- [x] `open_issues.md` 每筆查證現況（約 10 筆），已解的附證據刪除並把結論寫進對應文件；屬於尚未進行的工程項目的只查證描述是否仍符合現況，不在本票實作
- [x] `fd2-knowledge` 只改說明檔，標明「攻略本資料、未經驗證，只當參考，不當證據」
- [x] 專有名詞錯誤寫法零殘留後刪除對照表的「既有寫法」欄
- [x] 所有 `_index.md` 都已更新：各資料夾的 `_index.md`（共 76 份）已在負責該資料夾的票核對過，這裡只處理之後又被改動而被點名列為失效的段落，不重做
- [x] 範圍內每份文件的核對紀錄點名零缺漏、沒有失效的段落
- [x] 交使用者過目的三樣材料已彙整成一份白話文件：被推翻或刪除的說法摘要（由第 67 張的點名腳本從全部核對紀錄抽出結論是修改或刪除的段落，依文件分組後由 agent 分批寫成白話）、刪減與未用條目總表、需要使用者本人判斷的事項（清單見[第 71 張](71-phase4-user-review.md)）；過目本身在第 71 張
- [x] 會改變 `FD2.EXE` 的發現都已查證並記進 [`program_fixes.md`](../program_fixes.md)；本票結束時 `FD2.EXE` 與開工時的 baseline 相同。結案前把清單從頭核對一次：每一則仍成立、沒有重複、寫明修法與關卡，清單就此固定，交編排者開票

依據：[spec](../spec.md)。

## Comments

- 第 24 張交接：核對每份文件時，從 `tools/proper_noun_occurrences/` 的 `occurrences.tsv` 篩出 `side` 為 kb、位置在該文件的列，逐處決定改或不改並寫進核對紀錄（同一個字串可能是另一列的正確中文名，例如互換的單位名；`ident` 列是對照表的正確識別字；kind 為 `adr` 的是 ADR，歷史不改）。
- 第 24 張交接：刪除對照表的「既有寫法」欄之前，重跑 `tools/proper_noun_occurrences/proper_noun_occurrences.py`，確認 `occurrences.tsv` 剩下的每一處都有判斷者「不是錯誤寫法」的紀錄（src/ 與 Ghidra 在第 3 階段的對照紀錄，知識庫在第 4 階段的核對紀錄）；欄刪除後這個工具沒有輸入；依使用者決定（2026-12-29）工具保留，在它的 `_index.md` 寫明要用時得另外提供錯誤寫法的清單。
- 第 60 張第三批交接：`rebuild_info/records/data/consts_job_id.md`「## 交出的事項」第 39 張一則的 (2)：`GLOSSARY.md`「空槽」的定義要排除「名稱頁空白但有單位使用」的編號（職業 0x1B 叫 `BLANK`），「？？？」一條補上職業 0x1C 也顯示 ？？？、識別字 `UNKNOWN_1C`。
- 第 39 張交接：核對 `resource_info/` 與 `assets/` 時發現的不符，列在 [`kb39_followups.tsv`](../kb39_followups.tsv)（`n ticket doc text`），`ticket` 是 48 的由本票處理。每則都是線索，處理前要依 asm 核對。
- 第 42 張交接：`README.md` 的「釐清敵人會升級的bug原因」與 `program_info/` 一列已依核對結果更正，其餘沒有核對。
- 第 42 張交接：`program_info/` 被推翻或刪除的說法寫在 `rebuild_info/records/kb/program_info/` 的「修改」列與「## 刪除」段，用 `python tools/kb_rollcall/kb_rollcall.py changes --ticket 42` 列出。
- 第 46 張交接：有些事件函式的名稱與行為不符，例如字尾 `_42__ch28_dialog_only` 的也會放置出場群組，字尾 `_37__ch25_first_time` 的可以重複觸發（註解與文件已改對）。逐一核對章節事件函式的名稱，不符的改名並同步 Ghidra、src/ 與知識庫。專有名詞的錯誤寫法 Dakuse、祛麻還留在 `GLOSSARY.md` 與 `rebuild_info/equivalence/rules.md`，是正文誤用就改，是刻意列出錯誤寫法就保留。
- 第 106 張交接：核對章節事件函式的名稱時一併看 `_27__ch15_eye_gem_drop`、`_29__ch17_eye_gem_drop`（掉落的是光之眼、冰之眼）與 `_35__ch23_mech_boss_defeat`（死的是機甲隊長）：都是英文，但不夠精確。
- 使用者決定（2026-12-28）：過程中發現、修正後會改變 `FD2.EXE` 的事項先不修，記進 [`program_fixes.md`](../program_fixes.md)（要記什麼、怎麼記寫在該檔開頭），等第 47、48 張都完成、清單固定後一起開票修正並跑長測試。不改變 `FD2.EXE` 的修正照常在本票做。
- 第 47 張交接：核對重建資訊、工具與測試時發現、屬於根目錄文件的事項：
  - `README.md`：需要的工具寫明最低 Python 3.12；補上 capstone、`fd2_game_files/FD2.LE` 與開著 FD2.LE 的 Ghidra（建置時的組語比對需要；只要 EXE 時加 `--no-gate`）。`tests/` 一列改成「差分、計數、playthrough 與單元測試的程式、規格與資料」。`rebuild_info/build_test/_index.md` 一列的「解過哪些 rebuild bug／src-only FD2.EXE」改成與 `playtest_bugs.md` 的標題一致。
  - `open_issues.md`：#35 的偵測路徑已確認（原版記憶體快照中 0x52832 = 1，判斷條件寫在 `rebuild_info/link/le_layout.md`），查證其餘部分後可刪。#32、#33 說函式還沒寫出、等分支合併，看來已過時（例如 `fd2_blit_indexed_sprite` 已在 `src/anim/anicine.c`），逐一查證。#31 的 204 筆程式碼已確認與程式庫目的檔相同，但重定位欄位的目標沒有比，比完才能結案。「資源檔格式」段的「40 sprite 全 round-trip」應為「40 張圖都能剛好解完」，「舊 12 dead 有 9 個誤判」是流水帳；「AIL 422 個 function」是過時的數字（現在 423）。
  - `docs/adr/0004-ghidra-state-as-versioned-text.md`：「快照不變」只能證明沒有改到快照涵蓋的內容（不含的項目見 `tools/ghidra_snapshot/_index.md`），依 ADR 慣例加註，不改內文。
- 結論：範圍內的文件都有核對紀錄，第 39、42、43、46、47、48 張的 `kb_rollcall.py check --ticket N` 全部通過，`scope` 沒有遺漏或重複的文件。`FD2.EXE` 與 baseline 相同（`7b5f8ae9b4d2f41f…`）。
- 章節事件函式 90 個都依 asm 核對過名稱，改名 54 個，src、Ghidra（含函式內的標籤）、快照、紀錄與知識庫同步。
- 對照表的「既有寫法」欄已刪除；`tools/proper_noun_occurrences/` 保留，用時以 `--names` 提供清單。`fd2-knowledge/data` 是攻略本原文，舊寫法不改。
- 使用者過目的文件是 [`phase4_review.md`](../phase4_review.md)。會改變 `FD2.EXE` 的事項與工具修正在 [`program_fixes.md`](../program_fixes.md)，清單已固定，本票沒有新增會改變 `FD2.EXE` 的事項。
