# 68: 刪減與未用：線索清單與候選條目

Status: resolved
Blocked by: 37, 69

## What to build

[第 43 張](43-cut-content-entries.md)要逐條驗證刪減與未用的條目，但「有哪些條目」沒有人定義過：線索有第 1 階段的痕跡候選 641 則（分布在 322 份函式層級判斷）、分派給第 43 張的後續事項 29 則、第 3 階段新增的痕跡候選與「原版沒有呼叫者」的函式、[第 69 張](69-cut-content-data-survey.md)的資料面調查結果、fdps-anatomy 的條目清單。這張票把線索整理成候選條目清單，編排者不逐筆讀線索（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節、`GLOSSARY.md`「刪減與未用」）。

1. **線索清單工具**：從上述來源即時收集每一則線索（來源、函式或資料、位址、原文），依封閉事實分桶：提到同一個函式、同一個資料物件或同一個位址的線索放在同一桶。腳本只收集與分桶，不判斷線索是不是刪減內容。
2. **初判**（workflow，依子系統分批，每批不超過 60 桶、一個判斷者）：判斷者讀自己那批的每一桶，依 asm 決定它是「候選條目」（寫一行是什麼、屬於殘留內容／空殼／被封住的內容哪一類的初步看法）還是「不是刪減與未用」（例如只是編譯器層級的事實：回傳值沒人讀、暫存沒有用到），後者寫一行理由。多數痕跡候選屬於後者，所以這一步先把數量降下來。
3. **與 fdps-anatomy 對照**：fdps-anatomy 的條目清單（repo 外：`%USERPROFILE%\Documents\fdps-anatomy\cut_content\`，5 份主題檔與索引）只當檢查表：它的每一條在 fd2 有沒有對應的線索，沒有的由判斷者查一次並寫結論。它的結論不當證據。

產出是一份候選條目清單（`.scratch/src-ghidra-refine-run/cut_content_candidates.tsv`：編號、初步分類、一行描述、線索的來源與位址、初判者），以及被排除的桶與理由。第 43 張以這份清單的每一條為單位驗證。

## Acceptance criteria

- [x] 線索清單工具的測試：每一則痕跡候選與每一則後續事項都在某一桶；來源檔改動後重跑會反映
- [x] 每一桶都有初判結論與 asm 依據；候選條目與排除的桶合起來等於全部的桶
- [x] fdps-anatomy 的每一條都有對照結論
- [x] 候選條目數寫進 Comments；超過 150 條時，連同分類統計交使用者決定第 43 張要不要分批
- [x] 工具放在 `tools/cut_content/`，它的 `_index.md` 與 `tools/_index.md` 已寫

依據：[spec](../spec.md)。

## Comments

- 第 28 張交接：`phase1_followups.tsv` 中 `tickets` 含 43 的 29 則是線索來源之一，包括沒有呼叫者的函式、走不到的分支、寫了沒人讀的欄位與未釋放的緩衝區。
- 第 32 張交接（痕跡候選）：`runtime_char.flags` 的位元 2（`CHARFLAG_CANNOT_ACT`）在 0x11832、0x13ACA、0x170E4 被測試，但沒有任何指令設定它，只可能來自存檔或整筆複製。
- 第 60 張第二批交接（線索來源要包含第 2 階段的設計紀錄）：`rebuild_info/records/data/object2_00050004.md`（0x502C5 的字串 `"
Sorry your password is wrong !!!
"` 沒有任何引用）、`object2_00051ee5.md`（0x51F15 的狀態效果閃爍顏色表對畫面沒有作用；職業魔法抗性表 28 項都會被職業 0x01～0x1C 讀到，不是線索）。之後各批的設計紀錄中標明「痕跡候選」或「第 42 張（未用與痕跡調查）」的項目同樣是本票的線索；線索清單工具收集來源時要納入 `rebuild_info/records/data/` 的「## 交出的事項」。
- 第 60 張第三批交接（線索）：`rebuild_info/records/data/object2_000514ca.md`（0x51EC5 起 16 byte 沒有任何引用；0x51A93 永遠是 −1，`fd2_composite_battle_tile_map` 0x1215A-0x1215F 的分支走不到）、`object2_000521b3.md`（0x523B7-0x523B8 兩個沒有引用的 0）、`object3_00062980.md`（第 24 段腳本宣告 5 對只放 4 對、第 84 段尾端 4 byte 永遠不會執行）。
- 第 60 張第五批交接（線索）：`rebuild_info/records/data/params_anim_anicombt.md`（`fd2_animate_spell_impact_per_target` 與 `fd2_animate_status_effect_overlay_flicker` 的第 1 個參數「施法者」在函式本體中不被讀，0x1C4DD；紀錄寫成「第 42 張」，實際歸本票）。
- 第 60 張第六批 B 交接（`params_anim_anicine.md`「## 交出的事項」第 1 則）：`fd2_play_figani_animation_loop` 0x2B6AE `CMP ESI,0x23`／`JNZ` 只在 0x2B6A9 判定 ESI 有號 ≤ 3 後執行，不可能等於 0x23，條件恆假（痕跡候選）。
- 第 60 張第十批交接（`consts_ui_sprite_index.md`「## 交出的事項」第 4 則）：`fd2_render_inventory_item_grid` 0x18505-0x1850C 對類型 ≥ 0x20 的道具也在旗標 0x40 時把框加 3，結果是攻擊力圖示 0x40；推論消耗品不會有已裝備旗標，這條路徑走不到（未驗證）。
- 第 69 張交接（資料面線索 `cut_content_clues.tsv` 的限制）：全部是靜態推導，沒有實機播放確認；`COMPUTED_PAGES`（算出來的文字頁碼）的頁值與分支條件沒有經過獨立複查，判斷文字頁的線索時要自己對照 asm。
- 結論：1096 則線索分成 401 桶，每一桶都有初判與複審。281 桶全部排除，56 桶全部是候選，64 桶兩者都有。候選條目 103 條（C001～C103）：殘留內容 60、空殼 36、被封住的內容 7，沒有超過 150 條，第 43 張不必另外分批。排除的桶與理由在 `cut_content_judged/*.tsv`（「結論」欄是「排除」的列），候選條目在 `cut_content_candidates.tsv`。
- fdps-anatomy 的 85 條都有對照結論（`cut_content_fdps.tsv`）：41 條有線索、9 條查出新線索、35 條在 fd2 沒有對應。
- 分桶與「What to build」第 1 項的差別：一則線索只依它的主題歸一桶，內文順帶提到的其他函式改列成「相關線索」。全部併桶會讓大半線索連成同一桶，沒有辦法分批。分桶與判斷候選或排除的標準在 `tools/cut_content/clue_rules.md`。
- 分給第 43 張的後續事項現有 28 則（第 28 張交接寫 29 則），全部都在桶裡。
