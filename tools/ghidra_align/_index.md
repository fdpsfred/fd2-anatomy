# ghidra_align — Ghidra 對齊比對（函式層級）

機械比對 Ghidra 的每個遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`）與 src/：簽章、呼叫慣例、plate、區域變數名稱、未宣告的輸入、flow override。名稱、型別與標頭以 src/ 為準，Ghidra 跟隨；腳本只比對與點名，不做任何決定，也不改 Ghidra 或 src/。

| 檔案 | 內容 |
| --- | --- |
| `AlignFacts.java` | Ghidra script：列出每個遊戲函式的呼叫慣例、簽章、參數、資料庫中的區域變數、反編譯結果中出現的變數名稱與是否已提交、plate、呼叫者、flow override，以及全部指令起點；只讀不改 |
| `ghidra_align.py` | 執行上述 script、解析 src/ 的函式定義與標頭、讀 `rebuild_info/records/ghidra/` 的判斷者紀錄、比對並寫出 `report.tsv`；有任何差異或紀錄錯誤就以 exit 1 結束 |
| `test_ghidra_align.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/ghidra_align/ghidra_align.py                 # 全部遊戲函式，輸出到 workspace/ghidra_align/
python tools/ghidra_align/ghidra_align.py --list          # 另外印出每一筆差異
python tools/ghidra_align/ghidra_align.py --only A,B      # 只比對列出的函式
python tools/ghidra_align/ghidra_align.py --out DIR       # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再讓 Ghidra 重新收集，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string；回應的 `Program:` 行不是 FD2.LE、或 script 沒有完成，都拋例外。
- `--only` 的部分執行不檢查清單外函式的紀錄是否過期；清單中有不是遊戲函式的名稱就拋例外。
- 報告印出每種差異的筆數與函式數；`report.tsv` 每筆差異一列：`func entry kind detail`。

## src/ 這一邊

- **函式定義**：掃描 `src/` 全部 `.c`、`.h` 的最上層，`<宣告>名稱(參數) {` 就是定義；`#if` 的各分支都會讀到，同名的多個定義（例如組語版與可攜 C 版）必須原型完全相同，否則報 `src-ambiguous`。src/ 有定義而 Ghidra 沒有同名遊戲函式的只列在報告裡，不算差異。
- **型別**：展開 src/ 中全部 `typedef`，基本型別依 Watcom 32 位元的大小與號性換成描述（`uint32` → `u4`、`char` → `char:1`、`int` → `s4`），指標與陣列參數都是指標；`typedef struct {…} X` 是 `struct:X`，`typedef struct tag {…} X` 之後寫的 `struct tag` 也是 `struct:X`。解不出的型別（不在 src/ 的 typedef、函式指標參數、同名而不同的 typedef）報 `src-unparsed`，該項不再比型別。
- **enum 註解**（ADR 0002）：宣告中的 `/* enum X */` 標在最底層的整數上；Ghidra 的「大小 N 的 enum X」對應 src/ 的「N byte 整數加上 `/* enum X */`」，號性不比；任一邊有 enum 而另一邊沒有、名稱或大小不同，都是型別差異。
- **呼叫慣例**：定義或任何一個原型（例如 `protos.h` 的宣告）有 `__cdecl`／`__watcall`／`__stdcall` 等關鍵字就用它，兩處的關鍵字不同報 `src-ambiguous`；沒有就依 `tools/fd2_build/build_fd2.py` 編譯旗標中的 `-3s`（stack-based，Ghidra 的 `__cdecl`）或 `-3r`（`__watcall`）。只帶 `modify [...]` 的 `#pragma aux`（ADR 0001 宣告改寫集合的寫法）不改變呼叫慣例；帶其他子句（`parm`、`value`、內嵌程式碼、別名）或繼承別的慣例（`#pragma aux (<慣例>) <函式>`）時無法判定，報 `pragma-aux`；pragma 內的 `/* */` 註解不影響判定。
- **標頭**：上一個定義結束到這個定義之間，最後一個內文以函式名稱開頭的區塊註解；內文是去掉 `/*`、`*/`，每行去掉開頭的 `*` 與其後一個空白、去掉行尾空白，再去掉開頭與結尾空的或只有 `-`、`=` 的行。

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
| `param-count`／`param-name` | 參數數量、名稱與 src/ 不同 |
| `return-undefined`／`param-undefined` | Ghidra 的型別是 `undefined`（含指向 `undefined` 的指標，以及沒有指向型別的 `pointer`） |
| `param-auto-name` | 參數名是 `param_N` 或來源為 DEFAULT |
| `header-missing` | src/ 定義沒有標頭 |
| `plate` | plate 不等於標頭，也不等於「標頭、空一行、`Callers:`、每個 Ghidra 呼叫者一行（兩個空白開頭、依名稱排序）」；比對前兩邊都去掉行尾空白與結尾空行，報告列出第一個不同的行 |
| `register-live-in` | 反編譯結果有 `in_<暫存器>`／`unaff_<暫存器>`：讀了沒有宣告成參數的暫存器（漏建的 register 參數） |
| `stack-live-in` | 反編譯結果有 `in_stack_`：讀了宣告的參數以外的堆疊位置 |
| `local-auto` | 反編譯結果中名稱沒有提交到資料庫的區域變數（`iVar1`、`extraout_EAX`、由參數名衍生的 `x_00` 等都是自動名稱） |
| `db-local-auto` | 資料庫中來源為 DEFAULT 的區域變數（如 `local_14`） |
| `decompile-error` | 反編譯失敗 |
| `flow-override` | 函式本體內有 flow override，卻沒有記在 `flow_overrides.tsv` |
| `error-bookmark` | 程式中有 Error 類型的 bookmark（不在函式內的列成 `-`；`--only` 只報清單內函式的） |

