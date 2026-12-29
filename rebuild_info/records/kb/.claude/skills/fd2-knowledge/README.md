# .claude/skills/fd2-knowledge/README.md

判斷者：agent
commit：0ebf56284

## L3-7 4:41641f73f6e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| SKILL.md 是使用入口 | repo .claude/skills/fd2-knowledge/SKILL.md | 保留 |  |
| 攻略資料未經驗證 | repo .claude/skills/fd2-knowledge/SKILL.md | 修改 | 新增 |

## L11-34 24:d3fb051832c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案結構 | run `ls -R .claude/skills/fd2-knowledge`，與這裡相同；repo .claude/skills/fd2-knowledge/query.py；repo .claude/skills/fd2-knowledge/build_index.py | 修改 | 位址表是兩個版本的檔案 offset；道具 198 筆，原寫 200 多 |
| 法術 35 個 | run `python .claude/skills/fd2-knowledge/query.py spell --list`，35 entries | 保留 |  |

## L38-38 1:72654e3ac7a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不能重建；更正寫在哪裡 | run 在暫存副本執行 `build_index.py --verify`，FileNotFoundError；run `git ls-files`，沒有攻略的 HTML | 修改 | 原來是重建、加入新來源的步驟，都需要不存在的 HTML |

## L42-45 4:387ceb15c2b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只用標準函式庫 | run 列出 query.py 與 build_index.py 的 import，都是標準函式庫 | 保留 |  |
| 表格保留原樣 | repo .claude/skills/fd2-knowledge/data/offsets.md | 保留 |  |
| JSON 供查詢、Markdown 供閱讀 | repo .claude/skills/fd2-knowledge/index/items.json；repo .claude/skills/fd2-knowledge/query.py | 修改 | 鍵是 `0B`，原寫 `0Bh`；`data/` 不是 ground truth |
| 一章一個檔 | run `python .claude/skills/fd2-knowledge/query.py chapter 17`；repo .claude/skills/fd2-knowledge/data/chapters/chapter_17.md | 保留 |  |

## L49-61 11:d71ae5a5e15a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 測試指令 | run 逐一執行這七個指令，都有輸出，exit 0 | 修改 | 刪掉不能執行的 `--verify` |
| 輸出是 UTF-8 | repo .claude/skills/fd2-knowledge/query.py:32 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個 offsets.json 條目都有的欄位 | repo .claude/skills/fd2-knowledge/index/offsets.json | 刪除 | 18 個條目中 9 個是別名，沒有這些欄位 |
| 原始 HTML 的編碼 | run `git ls-files`，沒有攻略的 HTML | 刪除 | 來源不在 repo |
