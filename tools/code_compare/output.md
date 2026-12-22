# 比對規則與輸出

## 比對規則

**單位**：wlink map 的每個符號是一個單位，物件 1 的符號是函式，其他物件的符號是資料區段。函式只比從入口沿控制流走得到的指令，後面的對齊填充不影響結果；資料區段到下一個符號或它所在模組那一塊的結尾為止，BSS 照全 0 比。

**目標**：每個 fixup 與相對跳躍不比數值，比它指向哪裡。目標在函式自己的範圍內時寫成相對入口的位移；其他目標有三種寫法，任一種兩邊相同就算同一目標：

- 下方最近符號＋位移。
- 上方最近符號－位移。全域搬動時至少一種寫法不變；折疊基底（`table[i - 1]` 指進前一個符號體內）也比得到。
- 所在資料區段的起點＋位移，用於目標落在某個模組沒有名稱的資料中時。

函式「引用到哪些資料區段」取第三種寫法與上方最近符號的名稱。

**改名**：只有一邊有的名稱，內容（不含任何符號名稱）在兩邊的單邊名稱中都唯一時配成改名對，不算不同；沒配到的算新增或刪除。

**只差對齊填充**：編譯器為了讓模組內下一個符號對齊，會在前一個符號後面補 0，map 分不出填充與符號自己結尾的 0。同一個資料區段兩邊長度不同時，下列各項都成立就算相同，列在 `data.padding_only`：共同長度內的內容與目標相同；較長那一邊多出 1～3 個 0，而且沒有 fixup；多出的部分結束在同一個模組的下一個符號，那個符號的位址也對齊（多 1 個要是偶數，多 2～3 個要是 4 的倍數）。

**模組的範圍**：資料依 map 的「Module Segments」一節（wlink 的 `option verbose`）再切一次，沒有名稱的資料（區域陣列的初值、字串字面值）因此屬於自己的模組。任何一邊的 map 沒有這一節時，兩邊都只依符號切，也不判定對齊填充，`module_segments` 是 `false`。

**LE 標頭**：DOS stub、固定欄位、入口、初始 ESP 與物件旗標要相同；由內容決定的大小、位移、頁數與 checksum 不比。

## 區段名稱

| 寫法 | 意義 |
|---|---|
| `名稱@模組` | static 符號；模組是原始檔路徑（`life/main.c`）或程式庫模組（`CLIB3S.LIB(cstart)`） |
| `obj<N>.head`、`obj<N>.end` | 物件 N 開頭到第一個符號的一段；物件 N 的結尾 |
| `<模組>:<區段名>` | 模組那一塊開頭沒有名稱的資料，例如 `anim/anicombt.c:_DATA`；同名的第二塊起加 `#2` |
| `<符號>.pre-<距離>` | 程式碼物件中的資料，位在該函式之前（十六進位距離），例如 `DLL_read@ail/dllload.c.pre-8`。以 flat 記憶體模型編譯的 C 檔把區域陣列的初值放在這裡 |

## 輸出欄位

輸出在 `workspace/code_compare/<tag>/`，每個 `.json` 有同名的 `.txt` 摘要；`<tag>` 預設是 `compare`、`coverage`、`vs_original`。

`compare.json`：

| 欄位 | 內容 |
|---|---|
| `old`／`new` | 兩邊的 EXE 與 map 路徑、標籤，以及比對時 EXE 內容的 sha256 |
| `identical` | 機器碼、資料與 LE 標頭全部相同 |
| `module_segments` | 資料有沒有依模組的範圍切 |
| `functions.different`／`only_old`／`only_new`／`renamed` | 機器碼不同的函式、只有一邊有的函式、改名對 |
| `functions.affected_by_data` | 自己的機器碼相同、但引用到不同資料區段的函式（以新建置的名稱列出） |
| `data.different`／`only_old`／`only_new`／`renamed`／`padding_only` | 資料區段的同類結果；`padding_only` 不算不同 |
| `header` | 不同的標頭欄位與兩邊的值 |
| `fingerprints.old`／`.new` | 每個函式的指紋。指紋相同保證比對判定相同，反之不保證，所以用指紋判斷過期只會偏保守 |
| `changed_instructions` | 兩邊都有而機器碼不同的函式，在新建置中改變的指令位址，標記是 `replace`、`insert`、`delete`、`delete-at-end`；`delete` 記在刪除點之後的那條指令，`delete-at-end` 記在最後一條 |

「受影響的函式」是 `different`、`only_new`、`affected_by_data` 三者的聯集。

`coverage.json` 列出每段沒被比到的非零 byte 的位址、長度、所在符號與內容。`vs_original.json` 列出每個指定符號的結果：

| 結果 | 意義 |
|---|---|
| `same` | 逐 byte 相同，指標指向同名的目標 |
| `different` | 內容、指標或長度不同，附第一個不同處 |
| `missing` | Ghidra 沒有這個名稱，或同名在兩個位址 |
| `no-item` | Ghidra 在該位址沒有定義資料項目 |
