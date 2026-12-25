# kb_rollcall — 知識庫點名

第 4 階段（知識庫翻新）的檢查工具：哪份文件屬於哪張票、每一行是否都有判斷者的核對紀錄、紀錄與文件現況是否一致、正文的引用是否成立、大型資料表與對話全文是否與遊戲資料相同。腳本只列出、比對與搬動行範圍，不判斷說法對不對，也不填寫說法與結論。

紀錄的格式（段落、證據種類、引用例外、比對）以 [`rebuild_info/records/_index.md`](../../rebuild_info/records/_index.md) 的 `kb/` 一節為準。

| 檔案 | 內容 |
| --- | --- |
| `kb_rollcall.py` | 範圍清單、點名、寫入指紋、更新行範圍、列出修改與刪除的說法 |
| `table_compare/` | 大型資料表逐格比對，對應規則的寫法見它的 [`_index.md`](table_compare/_index.md) |
| `text_compare/` | 對話與文字全文逐字比對，對應規則的寫法見它的 [`_index.md`](text_compare/_index.md) |
| `kb_doc.py` | 讀文件與核對紀錄、算指紋、找出搬動後的位置 |
| `refs.py` | 正文引用的檢查 |
| `facts.py` | 檢查用的事實：Ghidra 的即時匯出、`src/`、版控中的檔案、遊戲檔 |
| `compare_cli.py` | 兩支比對工具共用的命令列 |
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

5. `check` 以 exit 0 結束就是通過；exit 1 時逐項處理 `FAIL` 之後再跑一次。文件與它的紀錄放在同一個 commit。

`check` 需要 Ghidra 開著 FD2.LE（127.0.0.1:8089），一份文件約 5 秒，不改任何檔案。多個 agent 可以同時執行：Ghidra 的匯出經 `tools/ghidra_slot/` 排隊、各用各的暫存資料夾，每份文件的結果另外寫在 `workspace/kb_rollcall/check/<文件路徑>.txt`。Bash 的輸出中文變成亂碼時讀那個檔。

## 改了已經核對過的文件

1. `python tools/kb_rollcall/kb_rollcall.py update <文件>`：文字沒變、只是搬了位置的段落由腳本更新行範圍，不必重新核對。結論與說法不動。
2. `update` 列出的段落（文字變了，或同樣的文字有好幾處、無法決定是哪一處）與 `check` 列出的沒有涵蓋的行，由改動的人重新核對：改好那一段的行範圍、說法、證據與結論，刪掉標題中的指紋，段落內加一行 `commit：<這次核對的 commit>`。
3. `stamp`，再 `check`。

`stamp` 只寫入沒有指紋的段落，不會更換既有的指紋，所以文字變了的段落不會被悄悄接受。不要為了通過點名而刪指紋卻不重新核對。

## 指令

| 指令 | 做什麼 |
| --- | --- |
| `kb_rollcall.py scope [--list]` | 列出每張票的文件份數與行數，`--list` 加列每一份；有 `.md` 不屬於任何一列或同時屬於兩列就 exit 1 |
| `kb_rollcall.py check <文件>...` | 點名指定的文件；`--ticket N` 是這張票範圍內的全部文件，`--all` 是全部，兩者也檢查文件已不存在的紀錄 |
| `kb_rollcall.py stamp <文件>...` | 替沒有指紋的段落寫入指紋 |
| `kb_rollcall.py update <文件>...` | 更新行範圍；也接受 `--ticket`、`--all`。有段落要重新核對時 exit 1 |
| `kb_rollcall.py changes [<文件>...]` | 列出紀錄中結論不是「保留」的說法，不給文件就是全部。`--ticket N` 同時寫到 `workspace/kb_rollcall/changes-N.md`，全部則寫到 `changes.md`；指定的文件沒有紀錄時 exit 1 |

`--docs`、`--records` 改從別的資料夾讀文件與紀錄，供測試與試寫使用。

## 範圍

範圍寫在 `kb_rollcall.py` 的 `SCOPE`：每一列是票號（或排除）與路徑的樣式，每份 `.md` 必須恰好符合一列。份數與行數即時算出。新增的資料夾若有 `.md`，要在這裡加一列。

