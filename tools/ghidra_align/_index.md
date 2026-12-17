# ghidra_align — Ghidra 對齊比對

機械比對 Ghidra 與 src/ 的兩個層級：每個遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`）的簽章、呼叫慣例、plate、區域變數名稱、未宣告的輸入、flow override；以及 struct、union、enum、整數常數與 `data_fd2_` 全域的名稱、欄位、型別與 category（寫法規則見 [`rebuild_info/src_conventions.md`](../../rebuild_info/src_conventions.md)、[ADR 0002](../../docs/adr/0002-enum-names-fixed-width-storage.md)）。名稱、型別與標頭以 src/ 為準，Ghidra 跟隨；腳本只比對與點名，不做任何決定，也不改 Ghidra 或 src/。

| 檔案 | 內容 |
| --- | --- |
| `AlignFacts.java` | Ghidra script：列出每個遊戲函式的呼叫慣例、簽章、參數、資料庫中的區域變數、反編譯結果中出現的變數名稱與是否已提交、plate、呼叫者、flow override，全部指令起點，程式的資料型別（struct、union、enum、typedef、function definition，不含 `/_le`）與其欄位、enum 值，以及每個 `data_fd2_` 標籤與該處的資料；只讀不改 |
| `ghidra_align.py` | 執行上述 script、解析 src/ 的函式定義與標頭、型別、常數與全域、讀 `rebuild_info/records/ghidra/` 的判斷者紀錄、比對並寫出 `report.tsv`；有任何差異或紀錄錯誤就以 exit 1 結束 |
| `test_ghidra_align.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/ghidra_align/ghidra_align.py                 # 全部遊戲函式，輸出到 workspace/ghidra_align/
python tools/ghidra_align/ghidra_align.py --list          # 另外印出每一筆差異
python tools/ghidra_align/ghidra_align.py --only A,B      # 只比對列出的函式
python tools/ghidra_align/ghidra_align.py --out DIR       # 輸出到 workspace/ 底下的其他目錄
python tools/ghidra_align/ghidra_align.py --src-only [--only A,B]   # 只做不需要 Ghidra 的檢查
```

- 每次執行先清空輸出目錄，再讓 Ghidra 重新收集，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、或 script 沒有完成，都拋例外。
- `--src-only` 只讀 src/，不連 Ghidra、不寫輸出目錄：列出 `proto-type`、`enum-width`，以及函式的標頭不是正好一份的 `header-missing`（沒有）與 `src-ambiguous`（不只一份）與帶型別前綴的名稱 `hungarian-name`（每筆一行，最後一行是筆數；有差異結束碼 1）。加 `--only` 時只看清單中的函式（src/ 沒有定義的名稱沒有東西可比），不加時另列型別層級的 `enum-width` 與 `stale-name`。第 3 階段的送件以它檢查單位改寫的函式。
- `--only` 的部分執行只比對清單中的函式，不比對型別、常數與全域，也不檢查清單外函式的紀錄是否過期；清單中有不是遊戲函式的名稱就拋例外。型別與全域的事實不論函式清單都完整收集。
- 報告分兩段印出每種差異的筆數：函式層級（筆數與函式數）、型別常數與全域（筆數與名稱數）。`report.tsv` 每筆差異一列：`scope name where kind detail`，`scope` 是 `func`、`type`（型別、enum、常數）或 `global`；`where` 是函式入口、標籤位址、src/ 的 `檔案:行` 或 Ghidra 型別路徑。

## src/ 這一邊

- **函式定義**：掃描 `src/` 全部 `.c`、`.h` 的最上層，`<宣告>名稱(參數) {` 就是定義；`#if` 的各分支都會讀到，同名的多個定義（例如組語版與可攜 C 版）必須原型完全相同，否則報 `src-ambiguous`。src/ 有定義而 Ghidra 沒有同名遊戲函式的只列在報告裡，不算差異。
- **型別**：展開 src/ 中全部 `typedef`，基本型別依 Watcom 32 位元的大小與號性換成描述（`uint32` → `u4`、`char` → `char:1`、`int` → `s4`），指標與陣列參數都是指標；`typedef struct {…} X` 是 `struct:X`，`typedef struct tag {…} X` 之後寫的 `struct tag` 也是 `struct:X`。解不出的型別（不在 src/ 的 typedef、函式指標參數、同名而不同的 typedef）報 `src-unparsed`，該項不再比型別。
- **enum 註解**（ADR 0002）：宣告中的 `/* enum X */` 標在最底層的整數上；Ghidra 的「大小 N 的 enum X」對應 src/ 的「N byte 整數加上 `/* enum X */`」，號性不比；任一邊有 enum 而另一邊沒有、名稱或大小不同，都是型別差異。
- **呼叫慣例**：定義或任何一個原型（例如子系統 header 的宣告）有 `__cdecl`／`__watcall`／`__stdcall` 等關鍵字就用它，兩處的關鍵字不同報 `src-ambiguous`；沒有就依 `tools/fd2_build/build_fd2.py` 編譯旗標中的 `-3s`（stack-based，Ghidra 的 `__cdecl`）或 `-3r`（`__watcall`）。只帶 `modify [...]` 的 `#pragma aux`（ADR 0001 宣告改寫集合的寫法）不改變呼叫慣例；帶其他子句（`parm`、`value`、內嵌程式碼、別名）或繼承別的慣例（`#pragma aux (<慣例>) <函式>`）時無法判定，報 `pragma-aux`；pragma 內的 `/* */` 註解不影響判定。
- **型別、全域與常數**：見下一節。
- **標頭**：上一個定義結束到這個定義之間，最後一個內文以函式名稱開頭的區塊註解；內文是去掉 `/*`、`*/`，每行去掉開頭的 `*` 與其後一個空白、去掉行尾空白，再去掉開頭與結尾空的或只有 `-`、`=` 的行。

## src/ 這一邊：型別、常數與全域

掃描 `src/` 全部 `.c`、`.h` 的最上層宣告（函式本體內的宣告不看），`#if` 的各分支都會讀到。有一份定義沒有本體的 object-like 巨集（include guard，以及 `src/include/fd2.h` 的 `FD2_EXTERN_C_BEGIN`、`FD2_EXTERN_C_END`）以 C 的讀法是空的，出現在宣告中時略過。

- **型別**：`typedef struct|union|enum [tag] {…} 名稱;` 以 typedef 名稱、沒有 typedef 的 `struct|union|enum tag {…}` 以 tag 為型別名稱。同名的多個定義內容必須相同，否則報 `src-ambiguous`。
- **category**：Ghidra category 與定義型別的檔案一對一，名稱取檔名主幹：共用 header `src/include/common.h` 的型別要在 `/fd2/common`，子系統 header `battle.h`（不論放在哪個資料夾）的型別要在 `/fd2/battle`。不同位置的同名檔案都定義型別時，兩者會對到同一個 category，報 `src-ambiguous`。
- **版面**：只計算定義在 `#pragma pack(1)` 之下的 struct 與 union：欄位依宣告順序緊接排列，union 的大小是最大欄位。每個檔案從 `tools/fd2_build/build_fd2.py` 建置旗標的 `-zp<n>` 開始，追蹤 `#pragma pack(n)`、`pack()`、`pack(push[, n])`、`pack(pop)`；不追蹤 include。其他 packing 下的版面、bitfield、欄位內的巢狀型別定義、大小未知的欄位（src/ 沒有定義的型別、指向這種型別的指標、`enum X` 型別的欄位）都不計算，報 `src-unparsed`。
- **宣告**：解析一般的 C declarator（指標、陣列、括號、函式指標與其參數），一行多個 declarator 共用型別；陣列大小是常數運算式，沒寫大小的陣列由初始值的元素數或字串長度（含結尾 0）決定。函式指標的型別是 `fn(<回傳>;<參數>,…[,...])`。
- **enum 註解**：struct 欄位與全域的 `/* enum X */` 寫在宣告之內，或寫在分號之後的同一行（例如 `uint8 team; /* enum team */`）；前一行的註解不算。註解標在最底層的整數上，經過指標與陣列（`uint8 x[4]; /* enum e */` 是 `arr(u1{e},4)`）。
- **全域**：最上層、不是 typedef、函式原型或函式定義的宣告中，名稱以 `data_fd2_` 開頭的每個 declarator；`extern` 宣告與定義的型別必須相同（沒寫大小的 `extern x[]` 取定義的大小），否則報 `src-ambiguous`。名稱以 `data_fd2_` 開頭的 object-like 巨集（例如 `#define data_fd2_input_key_input_mode (data_fd2_input_int16_regs.h.ah)`）是全域的別名，兩個方向都不比對。
- **常數運算式**：整數字面值（16、8、10 進位與 `u`／`l` 字尾）、字元常數、enum 常數、object-like 巨集（定義多次而值不同的不算常數）、轉型成整數型別、`sizeof(型別)`、`offsetof(型別, 欄位)`、一元、二元與 `?:` 運算子；以任意精度計算，除法向零截斷，plain `char` 是無號（Watcom 沒有 `-j`）。enum 沒寫值的成員是前一個加 1。enum 成員逐個求值與快取（值只取決於自己的運算式與前一個成員），所以結果與求值的先後順序無關；互相引用成圈的成員算不出值。

## 比對項目

全部遊戲函式都檢查 Ghidra 這一邊的項目；有 src/ 定義的再與 src/ 比對；沒有 src/ 定義的必須記在 `no_src.tsv`。

| kind | 條件 |
| --- | --- |
| `no-src` | Ghidra 有這個遊戲函式，src/ 沒有同名定義，也沒有記在 `no_src.tsv` |
| `src-ambiguous` | 同名定義的原型不同，或不只一個定義有標頭 |
| `src-unparsed` | src/ 的型別解不出，或參數沒有名稱 |
| `pragma-aux` | 函式的 `#pragma aux` 不只宣告 `modify` |
| `cc` | 呼叫慣例與 src/ 不同 |
| `custom-storage` | Ghidra 用了 custom variable storage |
| `varargs` | 可變參數與 src/ 不同 |
| `return-type`／`param-type` | 型別與 src/ 不同（Ghidra 的 typedef 先展開） |
| `proto-type` | 原型的回傳型別、參數型別（含 `/* enum X */`）或可變參數與定義不同（只讀 src/；參數名稱不比。Ghidra 只和定義比，所以原型另外對定義比） |
| `enum-width` | 函式的定義或原型把 `/* enum X */` 標在某個寬度的整數上，而 src/ 別處把同一個 enum 標在另一種寬度上（只讀 src/；`src_conventions.md`「一個 enum 只註明在一種寬度上」）。寬度取自遊戲函式的定義與原型、struct 與 union 的欄位、全域 |
| `param-count`／`param-name` | 參數數量、名稱與 src/ 不同 |
| `return-undefined`／`param-undefined` | Ghidra 的型別是 `undefined`（含指向 `undefined` 的指標，以及沒有指向型別的 `pointer`） |
| `param-auto-name` | 參數名是 `param_N` 或來源為 DEFAULT |
| `header-missing` | src/ 定義沒有標頭（以函式名稱開頭的註解；幾個函式共用的一段註解不是其中任何一個的標頭） |
| `hungarian-name` | src/ 定義的程式碼（含參數，不含註解與字串）或 Ghidra 的區域變數使用帶型別前綴的名稱（`pBuf`、`dwCount`），`src_conventions.md` 不允許 |
| `plate` | plate 不等於標頭，也不等於「標頭、空一行、`Callers:`、每個 Ghidra 呼叫者一行（兩個空白開頭、依名稱排序）」；比對前兩邊都去掉行尾空白與結尾空行，報告列出第一個不同的行 |
| `register-live-in` | 反編譯結果有 `in_<暫存器>`／`unaff_<暫存器>`：讀了沒有宣告成參數的暫存器（漏建的 register 參數） |
| `stack-live-in` | 反編譯結果有 `in_stack_`：讀了宣告的參數以外的堆疊位置 |
| `local-auto` | 反編譯結果中名稱沒有提交到資料庫的區域變數（`iVar1`、`extraout_EAX`、由參數名衍生的 `x_00` 等都是自動名稱） |
| `db-local-auto` | 資料庫中來源為 DEFAULT 的區域變數（如 `local_14`） |
| `decompile-error` | 反編譯失敗 |
| `flow-override` | 函式本體內有 flow override，卻沒有記在 `flow_overrides.tsv` |
| `error-bookmark` | 程式中有 Error 類型的 bookmark（不在函式內的列成 `-`；`--only` 只報清單內函式的） |

`main` 是遊戲函式中唯一不以 `fd2_` 開頭的，一樣比對。

### 型別、常數與全域

src/ 定義的每個 struct、union、enum 以名稱找 Ghidra 中任何 category 的同名型別（任何種類）。src/ 沒有定義、來自編譯器標頭的型別（例如 `<i86.h>` 的 `union REGS`）只在用到它的欄位、全域與參數的型別描述中比名稱。`/fd2` 以外沒有 src/ 對應的 Ghidra 型別（LE loader、CRT 的型別，以及舊命名的遊戲型別）不單獨點名：遊戲的全域、欄位與函式簽章若用到它們，會在該處報型別差異。型別描述的比對規則與函式層級相同（Ghidra 的 typedef 先展開、enum 註解對應指定大小的 enum），另外陣列比元素數、函式指標比回傳、每個參數與可變參數。

| kind | 條件 |
| --- | --- |
| `src-ambiguous` | 同名型別的定義不同、同名檔案都定義型別、同一個 enum 常數名定義在不只一個 enum（該常數不再當常數使用），或全域的宣告與定義型別不同 |
| `src-unparsed` | 版面不計算（見上節）、enum 成員的值算不出，或全域的型別解不出；型別的這兩項不論 Ghidra 有沒有這個型別都報 |
| `type-missing` | Ghidra 沒有同名型別 |
| `type-duplicate` | Ghidra 有不只一個同名型別（含不同 category、不同種類）；比對時優先取預期 category 的那一個 |
| `type-category` | 型別不在預期的 category |
| `type-kind` | struct、union、enum 的種類不同 |
| `struct-size` | 大小不同 |
| `field-missing`／`field-extra` | 依位移（union 依順序）對應不到的 src/ 欄位與 Ghidra 欄位（Ghidra 只看已定義的欄位） |
| `field-name` | 欄位名不同（Ghidra 沒有欄位名也算） |
| `field-type` | 欄位型別或長度不同 |
| `enum-member-missing`／`enum-member-extra` | src/ 有而 Ghidra 沒有、Ghidra 有而 src/ 沒有的成員 |
| `enum-value` | 成員值在 Ghidra enum 的大小下不同（例如 1 byte 的 enum，-1 與 255 相同） |
| `typedef-type` | `/fd2` 下的 Ghidra typedef 展開後與 src/ 同名 typedef 不同（function definition 只比名稱與 category） |
| `ghidra-only-type` | `/fd2` 下的 Ghidra struct、union、enum 在 src/ 沒有同名的型別，或 typedef、function definition 在 src/ 沒有同名的 typedef |
| `enum-undefined` | `/* enum X */` 註解（任何位置，含函式參數）指名的 X 不是 src/ 的 enum |
| `enum-width` | src/ 把同一個 enum 標在不只一種寬度的整數上（每個 enum 一筆，列出各寬度的筆數與位置） |
| `stale-name` | `src/include/` 的 header 註解中的遊戲識別字（`fd2_…`、`data_fd2_…`）不是 src/ 程式碼中的任何識別字（也不在 `tests/` 最上層 `.c`、`.h`、`.py` 的文字中）：改名後留在註解的舊名。header 不屬於任何函式，逐函式改寫不會經過它。寫成樣式的名稱不算（以 `_` 結尾、後面接 `*` 或 `<`、以 `_NNN` 結尾）；只讀 src/ |
| `define-int` | 值是整數常數運算式的 object-like `#define`（ADR 0002：整數常數寫成 enum 常數，才有 Ghidra 的對應）；不帶本體的、帶參數的、`data_fd2_` 別名不算 |
| `global-no-src`／`global-no-ghidra` | Ghidra 有 `data_fd2_` 標籤而 src/ 沒有同名全域、src/ 有而 Ghidra 沒有 |
| `global-duplicate` | Ghidra 有不只一個同名標籤 |
| `global-undefined` | 標籤處沒有已定義的資料 |
| `global-mid-data` | 標籤不在最上層資料的開頭（在某個欄位或陣列元素的開頭，或在資料中段） |
| `global-type` | 標籤處資料的型別與 src/ 不同；Ghidra 的 `string` 型別不等於 `char[N]` |

## 判斷者紀錄

放在 `rebuild_info/records/ghidra/`，格式與點名規則見該資料夾的 `_index.md`。紀錄有下列情形之一即是紀錄錯誤：缺檔、表頭不對、欄數不對、有空欄、判斷者是 `script`、依據不是指令起點或範圍遞減（依據的寫法與 `tools/rollcall/` 相同）、重複；`flow_overrides.tsv` 的指令上已沒有 override、所在函式或 override 種類與紀錄不同；`no_src.tsv` 的函式不是 Ghidra 的遊戲函式，或 src/ 有它的定義。

## 輸出（`workspace/ghidra_align/`）

`AlignFacts.java` 的輸出全部是 UTF-8、LF、tab 分隔，第一行是欄名，文字欄的 `\`、tab、換行跳脫成 `\\`、`\t`、`\n`、`\r`；各檔欄位與型別描述的寫法寫在 script 開頭。同一個 Ghidra 狀態重複執行逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `functions.tsv`、`params.tsv`、`locals.tsv` | 簽章、參數、資料庫中的區域變數 |
| `decomp.tsv` | 反編譯結果中出現的每個變數名稱與名稱是否已提交，或反編譯錯誤；不含全域與常數，反編譯器自己組出、印成常數的 token（例如 `builtin_strncpy` 的字串引數）也算常數 |
| `plates.tsv`、`callers.tsv`、`overrides.tsv` | plate、每個呼叫參考、flow override |
| `instructions.txt` | 程式中每個指令起點，用來檢查紀錄的依據 |
| `error_bookmarks.tsv` | 程式中每個 Error 類型的 bookmark 與所在函式 |
| `types.tsv`、`fields.tsv`、`enum_values.tsv` | 程式的 struct、union、enum、typedef、function definition（不含 `/_le`），已定義的欄位與 enum 值；最外層的 function definition 寫成簽章 `fn(…)` |
| `globals.tsv` | 每個 `data_fd2_` 標籤（不含 Ghidra 依參考推出的動態標籤）、是否 primary，以及標籤處的資料：最上層資料的開頭（`top`）、某個欄位或元素的開頭（`component`）、資料中段（`inside`）或沒有資料（`none`） |
| `report.tsv` | 差異清單 |

## 測試

```
python tools/ghidra_align/test_ghidra_align.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/ghidra_align/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態收集兩次逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行。
- 收集到的遊戲函式、入口、呼叫慣例、參數名、可變參數、plate、Error bookmark 與 `ghidra_snapshot/` 的快照逐一相同；flow override 與呼叫參考的位址都是指令起點，`CALL_RETURN` 的 `JMP` 指向函式入口時有對應的呼叫參考，條件式跳躍上的 `CALL_RETURN`（條件式尾呼叫）則沒有（Ghidra 只讓反編譯器依 override 呈現，流程型別與參考仍是條件式跳躍，所以那個函式不算目標的呼叫者）；部分收集與完整收集的同一函式事實相同；反編譯結果的每個變數名稱都是識別字（反編譯器印成常數的 token 不列）；內建型別（`byte`、`uchar`、`schar`、`char`、`bool`、`undefined4`、指標、沒有指向型別的 `pointer`、typedef、陣列等）的描述逐一符合規則。
- src/ 的定義與另一套獨立的正規式掃描逐名逐數相同；標頭第一行寫有 `@ 0x<位址>` 的都等於 Ghidra 同名函式的入口；預設呼叫慣例來自建置旗標 `-3s`。
- 真實報告沒有紀錄錯誤、只用已定義的 kind、`no-src` 的函式加上 `no_src.tsv` 記錄的函式就是 Ghidra 有而獨立掃描沒有的、`flow-override` 筆數等於收集到的 override 數減去 `flow_overrides.tsv` 記錄保留的。
- 在真實事實的複本上把 `fd2_tick_status_effects_and_show_messages` 改成完全對齊（模擬的 Ghidra 修改）後零差異；再逐項注入：plate 不同、缺 plate、附正確與錯誤的呼叫者清單、呼叫慣例、custom storage、可變參數、回傳型別與 `undefined`、Ghidra 端 typedef 不影響、參數名、`param_N`、參數型別與 `undefined`、參數數量、自動名稱與衍生名稱、已提交的名稱、register 與堆疊輸入、資料庫的預設名稱、反編譯錯誤、沒有理由與有理由的 override、Error bookmark（部分執行只報清單內的）；src/ 複本上的缺定義、`no_src.tsv` 紀錄、沒有標頭、enum 註解（Ghidra 為整數、同名同大小的 enum、大小不同、名稱不同）、Ghidra 有 enum 而 src/ 沒有註解、只帶 `modify`（含註解）、帶 `parm`、繼承別的慣例的 `#pragma aux`、定義與原型上的呼叫慣例關鍵字與兩處不同、兩份定義原型不同與相同、解不出的型別；以及每一種紀錄錯誤、CRLF 換行的紀錄檔、部分執行時不檢查清單外的紀錄。每種都只出現預期的 kind 或紀錄錯誤。
- 型別與全域的真實事實：Ghidra 的 struct、union 與 enum（路徑、大小、欄位位移長度名稱、enum 值）與 `ghidra_snapshot/data_types.txt` 逐一相同（快照中 `    # ` 開頭的行是型別的描述，不是 enum 成員；負的 enum 值以 Java `long` 的 64 位元二補數十六進位寫出）；`data_fd2_` 標籤的位址與 primary 與 `labels.txt` 相同，標籤處資料的狀態與長度與 `data.txt` 的範圍一致；src/ 的全域與獨立的正規式掃描相同；`src/include/` 全域宣告註解寫的位址都等於 Ghidra 同名標籤的位址；每個 struct 與 union（src/ 的型別清單也含 enum，enum 沒有版面）的欄位位移等於定義它的檔案中欄位註解的 `+位移`，標頭註解以「`<型別名>  (N bytes`」寫出大小時等於 N（同一段標頭可能也寫出別的型別的大小）；Ghidra 已有的同名 struct 與 union 的欄位位移與長度與 src/ 版面相同；預設 packing 等於建置旗標的 `-zp<n>`。真實報告只用已定義的 kind，`global-no-src`／`global-no-ghidra`／`type-missing` 等於獨立算出的集合；報 `define-int` 的都是另外掃描找到的 object-like `#define`，本體只由整數字面值、括號與 `+ - * << >> | & ~ ^` 組成的都以 Python 算出的值報出（ADR 0002 把整數常數寫成 enum 常數，這種 `#define` 不要求數量）。
- 在真實事實與 src/ 的複本上逐項注入：完全對齊的 struct 零差異；category、重複、缺少、種類、大小、少欄位、多欄位、欄位名與空名、欄位型別與長度、Ghidra typedef 不影響；header 拆分（型別從 `src/include/table.h` 移到 `src/include/spell.h`，category `/fd2/spell` 零差異、`/fd2/table` 報 category）；同名檔案；pack(1) 以外的版面與 bitfield；`/fd2` 下與 `/` 下的 Ghidra 獨有型別；Ghidra typedef 與 function definition；enum 對齊、同一個常數名在兩個 enum、成員缺少多出與值不同（含 1 byte 與 2 byte 下的 -1）、欄位為不同大小或名稱的 enum 與純整數、未定義的 enum 註解、enum 型別的全域；`define-int` 的各種本體；全域的型別（含 Ghidra typedef）、沒有資料、在資料中段、重複、src/ 沒有、Ghidra 沒有、別名巨集、`extern []` 與定義的大小、`extern` 與定義不同；部分執行沒有型別差異。enum 欄位的注入對象是執行時從 `runtime_char` 找出的、還沒有 enum 註明的 1 byte 整數欄位，enum 全域的注入對象是執行時找出的、在 header 以 `extern uint32` 宣告一次並在 `.c` 定義一次的全域，不寫死會隨設計進度改變的名稱。
- 只讀 src/ 的檢查在小檔案上：沒有標頭、只有一段不以自己名稱開頭的共用註解的函式報 `header-missing`，兩份定義都有標頭的報 `src-ambiguous`，只有一份有標頭的不報，`--src-only --only` 只列清單中的函式；原型的型別或 enum 註解與定義不同、可變參數不同時報 `proto-type`，參數名稱不同不報，部分執行只報清單中的函式；同一個 enum 標在 1 byte 欄位與 4 byte 參數時，定義與原型各報一筆 `enum-width`、型別層級一筆，只標在一種寬度的 enum（欄位與指標參數、全域與回傳值）不報，拿掉寬的註解後零差異。真實的 src/：沒有任何 enum 標在兩種寬度上，讀到的原型都屬於有定義的遊戲函式。`stale-name` 在自建的小 tree 上：header 的區塊註解與行註解中不存在的名稱各報一筆（行號是名稱所在的行），程式碼或 `#define` 中有的名稱、測試建置定義的名稱、樣式寫法、`.c` 檔註解中的名稱都不報；真實的 header 零筆。
- C 解析在小檔案上：沒有本體的巨集前後的宣告照常解析、有本體的巨集不略過；各種型別與 typedef 鏈、`void` 參數、可變參數、沒有名稱的參數、函式指標參數、enum 註解、標頭的辨認與內文規則（雙實作只有第一份有標頭、不跨越上一個定義、名稱要完全相同）、函式本體之後的 typedef、不是定義的大括號、呼叫慣例關鍵字、原型的呼叫慣例、`struct tag` 對應 typedef 名、同名不同的 typedef、`#pragma aux` 子句判定與型別比對規則（含陣列、簽章與 bitfield）；declarator（指標陣列、陣列指標、函式指標陣列與其參數、多個 declarator、初始值與字串決定的陣列大小、`struct tag {…} 變數`、`union REGS`）、enum 註解歸屬（同一行分號後、宣告之內、前一行不算）、pack(1) 與 push／pop 的版面（巢狀 struct 陣列、union）、無法計算的版面、enum 值（巨集、轉型、字元、`sizeof`、引用同一 enum 先前的成員、算不出的值；兩個 enum 互相引用對方的成員時，三種求值順序得到相同的值，互相引用成圈的成員算不出）、常數運算式（優先序、向零截斷、轉型、八進位、遞迴與多值巨集）、typedef 位置與 `#pragma pack` 的狀態。
