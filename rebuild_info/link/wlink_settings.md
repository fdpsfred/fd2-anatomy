# 重建版的連結設定與編譯旗標

本文件是重建版連結指示檔 `fd2.lnk` 與編譯旗標的正本。`fd2.lnk` 由 `tools/fd2_build/build_fd2.py` 每次建置時產生；
編譯器與連結器都是 Watcom 9.5a，在 DOSBox-X 內執行，與原版的 CRT 同一版（[`fid_match.md`](../crt/fid_match.md)）。
建置的操作見 [`tools/fd2_build/_index.md`](../../tools/fd2_build/_index.md)，原版執行檔的結構見 [`le_layout.md`](le_layout.md)。

## fd2.lnk

`src/` 的每個 `.c` 各編成一個目的檔，再與音效程式庫、Watcom 的程式庫連結。內容如下（省略目的檔與程式庫的完整路徑）：

```
system dos4g                 # LE 格式，前面加上 DOS stub
name FD2.EXE                 # 輸出檔；LE 的模組名稱取自它的主檔名
file lifemain.obj            # life/main.c，含 main
file <...>.obj               # 其餘全部 src 目的檔
reference AIL_startup        # 決定取用程式庫模組的次序，見下
reference sqrt
library ailv3.lib            # 音效程式庫（libs/ailv3）
library CLIB3S.LIB           # C 執行期程式庫，堆疊傳參數的版本，配合 -3s
library MATH387S.LIB         # 數學函式，以及 387 模擬器的安裝與移除
library EMU387.LIB           # 387 模擬器
option map=fd2.map           # 輸出 map，見「只影響 map 的選項」
option statics
option verbose
```

以 `wlink @fd2.lnk` 執行。沒有指定區段或 object 的排列，由連結器決定，所以資料與函式的位址和原版不同（[`rules.md`](../equivalence/rules.md) 的 Layer 2）。
`src/` 少定義了函式或資料時，連結器會回報 undefined symbol，建置就失敗。

- **`system dos4g`** 是 Watcom 附的 `WLSYSTEM.LNK` 中的一段設定：LE 格式（`format os2 le`）、stub（`wstub.exe`）與 `lib386`、`lib386\dos` 兩個程式庫搜尋路徑。
  它不指定任何程式庫，也不指定啟動模組。啟動模組 `cstart` 在 CLIB3S 內，由含 `main` 的目的檔引用 `_cstart_` 帶進來。
- **三個 Watcom 程式庫都要連結**。`ailv3.lib` 引用 CLIB3S 的 `strcpy`、`memset`、`sprintf` 等函式；含浮點運算的遊戲目的檔引用 MATH387S 的
  `__CHP`、`sqrt` 等函式與 EMU387 的 `__init_387_emulator`。`fd2.lnk` 以完整路徑列出它們。
