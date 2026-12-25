# table_compare — 大型資料表逐格比對

文件中的資料表由判斷者寫「表格欄 ↔ 資料欄位」的對應，腳本依對應從原版執行檔或遊戲檔算出每一格並逐格比對。表的位址、筆數、欄位位移與型別在執行時從 Ghidra 取得，規則中不寫位址。

| 檔案 | 內容 |
| --- | --- |
| `table_compare.py` | 比對；也由 `kb_rollcall.py check` 對紀錄中的每個規則執行 |

```
python tools/kb_rollcall/table_compare/table_compare.py <文件> [--name 比對名稱]
```

零差異 exit 0；有不同的格、缺少或重複的列、規則套用不了就列出並 exit 1。需要 Ghidra 開著 FD2.LE。

## 規則

規則寫在該文件核對紀錄的 `## 比對 <名稱>` 一節，內容是一個 `toml` 區塊；名稱不含空白。這是法術表的一條規則：

```toml
kind = "table"
basis = "table.h 的 struct spell_effect；名稱是 FDTXT 第 0 筆第 0x1B9 頁起"
heading = "1. 攻擊法術"
index = '[text(0x1B9 + k) for k in range(count)].index(cells[0])'
indexes = '[*range(0x0D), 0x20]'

[source]
symbol = "data_fd2_battle_spell_effect_table"

[columns]
"#1" = 'text(0x1B9 + i)'
"距離" = 'e.cast_range'
"範圍" = 'e.area'
"MP" = 'e.mp_cost'
"基礎傷害" = 'e.damage'
"實際傷害" = 'f"{e.damage * 9 // 10}-{e.damage * 9 // 10 + 99 * e.damage // 1000}"'
'命中率 ~ ^(\d+)%' = 'e.hit_rate'
```

| 欄位 | 內容 |
| --- | --- |
| `kind` | `"table"` |
| `basis` | 為什麼這些欄對到這些資料：struct、讀取它的函式、換算的依據 |
| `heading`、`nth` | 表所在的標題（不含 `#`，全文相同）；同樣的標題有好幾個時以 `nth` 指定第幾個 |
| `table` | 標題底下的第幾張表，從 1 起，預設 1；`"all"` 是把欄名相同的每張表接起來 |
| `index` | 這一列是第幾筆，預設 `row`（從 0 起的列序） |
| `indexes` | 表應該有哪些筆，預設是資料的全部；只列一部分的表要寫，並在 `basis` 說明取捨 |
| `[source]` | 資料在哪裡，見下 |
| `[columns]` | 每一欄的算法 |
| `[skip]` | 不比對的欄與理由；引用這個比對的段落要另外寫這一欄的說法與證據 |
| `[values]` | 算法要用的對照（例如中文說明），以 `v` 取用 |

每一欄都要出現在 `[columns]` 或 `[skip]`。欄名重複或空白時寫 `"#欄序"`，從 1 起。

一格含有好幾個值時，欄名寫成 `'欄名 ~ 樣式'`：樣式是恰好有一個群組的正規表示式，比對群組抓到的文字，抓不到時當成空字串。同一欄可以寫好幾個樣式。樣式以外的文字不比對，引用的段落要另外寫說法與證據。

### 資料來源

| 寫法 | 意義 |
| --- | --- |
| `symbol = "data_fd2_…"` | FD2.LE 中的資料，型別與筆數依 Ghidra；不再寫其他欄位 |
| `file = "FDFIELD.DAT"` | 遊戲檔（執行檔除外，執行檔的資料寫 `symbol`）。`entry` 是 LLLLLL 檔的第幾筆（不寫就是整個檔），`offset` 是起點，`stride` 是每筆的大小，`count` 是筆數；都可以寫成用到 `i` 的算式 |
| `type = "/fd2/…"` | 檔案中一筆的 Ghidra 型別 |
| `fields = { 名稱 = "+位移 型別" }` | 沒有合用的 Ghidra 型別時逐欄寫；型別是 `u8`、`i8`、`u16`、`i16`、`u32`、`i32`、Ghidra 型別路徑，或加上 `[個數]` 的陣列 |

不寫 `[source]` 時，以下面的函式自己取值，並且要寫 `indexes`。

### 算式

算式是 Python 運算式。結果是整數時，格的內容要是同一個數字（十進位或 `0x`）；是文字時要相同，連續空白算一個。

| 名稱 | 內容 |
| --- | --- |
| `i`、`row` | 第幾筆、列序 |
| `e` | 這一筆的資料：`e.欄位`，陣列以 `[k]` 取；以 `file` 讀的還有 `e.raw` |
| `cell["欄名"]`、`cells[k]` | 這一列的格 |
| `count`、`v` | 資料的筆數、`[values]` |
| `table("data_fd2_…")` | 另一個資料的全部元素 |
| `text(頁, 筆=0)` | FDTXT.DAT 一頁的文字，不含控制碼 |
| `enum("item_type", 值)` | Ghidra 列舉中這個值的成員名稱 |
| `dat("檔名", 筆)`、`file("檔名")` | 一筆或整個檔的 bytes |
| `u8(b, 位移)` 等、`read("型別", b, 位移)` | 從 bytes 取值 |
| `re` 與一般的內建函式 | `len`、`range`、`sum`、`f"{i:02X}"` 等 |

每一欄的算式都要用到遊戲資料（`e`、`i` 或讀資料的函式）。用到 `v` 或格子內容的欄會列在「由判斷者核對」，引用的段落要另外寫說法與證據。

對不上時，先確認規則對，再決定是文件錯（改文件，紀錄結論寫「修改」）。不要把規則改成湊出文件的值，也不要為了通過而把欄移到 `[skip]`。
