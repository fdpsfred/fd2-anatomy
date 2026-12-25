# 71: 第 4 階段的使用者過目

Status: ready-for-human
Blocked by: 48

## What to build

第 4 階段結束時由使用者本人過目的事項（spec 故事 107）。前面的票把材料整理成白話，這張票是使用者看完並回覆；agent 不能代替。

要過目的材料（由[第 48 張](48-kb-root-docs-and-close.md)彙整成一份）：

1. 被推翻或刪除的說法摘要。
2. 刪減與未用條目總表。
3. 需要使用者本人判斷的事項，至少包括：
   - 頭像編號對人名的對照表（[第 45 張](45-dialog-speaker-names.md)；使用者熟悉角色）；
   - 成長數值網頁的外觀與操作（[第 41 張](41-growth-page-features.md)），以及是否發佈到 GitHub Pages（發佈就是 push，由使用者執行或明確同意）；
   - golden 重新凍結時找不到原版同一情境畫面可對照、留給使用者決定的項目（`rebuild_info/verification.md`）；
   - 各票 Comments 中寫明「交使用者決定」的事項。

## Acceptance criteria

- [ ] 使用者已看過三樣材料並回覆
- [ ] 使用者要求修改的項目都已改完，或另開議題
- [ ] 第 4 階段完成條件（spec 故事 108）全部滿足

依據：[spec](../spec.md)。

## Comments

- 第 45 張交接，請使用者過目：頭像編號對人名的對照表 [`characters.tsv`](../../../rebuild_info/records/dialog_speakers/characters.tsv)（74 列，確定 67、待確認 7）。待確認的是 0x27 `老人`、0x4B `系統訊息`、0x80 `武器店的人`、0x81 `酒店的人`、0x82 `道具店的人`、0x83 `教會的人`、0x84 `隱藏商店的人`：遊戲沒有寫他們的名字，只能寫用途或外觀。
- 第 45 張交接，請使用者過目：5 處說話者待確認，文件寫的是標記指定的人（畫面上的人；最後一處除外）。第 19 章第 3 頁標記 3（寫巴拿羅西亞，像約拿）與標記 4（寫凱拉斯，像巴拿羅西亞）、第 25 章第 7 頁標記 10（寫凱拉斯，像聖寇拉斯）、第 26 章第 8 頁標記 4（寫索爾，像悠妮）、第 23 章第 12 頁標記 3（寫蜜蒂；這一頁只在她不在隊伍時顯示，原版讀到空指標，實際出現的頭像沒有實跑確認）。理由在 `rebuild_info/records/dialog_speakers/entry_NN.tsv` 的 note。
- 第 41 張交接，請使用者決定：`tools/growth_table/verify_js_browser.js` 是否刪除（`test_page.py` 已涵蓋它的比對），以及角色明細的逐級數值表一次只顯示一條轉職路線是否合用。