- 第 48 張負責的 skill 說明檔是各 skill 的 `SKILL.md` 與 `README.md`。
- 排除 `ghidra-usage` 的其他檔案：它們是 Ghidra MCP 附的英文工作流程，不是本專案的說法。

## 點名的檢查

| 檢查 | 內容 |
| --- | --- |
| 紀錄格式 | 標題是文件路徑，有判斷者與 commit，每節的表格欄名與結論合乎格式 |
| 涵蓋 | 每一行（空行與標題除外）恰好在一段之內；程式碼區塊中以 `#` 開頭的行是內容，不是標題 |
| 現況 | 每段的指紋與行範圍內的文字相同。不同時分成兩種：文字搬到別處（執行 `update`）、文字改變了（重新核對） |
| 證據 | 每筆說法的證據位置存在；`src`、`repo` 的行號以紀錄寫的 commit 為準 |
| 改成連結 | 該段有 Markdown 連結指向證據 `repo` 寫的正本，而且檔案存在 |
| 比對 | 每個 `## 比對` 零差異，而且有段落引用它。只以 `compare` 為證據的段落，每一行都要在比對的範圍內，也不能有要由判斷者核對的欄位或說話者標記 |
| 引用 | 正文引用成立，或寫在引用例外；例外列出的引用不再出現時，要刪掉那一列 |

## 正文引用的檢查

檢查整份文件，包括標題、表格與程式碼區塊；`text` 比對涵蓋的對話區塊除外。

| 引用 | 條件 |
| --- | --- |
| Markdown 連結 | 檔案存在，`#` 之後的標題存在 |
| 以頂層資料夾開頭的路徑 | 檔案或資料夾存在；`NN`、`*`、`<名稱>`、`{a,b}` 當萬用字元，至少符合一個。`workspace/` 與 git 忽略的建置產物不檢查；`legacy/` 底下的檔案不能引用 |
| 反引號內的檔名 | 相對於文件或 `src/` 等處存在；只有檔名時，repo、遊戲檔資料夾或工具程式中要有這個名稱。`.obj` 不檢查 |
| `檔案:行號` | 不能出現在正文，正文寫「檔案 + 函式名」 |
| `fd2_`、`data_`、`crt_`、`AIL_` 開頭的名稱 | `src/` 的程式碼或 Ghidra 中有這個名稱（`tools/`、`tests/`、`rebuild_info/` 的文件也可以是工具或測試程式中的名稱）；萬用字元至少符合一個 |
| `名稱 @ 0x位址` | 等於 Ghidra 中這個名稱的位址 |
| `名稱`（0x位址）、`名稱`，位址 0x…、`名稱` 位於 0x…、0x位址 `名稱`、0x位址（`名稱`）、表格同一列中單獨一格的名稱與單獨一格的位址 | 是它的位址，或落在它的函式本體或資料範圍內 |
| 落在程式各區塊所在 64 KB 頁內的五位數、任何 `@ 0x位址` | 在 Ghidra 的記憶體區塊內 |
| `名稱`（`檔案.c`）、`名稱` 在 `檔案.c`、`檔案.c` 的（中的）`名稱`、`檔案.c`：`名稱`、表格同一列中單獨一格的名稱與單獨一格的檔案 | 名稱定義在這個檔 |
| `檔名 offset 0x…`、`檔名.DAT[筆]` | 在遊戲檔的大小或筆數之內 |

不屬於真正引用的命中（別的程式的位址、執行期配置的位址、刻意提到的舊名稱、repo 外的檔案）寫進紀錄的「引用例外」並附理由。
腳本不檢查、要由判斷者核對的：上面沒有列出的寫法中名稱與位址、檔案的配對，其他前綴的名稱，以及大小、呼叫者、行為等敘述。證據寫 `src 檔案:行 名稱` 與 `ghidra 0x位址 名稱`，腳本就會核對證據中的配對。

## 測試

```
python tools/kb_rollcall/test_kb_rollcall.py [-k 名稱]
```

需要 Ghidra 與真實遊戲檔，約 10 秒。
