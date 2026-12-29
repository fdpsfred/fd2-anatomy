# .claude/skills/fd2-knowledge/SKILL.md

判斷者：agent
commit：0ebf56284

## L1-4 4:c62344a68bc3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略的位址是 FD2.EXE 的檔案 offset | run 在本 repo 的 FD2.EXE 與 95 初版 FD2.EXE 中搜尋九個 `search_bytes`，每個各出現一次，位置就是攻略寫的位址（暴擊率表的 95 初版位址除外）；repo assets/tables/_index.md | 修改 | 原寫成記憶體位址；道具表起點改成 0x540AD |
| 各資料的 stride | repo assets/tables/item_effect.md；repo assets/tables/spell_effect.md；repo assets/tables/character_base.md；repo assets/tables/character_growth.md；repo assets/tables/enemy_data.md；repo assets/tables/spell_learning.md；src src/include/common.h:663-700 | 保留 |  |
| ID 範圍 | repo assets/items.md；repo assets/spells.md；repo assets/jobs.md；repo assets/characters.md；run `python .claude/skills/fd2-knowledge/query.py job --list` 與 portrait 的索引，攻略的職業到 1Ah、肖像到 41h | 修改 | 職業改成 00h-1Ch；肖像補上實際範圍 00h-87h |
| 主要介面是 `query.py` | repo .claude/skills/fd2-knowledge/query.py | 保留 |  |

## L8-14 6:e513db9145fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略本資料未經驗證，正本在 assets、chapters、program_info | repo assets/_index.md；repo chapters/_index.md；repo program_info/_index.md；repo .claude/skills/fd2-knowledge/data/offsets.md:3 | 修改 | 新增 |

## L18-26 8:3c4ecafb62dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種適用情形 | repo .claude/skills/fd2-knowledge/query.py；run `python .claude/skills/fd2-knowledge/query.py struct --list`，stride 與這裡相同 | 修改 | 原寫任何位址都可直接查；Ghidra 位址要先換算 |

## L30-32 2:cae8ff90e24f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍代碼以整個 byte 解讀 | ghidra 0x14818-0x149D2 fd2_compute_aoe_targets；repo assets/tables/spell_effect.md；repo .claude/skills/fd2-knowledge/data/offsets.md:52,73 | 修改 | 新增；程式在 0x148C9 以 `SUB EBX,0x10` 取十字的長度 |

## L33-38 6:fc33ace1d91f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 影響範圍有 5、7、9；道具有 4 | repo assets/tables/spell_effect.md；repo assets/spells.md；repo assets/items.md | 修改 | 新增 |
| 對象有 3 等其他值 | repo assets/tables/spell_effect.md；repo assets/tables/item_effect.md:98 | 修改 | 新增 |
| 道具表從 0x540AD 開始 | data FD2.EXE+0x540ac；repo assets/tables/_index.md | 修改 | 新增；0x540AC 是 `0B` |
| 沒有類型 2 的道具 | run 讀取 FD2.EXE 道具表 215 筆的第一個 byte，沒有 2；repo assets/tables/item_effect.md | 修改 | 新增 |
| EV 是迴避率 | ghidra 0x1B7B4-0x1B834；repo assets/tables/item_effect.md | 修改 | 新增 |
| 95 初版的暴擊率表在 0x774BC | run 在本 repo 的 FD2.EXE 與 95 初版 FD2.EXE 中搜尋九個 `search_bytes`，每個各出現一次，暴擊率表在 0x774BC，0x773AF 是別的內容；repo assets/tables/_index.md | 修改 | 新增 |

## L39-44 5:a60f0bb6b3bc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 29 個職業 | repo assets/jobs.md；run `python .claude/skills/fd2-knowledge/query.py job 1C`，印出 No job matches | 修改 | 新增 |
| `runtime_char` 的位移多 8 | src src/include/common.h:663-700；repo .claude/skills/fd2-knowledge/data/memory_layout.md | 修改 | 新增；`pos_x` 在 +0x00，攻略寫 0x08 |
| 狀態 byte 是剩餘回合 | src src/include/common.h:358,680 | 修改 | 新增 |
| 商店每筆 31 byte | repo assets/tables/chapter_town_metadata.md | 修改 | 新增；攻略寫 28 |
| 攻擊經驗值只乘一次守方等級 | src src/battle/battle.c:478-486；repo program_info/battle.md；repo .claude/skills/fd2-knowledge/data/formulas.md | 修改 | 新增 |
| 沒列出的不代表正確 | repo .claude/skills/fd2-knowledge/data/offsets.md | 修改 | 新增 |

