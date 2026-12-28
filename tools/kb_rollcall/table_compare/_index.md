# table_compare — 大型資料表逐格比對

文件中的資料表由判斷者寫「表格欄 ↔ 資料欄位」的對應，腳本依對應從原版執行檔或遊戲檔算出每一格並逐格比對。執行檔中的資料，位址、筆數、欄位位移與型別都在執行時從 Ghidra 取得，規則中只寫名稱。

| 檔案 | 內容 |
| --- | --- |
| `table_compare.py` | 比對；也由 `kb_rollcall.py check` 對紀錄中的每個規則執行 |

```
python tools/kb_rollcall/table_compare/table_compare.py <文件> [--name 比對名稱]
```

文件路徑從 repo 根目錄算起。`--name` 只跑一條規則，不寫就跑這份文件全部的表格規則；`--docs`、`--records` 改從別的資料夾讀文件與紀錄。零差異 exit 0；有不同的格，有缺少、多出或重複的列，或規則套用不了時，逐項列出並 exit 1；找不到紀錄或符合的規則也是 exit 1。需要 Ghidra 開著 FD2.LE。

紀錄有不合格式的地方時（例如 `toml` 區塊讀不出來，那條規則就無法執行），結束碼是 1。還有別的規則可以執行時，會先列出「紀錄格式 …」；一條都沒有時只說沒有符合的「比對」，這時要自己檢查紀錄的格式。

## 規則

規則寫在該文件核對紀錄的 `## 比對 <名稱>` 一節，內容是一個 `toml` 區塊；名稱不含空白，在同一份紀錄中不重複。這是 `assets/spells.md` 攻擊法術表的規則：

```toml
kind = "table"
basis = "名稱是 FDTXT.DAT 第 0 筆的 GAME_TEXT_SPELL_NAME_BASE（0x1B9）頁起；數值是 table.h 的 struct spell_effect；實際值依 fd2_apply_damage_and_award_xp（恢復是 fd2_apply_hp_heal_and_award_xp）的算式取亂數 0 與 99"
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
'命中率 ~ ^(\d+)%$' = 'e.hit_rate'
```

| 欄位 | 內容 |
| --- | --- |
| `kind` | `"table"` |
| `basis` | 為什麼這些欄對到這些資料：struct、讀取它的函式、換算的依據 |
| `heading`、`nth` | 表所在的標題（不含 `#`，全文相同）；同樣的標題有好幾個時一定要以 `nth` 指定第幾個，從 1 起 |
| `table` | 標題底下（包括它的下層標題）的第幾張表，從 1 起，預設 1；`"all"` 是把底下的每張表接起來，這些表的欄名必須全部相同 |
| `index` | 這一列是第幾筆，預設 `row`（從 0 起的列序，`table = "all"` 時跨表連續） |
| `indexes` | 表應該有哪些筆，預設是資料的全部（`range(count)`）；沒有 `count` 可用時必須寫。只列一部分的表也要寫，並在 `basis` 說明取捨 |
| `[source]` | 資料在哪裡，見下 |
| `[columns]` | 每一欄的算法 |
| `[skip]` | 不比對的欄與理由；引用這個比對的段落要另外寫這一欄的說法與證據 |
| `[values]` | 算法要用的對照（例如中文說明），以 `v["鍵"]` 取用；TOML 的鍵一律是文字，用編號查要寫 `v[str(i)]` |

每一欄都要出現在 `[columns]` 或 `[skip]`。欄名重複或空白時寫 `"#欄序"`，從 1 起。

一格含有好幾個值時，欄名寫成 `'欄名 ~ 樣式'`：樣式是恰好有一個群組的正規表示式，比對群組抓到的文字，抓不到時當成空字串。同一欄可以寫好幾個樣式，但不能同時又有整格的算法。樣式以外的文字不比對，引用的段落要另外寫說法與證據。

### 資料來源

| 寫法 | 意義 |
| --- | --- |
| `symbol = "data_fd2_…"` | FD2.LE 中的資料，型別與筆數依 Ghidra；不再寫其他欄位 |
| `file = "FDFIELD.DAT"` | 遊戲檔（執行檔除外，執行檔的資料寫 `symbol`）。`entry` 是 LLLLLL 檔的第幾筆（不寫就是整個檔），`offset` 是起點（預設 0），`stride` 是每筆的大小，第 `i` 筆在 `offset + i * stride`；不寫 `stride` 時就在 `offset`。`count` 是筆數。四者都可以寫成算式，除了 `count` 以外都可以用到 `i` |
| `type = "/fd2/…"` | 檔案中一筆的 Ghidra 型別 |
| `fields = { 名稱 = "+位移 型別" }` | 沒有合用的 Ghidra 型別時逐欄寫；型別是 `u8`、`i8`、`u16`、`i16`、`u32`、`i32`、Ghidra 型別路徑，或加上 `[個數]` 的陣列；位移是十進位或 `0x`。`type` 與 `fields` 只寫一種，都不寫時只有 `e.raw` 可用 |

不寫 `[source]` 時，以下面的函式自己取值，並且要寫 `indexes`。

### 算式

算式是 Python 運算式，結果必須是整數或文字。結果是整數時，格的內容要是同一個數字（十進位或 `0x`，外圍的反引號與星號不算）；是文字時要相同，頭尾的空白不算，連續空白算一個，反引號等 Markdown 標記也要相同。

| 名稱 | 內容 |
| --- | --- |
| `i`、`row` | 第幾筆、列序 |
| `e` | 這一筆的資料：`e.欄位`，陣列以 `[k]` 取；一筆不是 struct 時（例如 `u16`），`e` 就是那個值。`e.raw` 是原始的 bytes：struct 是這一筆，`file` 不寫 `type` 時是從這一筆的起點到資料結尾 |
| `cell["欄名"]`、`cells[k]` | 這一列的格；`k` 從 0 起，重複的欄名只能用 `cells[k]` |
| `count`、`v` | 資料的筆數（`symbol` 或有寫 `count` 的 `file`）、`[values]` |
| `table("data_fd2_…")` | 另一個資料的全部元素 |
| `text(頁, 筆=0)` | FDTXT.DAT 一頁的文字，不含控制碼；只有插入數字的位置留下 `[EMBED_NUMBER]` |
| `enum("item_type", 值)` | Ghidra 列舉中這個值的成員名稱；沒有成員或不只一個成員時算是錯誤 |
| `dat("檔名", 筆)`、`file("檔名")` | LLLLLL 檔的一筆，或整個檔的 bytes |
| `u8(b, 位移)` 等、`read("型別", b, 位移)` | 從 bytes 取值 |
| `re` 與常用的內建函式 | `len`、`range`、`sum`、`int`、`str`、`sorted` 等；完整清單是 `table_compare.py` 的 `Library.names`，其他的不能用 |

每一欄的算式都要用到 `e`、`i` 或上表中讀資料的函式，而且整條規則至少有一處用到 `i` 與 `enum` 以外的遊戲資料。`[skip]` 的欄、以樣式比對的欄，以及用到 `v` 或格子內容的欄，會列在輸出的「由判斷者核對」，引用的段落要另外寫說法與證據。

對不上時，先確認規則對，再決定是文件錯（改文件，紀錄結論寫「修改」）。不要把規則改成湊出文件的值，也不要為了通過而把欄移到 `[skip]`。
