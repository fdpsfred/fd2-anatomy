# kb_rollcall — 知識庫點名

知識庫文件與核對紀錄的檢查工具：哪份文件屬於哪張票、每一行是否都有判斷者的核對紀錄、紀錄與文件現況是否一致、正文的引用是否成立、大型資料表與對話全文是否與遊戲資料相同。腳本只列出、比對與搬動行範圍，不判斷說法對不對，也不填寫說法與結論。

紀錄的格式（段落、證據種類、引用例外、比對）以 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `kb/` 一節為準。

| 檔案 | 內容 |
| --- | --- |
| `kb_rollcall.py` | 範圍清單、點名、寫入指紋、更新行範圍、列出修改與刪除的說法 |
| `table_compare/` | 大型資料表逐格比對，對應規則的寫法見它的 [`_index.md`](table_compare/_index.md) |
| `text_compare/` | 對話與文字全文逐字比對，對應規則的寫法見它的 [`_index.md`](text_compare/_index.md) |
| `checks.md` | 點名檢查哪些項目、正文的哪些寫法會當成引用檢查 |
| `kb_doc.py` | 讀文件與核對紀錄、算指紋、找出搬動後的位置 |
| `refs.py` | 正文引用的檢查 |
| `facts.py` | 檢查用的事實：Ghidra 的即時匯出、`src/`、repo 中 git 沒有忽略的檔案、遊戲檔 |
| `compare_cli.py` | 執行一條比對規則，與兩支比對工具共用的命令列 |
| `test_kb_rollcall.py` | 測試 |

## 核對一份文件的步驟

以 `chapters/chapter_04.md` 為例，紀錄是 `rebuild_info/records/kb/chapters/chapter_04.md`。

1. 逐句核對並改好文件。大型資料表與對話全文區塊不逐句核對，改寫比對規則。
2. 寫紀錄：`commit：` 寫取得 `src/` 行號時的 commit（通常是當時的 HEAD）；每段的標題只寫行範圍（`## L12-18`），不自己算指紋。
3. 有比對規則時單獨試跑，直到零差異：

   ```
   python tools/kb_rollcall/table_compare/table_compare.py assets/spells.md
   python tools/kb_rollcall/text_compare/text_compare.py chapters/chapter_04.md
   ```

4. 寫入指紋，再點名：

   ```
   python tools/kb_rollcall/kb_rollcall.py stamp chapters/chapter_04.md
   python tools/kb_rollcall/kb_rollcall.py check chapters/chapter_04.md
   ```

5. `check` 以 exit 0 結束就是通過；exit 1 時逐項處理 `FAIL` 之後再跑一次，各項檢查的意思見 [`checks.md`](checks.md)。文件與它的紀錄放在同一個 commit。

`check` 需要 Ghidra 開著 FD2.LE（127.0.0.1:8089），一份文件約 5 秒（要排隊等 Ghidra 時更久），不改文件與紀錄。多個 agent 可以同時執行：Ghidra 的匯出經 `tools/ghidra_slot/` 排隊、各用各的暫存資料夾，每份文件的結果另外寫在 `workspace/kb_rollcall/check/<文件路徑>.txt`。Bash 的輸出中文變成亂碼時讀那個檔。

## 改了已經核對過的文件

1. `python tools/kb_rollcall/kb_rollcall.py update <文件>`：文字沒變、只是搬了位置的段落由腳本更新行範圍，不必重新核對。結論與說法不動。
2. `update` 列出的段落（文字變了，或同樣的文字有好幾處、無法決定是哪一處）與 `check` 列出的沒有涵蓋的行，由改動的人重新核對：改好那一段的行範圍、說法、證據與結論，刪掉標題中的指紋，段落內加一行 `commit：<這次核對的 commit>`。
3. `stamp`，再 `check`。

`stamp` 只寫入沒有指紋的段落，不會更換既有的指紋，所以文字變了的段落不會被悄悄接受。不要為了通過點名而刪指紋卻不重新核對。

## 指令

| 指令 | 做什麼 |
| --- | --- |
| `kb_rollcall.py scope [--list]` | 列出每張票的文件份數與行數，`--list` 加列每一份（排除的只列資料夾與份數）；有 `.md` 不屬於任何一列或同時屬於兩列就 exit 1 |
| `kb_rollcall.py check <文件>...` | 點名指定的文件；`--ticket N` 是這張票範圍內的全部文件，`--all` 是全部，兩者也檢查文件已不存在的紀錄 |
| `kb_rollcall.py stamp <文件>...` | 替沒有指紋的段落寫入指紋；只接受文件路徑。行範圍超出文件時不寫入並 exit 1 |
| `kb_rollcall.py update <文件>...` | 更新行範圍；也接受 `--ticket`、`--all`。有段落要重新核對時 exit 1 |
| `kb_rollcall.py changes [<文件>...]` | 列出紀錄中結論不是「保留」的說法，不給文件就是全部。`--ticket N` 同時寫到 `workspace/kb_rollcall/changes-N.md`，全部則寫到 `workspace/kb_rollcall/changes.md`；指定的文件沒有紀錄時 exit 1 |

`scope` 以外的指令可以用 `--docs`、`--records` 改從別的資料夾讀文件與紀錄，供測試與試寫使用；`stamp`、`update` 會寫進 `--records` 指定的那一份。

## 範圍

範圍寫在 `kb_rollcall.py` 的 `SCOPE`：每一列是票號（或排除）與路徑的樣式，每份 `.md` 必須恰好符合一列。份數與行數即時算出。`scope` 列出不屬於任何一列的 `.md` 時（例如新增了頂層資料夾），要在這裡加一列。

- skill 只核對各自的 `SKILL.md` 與 `README.md`。`fd2-knowledge` 的 `data/` 是攻略本原文，`ghidra-usage` 的其他檔案是 Ghidra MCP 附的英文工作流程，都不是本專案的說法，所以排除。
- 判斷者紀錄也排除，各種紀錄由哪個工具檢查見 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md#種類)「種類」。過時（`legacy/`）、暫存（`workspace/`）與議題（`.scratch/`）的資料夾同樣排除。

## 測試

```
python tools/kb_rollcall/test_kb_rollcall.py [-k 名稱]
```

需要 Ghidra 開著 FD2.LE 與真實遊戲檔，約 40 秒。輸出寫到 `workspace/kb_rollcall/test/`，開始時會先清空它，所以不要同時跑兩份。
