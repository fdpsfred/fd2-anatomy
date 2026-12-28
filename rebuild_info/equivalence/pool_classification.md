# pool 分類

FD2.LE 的每個函式都歸入四個 pool 之一：`ail`、`crt`、`fd2`、`binary_artifact`。分類依函式在 Ghidra 中的名稱決定，
規則寫在 `tools/program_analysis/build_call_graph.py` 的 `categorise()`；名稱不符合任何一條規則時，它會拋出 `ValueError`。
`main` 沒有 `fd2_` 前綴，但也屬於 `fd2`。

不能只看位址分類。遊戲函式雖然集中在三段連續的範圍，CRT 與 AIL 的模組卻互相交錯，`binary_artifact` 又夾在 AIL 的函式之間。
各範圍見 [`le_layout.md`](../link/le_layout.md)「Object 1」。替還沒有命名的函式決定 pool 時，要看它的呼叫者、被呼叫者與 byte 內容。

## 四個 pool

| pool | 名稱 | 內容 |
|---|---|---|
| `ail` | `AIL_*`，以及 `DLLLOAD.C` 模組的原廠名稱（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`） | Miles 音效程式庫 AIL，與它以原始碼隨附的支援模組 |
| `crt` | Watcom 的符號名稱、`crt_*`（含 `crt_equivalent_*`）、`L$*`、`L_*`、`IF@*`、`__*` | Watcom 9.5a 的 C 執行期程式庫：CLIB3S、MATH387S、EMU387 |
| `fd2` | `fd2_*` 與 `main` | 遊戲自己的函式 |
| `binary_artifact` | `binary_artifact_*` | 編譯器在函式之間插入的對齊填充，不會執行 |

要列出一個 pool 的函式，用 Ghidra MCP 查名稱。`name_pattern` 比對的是名稱中的一段文字，不是正規表示式，所以結果要再挑出開頭符合的：

```
mcp__ghidra__search_functions(name_pattern="AIL_", limit=1000)
mcp__ghidra__search_functions(name_pattern="fd2_", limit=1000)
mcp__ghidra__search_functions(name_pattern="binary_artifact_", limit=1000)
```

`crt` 是全部函式扣掉其他三個 pool。

## ail pool

程式庫的函式清單、命名與模組見 [`inventory.md`](../ail/inventory.md)，暫存器的保存規則見
[`calling_convention.md`](../ail/calling_convention.md)。`DLLLOAD.C` 模組由 `src/ail/dllload.c` 編譯，不在 `ailv3.lib` 內；
其餘的 `ail` 函式都由 `ailv3.lib` 連結。

## crt pool

沒有任何函式來自 Watcom 的繪圖程式庫 GRAPH。名稱分成三類：

- **Watcom 的符號**：在程式庫的目的檔中找到對應的函式，沿用 Watcom 的名稱（`malloc`、`_nmalloc`、`__filbuf`、`IF@COS`、`__CHK` 等）。
  目的檔中沒有公開名稱的，另外取 `L$1_*` 這類名稱。位址與符號的對照存於 `rebuild_info/crt/lookup_9.5a.json`，
  可以閱讀的版本是 [`matched_function_sources.md`](../crt/matched_function_sources.md)。
- **`crt_*`**：程式庫模組內的 static 常式，沒有 Watcom 的名稱，名稱依行為取，隨所屬的模組連結進來。`__CmpBigInt` 中取得常數表位址的兩小段程式
  以 `L_*` 命名，也是同一類。
- **`crt_equivalent_*`**：四個預設的處理常式。它們在原版中也是 Watcom 程式庫的內容，見下表。重建版已經連結這些模組，
  另外又在 `src/crt/crt.c` 定義了同樣的四個函式；除了 0x4D340 那一份跳到 0x4D8EA 那一份，這四份沒有任何地方引用，不影響行為。

| 位址 | 名稱 | 程式庫中的內容 |
|---|---|---|
| 0x36DE3 | `crt_equivalent_atexit_default_stub` | CLIB3S 的 `exit` 模組的 `__null_int23_exit` |
| 0x3D26E | `crt_equivalent_fpe_default_handler` | CLIB3S 的 `crwdata` 模組的程式碼（1 byte 的 `RET`），`__FPE_handler` 的初值指向它 |
| 0x4D340 | `crt_equivalent_matherr_default_thunk` | MATH387S 的 `__mtherr` 模組的 `__matherr` |
| 0x4D8EA | `crt_equivalent_matherr_default_return_zero` | MATH387S 的 `matherr` 模組的 `matherr` |

`categorise()` 除了看前綴，也查 `rebuild_info/crt/lookup_9.5a.json` 的名稱。
新認出的 Watcom 公開符號如果沒有上述前綴，就要收進這份對照表。

各函式的細節，以及 387 模擬器內三角函數共用的常式歸在哪裡，見 [`symbol_inventory.md`](../crt/symbol_inventory.md)。

## fd2 pool

遊戲自己的函式，包括以 C 寫的與手寫組語的，也包括沒有任何呼叫者的。`fd2_noop_stub_*` 是編譯器合併相同結尾留下的片段：
內容只有調整堆疊、還原暫存器與返回，由別的遊戲函式落入或跳入。C 的進入點 `main` 依 CRT 的約定保留原名。

執行檔的進入點 `_cstart_` 與呼叫 `main` 的 `__CMain` 屬於 `crt`，由程式庫連結。從進入點到 `main` 的流程見
[`overview.md`](../../program_info/overview.md)。

## binary_artifact pool 與對齊填充

### Compiler alignment NOP（`binary_artifact_align_nop_<addr>`）

編譯器把函式的進入點對齊到 16 byte 時，在前一個函式之後填入沒有作用的指令。FD2.LE 中只有 AIL 的兩段有這種填充，範圍見
[`inventory.md`](../ail/inventory.md)「函式之間的對齊填充」。它們在 Ghidra 中建成函式，沒有任何引用，前面的指令也不會落入，所以不會執行。
少數填充在 Ghidra 中分成連續的兩三個函式。

一段填充長 1 到 15 byte，每 6 byte 一組，剩下的不足 6 byte 自成一組。第一組與第三組用 EAX 的編碼，第二組用 EDX 的編碼：

| 長度 | EAX 的編碼 | EDX 的編碼 |
|---|---|---|
| 6 | `8D 80 00 00 00 00`（`LEA EAX,[EAX+0]`） | `8D 92 00 00 00 00`（`LEA EDX,[EDX+0]`） |
| 5 | `8D 40 00 8B C9`（`LEA EAX,[EAX+0]`、`MOV ECX,ECX`） | `8D 52 00 8B DB`（`LEA EDX,[EDX+0]`、`MOV EBX,EBX`） |
| 4 | `8D 44 20 00`（`LEA EAX,[EAX+0]`） | `8D 54 22 00`（`LEA EDX,[EDX+0]`） |
| 3 | `8D 40 00`（`LEA EAX,[EAX+0]`） | `8D 52 00`（`LEA EDX,[EDX+0]`） |
| 2 | `8B C0`（`MOV EAX,EAX`） | `8B D2`（`MOV EDX,EDX`） |
| 1 | `90`（`NOP`） | `90`（`NOP`） |

Watcom 9.5a 的編譯器 `WCC386.EXE` 與 `WPP386.EXE` 內就有這張編碼表，所以這些填充是編譯器產生的，不是手寫的。
`ailv3.lib` 照原樣保留這些 byte，`src/` 不必處理。

### 連結時的對齊填充（`data_align_<addr>`，不是函式）

連結器把各個目的檔的區段接在一起時，依下一個區段要求的對齊（2、4 或 16 byte）補 `00`。這種填充在 Ghidra 中是資料或未定義的 byte，
不屬於任何 pool。標籤多半是 `data_align_*`，另有三個是 `align_fill_*`。用下列查詢列出 `data_align_*`：

```
mcp__ghidra__list_globals(name_substring="data_align_")
```

`data_align_*` 這個名稱也用在別的填充上，下列幾個不是連結器補的 `00`：

- `data_align_40354_lea_nop_pad_12b`、`data_align_41558_lea_nop_pad_8b`：AIL 的跳躍表與下一個函式之間的編譯器填充，編碼與上表相同。
- `data_align_49d95`（`87 DB 90`）：`emu387` 模組內 `__int7_pl3` 與 `__int7` 之間的填充。
- `data_align_nop*_within_int7_at_*`：`__int7` 本體內的 `NOP`。

`data_align_535fe`（2 byte 的 `00`）推論也不是連結器補的：它夾在 AIL 計時器中斷常式（0x3E73E）保存 SS 與 ESP 的兩個變數（0x535FC、0x53600）之間，
而兩個變數只有這個常式存取，應屬於同一個模組，填充在模組組譯時就有了。

object 1 中不屬於任何函式的每一段是什麼，見 [`code_coverage.md`](../link/code_coverage.md)。

## 軟體中斷的 stub 表

0x465F8..0x468F7 是 256 段各 3 byte 的程式，第 N 段是 `INT N` 加 `RET`（`INT 3` 用 1 byte 的編碼，再補一個 `NOP`）。
它是 CLIB3S 的 `int386xa` 模組的一部分，在 Ghidra 中屬於 `crt_dointr_invoke` @ 0x465C5 的本體，不是 256 個獨立的函式。

遊戲以 `int386` 觸發軟體中斷時，最後由 `crt_int386x_invoke` @ 0x46557 依中斷編號算出 stub 的位址並推入堆疊，載入暫存器後以 `RET` 跳過去。
同一個模組的 `_DoINTR_` @ 0x4657B 經 `crt_dointr_invoke` 使用同一張表，但是 FD2.LE 中沒有任何函式呼叫 `_DoINTR_`。
