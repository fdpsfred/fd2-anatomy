# 專有名詞出現位置的規則與輸出

`proper_noun_occurrences.py` 怎麼讀清單、怎麼比對、搜尋哪些地方，以及輸出檔的欄位。用法見 [`_index.md`](_index.md)。

## 寫法從哪裡來

清單由使用的人準備，以 `--names` 指定：一份 Markdown 檔，表格的欄與 `assets/proper_nouns.md` 相同（`id` 可省略、`中文名`、`識別字`、`備註`），另外加一欄「src／知識庫既有寫法」。讀其中每個表頭含這一欄的表格，空白的格子表示沒有要找的寫法。

非空白的格子是以「; 」分隔的段落，每段依序是可省略的「來源: 」、以「 / 」分隔的寫法、可省略的「 (位置)」與可省略的「，」開頭附註，例如 `src: Sol (uitab.c); KB: Lan / lan`。另外要求：

- 來源只能是 `src`、`KB` 或帶副檔名的檔案路徑。
- 寫法不能是空的，不能有前後空白，不能以 `/` 開頭或結尾，不能含括號、分號、冒號、雙引號或 `，`。
- 同一列的「識別字」欄必須是反引號括起的識別字，只含大寫字母、數字與底線。

不符合就拋例外並指出格子內容，不猜。欄數與表頭不符、找不到這種表格也拋例外。

格子裡的來源與位置不限制搜尋範圍：每種寫法都在 src/、Ghidra、知識庫全部搜尋。同一種寫法出現在多列時合併成一種，`entries` 欄列出全部的列。

## 比對規則

- **精確**：與格子中的寫法逐字相同（大小寫、空白、連字號都相同）。
- **變體**：只由英文字母、數字、空白、底線與連字號組成的寫法，另外不分大小寫比對。寫法先切成詞：以空白、底線、連字號、駝峰轉折，以及字母與數字的交界切開；詞與詞之間可以是一個空白、底線、連字號或什麼都沒有。所以同一個名稱的 `snake_case`、駝峰、全大寫、連字號寫法都會列出。中文寫法沒有變體，照子字串找。
- **詞的邊界**：開頭或結尾是 ASCII 英數字的那一端要在詞的邊界上：相鄰字元不是 ASCII 英數字（底線、標點、空白、中文都算邊界），或兩者構成駝峰的轉折（小寫字母或數字接大寫字母）。較長單字的一部分（含複數形）不算。
- **每處一列**：同一段文字（起點與終點都相同）被多種寫法對到時只列一次，`match` 欄依序取：
  1. `exact`：該段文字就是某種寫法本身；
  2. `ident`：該段文字正好是列出這種寫法的某一列的識別字，也就是正確寫法；
  3. `variant`：其他變體。

  同一類有好幾種寫法時，取清單中最先出現的那一種。起點或終點不同的對到（例如一個寫法是另一個寫法的開頭詞）各自列出。
- **逐行比對**：寫法跨行就找不到。
- **清單本身**：清單放在搜尋範圍內時，「src／知識庫既有寫法」欄就是清單，不算出現位置；同一列的其他欄照樣搜尋。

## 搜尋範圍

| side | stage | 範圍 | kind |
| --- | --- | --- | --- |
| `src` | `3` | `src/` 底下的每個檔案的內容（不含檔名） | `.c`、`.h` 是所在的 C 區域：`comment`、`string`、`char`、`code`，分法與英文檢查相同，見 [`english_check/rules.md`](../english_check/rules.md)「src/ 收集的文字」；其他檔案是 `text` |
| `ghidra` | `3` | FD2.LE 中每一筆使用者可編輯的文字，由 `tools/english_check/TextFacts.java` 收集 | 該筆文字的 kind，如 `comment:PLATE`、`symbol:Function`，全部種類見 [`english_check/rules.md`](../english_check/rules.md)「Ghidra 收集的文字」 |
| `kb` | `4` | repo 根目錄的 `.md`，以及 `program_info/`、`resource_info/`、`rebuild_info/`（含 `records/`）、`chapters/`、`assets/`、`tools/`、`tests/`、`cut_content/`、`docs/agents/`、`docs/adr/` 底下的全部 `.md` | `docs/adr/` 底下是 `adr`（ADR 只核對決定是否仍成立，歷史不改），其他是 `md` |

- `stage` 是由哪個工作階段的判斷者處理：`3` 是改寫 src/ 與 Ghidra，`4` 是核對知識庫。
- 不在上表的 `.md` 不搜尋，例如 `docs/README.md`、`ghidra_snapshot/_index.md` 與 `.claude/skills/`。
- src/ 的字串與字元常數是遊戲資料，照樣列出，由判斷者依 `kind` 決定。
- src/ 與知識庫的檔案必須是 UTF-8；CRLF 視同 LF。

## 輸出

UTF-8、LF、tab 分隔，第一行是欄名，文字欄的 `\`、tab、換行跳脫成 `\\`、`\t`、`\n`、`\r`。同一個狀態重複執行逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `occurrences.tsv` | 每一處一列，欄位見下表。依 `side`（src、ghidra、kb）排列；src/ 與知識庫再依檔案路徑、行、欄，Ghidra 依 `texts.tsv` 的順序、文字內的行、欄 |
| `forms.tsv` | 每種寫法一列，依清單中第一次出現的順序：`form`、`entries`、`src`、`ghidra`、`kb`（各邊的處數）、`exact`、`ident`、`variant`（各類別的處數） |
| `ghidra/texts.tsv`、`ghidra/code.tsv` | `TextFacts.java` 的輸出；比對只用 `texts.tsv` |

`occurrences.tsv` 的欄位：

| 欄 | 內容 |
| --- | --- |
| `form` | 對到的寫法，照清單的格子 |
| `match` | `exact`、`ident` 或 `variant` |
| `entries` | 列出這種寫法的清單列：節名、id、識別字，如「法術 0x15 `CURE_PARALYSIS`」；地名表沒有 id 欄，用中文名。多列以 `; ` 連接 |
| `side`、`stage`、`kind` | 見「搜尋範圍」 |
| `where` | src/ 與知識庫是 `檔案:行:欄`，欄以字元計、從 1 起算；Ghidra 是該筆文字的 `where`，如位址 |
| `line` | src/ 與知識庫是檔案行號，Ghidra 是文字內的行號，都從 1 起算 |
| `context` | 所在的整行，去掉前後空白 |