`main` 是遊戲函式中唯一不以 `fd2_` 開頭的，一樣比對。

## 判斷者紀錄

放在 `rebuild_info/records/ghidra/`，格式與點名規則見該資料夾的 `_index.md`。紀錄有下列情形之一即是紀錄錯誤：缺檔、表頭不對、欄數不對、有空欄、判斷者是 `script`、依據不是指令起點或範圍遞減（依據的寫法與 `tools/rollcall/` 相同）、重複；`flow_overrides.tsv` 的指令上已沒有 override、所在函式或 override 種類與紀錄不同；`no_src.tsv` 的函式不是 Ghidra 的遊戲函式，或 src/ 有它的定義。

## 輸出（`workspace/ghidra_align/`）

`AlignFacts.java` 的輸出全部是 UTF-8、LF、tab 分隔，第一行是欄名，文字欄的 `\`、tab、換行跳脫成 `\\`、`\t`、`\n`、`\r`；各檔欄位與型別描述的寫法寫在 script 開頭。同一個 Ghidra 狀態重複執行逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `functions.tsv`、`params.tsv`、`locals.tsv` | 簽章、參數、資料庫中的區域變數 |
| `decomp.tsv` | 反編譯結果中出現的每個變數名稱（不含全域與常數）與名稱是否已提交，或反編譯錯誤 |
| `plates.tsv`、`callers.tsv`、`overrides.tsv` | plate、每個呼叫參考、flow override |
| `instructions.txt` | 程式中每個指令起點，用來檢查紀錄的依據 |
| `error_bookmarks.tsv` | 程式中每個 Error 類型的 bookmark 與所在函式 |
| `report.tsv` | 差異清單 |

## 測試

```
python tools/ghidra_align/test_ghidra_align.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/ghidra_align/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態收集兩次逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行。
- 收集到的遊戲函式、入口、呼叫慣例、參數名、可變參數、plate、Error bookmark 與 `ghidra_snapshot/` 的快照逐一相同；flow override 與呼叫參考的位址都是指令起點，`CALL_RETURN` 的 `JMP` 指向函式入口時有對應的呼叫參考；部分收集與完整收集的同一函式事實相同；內建型別（`byte`、`uchar`、`schar`、`char`、`bool`、`undefined4`、指標、沒有指向型別的 `pointer`、typedef、陣列等）的描述逐一符合規則。
- src/ 的定義與另一套獨立的正規式掃描逐名逐數相同；標頭第一行寫有 `@ 0x<位址>` 的都等於 Ghidra 同名函式的入口；預設呼叫慣例來自建置旗標 `-3s`。
- 真實報告沒有紀錄錯誤、只用已定義的 kind、`no-src` 的函式就是 Ghidra 有而獨立掃描沒有的、`flow-override` 筆數等於收集到的 override 數。
- 在真實事實的複本上把 `fd2_tick_status_effects_and_show_messages` 改成完全對齊（模擬的 Ghidra 修改）後零差異；再逐項注入：plate 不同、缺 plate、附正確與錯誤的呼叫者清單、呼叫慣例、custom storage、可變參數、回傳型別與 `undefined`、Ghidra 端 typedef 不影響、參數名、`param_N`、參數型別與 `undefined`、參數數量、自動名稱與衍生名稱、已提交的名稱、register 與堆疊輸入、資料庫的預設名稱、反編譯錯誤、沒有理由與有理由的 override、Error bookmark（部分執行只報清單內的）；src/ 複本上的缺定義、`no_src.tsv` 紀錄、沒有標頭、enum 註解（Ghidra 為整數、同名同大小的 enum、大小不同、名稱不同）、Ghidra 有 enum 而 src/ 沒有註解、只帶 `modify`（含註解）、帶 `parm`、繼承別的慣例的 `#pragma aux`、定義與原型上的呼叫慣例關鍵字與兩處不同、兩份定義原型不同與相同、解不出的型別；以及每一種紀錄錯誤、CRLF 換行的紀錄檔、部分執行時不檢查清單外的紀錄。每種都只出現預期的 kind 或紀錄錯誤。
- C 解析在小檔案上：各種型別與 typedef 鏈、`void` 參數、可變參數、沒有名稱的參數、函式指標參數、enum 註解、標頭的辨認與內文規則（雙實作只有第一份有標頭、不跨越上一個定義、名稱要完全相同）、函式本體之後的 typedef、不是定義的大括號、呼叫慣例關鍵字、原型的呼叫慣例、`struct tag` 對應 typedef 名、同名不同的 typedef、`#pragma aux` 子句判定與型別比對規則。
