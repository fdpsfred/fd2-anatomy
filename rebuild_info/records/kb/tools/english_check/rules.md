# tools/english_check/rules.md

判斷者：agent
commit：90e028f01

## L3-3 1:33c4cdad2821

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍 | repo tools/english_check/english_check.py:47-627 | 修改 | 新文件：內容從 `tools/english_check/_index.md` 搬來，以下的「原寫」都指搬移前的索引 |

## L7-9 3:f2c4fd2fb60b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CJK 文字的範圍 | repo tools/english_check/english_check.py:47-65 | 修改 | 補上漏寫的圈字與括號字（U+3200 到 U+33FF） |
| 為什麼包含日文、韓文 | repo rebuild_info/src_conventions.md:10 | 保留 | |
| 其他字母是 `L*` 與 `M*` 的非 ASCII 字元 | repo tools/english_check/english_check.py:68-83；run 對 `é Ω ж` 切段，三個字母各成一段 | 保留 | |
| CJK 以外的標點與符號不算 | repo tools/english_check/english_check.py:142-146；run 對 `— → × ± ‘` 切段，沒有段落 | 修改 | 原寫標點與符號都不算，但 CJK 標點算 |
| 連續的字元整段算一段，三個例子各是一段 | run 對三個例子切段，各得一段 | 保留 | |

## L10-16 6:62b68f14571d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種 `status` 的條件 | repo tools/english_check/english_check.py:509-543 | 保留 | |
| 字串與字元常數是遊戲資料，不在規定的範圍 | repo rebuild_info/src_conventions.md:10；repo tools/english_check/english_check.py:517-519 | 保留 | |

## L18-20 3:e62292ada888

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有註解能寫中文名，識別字用對照表的識別字 | repo rebuild_info/src_conventions.md:10；repo tools/english_check/english_check.py:509-520 | 保留 | |
| `match` 欄對識別字也列出對到的列 | repo tools/english_check/english_check.py:536-543 | 保留 | |
| 算註解的 kind | repo tools/english_check/english_check.py:509-514 | 保留 | |
| 夾標點或連寫不放行，`inner` 列出切開後對到的名稱 | repo tools/english_check/english_check.py:502-506,523-527；run 對「羅德鎮」加上引號，`inner` 得到 `羅德鎮 (章節 0x01; 地名與組織)` | 修改 | 切開用的標點原寫全形字元中非英數的部分，實際也包括半形的 CJK 標點 |
| 讀每個表頭含「中文名」的表格，「（空白）」不算名稱 | repo tools/english_check/english_check.py:85-87,93-125；repo assets/proper_nouns.md:63,116-120 | 保留 | |
| 職業 0x1A、0x1B、0x1C 與道具 0x7D、0x7E 照收，「11」「22」不成為段落 | repo assets/proper_nouns.md:174-176,309-310；run 讀入對照表，五筆都在，而「11 22」切不出段落 | 保留 | |
| 三種拋例外的情形 | repo tools/english_check/english_check.py:113-124 | 保留 | |

## L24-34 8:f6d84b019a49

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一段正好屬於一個範圍，兩個範圍的內容 | repo tools/english_check/english_check.py:191-194,246-282,362-414 | 修改 | 拿掉階段分工的說法；`code` 補上資料夾名 |
| `.c` 檔的資料定義行，「緊貼」的定義，與 `tools/ghidra_align/` 相同 | repo tools/english_check/english_check.py:197-243；repo tools/ghidra_align/ghidra_align.py:528-534,637-650 | 保留 | |
| 以位址開頭的 kind 依是否落在指令上分範圍 | repo tools/english_check/english_check.py:362-402 | 保留 | |
| `--scope` 影響的輸出，讀不了的檔案在任何範圍都算失敗 | repo tools/english_check/english_check.py:597-615；run 加 `--scope data` 與 `--scope code`，摘要只有該範圍的段落，兩者的段落數相加等於不加選項時的段落數 | 保留 | |

