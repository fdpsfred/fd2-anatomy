# tools/cut_content/_index.md

判斷者：agent
commit：f76f56e0c

## L3-5 2:e2da4b6c4185

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具有四部分，各由一支程式負責 | repo tools/cut_content/survey.py:1-3；repo tools/cut_content/clue_list.py:1-3；repo tools/cut_content/entries.py:1-3；repo tools/cut_content/media.py:1-3 | 修改 | 意思不變，把一長句拆短 |
| 工具不判斷線索成不成立、屬於哪一類 | repo tools/cut_content/clue_list.py:127-154；repo tools/cut_content/entries.py:34-83 | 保留 | |
| 條目在 cut_content/，紀錄在 rebuild_info/records/cut_content/ | repo tools/cut_content/entries.py:17-18 | 修改 | 原來在「條目的紀錄」一節；移到開頭，讓讀者先知道成品在哪裡 |

## L9-16 6:aedf10e2e962

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個 check 都以結束碼 0 結束 | run `python tools/cut_content/entries.py check` 的程式（只改輸出資料夾），104 條、0 個問題、exit 0；run `python tools/cut_content/media.py check`，69 個素材、0 個問題、exit 0 | 修改 | 原來兩個指令散在各節，沒有寫什麼時候要跑；它們核對紀錄、主題檔、總表與素材是否一致，所以寫成改動之後要跑的檢查 |
| 前者需要 Ghidra，後者不需要 | repo tools/cut_content/entries.py:175-179；repo tools/cut_content/media.py:15-22,183-227；repo tools/kb_rollcall/facts.py:55-66 | 保留 | |
| 用法在 usage.md | repo tools/cut_content/usage.md | 修改 | 指令、欄位表與檢查項目原來都寫在索引，索引只寫用途與指引，所以搬到新的 usage.md，核對結果在它自己的紀錄 |

## L18-31 14:ae474c31d05d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份規則說明的用途 | repo tools/cut_content/reference_rules.md:1-3；repo tools/cut_content/clue_rules.md:1-17 | 保留 | |
| 四支命令列程式的用途 | repo tools/cut_content/survey.py:348-370；repo tools/cut_content/clue_list.py:300-331；repo tools/cut_content/entries.py:158-182；repo tools/cut_content/media.py:233-253 | 保留 | |
| rules_*.py、story.py、units.py、program.py、game_data.py、kinds.py 的用途 | repo tools/cut_content/rules_graphics.py:1-2；repo tools/cut_content/rules_text.py:1；repo tools/cut_content/rules_units.py:1；repo tools/cut_content/rules_sound.py:1；repo tools/cut_content/story.py:1-3；repo tools/cut_content/units.py:1；repo tools/cut_content/program.py:1-5；repo tools/cut_content/game_data.py:1-3；repo tools/cut_content/kinds.py:1 | 保留 | |
| 四支測試各對應一支程式；清單與資料夾現況相同 | repo tools/cut_content/test_cut_content.py:1-4；repo tools/cut_content/test_clue_list.py:1-5；repo tools/cut_content/test_entries.py:1-5；repo tools/cut_content/test_media.py:1-5；run `ls tools/cut_content`，除 __pycache__ 外都在表中 | 修改 | 原來四列各自說明測試內容，合成一列；另加上新的 usage.md |
