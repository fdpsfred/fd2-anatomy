# english_check — 英文檢查

英文規定（[`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md)「真相來源與語言」）的可執行關卡：src/ 與 Ghidra 一律英文，唯一例外是註解中的遊戲名詞寫中文原名。腳本列出 src/ 與 Ghidra 中每一段英文以外的文字（CJK 文字與 ASCII 以外的字母，含 src/ 的檔名與資料夾名），位在註解中、整段等於 [`assets/proper_nouns.md`](../../assets/proper_nouns.md) 某個中文名的放行，src/ 的字串與字元常數另列，其餘列為待處理，交判斷者改成英文，或提補充請求把漏收的遊戲名詞加進對照表。腳本只列出與比對，不改 src/、Ghidra 或對照表；用英文字母寫的非英文（拼音、音譯），以及註解中沒有寫成中文原名的遊戲名詞，抓不到，由靜態 review 負責；要全部重判時以 `list_text.py` 列出清單，判斷準則與結論見 [`rebuild_info/records/language/non_english_text.md`](../../rebuild_info/records/language/non_english_text.md)。

| 檔案 | 內容 |
| --- | --- |
| `TextFacts.java` | Ghidra script：列出 FD2.LE 中每一筆使用者可編輯的文字（見下表）與指令涵蓋的位址範圍；只讀不改 |
| `english_check.py` | 讀對照表、掃描 src/、執行上述 script、切出段落並判定，寫出報告；有待處理或讀不了的檔案就以 exit 1 結束 |
| `PlantTexts.java` | 測試用：在會回滾的 transaction 中寫入 FD2.LE 目前沒有的幾種文字，再執行 `TextFacts.java` |
| `test_english_check.py` | 對執行中的 Ghidra 實跑的測試 |
| `list_text.py` | 列出 src/ 與 Ghidra 的每一個名稱與每一則註解（各一次，附第一個位置），供判斷者逐筆判斷用英文字母寫的非英文；本身不判斷 |
| `test_list_text.py` | `list_text.py` 的測試，不需要 Ghidra |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/english_check/english_check.py              # 輸出到 workspace/english_check/
python tools/english_check/english_check.py --list       # 另外印出每一段待處理
python tools/english_check/english_check.py --out DIR    # 輸出到 workspace/ 底下的其他目錄（相對路徑以 repo 根目錄為準）
python tools/english_check/english_check.py --scope data # 只檢查 header 與資料（見「範圍」）
python tools/english_check/english_check.py --scope code # 只檢查函式
python tools/english_check/english_check.py --only A,B   # 只檢查這些遊戲函式（見「函式範圍」）
```

每次執行先清空輸出目錄，再讓 Ghidra 重新收集，不沿用暫存區任何既有資料；輸出目錄必須在 `workspace/` 底下，否則拋例外。經 HTTP 呼叫 `run_ghidra_script`，回應的 `Program:` 行不是 FD2.LE、或 script 沒有印出 `texts=` 完成行，都拋例外；少了 `texts.tsv` 或 `code.tsv` 也拋例外。印出的摘要是兩邊各自的段落數、放行數、字串常數數、待處理數（與不同文字數、兩個範圍各幾筆），以及待處理依範圍與種類的筆數；`--list` 印出的每一行是 `side where kind scope line segment inner context`。

## 全部名稱與註解的清單

`python tools/english_check/list_text.py [--out DIR]` 寫到 `workspace/english_check_list/`，兩個檔案都是「文字、位置」兩欄（tab 分隔，沒有欄名列）：

- `names.tsv`：src/ 的檔名與資料夾名、程式碼與字串（內嵌組語寫在字串裡）中的每個識別字，以及 Ghidra 的每個名稱。
- `comments.tsv`：每則註解併成一行；連續的 `//` 行是一則，與 src/ 相同的 Ghidra 註解不重複列。

LE loader 產生的 fixup 標籤與註解不列。

## 範圍

英文規定由兩個階段分工：詞彙設計負責 header 與資料，逐函式改寫負責函式。每一段正好屬於一個範圍（`scope` 欄）：

| 範圍 | src/ | Ghidra |
| --- | --- | --- |
| `data` | header（`.h`）的每一段與檔名；`.c` 檔中資料定義所在的行 | 型別、欄位、enum 成員、category、function definition 的參數、equate、memory block、program tree 的名稱與說明，程式名稱、program option、property map；位址不在任何指令上的註解、符號名稱與 bookmark |
| `code` | 其餘全部（函式本體、函式標頭註解、原型、其他副檔名的檔案） | 函式的參數、區域變數與 tag（及其註解）；位址在指令上的註解、符號名稱與 bookmark（函式的 plate 在入口指令上，所以屬於這裡） |

- **`.c` 檔的資料定義行**：不是函式定義也不是原型的每個頂層敘述（有或沒有初值的物件、`extern` 宣告、`typedef`、struct／union／enum 定義），從它的第一個程式碼 token 到 `;`，加上 `;` 同一行後面的註解，以及緊貼在它上方的那一個註解。「緊貼」指註解結束的那一行就是敘述第一個程式碼 token 開始的那一行或它的前一行；中間隔了空行或前置處理器行的註解不算，更上面的註解也不算（函式標頭註解寫在函式前一張表的註解正上方時，仍屬於函式）。頂層敘述的分辨與 `tools/ghidra_align/` 相同（它的 tokenizer 與 `def_paren`）。
- **Ghidra 的位址**：`TextFacts.java` 另外寫出 `code.tsv`（`start end`，指令涵蓋的位址範圍，相鄰的指令併成一段，兩端都含）。`comment:*`、`symbol:*`、`bookmark`、`bookmark-category` 的 `where` 開頭是位址：落在某一段內就是 `code`，否則（資料、未定義的 byte、overlay 空間）是 `data`。

`--scope data` 或 `--scope code` 時，摘要、`pending.tsv`、`--list` 與結束碼只看該範圍的段落；`segments.tsv` 永遠列出全部段落。讀不了的檔案在任何範圍都算失敗。詞彙設計的完成條件是 `--scope data` 結束碼 0；逐函式改寫結束時不加選項也要是 0。

## 函式範圍（`--only`）

逐函式改寫時檢查一個單位的函式（語意與 `tools/ghidra_align/ghidra_align.py --only` 相同：名稱不是 Ghidra 的遊戲函式就拋例外）。摘要、`pending.tsv`、`--list` 與結束碼只看這些函式的段落，可與 `--scope` 併用；`segments.tsv` 照樣列出全部段落。

- **src/**：函式每一份定義（例如組語版與可攜 C 版）從第一個程式碼 token 到右大括號的行，加上它的標頭註解（`tools/ghidra_align/` 認定的那一段）所在的行。
- **Ghidra**：位址落在函式本體範圍內的註解、符號名稱與 bookmark（plate 在入口上，所以包含在內），以及這些函式的參數、區域變數與它們的註解。本體範圍由 `tools/worklist/BodyRanges.java` 收集到輸出目錄的 `ghidra/bodies.tsv`。

## 判定規則

- **CJK 文字**：CJK 標點與符號、平假名、片假名、注音、諺文、CJK 部首、CJK 統一表意文字（含擴充 A 與輔助平面）、相容表意文字與相容形式、全形與半形字元。範圍不只中文，是因為日文、韓文同樣違反英文規定，而靜態 review 只負責英文字母寫成的非英文。
- **其他字母**：Unicode 類別是字母（`L*`）或組合記號（`M*`）的非 ASCII 字元，例如 `é`、希臘字母、西里爾字母；英文用不到。標點與符號（`—`、`→`、`×`、`±`、`‘` 等）不屬於任何語言，不算。
- **段落**：連續的上述字元整段算一段，所以「「北山道」」、「索爾、哈諾」、「武者凱麗」各是一段。
- **判定**（`status`）：

  | status | 條件 |
  | --- | --- |
  | `ok` | 段落在註解中，而且整段完全等於對照表某列的「中文名」欄 |
  | `literal` | 段落在 src/ 的字串或字元常數中：這是遊戲資料，不在英文規定的範圍（規定的範圍是註解、識別字與型別名），改動會改變程式行為；只列出，不算待處理 |
  | `pending` | 其他全部 |

- **註解才有例外**：規定只讓註解中的遊戲名詞寫中文原名，識別字中的專有名詞要用對照表的識別字。所以名稱、型別、欄位、標籤等識別字中的中文即使對得到對照表也是待處理，`match` 欄列出對到的列，指出該用哪個識別字。算註解的 kind：src/ 的 `comment`；Ghidra 的 `comment:*`、以 `-comment` 結尾的各種註解、`type-description`、`bookmark`。
- **夾著標點或連寫**：夾著全形引號、頓號或連寫兩個名詞都不放行，判斷者改成英文標點或在名詞之間加空白。待處理段落以 CJK 標點（CJK 標點與符號、相容形式、全形字元中非英數的部分）切開後，對得到名稱的片段列在 `inner` 欄，讓判斷者分辨「只需要改標點」與「名詞沒有收錄」。
- **對照表**：讀 `assets/proper_nouns.md` 中每個表頭含「中文名」的 Markdown 表格。名稱頁空白的編號（`GLOSSARY.md`「空槽」與系統、店家的說話者）沒有中文名，其「中文名」欄的「（空白）」是標記，不算名稱；兩個全形空白（職業 0x1B）、「？？？」（職業 0x1A、0x1C）、「11」「22」（道具 0x7D、0x7E）是名稱頁的實際字串，照收（「11」「22」不是 CJK 文字，不會成為段落）。欄數與表頭不符、中文名空白、找不到任何表格都拋例外。

## src/ 這一邊

掃描 `src/` 底下的每個檔案（不只進版控的，讓改寫中的新檔也受檢查；誤放的備份檔或非 UTF-8 檔也會讓關卡失敗，正是要它移走）。檔案必須是 UTF-8，否則列為錯誤；CRLF 視同 LF。`.c`、`.h` 先依 C 的第 2 轉譯階段接起反斜線加換行，再用簡易 C lexer 標出每段所在的區域：

| kind | 區域 |
| --- | --- |
| `comment` | `/* */` 與 `//` 註解（接行之後，`//` 註解可能延續到下一行，`/` 加接行加 `*` 也是註解開頭） |
| `string`／`char` | 字串與字元常數（處理反斜線跳脫，遇到換行即結束） |
| `code` | 其他 |

其他副檔名的檔案整份是 `text`。檔名與資料夾名是 `path`，每個名稱各自列一次，位置只寫路徑、行號是 0。位置寫成原始檔的 `檔案:行:欄`，欄以字元（code point）計、從 1 起算。lexer 不處理前置處理器：`#if 0` 區塊或 `#error` 內文中單獨的引號會被當成字串開頭（這種寫法在 C 中本身就不是合法的 token）。

## Ghidra 這一邊

`TextFacts.java` 寫出 `texts.tsv`（`kind where text`）與 `code.tsv`（見「範圍」）。`kind` 與收集的範圍：

| kind | where | 內容 |
| --- | --- | --- |
| `comment:<類型>` | 位址 | PRE、POST、EOL、PLATE、REPEATABLE 註解 |
| `symbol:<SymbolType>` | 位址 | 來源不是 DEFAULT 的每個符號名稱（函式、標籤、namespace、外部符號與外部程式庫等，外部程式庫的 `where` 是 `-`；DEFAULT 名稱由位址產生，參數與區域變數另列） |
| `param`／`local` | 函式入口與名稱 | 函式資料庫中的參數與區域變數名稱 |
| `param-comment`／`local-comment` | 同上加變數名 | 變數的註解 |
| `tag`／`tag-comment` | tag 名稱 | function tag |
| `category` | 上層 category 路徑 | 資料型別 category 名稱 |
| `type`／`type-description` | category 路徑／型別路徑 | 指標與陣列以外每個資料型別的名稱與說明（指標、陣列的名稱只是重複被指的型別） |
| `field`／`field-comment` | 型別路徑加 `+0x位移`（union 為 `#序號`） | struct、union 已定義欄位的名稱與註解 |
| `enum-member`／`enum-member-comment` | enum 路徑 | enum 成員名稱與註解 |
| `funcdef-comment` | function definition 路徑 | 它的註解 |
| `funcdef-param`／`funcdef-param-comment` | function definition 路徑加 `#序號` | 參數名稱與註解 |
| `equate` | 值 | equate 名稱 |
| `bookmark-category`／`bookmark` | 位址與 bookmark 類型 | bookmark 的分類與註解 |
| `block`／`block-comment` | 起點位址 | memory block 名稱與註解 |
| `tree` | `-` | program tree 名稱 |
| `tree-group`／`tree-group-comment` | tree 名稱、`:`、上層 module 的路徑（根為 `/`；註解另加名稱） | 每個 program tree 的每個 module 與 fragment（從不只一條路徑到達的寫多次） |
| `program` | `-` | 程式名稱 |
| `option`／`option-value` | 選項群組／群組加選項名 | 不是預設值的 program option 的名稱與值 |
| `property-map`／`property` | `-`／位址與 map 名稱 | 使用者定義的 property map 名稱，與字串 property 的內容 |

多行文字逐行切段，`line` 是段落在該筆文字內的行號（從 1 起算）。LE loader 產生的 fixup 標籤、註解與型別一樣收集（內容全是 ASCII，不影響結果）。反編譯結果中的自動名稱不在資料庫，也不會有 CJK 文字，不收集。

## 輸出（`workspace/english_check/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名，文字欄的 `\`、tab、換行跳脫成 `\\`、`\t`、`\n`、`\r`。同一個 Ghidra 狀態重複執行逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `ghidra/texts.tsv` | `TextFacts.java` 的輸出，依 `kind`、`where`、`text` 排序 |
| `ghidra/code.tsv` | `TextFacts.java` 的輸出：`start end`，指令涵蓋的位址範圍，依位址排序 |
| `ghidra/bodies.tsv` | 只在 `--only` 時：`tools/worklist/BodyRanges.java` 的輸出（`func entry start end`，每個遊戲函式本體的每一段位址範圍） |
| `segments.tsv` | 每一段：`side`（`src`／`ghidra`）、`where`、`kind`、`scope`（`data`／`code`）、`line`（src/ 是檔案行號，Ghidra 是文字內的行號）、`segment`、`status`（`ok`／`literal`／`pending`）、`match`（整段對到的對照表列，如 `章節 0x01; 地名與組織`）、`inner`（只有待處理才有：標點之間對到的名稱，如 `羅德鎮 (章節 0x01; 地名與組織)`，多個以 ` / ` 連接）、`context`（段落所在的整行，去掉前後空白） |
| `pending.tsv` | `segments.tsv` 中 `status` 為 `pending` 的列；加了 `--scope` 時只有該範圍的 |

## 測試

```
python tools/english_check/test_english_check.py
python tools/english_check/test_list_text.py
```

前者需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/english_check/test/`，每次先清空，只讀自己剛寫入的資料；`PlantTexts.java` 對 FD2.LE 的寫入全部回滾。
