# 原版連結的 Watcom 執行期程式庫

這份文件說明原版 `FD2.LE` 連結的是哪一版 Watcom 執行期程式庫（CRT）、用到哪幾個程式庫檔、怎麼判斷出來，以及對照資料檔 `lookup_9.5a.json` 的格式。

| 項目 | 結論 |
| --- | --- |
| CRT 的版本 | Watcom C/C++ 9.5a（DOS 32-bit） |
| 用到的程式庫 | `CLIB3S.LIB`、`MATH387S.LIB`、`EMU387.LIB` |
| DOS extender | DOS/4GW，見 [`le_layout.md`](../link/le_layout.md#dos4gw-是什麼)「DOS/4GW 是什麼」 |

這裡只談程式庫的版本。遊戲函式由哪個編譯器產生見 [`original_compiler.md`](../original_compiler.md)，重建版的連結設定見
[`wlink_settings.md`](../link/wlink_settings.md)。每個函式來自哪個目的檔見 [`matched_function_sources.md`](matched_function_sources.md)，
函式的命名見 [`symbol_inventory.md`](symbol_inventory.md)，辨識用的腳本見
[`tools/program_analysis/crt_fid_match/_index.md`](../../tools/program_analysis/crt_fid_match/_index.md)。

## 版本是 9.5a

`lookup_9.5a.json` 收錄的函式分屬 121 個程式庫模組。把每個模組在四個版本中的程式碼與 `FD2.LE` 比對（略過連結時才填入的重定位欄位），結果如下：

| 版本 | 程式碼與原版相同的模組 | 不同或沒有的模組 |
| --- | ---: | ---: |
| 9.5 | 103 | 18 |
| 9.5a | 121 | 0 |
| 9.5b | 109 | 12 |
| 9.5c | 102 | 19 |

只有 9.5a 全部相同。其中四個模組的程式碼只有 9.5a 那一版與原版相同，單獨看任何一個都能排除其他三版：

| 模組 | 程式庫 | 原版中的函式 |
| --- | --- | --- |
| `fread` | CLIB3S | `fread @ 0x37072` |
| `mktime` | CLIB3S | `mktime @ 0x46E03` |
| `grownear` | CLIB3S | `__ExpandDGROUP @ 0x3D4F2` |
| `cvt` | MATH387S | `__cvt @ 0x4D616` |

## 用到的程式庫

下表是 9.5a 的 `LIB386` 資料夾與其中的 `DOS` 資料夾所附的程式庫。名稱中的 `R` 是以暫存器傳參數的版本，`S` 是以堆疊傳參數的版本。

| 檔案 | 內容 | 原版有沒有用到 |
| --- | --- | --- |
| `CLIB3S.LIB` | C 標準程式庫與啟動碼 | 有，100 個模組 |
| `CLIB3R.LIB` | 同上，以暫存器傳參數 | 沒有 |
| `MATH387S.LIB` | 使用 x87 指令的數學函式、浮點數與字串的轉換、387 模擬器的安裝與移除（`dosinite` 模組） | 有，19 個模組 |
| `MATH387R.LIB` | 同上，以暫存器傳參數 | 沒有 |
| `MATH3R.LIB`、`MATH3S.LIB` | 以 `-fpc` 編譯的程式使用的數學函式 | 沒有 |
| `EMU387.LIB` | 387 模擬器，有 `386inite` 與 `emu387` 兩個模組 | 有，兩個都用到 |
| `NOEMU387.LIB` | 不要模擬器時的替代品，只有兩個直接返回的空函式 | 沒有 |
| `GRAPH.LIB` | 繪圖函式 | 沒有 |
| `PLIB*.LIB`、`PLBX*.LIB`、`CPLX*.LIB` | C++ 的執行期函式、輸入輸出串流、例外處理與複數 | 沒有；這不表示編譯器是 C 編譯器，見 [`original_compiler.md`](../original_compiler.md) |
| `ADIESTRT.OBJ`、`ADIFSTRT.OBJ`、`ADSSTART.OBJ` | AutoCAD 外掛程式的啟動碼 | 沒有 |

- **以堆疊傳參數的版本**：`memcpy @ 0x3CBD6` 從堆疊讀取三個參數，42 byte 與 CLIB3S 的 `memcpy` 模組完全相同；CLIB3R 的同名模組只有 37 byte。
  用到的 100 個 CLIB3S 模組中，只有 16 個在 CLIB3R 也有相同的程式碼，例如 `getch` 與 `errno`。
- **使用 x87 指令的數學函式**：`sqrt387`、`trig387`、`log387` 等模組只有 MATH387 有，MATH3 沒有。
- **沒有用到 `GRAPH.LIB`**：它的模組沒有任何一個的程式碼出現在 `FD2.LE` 中（重定位欄位以外不到 12 byte 的模組太短，不列入比對）。
- `FD2.LE` 中的字串 `RATIONAL DOS/4G`（0x51760）屬於 CLIB3S 的 `hook387` 模組。它隨 387 模擬器連結進來，不是遊戲自己的字串。

## 對照資料檔 `lookup_9.5a.json`

它收錄 204 個函式，以位址或名稱查詢：

```jsonc
{
  "by_address": {
    "0003cbd6": {
      "name":           "memcpy",                     // 目的檔中的公開名稱；沒有公開名稱的是自訂的 L$ 名稱（__FpAbort 例外）
      "current_name":   "memcpy",                     // Ghidra 中的名稱，與 name 相同
      "score":          346.35,                       // Ghidra Function ID 的分數，不是靠它辨識的記為 0
      "body_size":      42,                           // 算法見 matched_function_sources.md
      "source_obj":     "59aa526358b1_memcpy.obj",    // 目的檔 SHA-256 的前 12 位數與模組名稱
      "verified":       "auto_threshold",             // 見下表
      "aliases":        [],                           // 同分的其他候選名稱，或匿名常式的簡稱
      "source_libs":    [ {"version": "9.5a", "lib": "CLIB3S", "module": "memcpy"}, ... ],
      "source_summary": "CLIB3S:9.5+9.5a+9.5b+9.5c",  // source_libs 的簡寫
      "notes":          "..."                         // 有補充說明時才有
    }
  },
  "by_name": { "memcpy": ["0003cbd6"], ... }          // 名稱與 aliases 都可以查
}
```

少數幾筆另有 `alternate_shas`、`splitter_fragments`、`match_start_addr`、`match_end_addr`，是辨識時的紀錄，沒有工具讀取。

`verified` 記錄這個函式當初怎麼辨識出來：

| verified | 辨識的方式 | 數量 |
| --- | --- | ---: |
| `auto_threshold` | Function ID 的分數在 30 以上 | 102 |
| `conflict_resolved` | 分數在 30 以上，但與 Ghidra 當時的名稱意義不同，讀過組語後採用程式庫的名稱 | 3 |
| `manual` | 分數不到 30，或 Function ID 沒有找到，逐一讀組語確認 | 37 |
| `byte_match` | Function ID 沒有找到或分數很低，與目的檔逐 byte 比對找出來 | 62 |

不論是哪一種，204 個函式的程式碼都與 `source_obj` 相同（略過重定位欄位）。

重定位欄位的目標也與目的檔相符：同一個模組內的目標都落在該區段在原版中的位置，指向公開名稱的目標，同一個名稱在各處都是同一個位址，
引用到的資料區段內容也與目的檔相同。所以程式碼相同、只有引用內容不同的模組不會認錯。

有些模組的程式碼相同，要靠別的線索分辨：

- **看呼叫者**：`__nmemneed` 與 `crt_equivalent_matherr_default_return_zero @ 0x4D8EA` 的 7 byte 完全相同，都只回傳 0。
  `_nmalloc` 呼叫的（0x36D72）是 `__nmemneed @ 0x3D6F2`；0x4D8EA 只由 `crt_equivalent_matherr_default_thunk @ 0x4D340` 跳過去，是數學錯誤處理的預設函式。
- **看引用的內容**：`__FpAbort @ 0x46B41` 的程式碼與 `nomem` 模組相同，但它推入的字串（0x516CC）是「Floating-point support not loaded」，所以屬於 `noefgfmt` 模組。