## L38-41 3:ed382e9ce7b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名稱不是遊戲函式就拋例外，遊戲函式是 `fd2_` 開頭或 `main` | repo tools/english_check/english_check.py:477-486；repo tools/worklist/BodyRanges.java:34-38；run `--only nope`，拋 ValueError | 修改 | 原寫語意與 `ghidra_align.py --only` 相同；改為直接寫出條件 |
| 影響的輸出，`segments.tsv` 列出全部 | repo tools/english_check/english_check.py:597-615 | 保留 | |
| src/ 的範圍：每一份定義與標頭註解 | repo tools/english_check/english_check.py:487-494；repo tools/ghidra_align/ghidra_align.py:682-700 | 保留 | |
| Ghidra 的範圍：本體位址上的文字與函式的變數，本體範圍的來源 | repo tools/english_check/english_check.py:420-474；repo tools/worklist/BodyRanges.java:32-50 | 保留 | |

## L45-53 7:139ccdc19471

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描每個檔案，必須是 UTF-8，CRLF 視同 LF | repo tools/english_check/english_check.py:246-265 | 保留 | |
| 先接行再標區域，三種區域 | repo tools/english_check/english_check.py:149-188,266-275 | 保留 | |
| 其他副檔名是 `text`；檔名與資料夾名是 `path`、行號 0 | repo tools/english_check/english_check.py:254-269 | 保留 | |
| 位置的寫法，欄從 1 起算 | repo tools/english_check/english_check.py:272-281 | 保留 | |
| 不處理前置處理器，單獨的引號影響到行尾 | repo tools/english_check/english_check.py:179-185；run 對 `#if 0` 內含 `don't` 的一段標區域，字元常數區域到行尾結束 | 修改 | 原附「這種寫法在 C 中不是合法的 token」，沒有查證而且用不到；改寫成實際的影響範圍 |

## L57-79 22:1a56275a75a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `texts.tsv`、`code.tsv` 的欄位，空的文字不列 | repo tools/english_check/TextFacts.java:99-153 | 保留 | |
| 註解與符號（外部程式庫的 `where` 是 `-`） | repo tools/english_check/TextFacts.java:155-183 | 保留 | |
| 參數、區域變數與 tag | repo tools/english_check/TextFacts.java:185-204 | 保留 | |
| category、型別、欄位 | repo tools/english_check/TextFacts.java:206-229 | 保留 | |
| enum 成員與它的註解 | repo tools/english_check/TextFacts.java:230-236 | 修改 | 註解的 `where` 原寫 enum 路徑，實際還加上成員名稱 |
| function definition 的註解與參數 | repo tools/english_check/TextFacts.java:237-244 | 保留 | |
| equate、bookmark、memory block | repo tools/english_check/TextFacts.java:248-271 | 修改 | 補上 equate 的值是有號十進位 |
| program tree | repo tools/english_check/TextFacts.java:273-293；run 讀出 `texts.tsv`，最上層 module 的 `where` 是 `Program Tree:`，四個 fragment 是 `Program Tree:/` | 修改 | 原寫根的路徑是 `/`；`/` 是根底下那一層的，根本身是空的，根的註解也不加名稱 |
| 程式名稱、program option、property map | repo tools/english_check/TextFacts.java:295-321 | 保留 | |

## L81-83 2:8a938e5dffb2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 多行文字逐行切段，行號從 1 起算 | repo tools/english_check/english_check.py:405-414 | 保留 | |
| LE loader 產生的文字一樣收集，沒有英文以外的文字 | run 讀出 `texts.tsv`：Ghidra 的段落全部在 plate，loader 的欄位註解有彎引號 `‘ ’`，不成為段落 | 修改 | 原寫內容全是 ASCII，但欄位註解中有彎引號 |
| 沒有存進資料庫的自動名稱不收集 | repo tools/english_check/TextFacts.java:185-197 | 保留 | |
| 執行不完整時拋例外 | repo tools/english_check/english_check.py:309-324,420-427 | 保留 | |

## L87-97 9:8e8e29be889b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編碼、換行與跳脫 | repo tools/english_check/english_check.py:546-552；repo tools/english_check/TextFacts.java:106-113,323-336 | 保留 | |
| 重複執行逐 byte 相同 | run 兩次收集的 `texts.tsv`、`code.tsv` 以 `cmp` 比較，相同 | 保留 | |
| 五個輸出檔與欄位 | repo tools/english_check/english_check.py:500,530-602；repo tools/worklist/BodyRanges.java:9-12 | 修改 | `pending.tsv` 原來漏寫 `--only` 也會限制範圍 |
| 摘要與 `--list` 印出的內容 | repo tools/english_check/english_check.py:555-567,603-614 | 保留 | |