- **不需要 `GRAPH.LIB`**。沒有它也沒有未解析的符號；原版中辨識出的 CRT 函式也沒有任何一個來自它。
- **`ailv3.lib` 引用的 `DLLLOAD.C` 模組由 `src/ail/dllload.c` 定義**，清單見
  [`calling_convention.md`](../ail/calling_convention.md#由-src-定義的符號)「由 src/ 定義的符號」。
- **`reference` 決定程式庫模組的次序**。wlink 依符號成為 undefined 的先後取用程式庫的模組，每個模組引用的符號排到隊伍的尾端，
  各模組在 `_TEXT`、`_DATA` 等區段的次序就是取用的次序。`AIL_internal_register_mix_globals` 鎖定的範圍比 mixer 的變數多一個 byte，
  原版那個 byte 屬於 MATH387S 的 `math2err`，所以在 `_DATA` 有內容的模組中，`math2err` 必須緊接在 mixer 之後。這靠兩個 `reference`，
  它們的次序不能對調，也不可以當成多餘的刪掉：
  - `reference AIL_startup`：讓音效程式庫的模組最先進入隊伍，mixer 是其中最後取用的一個。少了它，`math2err` 會排到 mixer 之前。
  - `reference sqrt`：讓 `sqrt387` → `math87e` → `math2err` 這一串緊跟在音效程式庫的各層引用之後。少了它，mixer 與 `math2err` 之間會排進別的有資料的模組。

  兩個都是程式本來就引用的符號，不會多連任何模組，遊戲目的檔的次序也不變。結果由 `tools/ail_extract/verify_lib.py --exe` 檢查。
- **其他 CRT 模組的次序不重現**，理由見 [`inventory.md`](../ail/inventory.md#ailv3lib-與原版的次序)「ailv3.lib 與原版的次序」。
- **不下 `option stack`**。4 KB 的 stack 是 CRT 啟動模組自己定義的區段，與原版相同（[`le_layout.md`](le_layout.md#stack-與命令列字串重疊)「Stack 與命令列字串重疊」）。

### 只影響 map 的選項

下列三個選項只決定 map 的內容，加或不加，`FD2.EXE` 都逐 byte 相同：

- `option map`：輸出每個符號的位址。建置的檢查與組語逐條比對關卡（`tools/asm_align/`）以它找出重建版的符號。
- `option statics`：map 也列出 static 符號（標記 `s`），組語版引用 static 時才能與原版的同名符號比對。
- `option verbose`：map 多出「Module Segments」一節，列出每個模組在每個區段的位址與大小；`tools/code_compare/` 依它把沒有名稱的資料歸給所屬的模組。

## 編譯旗標（實測）

```sh
wpp386 -bt=dos4g          # 建置目標是 DOS/4G
       -fp5 -fpi          # x87 指令直接寫進程式碼（為 Pentium 最佳化），並引用 387 模擬器
       -3s                # 386 指令，以堆疊傳參數
       -zp4               # struct 成員最多對齊 4 byte
       -i=include -i=...  # 標頭檔的路徑：src/include 與 libs/ailv3
```

建置用兩個編譯器，C++ 編譯器 WPP386 與 C 編譯器 WCC386，旗標相同，各自經同名的環境變數傳入。遊戲檔都用 WPP386。
唯一的例外是 `ail/dllload.c`：用 WCC386，命令列上另加 `-4s`。這樣選的依據見
[`original_compiler.md`](../original_compiler.md)「結論」與「音效程式庫的 `DLLLOAD.C` 模組」；哪個檔用哪個編譯器與旗標，定義在 `build_fd2.py` 的
`DEFAULT_CC`、`FILE_CC`、`CC_CF` 與 `FILE_CF`。

- **不給 `-m` 選項**，也就是 flat 記憶體模型，與原版相同（[依據](../original_compiler.md#記憶體模型)）。
- **`-fpi` 不能換成 `-fpi87`**。兩者的程式碼相同，但只有 `-fpi` 會把 387 模擬器連進來，而原版有連結它（[依據與模擬器的作用](../original_compiler.md#浮點選項)）。
- **不加 `-o` 類的最佳化選項**。實測過的附加選項中，不加時最接近原版（[比較表](../original_compiler.md#版本與編譯選項)）。
- **不加 `-s`**。它會拿掉函式開頭的堆疊探測（`PUSH n`、`CALL __CHK`），而原版由編譯器產生的完整遊戲函式都有探測；沒有探測時，stack 溢位會直接改寫緊鄰在下方的 `_BSS` 變數。
  原版的 CRT 等價函式、`DLLLOAD.C` 模組與手寫組語函式沒有探測，以 `#pragma off (check_stack)` 對齊：前兩者是 `src/crt/crt.c` 與 `src/ail/dllload.c` 整個檔，手寫組語函式的組語版是前後包住。
  編譯器合併相同結尾留下的片段也沒有探測，但不用這個 pragma（[依據](../original_compiler.md#沒有堆疊探測的函式)）。
  在音效程式庫的中斷堆疊上執行的函式若帶有探測，會被誤判成溢位而結束程式，見
  [`playtest_bugs.md`](../build_test/playtest_bugs.md)「G. 堆疊探測的分布」。
- **不定義 `__NO_MATH_OPS`**。WPP386 本來就以名稱呼叫 `sqrt`、`sin`、`cos`，與原版相同；WCC386 不同，見
  [`rules.md`](../equivalence/rules.md#math-intrinsic-呼叫形式)「math intrinsic 呼叫形式」。
- **不定義 `FD2_PORTABLE_C`**。手寫組語函式因此編成與原版逐條相同的組語版；定義它就改編可攜 C 版，見
  [`rules.md`](../equivalence/rules.md#手寫組語函式)「手寫組語函式」。正式建置與 replay 建置（`tools/fd2_play/build_replay.py`）都不定義，兩邊必須一致。
  定義它的都是不跑組語關卡的建置，例如 `tools/timing/` 與 `tools/func_io/` 的 `c` 邊、`tools/src_ghidra_refine/proto_asmalign_build.py c`，以及 replay 的涵蓋率版。

## 原版連結設定的證據

原版的連結指示檔沒有留下來，以下是從執行檔看得出來的部分。編譯選項的證據見 [`original_compiler.md`](../original_compiler.md)。

| 設定 | 原版執行檔中的證據 |
|---|---|
| `system dos4g` | 模組是 LE 格式，stub 是 Watcom 的 `WSTUB.EXE`，它尋找 `dos4gw.exe` 與 `dos4g.exe`。9.5a 的 DOS 版連結器附的設定中，同時指定這兩項的只有 `dos4g` 與內容相同的 `386`，兩者分不出來 |
| 輸出檔名 | 模組名稱是 `f2`。wlink 以輸出檔的主檔名當模組名稱，由此推論連結時的檔名是 `f2`（[`le_layout.md`](le_layout.md#le-header)） |
| 連結 CLIB3S、MATH387S、EMU387 | 辨識出的 CRT 函式都來自這三個程式庫（[`matched_function_sources.md`](../crt/matched_function_sources.md)） |
| 沒有除錯資料 | LE header 的除錯資料位移與長度都是 0。連結時沒有要求，或事後移除，分不出來 |

object 3 不需要用連結選項解釋：引用它的都是手寫組語函式，推論它是那些組語原始檔自己的資料區段（[`le_layout.md`](le_layout.md#object-30x600000x634d1)「Object 3」）。
原版的 C 程式怎麼分成目的檔，見 [`original_compiler.md`](../original_compiler.md#編譯單位)「編譯單位」。