## L48-72 24:87f250ab792b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 子指令與輸出 | run 逐一執行 offset、item、spell、char、chapter、job、portrait、enemy、struct、formula、hack、grep 與各選項，都有輸出；repo .claude/skills/fd2-knowledge/query.py | 保留 | offset 的說明改成查攻略的檔案 offset |

## L76-84 8:f726a2d3ad82

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種寫法 | run `python .claude/skills/fd2-knowledge/query.py item`，參數用 0Bh、0x0B、11、B，都是炎龍劍 | 保留 |  |
| 兩位數先當十進位 | run `python .claude/skills/fd2-knowledge/query.py item 20` 印出 14h；run `python .claude/skills/fd2-knowledge/query.py portrait 20` 印出 14h | 修改 | 原寫兩種都會試 |

## L89-95 6:af08911d8abc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由 Ghidra 位址換算再查 | run `python .claude/skills/fd2-knowledge/query.py offset 540AD`，印出 nearest item_effect_table + 1 bytes；repo assets/tables/_index.md | 修改 | 原來直接拿檔案 offset 當 Ghidra 位址 |
| 0x540B0 是 HIT | run `python .claude/skills/fd2-knowledge/query.py offset 540B0`，印出 + 4 bytes；repo assets/tables/item_effect.md:14 | 修改 | 原寫欄位位移 4；表的起點晚 1 byte，所以是 3 |

## L98-104 6:289ad9780942

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類型 06 是杖 | run `python .claude/skills/fd2-knowledge/query.py grep "06=杖"`，data/offsets.md 第 35 行；repo assets/tables/item_effect.md | 修改 | 出處改成 offsets.md |
| 傷害公式 | run `python .claude/skills/fd2-knowledge/query.py formula 物理攻擊傷害`；repo program_info/battle.md | 修改 | 範例的運算式改成與程式相同的形式 |

## L107-114 7:9b625d15323a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| +0x37 是力量 | src src/include/common.h:686；run `python .claude/skills/fd2-knowledge/query.py struct runtime_char`，印出 0x3F MT | 修改 | 原寫 +0x40 是力量；程式的 +0x40 是 `hp_current` |
| 第 17 章的心眼之書 | run `python .claude/skills/fd2-knowledge/query.py chapter 17 --treasures`，有心眼之書；run `python .claude/skills/fd2-knowledge/query.py hack 1`，心眼之書改成領悟之書 | 保留 |  |

## L118-125 5:76273c671c97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩欄位址的意思 | run 在本 repo 的 FD2.EXE 與 95 初版 FD2.EXE 中搜尋九個 `search_bytes`，每個各出現一次；repo assets/tables/_index.md | 修改 | 原寫多語版本與位址飄移，沒有證據 |
| 換算方法與兩版內容相同 | repo assets/tables/_index.md | 改成連結 | 原寫位址會隨版本飄移、要自己以特徵碼重新定位；換算方法以正本為準 |
| 特徵碼的用法 | run 在本 repo 的 FD2.EXE 與 95 初版 FD2.EXE 中搜尋九個 `search_bytes`，每個各出現一次，道具表與魔法傷害比例表的特徵碼比表早 1 byte；repo .claude/skills/fd2-knowledge/index/offsets.json | 修改 | 原寫每個條目都有；索引中有九個是別名 |

## L129-133 4:16faad9bf91d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標題同時寫兩種 ID | run `python .claude/skills/fd2-knowledge/query.py item 0B` 與 portrait、spell、job，標題都有兩種寫法 | 保留 |  |
| 攻略的名稱和遊戲不同 | repo assets/names.md；repo assets/proper_nouns.md | 修改 | 原寫保留原文；補上以對照表為準 |
| 原始表格保留在程式碼區塊 | repo .claude/skills/fd2-knowledge/data/offsets.md:25 | 修改 | 原寫 byte 精確、優先採用 |
| 不能重建索引 | run 在暫存副本執行 `build_index.py --verify`，FileNotFoundError；run `git ls-files`，沒有攻略的 HTML | 修改 | 原來教人重建 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲有繁中、簡中、日文多種版本，名稱隨語言不同 | repo assets/tables/_index.md | 刪除 | 查不到證據；攻略的兩欄是兩個版本的檔案 offset |
| 專案名稱 FLAME2 與攻略 HTML 的閱讀建議 | run `git ls-files`，沒有攻略的 HTML | 刪除 | 過時 |
