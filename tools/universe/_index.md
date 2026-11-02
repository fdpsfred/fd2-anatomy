# universe — 指令層全集列舉

列出第 1 階段判斷者要逐筆歸類的全部 key（全集），涵蓋全部遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`），並以運算元普查檢查全集沒有漏收。全集就是下方四種 key 的總和，每一筆都要有判斷者依 asm 證據做的歸類紀錄；腳本只列舉事實與做檢查，不做任何歸類。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `EnumerateUniverse.java` | Ghidra script：逐條遊戲函式指令，以 raw p-code 與運算元物件列出全集所需的事實（`raw.tsv`）與運算元普查（`operands.tsv`）|
| `universe.py` | 執行上述 script、由事實產生 key（`universe.tsv`）、做五項檢查並印出報告；任一檢查失敗就以 exit 1 結束 |
| `test_universe.py` | 對執行中的 Ghidra 實跑的測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/universe/universe.py            # 輸出到 workspace/universe/
python tools/universe/universe.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，再讓 Ghidra 重新列舉，不沿用暫存區任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外，避免打錯路徑時清掉別的目錄。
- `universe.py` 經 HTTP 呼叫 `run_ghidra_script`，目標程式放在 query string（放在 JSON body 會被忽略，腳本會在當下的 current program 上執行）；回應的 `Program:` 行不是 FD2.LE、或腳本沒有完成，都拋例外。
- 也可以從 Ghidra MCP 直接執行 `EnumerateUniverse.java`，唯一的參數是輸出目錄而且必填（腳本執行前會被複製到 `~/ghidra_scripts/`，無法從自己的位置找到 repo）；目前的 program 不是 FD2.LE 就在建立任何東西之前拋例外。

## key

| key | 種類（報告用的名稱） | 來源 |
| --- | --- | --- |
| `M:<指令位址>:<R\|W>` | 一般記憶體存取（`memory`） | 指令的 p-code `LOAD`／`STORE` 中指標不含堆疊基底者，以及直接位址讀寫（非流程目標的 ram varnode）；同一條指令同方向只有一個 key |
| `S:<指令位址>:<R\|W>` | 堆疊存取（`stack`） | 顯式的堆疊記憶體運算元：運算元自己的位址 varnode 被 `LOAD`／`STORE` 使用；讀改寫的運算元產生讀、寫兩個 key |
| `I:<指令位址>:<運算元索引>` | 立即數（`immediate`） | 非 dynamic 型態的 scalar 運算元 |
| `D:<指令位址>:<運算元索引>` | `LEA` 位移（`lea-displacement`）或堆疊 `LEA` 位移（`stack lea-displacement`） | 整條指令沒有任何記憶體存取時，dynamic 運算元裡的 scalar（位移與比例都算）；本程式中只有 `LEA` |

規則全部用指令層事實，不比對助記符：

- **堆疊基底**：位址運算的葉節點含 ESP，或在 EBP 框架函式中含 EBP。EBP 框架函式是含有「p-code 把 ESP 原樣 COPY 到 EBP」的指令（即 `MOV EBP,ESP`）的函式，該指令輸出成 `FRAME` 列。這個分界只代表指令上看得到的基底，不代表實際指向哪裡；經暫存器複製的堆疊指標歸為一般記憶體存取，實際歸屬由判斷者記錄。
- **運算元擁有的存取**：運算元 i 的位址是它自己的位址 p-code（`Instruction.getPcode(i)`）的輸出，沒有位址 p-code 時就是那個暫存器本身（`[ESP]`）。指令中的 `LOAD`／`STORE` 若以這個 varnode 為指標、且這個 varnode 在指令內沒有先被其他 op 改寫，就屬於運算元 i。一個運算元可以擁有多個 `LOAD`（例如 `INC [ESP]` 的 p-code 讀同一位址數次）。`PUSH`／`POP`／`CALL`／`RET` 隱含的堆疊存取用的是指令自己更新過的 ESP，不屬於任何運算元，所以沒有 `S:` key。
- 不屬於任何運算元的非堆疊存取只出現在字串指令（`MOVS`、`STOS`、`LODS` 的隱含 ESI／EDI），它們照樣是 `M:` key。
- 沒有顯式運算元的隱含常數（`INC`／`DEC` 的 1、字串指令的步進）不是運算元，不在全集。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | 同一個 key 不會由兩個不同的函式產生 |
| 2 | 運算元普查中每個帶 scalar 或位址的運算元都被 key 涵蓋：自己的 `I:`／`D:` key、它擁有的存取的 `M:`／`S:` key 加上它自己擁有的 `LOAD`／`STORE` 列（同一條指令同方向的 key 由別的列產生時也查得到漏列），或它的位址所對應的直接位址列的 `M:` key；唯一不算的是流程目標（Ghidra 運算元型態為 CODE，即 `CALL`／`JMP`／`Jcc` 的程式碼位址） |
| 3 | 每個堆疊 `LOAD`／`STORE` 不是屬於某個有同方向 `S:` 列的運算元，就是不屬於任何運算元、且指令本身會寫 ESP（隱含存取）；報告依助記符列出隱含存取 |
| 4 | 每個 `S:` 列都擁有至少一個同方向的堆疊 `LOAD`／`STORE`，且與普查一致（該運算元是堆疊運算元、擁有該方向）；每個被運算元擁有的存取，堆疊基底與該運算元相同 |
| 5 | 每個擁有存取的堆疊運算元，讀寫方向與 Ghidra 的運算元 reference type 相同（`R`＝`READ`、`W`＝`WRITE`、`RW`＝`READ_WRITE`） |
| 6 | 以 EBP 為基底（不含 ESP）的 dynamic 運算元，恰好在有 `FRAME` 列的函式中是堆疊運算元 |

## 輸出（`workspace/universe/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名。

