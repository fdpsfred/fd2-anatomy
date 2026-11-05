# proper_noun_occurrences — 專有名詞錯誤寫法的出現位置

為判斷者逐處修正專有名詞準備證據（[規劃票 25](../../.scratch/src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節、[規劃票 10](../../.scratch/src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。以 [`assets/proper_nouns.md`](../../assets/proper_nouns.md)「src／知識庫既有寫法」欄為起點，列出其中每種寫法在 src/、Ghidra、知識庫的每一處。輸出只當證據：src/ 與 Ghidra 的出現位置交第 3 階段的判斷者、知識庫的交第 4 階段的判斷者逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞），不整批取代。腳本不改 src/、Ghidra 或知識庫。

| 檔案 | 內容 |
| --- | --- |
| `proper_noun_occurrences.py` | 解析對照表的「既有寫法」欄、掃描 src/ 與知識庫、經 `english_check/` 收集 Ghidra 文字並比對，寫出報告；有讀不了的檔案就以 exit 1 結束 |
| `test_proper_noun_occurrences.py` | 對執行中的 Ghidra 與真實 repo 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/proper_noun_occurrences/proper_noun_occurrences.py            # 輸出到 workspace/proper_noun_occurrences/
python tools/proper_noun_occurrences/proper_noun_occurrences.py --out DIR  # 輸出到 workspace/ 底下的其他目錄（相對路徑以 repo 根目錄為準）
```

每次執行先清空輸出目錄，再讓 Ghidra 重新收集，不沿用暫存區任何既有資料；輸出目錄必須在 `workspace/` 底下。印出的摘要是寫法數、哪裡都沒出現的寫法數，以及各邊的出現處數、出現過的寫法數與各 `match` 類別的處數。

## 寫法從哪裡來

讀對照表中每個表頭含「src／知識庫既有寫法」的 Markdown 表格，每個非空白的格子依對照表開頭說明的格式解析。另外要求：來源只能是 `src`、`KB` 或檔案路徑；寫法不能是空的、不能有前後空白、不能以 `/` 開頭或結尾、不能含括號、分號、冒號、雙引號或 `，`；識別字欄必須是反引號括起的大寫識別字。不符合就拋例外並指出格子內容，不猜。

來源與位置不限制搜尋範圍：每種寫法都在三邊全部搜尋。同一種寫法出現在多列時合併成一種，`entries` 欄列出全部的列（`<節名> <id> <識別字>`，地名表沒有 id 欄，用中文名）。

## 比對規則

- **精確**：與格子中的寫法逐字相同（大小寫、空白、連字號都相同）。
- **變體**：英數字寫法另外不分大小寫比對，並把寫法切成詞（以空白、底線、連字號與駝峰轉折切開），詞與詞之間可以是一個空白、底線、連字號或什麼都沒有。所以同一個名稱的 `snake_case`、駝峰、全大寫、連字號寫法都會列出。中文寫法沒有變體，照子字串找。
- **詞的邊界**：開頭或結尾是 ASCII 英數字的那一端要在詞的邊界上：相鄰字元不是 ASCII 英數字（底線、標點、空白、中文都算邊界），或兩者構成駝峰的轉折（小寫字母或數字接大寫字母）。較長單字的一部分（含複數形）不算。
- **每處一列**：同一段文字（起點與終點都相同）被多種寫法對到時只列一次，`match` 欄依序取：
  1. `exact`：該段文字就是某種寫法本身；
  2. `ident`：該段文字正好是列出這種寫法的某一列的對照表識別字（例如全大寫的識別字），也就是對照表的正確寫法；
  3. `variant`：其他變體，寫法取對照表中最先出現的那一種。

  起點相同、長度不同的對到（例如一個寫法是另一個寫法的開頭詞）各自列出。
- 逐行比對，寫法跨行就找不到。對照表本身的「既有寫法」欄不算出現位置（那一欄就是清單本身）；同一列的其他欄照樣搜尋。

## 搜尋範圍

| side | stage | 範圍 | kind |
| --- | --- | --- | --- |
| `src` | 3 | `src/` 底下的每個檔案（必須是 UTF-8） | `.c`、`.h` 是所在的 C 區域：`comment`、`string`、`char`、`code`（沿用 `english_check.py` 的 lexer，先接起反斜線加換行）；其他檔案是 `text` |
| `ghidra` | 3 | `english_check/TextFacts.java` 列出的 FD2.LE 每一筆使用者可編輯的文字（註解、符號名稱、參數與區域變數、型別、欄位、enum 成員、tag、bookmark 等，見 [`english_check/_index.md`](../english_check/_index.md)） | 該筆文字的 kind，如 `comment:PLATE`、`symbol:Function` |
| `kb` | 4 | 規劃票 25 第 1 節的知識庫範圍：repo 根目錄的 `.md`，以及 `program_info/`、`resource_info/`、`rebuild_info/`、`chapters/`、`assets/`、`tools/`、`tests/`、`cut_content/`、`docs/agents/`、`docs/adr/` 底下的全部 `.md`（必須是 UTF-8） | `adr`（`docs/adr/` 底下：ADR 只核對決定是否仍成立，歷史不改）；其他是 `md` |

`.scratch/`、`workspace/`、`legacy/`、`docs/` 的其他內容（成長數值網頁）不在範圍內。src/ 的字串與字元常數是遊戲資料，照樣列出，由判斷者依 kind 決定。

## 輸出（`workspace/proper_noun_occurrences/`）

UTF-8、LF、tab 分隔，第一行是欄名，文字欄的 `\`、tab、換行跳脫成 `\\`、`\t`、`\n`、`\r`。同一個狀態重複執行逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `ghidra/texts.tsv` | `TextFacts.java` 的輸出 |
| `occurrences.tsv` | 每一處一列：`form`、`match`（`exact`／`ident`／`variant`）、`entries`、`side`、`stage`（`3` 或 `4`）、`where`（src/ 與知識庫是 `檔案:行:欄`，欄以字元計、從 1 起算；Ghidra 是該筆文字的 where，如位址）、`kind`、`line`（src/ 與知識庫是檔案行號，Ghidra 是文字內的行號）、`context`（所在的整行，去掉前後空白）；依 side（src、ghidra、kb）排列，src/ 與知識庫再依檔案路徑字串、行、欄，Ghidra 依 `texts.tsv` 的順序、文字內的行、欄 |
| `forms.tsv` | 每種寫法一列：`form`、`entries`、`src`、`ghidra`、`kb`（各邊的處數）、`exact`、`ident`、`variant`（各類別的處數），依對照表中第一次出現的順序 |

## 測試

```
python tools/proper_noun_occurrences/test_proper_noun_occurrences.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/proper_noun_occurrences/test/`，每次先清空，只讀自己剛寫入的資料：

- 解析：各種格子寫法的實例（多段、省略來源、路徑當來源、多個寫法、巢狀括號與引號加附註、沒有位置的附註、中文寫法），十四種格式錯誤都拋例外；真實對照表的每個格子都能解析，並由解析結果還原成原文；小型表格上的列標籤與行號，欄數錯誤、識別字欄格式錯誤與沒有表格拋例外。
- 比對：精確比對的大小寫、詞邊界（底線、標點、中文、數字、複數）、駝峰的前後轉折、空白與連字號照字面、中文子字串與重疊；切詞；變體的大小寫、分隔字元與邊界；同一處只列一次與 `exact`、`ident`、`variant` 的優先順序。
- 掃描：小型 src/ 上的 `檔案:行:欄`、C 區域（含接行延續的 `//` 註解、字串、`.h` 與其他副檔名）、三種類別與非 UTF-8 錯誤；知識庫檔案清單只含範圍內的 `.md`；對照表的「既有寫法」欄不算、識別字欄與其他檔案的表格照算，ADR 的 kind；Ghidra 多行文字的行號與類別。
- 報告：小型輸入上兩個檔案的完整內容、同一寫法在兩列時合併 `entries`、讀不了的檔案 exit 1、輸出目錄在 `workspace/` 以外與格式錯誤的格子拋例外。
- 實跑：exit 0、欄數、stage 與三種類別都出現、寫法集合等於對照表全部格子的寫法、`forms.tsv` 的處數等於 `occurrences.tsv` 的筆數；格子只列一種拼法的名稱，其他拼法確實找得到；另寫一套比對（每種寫法一個 lookaround 正規式對整份檔案搜尋，以插入空白切詞，行欄以數換行算出），src/ 每個檔案、知識庫每個檔案的出現位置與類別與它逐筆相同（對照表檔扣掉以格子原文定位的「既有寫法」欄），src/ 每處的 C 區域與 `english_check` 測試中以單一正規式寫成的 lexer 相同；Ghidra 的出現位置與同一份 `texts.tsv` 的獨立搜尋相同，註解與函式名稱的出現位置另與 `ghidra_snapshot/` 的 `comments.txt`、`functions.txt` 獨立搜尋的結果相同。
