# 43: 刪減與未用：條目調查與驗證（workflow）

Status: ready-for-agent
Blocked by: 42, 68

## What to build

知識庫翻新第 3 步：建立刪減與未用資料夾並逐條驗證（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節、`GLOSSARY.md`「刪減與未用」）。

前置票：[42：知識庫：程式資訊](42-kb-program-info.md)、[68：刪減與未用：線索清單與候選條目](68-cut-content-clue-list.md)

單位有兩種，依序進行：

1. **條目驗證**：以第 68 張的候選條目清單（`cut_content_candidates.tsv`）每一條為單位，一條一個 agent。
2. **主題檔**：條目全部驗證完後，依內容分主題檔撰寫，以文件為單位寫核對紀錄。

fdps-anatomy 的資料夾結構參照 `%USERPROFILE%\Documents\fdps-anatomy\cut_content\`（repo 外）。素材的產生在[第 70 張](70-cut-content-media-and-references.md)。

共同規則：範圍以[第 67 張](67-kb-rollcall-and-compare-tools.md)的範圍清單為準；程式碼區塊中的對話與文字全文、大型資料表由該票的比對工具核對，agent 逐句核對的是人寫的敘述。agent 只回傳摘要，被推翻或刪除的說法寫在核對紀錄，由第 48 張彙整。本票改動別張票已核對的文件時，要重新核對點名列出的失效段落。

## Acceptance criteria

- [x] 條目分成殘留內容、空殼、被封住的內容三類，加否定性結論與排除；疑似一代留下的照現況歸類並寫「可能來自一代，判斷不出來」
- [x] 資料夾結構照 fdps-anatomy：索引放分類規則、總表、排除清單，依內容分主題檔，每條寫「是什麼／為什麼到不了／暗示」
- [x] 第 68 張的每一條候選條目都有驗證結論：成立（寫成條目）、不成立（列進排除清單並寫理由）或判斷不出來（照實寫）
- [x] 一條一個 agent，至少一項第一手證據；有疑點換第二個 agent 再判；必查清單逐項查過；判斷不出來照實寫
- [x] 其他文件只放一行連結
- [x] 條目以條、主題檔以文件為單位用 workflow 平行，預設 6 個 agent；一個單位完成就 commit，續跑跳過已 commit 者
- [x] 每份文件切段寫核對紀錄（說法、證據種類與位置、保留／修改／刪除），點名腳本確認每一行都被涵蓋、範圍與文件現況一致、正文引用全部存在而且對得上
- [x] 每一句都對照證據：對的保留、錯的改、過時的刪；找不到證據的刪除，或明確標成推論並附理由
- [x] 重複內容只留正本，其餘改成一句話加連結（正本的歸屬依 spec 故事 95；改成連結的段落在核對紀錄中結論寫「改成連結」，點名檢查連結存在）；專有名詞錯誤寫法與以 0 起算的章號逐處改正

依據：[spec](../spec.md)。

## Comments

- 第 28、32 張關於線索的交接已移到[第 68 張](68-cut-content-clue-list.md)的 Comments。
- 第 68 張交接：`cut_content_candidates.tsv` 的「線索」欄是線索編號，初判說明與依據用編號在 `cut_content_judged/*.tsv` 查，原文用 `python tools/cut_content/clue_list.py clues` 產生。候選的標準是「拿不準就列入」，所以不成立的會不少；其中 C041、C091、C092 證據最弱，找不到旁證就排除。
- 第 68 張交接（C001）：`fd2_render_battle_preview_screen`（0x34010）畫的是密碼輸入畫面，`fd2_fill_palette_blink_pattern_6byte`（0x33FC1）推論是產生 6 個選項的程式，0x33FAF 是內容被拿掉的檢查點。`resource_info/fdother.md` 說「找不到畫這個畫面的程式」，與這個結果不合。驗證成立後，Ghidra、src/ 與知識庫中的名稱、註解要一起更正。
- 第 68 張交接（判成單純 bug、不列候選，寫知識庫時可用）：治療法術的評分測 ai_class 的位元 0（0x15C53），治療道具測 0x80（0x158D1）；商店「背包已滿」與「沒有東西可賣」用形態編號取名，轉職後的角色會少名字（0x2F385、0x2F6A2）；第 6 章的 13 名增援在第 15 回合出場後，結尾的過場腳本會移動錯的單位（0x34835、0x232C2）；第 2、9、17、22、25 章若在增援出場前過關也一樣。過場腳本這兩項是靜態推導，沒有實機確認。
- 第 68 張交接：`JOB_DRAGON`（0）不是職業，第 0x96 頁「龍」是種族名稱，移動消耗表第 0 列當成「每格消耗 1」的表使用，這個列舉名稱要重新判斷。
- 第 42 張交接：同時屬於本票的第 1 階段後續事項（n = 50、84、132、429、516）只核對了機制，結論與 asm 依據在 [`kb42_handover.tsv`](../kb42_handover.tsv) 的 P1-n 列；是不是刪減與未用由本票決定。
- 第 42 張交接：`fd2_render_battle_preview_screen`（0x34010）的名稱沒有改，機制文件也沒有寫它的用途，等本票驗證後一起處理。
- 第 42 張交接：FDTXT 第 0 筆第 0x1AB、0x1AF 頁「可惜是空的！」與顯示它們的 0x19436-0x19475 在遊戲中到不了：33 張地圖的 190 個寶物格中沒有金額 0 的金錢寶物，執行中也沒有程式會把金額改成 0。
- 結論：104 條候選（審查時補了第 68 張漏列的 C104）拆成 115 項：成立 81 項（殘留內容 48、空殼 28、被封住的內容 5），不成立 34 項，沒有「判斷不出來」的結論。另有 10 則否定性結論。條目在 `cut_content/`，分類的界線、總表與排除清單在 `cut_content/_index.md`，證據在 `rebuild_info/records/cut_content/`。
- 第 1 階段後續事項 n = 50、84、132、429、516 都不是刪減與未用：50、84、132 是原版 bug，由第 42 張處理；429 是潛在的表外讀取，正常遊玩走不到；516 是行為細節。
- `JOB_DRAGON` 改名 `JOB_NONE`，密碼輸入畫面的函式與答案表改名，見 `rebuild_info/records/requests/62-password_screen_and_job_none.md`。
- 還沒關票：全套工具測試沒有跑完，C 槽剩餘空間低於 5 GB 時中止。剩下的事：重跑 `tools/fd2_build/build_fd2.py`（中止時有一次建置正在進行，`workspace/fd2_build/` 的產物不完整）與 `eqcheck.py`，再跑 `tools/*/test_*.py` 中 `data_comments` 以後的各支與 `code_compare`、`compiler_id`；全部通過就把 Status 改成 resolved。