| 檔案 | 內容 |
| --- | --- |
| `raw.tsv` | 事實列：`kind func entry instr ord mnem size regs consts is_stack text owner`；`kind` 為 `LOAD`／`STORE`／`ABSR`／`ABSW`／`FRAME`／`IMM`／`DISP`／`SLOAD`／`SSTORE`，各欄意義寫在 `EnumerateUniverse.java` 開頭；`owner` 只在 `LOAD`／`STORE` 列有值（擁有它的運算元索引，沒有就是 -1） |
| `operands.tsv` | 運算元普查，每個運算元一列（沒有運算元的指令一列，`opidx` 為 -1）：`func instr opidx mnem optype objs ldst ramvn absvn wesp mem stack reftype text` |
| `universe.tsv` | 全集，每個 key 一列：`key kind func entry instr text`，依函式位址、指令位址、p-code 順序排列 |

同一個 Ghidra 狀態重複執行，`raw.tsv` 與 `operands.tsv` 逐 byte 相同。

`IMM` 列的 `size` 來自運算元的 scalar：script 先取 `getOpObjects` 再取 `getScalar`，兩者位元長度不同就拋例外。在運算元物件還沒建好的指令物件上先呼叫 `getScalar`，對 imm8／imm16 運算元有時回傳 32 位元的 scalar（本程式實測 5645 個運算元中 253 個），`size` 會隨呼叫順序改變。

## 測試

```
python tools/universe/test_universe.py
```

需要 Ghidra 開著 FD2.LE。測試的輸出寫到 `workspace/universe/test/`，每次先清空，只讀自己剛寫入的資料：

- 同一狀態列舉兩次逐 byte 相同；檔案是 UTF-8、只有 LF、結尾有換行。
- 普查涵蓋的函式與 Ghidra 的函式清單中 `fd2_` 函式與 `main` 完全相同。
- 真實的列舉通過全部檢查；`I:`／`D:` key 數等於對應事實列數，`M:`／`S:` key 數等於（指令, 方向）的組數；`universe.tsv` 的 key 不重複且順序與產生順序相同。
- 在真實列舉的複本上注入 16 種錯誤，每種都被對應的檢查擋下：少了立即數、`LEA`、堆疊 `LEA`、堆疊運算元、運算元的記憶體存取、直接位址的事實列；運算元自己的存取列失去歸屬、但同指令同方向的 key 仍由別的列產生；函式失去 `FRAME` 列；流程目標失去 CODE 型態；隱含存取所在的指令不再寫 ESP；被擁有的堆疊存取變成無主；`S:` 列沒有對應的 p-code；`S:` 列與普查不一致；被擁有的存取與運算元的堆疊基底不同；方向與 reference type 不同；同一個 key 來自兩個函式。
- 輸出目錄不在 `workspace/` 底下時拋例外；沒給輸出目錄時 script 拋例外；Ghidra 另外開著其他程式時，對該程式執行會拋例外且不建立輸出目錄（只開 FD2.LE 時略過）。
