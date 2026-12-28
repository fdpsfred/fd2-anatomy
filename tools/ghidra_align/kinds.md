# 每個 kind 的條件

src/ 怎麼解析見 [`src_side.md`](src_side.md)。比對型別時，Ghidra 的 typedef 先展開。

## 比對項目：函式

全部遊戲函式都檢查 Ghidra 這一邊的項目；有 src/ 定義的再與 src/ 比對。

| kind | 條件 |
| --- | --- |
| `no-src` | src/ 沒有同名定義，也沒有記在 `no_src.tsv` |
| `src-ambiguous` | 同名定義的原型不同、不只一個定義有標頭，或呼叫慣例的關鍵字互相不同 |
| `src-unparsed` | src/ 的型別解不出，或參數沒有名稱 |
| `pragma-aux` | 函式的 `#pragma aux` 不只宣告 `modify` |
| `cc`／`varargs` | 呼叫慣例、可變參數與 src/ 不同 |
| `custom-storage` | Ghidra 用了 custom variable storage |
| `return-type`／`param-type` | 型別與 src/ 不同 |
| `param-count`／`param-name` | 參數數量、名稱與 src/ 不同 |
| `return-undefined`／`param-undefined` | Ghidra 的型別是 `undefined`，或是指向 `undefined`、沒有指向型別的指標 |
| `param-auto-name` | 參數名是 `param_N` 或來源為 DEFAULT |
| `proto-type` | src/ 的原型與定義的回傳型別、參數型別（含 enum 註解）或可變參數不同；參數名稱不比 |
| `enum-width` | 函式的定義或原型標註的 enum，在 src/ 中也標在另一種寬度的整數上（看函式的定義與原型、struct 與 union 的欄位、全域，不看函式內的區域變數） |
| `header-missing` | src/ 定義沒有以自己名稱開頭的標頭；幾個函式共用一段註解時，它開頭寫的那個函式才算有標頭 |
| `hungarian-name` | src/ 定義的程式碼或 Ghidra 的區域變數使用帶型別前綴的名稱（`pBuf`、`dwCount`） |
| `plate` | plate 不等於標頭，也不等於「標頭、空一行、`Callers:`、每個 Ghidra 呼叫者一行（兩個空白開頭、依名稱排序）」；行尾空白與結尾空行不計，報告列出第一個不同的行 |
| `register-live-in` | 反編譯結果有 `in_<暫存器>`／`unaff_<暫存器>`：讀了沒有宣告成參數的暫存器 |
| `stack-live-in` | 反編譯結果有 `in_stack_`：讀了宣告的參數以外的堆疊位置 |
| `local-auto` | 反編譯結果中名稱沒有提交到資料庫的區域變數（`iVar1`、`extraout_EAX`、由參數名衍生的 `x_00` 等） |
| `db-local-auto` | 資料庫中來源為 DEFAULT 的區域變數（如 `local_14`） |
| `decompile-error` | 反編譯失敗 |
| `flow-override` | 函式本體內有 flow override，卻沒有記在 `flow_overrides.tsv` |
| `error-bookmark` | 程式中有 Error 類型的 bookmark；不在函式內的名稱列成 `-`，`--only` 只報清單內函式的 |

Ghidra 的簽章和 src/ 的定義比，原型由 `proto-type` 對定義比；只有呼叫慣例會連原型上的關鍵字一起看。`register-live-in`、`stack-live-in` 與 `local-auto` 都只看名稱沒有提交到資料庫的變數。

條件式跳躍上的 `CALL_RETURN`（條件式尾呼叫）在 Ghidra 中沒有呼叫參考，所以那個函式不會出現在目標的 `Callers:` 清單。

## 比對項目：型別、常數與全域

src/ 定義的每個 struct、union、enum 以名稱找 Ghidra 中任何 category 的同名型別（loader 建立的 `/_le` 除外）。`/fd2` 以外沒有 src/ 對應的 Ghidra 型別不單獨點名；遊戲的全域、欄位或簽章用到它們時，在該處報型別差異。

