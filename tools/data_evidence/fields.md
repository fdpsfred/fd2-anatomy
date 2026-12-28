# data_evidence 輸出各欄的意義

`tools/data_evidence/` 的輸出檔與欄名見 [`_index.md`](_index.md)。這裡說明判斷者讀證據時要知道的欄位意義、來源與限制。

## 存取的來源（`access.tsv` 的 `via`）

`access.tsv` 每列是一筆對資料的存取或取址。

| `via` | 來源 | `dir` |
| --- | --- | --- |
| `direct` | 遊戲函式的指令直接以位址讀寫（`tools/evidence/` 的 `addr_raw.tsv` 中 `ABSR`、`ABSW` 列）。`key` 是全集的 `M:` key | `R`／`W` |
| `register` | 遊戲函式的指令經暫存器讀寫，而且抽象解譯得到的位址形式只有一個靜態位址項 `A:`、係數是 1、不含堆疊項。`addr` 是那個靜態位址，不是實際存取的位址；索引與常數位移留在 `form`。`key` 是 `M:` key | `R`／`W` |
| `lea` | `LEA` 的結果，位址形式的條件同上。`key` 是全集的 `D:` key。目前遊戲函式中沒有這種 `LEA` | `A` |
| `imm` | 遊戲函式的立即數中有 `fact_fixup` 封閉事實的，也就是把位址當成值；只列目標是資料或未定義 byte 的 | `A` |
| `ref` | 遊戲函式以外的指令（AIL、CRT 等）的 Ghidra 非流程引用，不論有沒有 fixup 支持 | 引用種類 |
| `ref-unsupported` | 遊戲函式的指令沒有 LE fixup 支持的 Ghidra 非流程引用。有 fixup 支持的已經是全集的 key，不重複列 | 引用種類 |
| `ptr` | 存在資料中的 LE fixup，也就是資料裡的指標；只列目標是資料或未定義 byte 的。`from` 是 fixup 的位置 | `P` |

- `ref` 與 `ref-unsupported` 只列目標在預設空間、而且不是指令起點的引用。引用種類是 Ghidra 的 `READ`、`WRITE`、`READ_WRITE`、`DATA`、`PARAM`。
- 目標不一定在記憶體區塊內：讀寫 BIOS 資料區的引用（0x41A、0x41C、0x46C）也在裡面。目標也可能在指令中段：`AIL_internal_set_USE16_ISR_inner` 寫入 0x3EAAF 等位置，修改的是程式碼。
- 位址形式的寫法見 [`tools/evidence/fields.md`](../evidence/fields.md#形式form)。形式中沒有靜態位址項的存取不會出現在 `register` 列，例如只從指標變數（`G:` 項）出發，或形式是 `TOP`；所以沒有 `register` 列不代表該資料沒有經指標的存取。

**筆數不是指令數。** `direct` 與 `register` 的一列對應 Ghidra p-code 的一次讀或寫，同一條指令的一次記憶體讀取可能有好幾列內容相同的 `R`，因為 p-code 計算旗標時會重讀同一個位址：0x1AD6C 的 `ADD EBP,[0x51A0C]` 有三列。要算有幾條指令存取，以 `key` 去除重複。讀改寫的指令（`INC [mem]` 等）有 `R` 也有 `W`。

## 其他欄位（`access.tsv`、`items.tsv`）

- `addr` 是被存取的位址；`item`、`ioff` 是包含它的已定義資料項目的起點與位移，不在任何已定義資料內時兩欄都空白。
- Ghidra 對沒有定義的 byte 顯示的 1 byte `undefined` 單元不是已定義資料。`tools/evidence/` 的 `item` 欄則會把它寫成 `名稱@位址+0x0/0x1:undefined`。
- `size` 是讀寫的 byte 數，只有 `direct` 與 `register` 才有。
- `items.tsv` 先列每個已定義資料項目，再列不在已定義資料內、卻有標籤或存取的每個位址（`len`、`type`、`name`、`func` 空白）。只有標籤而標籤在指令上的位址不列。
- `items.tsv` 的 `labels` 是範圍內每個標籤的 `名稱@+位移`，位移是十進位。計數欄是各種 `via` 的列數（`ref` 含 `ref-unsupported`），`funcs` 是存取它的函式。

## 不列入的引用

`.image` 是 LE loader 保留的原始檔案映像，在 overlay 空間。Ghidra 對很多指令建了從指令中段的 LE fixup 位置指向 `.image` 的非流程引用；這些是載入格式的產物，不是程式的運算元，不列入 `access.tsv`，只在 `facts/refs.tsv` 與報告的筆數出現。檢查 4 確認每一筆都從 fixup 的位置出發。

## 事實檔（`facts/`）

- **位置欄**（`where`、`to_where`、`twhere`）：`code` 是指令起點，`insn` 是指令中段，`data` 在已定義資料內（`item`、`ioff` 是所在項目與位移），`undef` 是區塊內沒有定義的 byte，`unmapped` 不在任何記憶體區塊。
- `items.tsv`：`name` 是起點的主要符號，`func` 是本體包含它的函式；沒有時空白。
- `labels.tsv`：`fixup` 是 `yes` 時，標籤的位址恰好是一筆 LE fixup 的位置。Ghidra 臨時合成的動態名稱不列。
- `refs.tsv`：
  - `from_unit` 是來源所在的指令或資料項目的起點；`from_site` 是 `yes` 時，來源位址恰好是 fixup 的位置。
  - `fixup` 是 `yes` 時，來源的指令或資料項目內有一筆 fixup，存的值等於目標位址。這就是「有 fixup 支持」，規則與 [`tools/coverage/`](../coverage/rules.md#名詞) 相同。
  - `to_symbol` 是 Ghidra 在目標顯示的主要符號，`to_dynamic` 是 `yes` 時它是 `DAT_` 這類動態名稱。
- `fixups.tsv`：`site` 是 fixup 的位置，`stored` 是那裡存的 dword，`where` 是 `site` 的位置，`twhere` 是把 `stored` 當成預設空間位址時的位置。

## 檢查

| 編號 | 檢查 |
| --- | --- |
| 1 | `tools/evidence/` 與全集通過自己的檢查 |
| 2 | 資料項目互不重疊，每個都整個落在一個記憶體區塊內；每個標籤與每筆 fixup 的 `where`、`item`、`ioff` 與資料項目、記憶體區塊相符（不檢查 `code`、`insn`、`undef` 三者的區別，也不檢查 `twhere`） |
| 3 | 對遊戲指令的每筆直接位址存取，`DataFacts.java` 與 `tools/evidence/` 看到的已定義資料項目（起點、長度、型別、主要符號）相同，而且該位址上的標籤 `tools/evidence/` 都有列出 |
| 4 | 每筆指向 overlay 空間的引用都從 LE fixup 的位置出發 |
