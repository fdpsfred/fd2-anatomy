# tools/kb_rollcall/_index.md

判斷者：agent
commit：f76f56e0c

## L3-3 1:36c78b7ed7ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查票的歸屬、涵蓋、現況、引用、資料表與對話全文；腳本不判斷說法 | repo tools/kb_rollcall/kb_rollcall.py:30-41,184-258；repo tools/kb_rollcall/kb_rollcall.py:262-298 | 修改 | 原寫「第 4 階段（知識庫翻新）的檢查工具」；階段名稱是流水帳，刪去 |

## L5-5 1:4b40a4f3c02d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄格式以 `rebuild_info/records/_index.md` 的 kb/ 一節為準 | repo rebuild_info/records/_index.md:314-397；repo tools/kb_rollcall/kb_doc.py:210-308 | 保留 |  |

## L7-17 11:6ba23111ba03

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `kb_rollcall.py` 的五件工作 | repo tools/kb_rollcall/kb_rollcall.py:342-355 | 保留 |  |
| `table_compare/`、`text_compare/` 逐格與逐字比對 | repo tools/kb_rollcall/table_compare/table_compare.py:1-11；repo tools/kb_rollcall/text_compare/text_compare.py:70-130 | 保留 |  |
| `checks.md` 是檢查項目與引用寫法 | repo tools/kb_rollcall/checks.md | 修改 | 新增：兩節檢查規則從本檔搬到 `checks.md`，因為 `_index.md` 只寫用途與指引 |
| `kb_doc.py`、`refs.py` 的用途 | repo tools/kb_rollcall/kb_doc.py:55-136,210-276,323-359；repo tools/kb_rollcall/refs.py:291-299 | 保留 |  |
| `facts.py` 讀 Ghidra 匯出、`src/`、git 沒有忽略的檔案、遊戲檔 | repo tools/kb_rollcall/facts.py:131-167,182-227 | 修改 | 原寫「版控中的檔案」；`files` 也含尚未加入版控但沒有被忽略的檔案 |
| `compare_cli.py` 執行比對規則並提供共用命令列 | repo tools/kb_rollcall/compare_cli.py:18-31,40-67；repo tools/kb_rollcall/kb_rollcall.py:25,238 | 修改 | 原只寫「兩支比對工具共用的命令列」；`run_rule` 也由點名呼叫 |
| `test_kb_rollcall.py` 是測試 | repo tools/kb_rollcall/test_kb_rollcall.py:1-8 | 保留 |  |

## L21-37 13:78c6b2a1ae6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範例的紀錄路徑 | repo tools/kb_rollcall/compare_cli.py:14；repo rebuild_info/records/kb/chapters/chapter_04.md | 保留 |  |
| 表與對話全文改寫比對規則；標題只寫行範圍，指紋由 stamp 寫 | repo tools/kb_rollcall/kb_doc.py:144,231-240,259-268；repo tools/kb_rollcall/kb_rollcall.py:271-281 | 保留 |  |
| `commit：` 是證據行號的依據 | repo tools/kb_rollcall/kb_rollcall.py:84-90,244-245 | 保留 |  |
| 兩個比對指令 | run `table_compare.py assets/spells.md`：6 條規則零差異、exit 0；run `text_compare.py chapters/chapter_04.md`：7 頁零差異、exit 0 | 保留 |  |
| stamp 與 check 指令 | run 在紀錄的複本（`--records`）拿掉 chapter_04 的指紋後 `stamp`：寫入 21 段、結果與原紀錄逐位元組相同；run `check chapters/chapter_04.md`：通過、exit 0 | 保留 |  |

## L39-41 2:5b2cefb615d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| exit 0 通過，exit 1 有 `FAIL` | repo tools/kb_rollcall/kb_rollcall.py:380-402 | 保留 |  |
| 各項檢查的意思在 `checks.md` | repo tools/kb_rollcall/checks.md | 改成連結 | 原本兩節檢查表寫在本檔後半 |
| 需要 Ghidra 開著 FD2.LE，位址 127.0.0.1:8089 | repo tools/kb_rollcall/facts.py:28-29,50-59 | 保留 |  |
| 一份約 5 秒，排隊時更久 | run 逐份執行 `check`：chapter_04 為 5 秒，items、spells、chapter_30 為 2～3 秒，items 另一次 21 秒 | 修改 | 原文沒有提排隊時會更久 |
| 不改文件與紀錄 | repo tools/kb_rollcall/kb_rollcall.py:382-390 | 修改 | 原寫「不改任何檔案」；它會寫結果檔到 workspace |
| 多個 agent 可同時執行；排隊、各用暫存資料夾、結果檔一份文件一個 | repo tools/kb_rollcall/facts.py:50-59,131-142；repo tools/kb_rollcall/kb_rollcall.py:387-390；run 兩份文件同時 `check`，都通過 | 保留 |  |