| kind | 條件 |
| --- | --- |
| `src-ambiguous` | 同名型別的定義不同、同名檔案都定義型別、同一個 enum 常數名定義在不只一個 enum，或全域的宣告與定義型別不同 |
| `src-unparsed` | 版面不計算、enum 成員的值算不出，或全域的型別解不出 |
| `type-missing`／`type-duplicate` | Ghidra 沒有同名型別、有不只一個（比對時優先取預期 category 的那一個） |
| `type-category`／`type-kind` | 不在預期的 category；struct、union、enum 的種類不同 |
| `struct-size` | 大小不同 |
| `field-missing`／`field-extra` | 依位移（union 依順序）對應不到的 src/ 欄位、Ghidra 欄位；Ghidra 只看已定義的欄位 |
| `field-name`／`field-type` | 欄位名不同（Ghidra 沒有欄位名也算）；欄位型別或長度不同 |
| `enum-member-missing`／`enum-member-extra` | src/ 有而 Ghidra 沒有、Ghidra 有而 src/ 沒有的成員 |
| `enum-value` | 成員值在 Ghidra enum 的大小下不同（1 byte 的 enum，-1 與 255 相同） |
| `typedef-type` | `/fd2` 下的 Ghidra typedef 展開後與 src/ 同名 typedef 不同；函式型別（function definition、指向函式的 typedef）只比名稱與 category |
| `ghidra-only-type` | `/fd2` 下的 Ghidra 型別在 src/ 沒有同名的對應 |
| `enum-undefined` | `/* enum X */` 註解指名的 X 不是 src/ 的 enum |
| `enum-width` | src/ 把同一個 enum 標在不只一種寬度的整數上（每個 enum 一筆，列出各寬度的筆數與最多 3 個位置） |
| `stale-name` | `src/include/` 的 header 註解提到的 `fd2_…`、`data_fd2_…` 名稱已不存在於 src/ 的程式碼與 `tests/` 最上層的檔案；以 `_` 結尾、後面接 `*` 或 `<`、以 `_NNN` 結尾的樣式寫法不算 |
| `define-int` | 值是整數常數的 object-like `#define`；依 ADR 0002 應寫成 enum 常數。`data_fd2_` 別名不算 |
| `global-no-src`／`global-no-ghidra` | Ghidra 有標籤而 src/ 沒有同名全域，也沒有處置為「對應」的紀錄；src/ 有而 Ghidra 沒有；src/ 以 `#define` 寫成別名的名稱不比 |
| `global-duplicate` | Ghidra 有不只一個同名標籤 |
| `global-undefined`／`global-mid-data` | 標籤處沒有已定義的資料；標籤不在最上層資料的開頭 |
| `global-type` | 標籤處資料的型別與 src/ 不同；Ghidra 的 `string` 型別不等於 `char[N]` |

有些標籤的資料在 src/ 有別的寫法（例如函式中區域陣列的初值、字面值），所以沒有同名全域。判斷者把它們記在 `rebuild_info/records/data/`，在「Ghidra 標籤」表中的處置是「對應」；位址與名稱都與那一列相同的標籤不報 `global-no-src`，只在執行時印出個數。改了名、換了位址、沒有紀錄或處置是別種的標籤照樣列出。紀錄本身由 [`tools/data_rollcall/`](../data_rollcall/_index.md) 點名。

## 比對項目：資料的註解

報告的 `scope` 是 `data`。規則見 `rebuild_info/src_conventions.md`「資料的註解」。函式入口以外的每則註解都檢查用詞；其他項目只檢查不在指令上的位址。loader 的 fixup 註解不算。

| kind | 條件 |
| --- | --- |
| `global-header` | src/ 的 `data_fd2_` 全域定義沒有標頭，或標頭第一行不是「`<名稱> @ 0x<位址>`」 |
| `comment-missing` | src/ 有定義的全域在 Ghidra 沒有 PLATE |
| `comment-differs` | src/ 有定義的全域，PLATE 不等於標頭（行尾空白與結尾空行不計） |
| `comment-title` | PLATE 的第一行不是「`<標籤> @ 0x<位址>`」，或位址不對 |
| `comment-kind` | 資料位址上有 PLATE 以外的註解 |
| `comment-not-at-start`／`comment-no-label` | 註解不在最上層資料的開頭；資料沒有標籤卻有註解 |
| `comment-not-wanted` | 字串字面值或對齊空白有 PLATE；依標籤名判斷：`data_` 開頭且含 `string_`，或 `data_align_` 開頭，而且 src/ 沒有同名全域的定義 |
| `comment-process-word` | 含分析與產出流程的字樣（`ghidra_align.py` 的 `PROCESS_WORDS`） |
| `comment-hungarian` | 含帶型別前綴的名稱，而它不是 Ghidra 或 src/ 的識別字 |
| `comment-stale-name` | 提到的 `fd2_`、`crt_`、`data_<類別>_` 名稱在 Ghidra 與 src/ 都不存在；以 `_` 結尾、後面接 `*` 或 `<` 的樣式寫法不算 |
