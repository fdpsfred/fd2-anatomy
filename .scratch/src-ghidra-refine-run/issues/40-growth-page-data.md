# 40: 成長數值網頁：改讀原版遊戲檔與單元測試

Status: ready-for-agent
Blocked by: 39

## What to build

成長數值網頁的數值改成直接讀原版遊戲檔，位址即時從 Ghidra 或執行檔取得，名稱從名稱表讀出（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 9 節）。

前置票：[39：知識庫：資源資訊與素材](39-kb-resource-and-assets.md)

## Acceptance criteria

- [ ] 網頁維持原版數值，重新產生後與改版前的數值相同（差異由判斷者逐筆查證）
- [ ] 新建 `build_page.py --check`（現在的 `build_page.py` 只有 23 行、沒有這個選項）並通過；現行 `gen_growth.py` 讀 `workspace/growth_table/raw_tables.json`，改成自己從遊戲檔產生，不假設暫存區已有資料
- [ ] 新建單元測試（repo 中還沒有），以 `fd2-knowledge` 的排名與成長資料當獨立期望值，對不上的交判斷者依原版遊戲檔與 asm 判定
- [ ] 需要的規則（法術習得、戰場加入者的等級等）已在素材文件查證

依據：[spec](../spec.md)。

## Comments

- 第 39 張交接（加入等級）：14 名角色由出場紀錄加入，加入後的等級來自出場紀錄，該章結尾 `fd2_save_runtime_char_to_template` 會整筆寫回隊伍；名單與等級見 `assets/characters.md`「由出場紀錄決定的角色」。`gen_growth.py` 第 205 行用 `character_base` 的等級當加入等級，網頁也照此顯示（例如哈諾 3，實際 1），14 名中有 11 名不同；`tools/growth_table/_index.md`「補充機制」寫的「不影響 roster 等級」與此相反。這是「與改版前的數值相同」那條要逐筆查證的差異。
- 第 39 張交接（種族名）：`gen_growth.py` 第 81 行附近的「魔神」「魔物」應為「元素」「其他」，見 `assets/races.md`。
