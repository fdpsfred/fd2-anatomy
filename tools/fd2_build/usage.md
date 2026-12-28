# fd2_build 的用法

檔案清單與常用指令見 [`_index.md`](_index.md)。

## 建置：build_fd2.py

編譯來源樹中的每個 `.c`，與 `libs/ailv3/ailv3.lib` 和 Watcom 的程式庫連結，再做連結後的檢查。Watcom 在 DOSBox-X 內以 silent 模式執行，安裝位置取自環境變數 `WATCOM`，沒有設定時是 `%USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a`。每次都重新編譯全部檔案；來源與設定相同時，產生的 `FD2.EXE` 逐 byte 相同。

| 選項 | 作用 |
| --- | --- |
| `--timeout N` | 等待編譯與連結的秒數，預設 300，從取得 DOSBox-X 名額（[`tools/dosbox_slots/`](../dosbox_slots/_index.md)，工具名 `build_fd2`）後起算 |
| `--src DIR`、`--libs DIR` | 來源樹與程式庫的資料夾，預設是這個 checkout 的 `src/` 與 `libs/` |
| `--out DIR` | 建置資料夾，預設 `workspace/fd2_build/exe/` |
| `--no-gate` | 不跑組語逐條比對關卡；哪些建置可以不跑見 [`tools/asm_align/_index.md`](../asm_align/_index.md#不跑關卡的建置) |
| `--map` | 沒有作用，map 一律輸出；保留給舊的呼叫端 |

`--src`、`--libs`、`--out`、`--no-gate` 不能改名或移除：`tools/shared_cache/` 重建某個 commit 時，執行的是那個 commit 自己的 `build_fd2.py`，並以這四個選項呼叫。

建置資料夾的內容：

| 檔案 | 內容 |
| --- | --- |
| `out/FD2.EXE` | 重建版 |
| `out/fd2.map` | wlink map，每個符號的位址 |
| `out/build.out` | 編譯器與連結器的全部輸出 |
| `out/obj/` | 目的檔，命名規則見 [`src_map.md`](../../rebuild_info/src_map.md) 的「8.3 檔名」 |
| `fd2.lnk`、`build.bat`、`fd2build.conf` | 每次產生的連結指示檔、批次檔與 DOSBox-X 設定 |

在 DOSBox-X 內，`C:` 是來源樹，`D:` 是 Watcom，`E:` 是建置資料夾，`F:` 是程式庫的資料夾。

### 結束碼

全部符合下列條件時是 0，否則是 1：

- 產生了 `FD2.EXE`，而且沒有未定義的符號。
- 編譯與連結沒有錯誤，也沒有警告。編譯器報錯時仍可能寫出目的檔，連結照樣成功，所以錯誤要從 `build.out` 判斷。
- map 中沒有以 C++ 寫法出現的公開符號。有的話，代表那個函式或全域沒有宣告在 header 的 `FD2_EXTERN_C_BEGIN` 與 `FD2_EXTERN_C_END` 之間。
- 程式碼物件中，由來源樹編譯的模組只有函式。有其他符號時，通常是定義了不是陣列的 `const` 全域，寫法見 [`src_conventions.md`](../../rebuild_info/src_conventions.md#唯讀資料的-const-與擺放)。`FILE_CC` 列出的 vendor 檔不檢查。
- 組語逐條比對關卡通過（[`tools/asm_align/`](../asm_align/_index.md)）。

`--no-gate` 只略過最後一項。前兩項不過時，後三項都不執行；第三、四項不過時，不執行最後一項。

## 給其他工具用的函式

每個檔用哪個編譯器與哪些旗標，由 `build_fd2.py` 的表決定（內容與理由見 [`wlink_settings.md`](../../rebuild_info/link/wlink_settings.md#編譯旗標實測)）。編譯 `src/` 的工具都要經由下列函式取用，不自己寫一份：

| 函式 | 傳回 |
| --- | --- |
| `file_cc(rel)` | 這個檔的編譯器，`WCC386` 或 `WPP386`。`rel` 是在 `src/` 下的路徑；不在 `src/` 的檔（單元測試、replay 的 harness）用預設的編譯器 |
| `file_cf(rel)` | 這個檔另加的旗標，寫在命令列上；多數檔案是空字串 |
| `cc_cf(extra)`、`cc_env_lines(flags)` | 兩個編譯器共用的旗標，以及設定同名環境變數的 `set` 行 |
| `compile_line(...)` | 一行編譯命令 |

改了 `DEFAULT_CC`、`FILE_CC` 或 `FILE_CF` 之後，要執行 `python tests/genbuild.py --apply` 重新產生 `tests/build.bat`；有檔案用錯編譯器或少了旗標時，`tools/code_emit/build_test.py` 會列出那些行並停下；多出來的旗標它不會發現。

`build()` 以同一套設定建置變體，傳回值就是上面的結束碼。參數：

| 參數 | 作用 |
| --- | --- |
| `exe_dir` | 建置資料夾，變體要用自己的 |
| `extra_cf` | 附加到兩個編譯器的旗標，例如 `tools/timing/` 的可攜 C 版 |
| `extra_objs` | 接在 `src/` 之後連結的目的檔，要先放進 `exe_dir`，例如 `tools/wgd/blockcov.py` 的區塊涵蓋率版 |
| `with_map` | 是否輸出 map，預設不輸出；沒有 map 時不做 map 的兩項檢查。跑組語關卡時一律輸出 |
| `timeout` | 同 `--timeout` |
| `gate` | 組語關卡，預設執行；可以給的值見 [`tools/asm_align/_index.md`](../asm_align/_index.md#不跑關卡的建置) |
| `src`、`libs` | 來源樹與程式庫的資料夾，不給時取呼叫當下的模組變數 `SRC`、`LIBS` |

## 讀 map：wlink_map.py

map 的符號行是「段:位移、一個旗標、符號」。旗標空白是一般的公開符號，`*` 是沒有被引用，`+` 是只在自己的模組內被引用，`s` 是 static。符號有兩種寫法：

- **C 的寫法**：只有連結名稱，例如 `fd2_load_resource`。
- **C++ 的寫法**：整個宣告，例如資料 `char unsigned const near cutscene_event_script_data[]`、函式 `void near f( long unsigned )`、函式指標 `void (near * const near t[])( long unsigned )`。WPP386 編譯的檔中，不在 `extern "C"` 內的符號（包括 static）是這種寫法。

| 函式 | 作用 |
| --- | --- |
| `parse_line(line)` | 讀一行，兩種寫法都取出識別字。不是符號行時傳回 `None`；以段:位移開頭卻讀不懂的行丟出 `MapError`，不會略過 |
| `symbols(text)` | 逐筆列出符號與它所在的 `Module:` 行 |
| `identifier(text)` | 從符號的寫法取出識別字，連結器的訊息也適用 |
| `cxx_public_problems(text)`、`code_object_data_problems(text, vendor)` | 建置在連結後做的兩項檢查 |

程式碼物件的檢查以模組的原始檔判斷是不是來源樹的檔：在 `C:` 上或寫成相對路徑的 `.c` 才算，所以程式庫模組、沒有 `.c` 的目的檔與 replay 的 harness 都不檢查。C 寫法的符號依名稱判斷是不是函式（`fd2_*`、`main`、`crt_equivalent_*`），C++ 寫法的依宣告判斷。

`tools/emu/symbols.py` 與 `tools/wgd/snapshot.py` 不用它，各有自己的讀法：只讀 C 寫法的公開符號，其他行直接略過。

這個檔必須留在 `tools/fd2_build/`：建置要用它，而 `tools/shared_cache/` 重建某個 commit 時匯出的工具只有這個資料夾。

## 分類未定義的符號：analyze_undefined.py

讀正式建置的 `workspace/fd2_build/exe/out/build.out`，沒有選項。它把未定義的符號分成五類：程式庫函式（C 執行期、數學與啟動程式碼）、遊戲資料 `data_fd2_*`、遊戲函式 `fd2_*`、`crt_*` 與 `AIL_*`、其他。各類的數量，以及遊戲函式與「其他」兩類的符號和引用它們的目的檔，會印在畫面上；程式庫函式以外的符號寫到 `workspace/fd2_build/game_worklist.tsv`，欄位是符號、分類與引用它的目的檔。沒有未定義的符號時，那個檔只有表頭。

## 比對程式庫模組：crt_modules.py

原版有哪些模組取自 `rebuild_info/crt/lookup_9.5a.json`，重建版有哪些取自 wlink map。預設讀正式建置的 map，也可以在命令列給另一份 map 的路徑。每行是一個沒有連結的模組與原版中屬於它的函式；不論有沒有列出模組，結束碼都是 0。只含資料的模組不在 `lookup_9.5a.json` 內，所以看不到。哪些模組只靠編譯器加上的引用帶進來，見 [`symbol_inventory.md`](../../rebuild_info/crt/symbol_inventory.md#由編譯結果帶進來的模組)。