## L45-49 4:80ccf1f19fa1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `update` 只改行範圍 | repo tools/kb_rollcall/kb_rollcall.py:262-298；repo tools/kb_rollcall/kb_doc.py:323-359；run 對全部紀錄的複本執行 `update --ticket 46`（exit 0）與 `update --all`（有段落要處理，exit 1） | 保留 |  |
| 列出的段落要重新核對，段落可以有自己的 commit | repo tools/kb_rollcall/kb_rollcall.py:297-298,244-245；repo tools/kb_rollcall/kb_doc.py:241-245 | 保留 |  |
| `stamp` 不更換既有指紋 | repo tools/kb_rollcall/kb_rollcall.py:275-279；run 對已有指紋的複本再 `stamp`：寫入 0 段 | 保留 |  |

## L53-61 8:7f4818068486

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `scope [--list]` | repo tools/kb_rollcall/kb_rollcall.py:320-339；run `scope`、`scope --list`：0 份不屬於任何一列，exit 0 | 修改 | 原寫加列「每一份」；排除的列只印資料夾與份數 |
| `check` 的三種範圍與已不存在文件的紀錄 | repo tools/kb_rollcall/kb_rollcall.py:360-369；run `check` 不給文件：argparse 錯誤、exit 2 | 保留 |  |
| `stamp` 只接受文件路徑；超出文件時不寫入並 exit 1 | repo tools/kb_rollcall/kb_rollcall.py:276-281,351-353,395-402；run `stamp --all`：不認得的參數、exit 2 | 修改 | 原文沒有寫不接受 `--all` 與失敗的情形 |
| `update` 的範圍與 exit 1 | repo tools/kb_rollcall/kb_rollcall.py:284-298,351-353,391-402；run 複本上 `update --all`：exit 1 | 保留 |  |
| `changes` 的範圍、輸出檔與 exit code | repo tools/kb_rollcall/kb_rollcall.py:301-316,370-379；run 輸出資料夾指到暫存處執行：`--ticket 46` 寫 `changes-46.md`，`--all` 與不給文件寫 `changes.md`，指定沒有紀錄的文件 exit 1 | 保留 |  |
| `--docs`、`--records` | repo tools/kb_rollcall/kb_rollcall.py:347-355,262-268；repo tools/kb_rollcall/compare_cli.py:45-46 | 修改 | 補上 `scope` 沒有這兩個旗標，`stamp`、`update` 會寫進 `--records` |

## L65-68 3:66aef08f2ec5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| SCOPE 的形式，每份 `.md` 恰好一列，即時計數 | repo tools/kb_rollcall/kb_rollcall.py:29-56,320-339 | 保留 |  |
| 不屬於任何一列時加一列 | repo tools/kb_rollcall/kb_rollcall.py:320-339；repo tools/kb_rollcall/test_kb_rollcall.py:545-546 | 修改 | 原寫「新增的資料夾若有 `.md`，要在這裡加一列」；既有頂層資料夾下的新資料夾已經涵蓋 |
| skill 只核對 SKILL.md 與 README.md，其餘排除 | repo tools/kb_rollcall/kb_rollcall.py:36,39-40；repo .claude/skills/ghidra-usage | 修改 | 原以票號說明，並漏列同樣排除的攻略本原文 |
| 判斷者紀錄、`legacy/`、`workspace/`、`.scratch/` 排除 | repo tools/kb_rollcall/kb_rollcall.py:37-38 | 修改 | 原文沒有列出；判斷者紀錄不能寫成都有點名腳本，因為有幾種紀錄沒有 |
| 各種紀錄由哪個工具檢查 | repo rebuild_info/records/_index.md | 改成連結 | 正本是該檔「種類」表的「點名」欄 |

## L72-76 4:b41ed43a0ff4

commit：1812be058

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與結果 | run `python tools/kb_rollcall/test_kb_rollcall.py`：45 項全部通過，38 秒，exit 0 | 保留 | |
| 約 40 秒 | run `python tools/kb_rollcall/test_kb_rollcall.py`：38 秒 | 修改 | 原寫「約 10 秒」；與實跑不符 |
| `-k 名稱` 由 unittest 處理 | repo tools/kb_rollcall/test_kb_rollcall.py | 保留 | |
| 需要 Ghidra 與遊戲檔，開始時清空 `workspace/kb_rollcall/test/`，不能同時跑兩份 | repo tools/kb_rollcall/test_kb_rollcall.py:30,72-74；repo tools/kb_rollcall/facts.py:31 | 修改 | 補上清空的注意事項 |
