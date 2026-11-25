# 39: 知識庫：資源資訊與素材

Status: ready-for-agent
Blocked by: 37, 38, 67

## What to build

知識庫翻新第 1 步：逐句核對資源格式與數值、名稱的文件（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 2～5 節）。點名腳本與比對工具由[第 67 張](67-kb-rollcall-and-compare-tools.md)建立。

規模：`resource_info/` 19 份 2,107 行、`assets/` 27 份 10,036 行。`assets/` 的行數有 78% 在三份檔（`assets/text/global_text.md` 4,702 行、`glyph_table.md` 1,833 行、`endgame_text.md` 1,289 行），主體是文字全文與資料表，由比對工具核對；其餘文件都在 250 行以下，一份文件一個 agent。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

前置票：[37：完整案例集收尾與「只做靜態 review」清單](37-phase3-close-full-cases.md)、[38：7800 cycles 整局計時逐鍵歸因](38-phase3-timing-attribution.md)、[67：知識庫點名、資料表比對與對話全文比對工具](67-kb-rollcall-and-compare-tools.md)

## Acceptance criteria

- [ ] 大型資料表與文字全文區塊由判斷者定對應，腳本比對，差異都已處理
- [ ] 以文件為單位用 workflow 平行，預設 6 個 agent；一份文件完成就 commit，續跑跳過已 commit 者
- [ ] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [ ] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [ ] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正

依據：[spec](../spec.md)。

## Comments

- 第 24 張交接：`occurrences.tsv` 不在版控，要 Ghidra 開著重跑 `tools/proper_noun_occurrences/` 才有。核對每份文件時，從 `tools/proper_noun_occurrences/` 的 `occurrences.tsv` 篩出 `side` 為 kb、位置在該文件的列，逐處決定改或不改並寫進核對紀錄（同一個字串可能是另一列的正確中文名，例如互換的單位名；`ident` 列是對照表的正確識別字；kind 為 `adr` 的是 ADR，歷史不改）。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 39 的 8 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。
- 第 32 張交接（`runtime_char` 設計）：`resource_info/fdfield.md` 出場紀錄 +0x12／+0x13 的 AI 參數說法與 asm 不符：AI 類別 3／9 是目標角色編號（0x13B7D、0x13DA5），類別 4／7／10 是目的格（0x13BF6、0x13D43）。
- 第 32 張交接（`param_fd2_play_sfx_with_handle` 設計）：FDOTHER.DAT 第 0x1F 項（`main` 0x25C63-0x25C78 載入到 0x53EEC）是整個執行期間共用的音效庫，`audio.h` 的 `enum common_sfx` 是它的樣本索引表；知識庫描述音效時引用這組名稱。
