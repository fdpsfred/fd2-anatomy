# compiler_id 的用法

工具的用途與檔案清單見 [`_index.md`](_index.md)。

## 需要的環境

- **DOSBox-X 與 Watcom**：會編譯的指令（註解以「編譯：」開頭，或寫「編譯」）在 DOSBox-X（`-silent`）內執行 Watcom 工具，經 `tools/dosbox_slots/` 排隊，不在主機上執行任何 Watcom 程式。預設用正式建置的 Watcom 9.5a；其他版本要裝在它旁邊的 `WATCOM_9.5`、`WATCOM_9.5b`、`WATCOM_9.5c` 資料夾。
- **原版的資料**：函式清單、`__CHK` 的位址與標籤讀自 `ghidra_snapshot/`，機器碼與 fixup 讀自真實的 `FD2.LE`。不需要開 Ghidra。
- **正式建置**：註解標「建置」的指令讀 `workspace/fd2_build/exe/`，要先執行 `python tools/fd2_build/build_fd2.py`。
- **tag**：註解標「tag」的指令讀 `compile.py` 先前編譯的結果，沒有就報錯，要先編譯。

中間產物與輸出都在 `workspace/compiler_id/`。同一時間只執行一個會編譯的指令：它們開始時會刪掉自己上次的目的檔，測試也用同一批資料夾。

## 建置的 tag

`compile.py` 的每次編譯以三個字元的 tag 命名，其他工具以 tag 指定要讀哪一次：

| 位置 | 字元 | 意思 |
| --- | --- | --- |
| 1 | `C`、`P` | WCC386、WPP386，正式建置的旗標（flat 記憶體模型） |
| 1 | `K`、`Q` | WCC386、WPP386，另加 `-ms`（small 記憶體模型） |
| 1 | `B` | 每個檔用正式建置給它的編譯器；只有 `BAS`，沒有其他版本與選項組 |
| 2 | `0`、`A`、`B`、`C` | Watcom 9.5、9.5a、9.5b、9.5c |
| 3 | `S` | src/ |
| 2～3 | `01`～`24` | 9.5a 加上 `compile.py` 的 `OPTSETS` 中這個編號的選項組，例如 `P01` |

例如 `BAS` 是照正式建置的方式編譯 src/，`KAS` 是 9.5a 的 WCC386 加 `-ms`。選項組 16 以後都定義 `FD2_PORTABLE_C`，手寫組語函式編的是可攜 C 版，用來看同一件事以 C 寫時離原版多遠。

個別檔案另加的旗標（`build_fd2.FILE_CF`）在每一種編譯都會加上。

## 指令

結束碼：另外註明的以外，完成是 0，讀不到需要的資料、編譯批次沒有跑完，或 tag、版本、`--compilers` 的字母、函式名不認得是 1，旗標或子指令寫錯是 2。編譯批次有跑完、只是某個檔編不過時，`compile.py` 仍以 0 結束，用 `compile.py status` 查看。

### 編譯 src/

```
python tools/compiler_id/compile.py build                   # 編譯：照正式建置的方式（BAS）
python tools/compiler_id/compile.py src                     # 編譯：9.5a 的兩個編譯器，small 模型（KAS、QAS）
python tools/compiler_id/compile.py src --versions 0ABC     # 編譯：四個版本（K?S、Q?S），約 12 分鐘
python tools/compiler_id/compile.py options --compilers KP  # 編譯：每一組選項（K01…、P01…）
python tools/compiler_id/compile.py status                  # 每個 tag 的目的檔數與編不過的檔
python tools/compiler_id/wppcheck.py                        # 編譯：src/ 與 tests/ 的每個 .c
```

- `--compilers` 是 `C`、`P`、`K`、`Q` 的組合，預設 `KQ`，用於 `src` 與 `options`；`--sets 1,15` 只編譯指定編號的選項組，不給就是全部 24 組，兩個編譯器每組約 3 分鐘。
- `wppcheck.py` 使用正式建置給 WPP386 的旗標，不連結。內文提到 `FD2_REPLAY` 或 `FD2_PORTABLE_C` 的 src/ 檔另外定義該巨集再各編譯一次，`tests/play/` 一律定義 `FD2_REPLAY`；不檢查正式建置交給 C 編譯器的 `ail/dllload.c`。有任何錯誤或警告就以 1 結束。

### 比較函式

```
python tools/compiler_id/fndiff.py fd2_check_battle_end_condition   # 建置：與原版不同的指令
python tools/compiler_id/signedness.py                      # 建置：號性不同的條件跳躍；可只給函式名
python tools/compiler_id/survey.py BAS BAS                  # tag：重建版對原版（同一個 tag 給兩次）
python tools/compiler_id/survey.py KAS QAS --by-file        # tag：兩個編譯器對原版，加印逐檔的表
python tools/compiler_id/survey.py KAS QAS --against K0S    # tag：另列 KAS 與 K0S 不同的函式
python tools/compiler_id/survey.py --table BAS KAS P01 K01  # tag：每個建置一列
python tools/compiler_id/survey.py --runs                   # 只看原版：特徵沿位址的分布
python tools/compiler_id/diffcat.py hunks KAS QAS --min 3   # tag：差異的樣式，依出現次數
python tools/compiler_id/diffcat.py count KAS QAS           # tag：每個偵測器在三邊的次數
python tools/compiler_id/diffcat.py sides KAS QAS           # tag：每一段差異原版與哪一邊相同
python tools/compiler_id/explain.py KAS QAS --nearer a      # tag：偏向 KAS 的函式，讓它偏向的每一段
python tools/compiler_id/units.py clusters                  # 建置：原版的編譯單位
python tools/compiler_id/units.py probe rsrc/rsrc.c spell/spellcin.c fd2_play_rising_pre_cast_effect   # 編譯
```

- `fndiff.py`：`--all` 連相同的段落也印；`--original` 只印原版的指令，不需要建置；`--obj` 改讀別的目的檔資料夾（`signedness.py`、`units.py clusters` 也有）。它不比較跳躍與呼叫的目的地，也不比較 fixup 指向什麼。
- `survey.py` 比較兩個 tag 時，逐函式的表寫到 `survey_<a>_<b>.tsv`。
- `diffcat.py`：`--top N` 限制印出的樣式數（`hunks`、`count`），`sides` 加 `--list 偵測器` 另印該類的每一段。
- `explain.py`：也可以直接給函式名；`--tally` 只印計數，`--width N` 是每一段印出的指令數。`--nearer a --rollcall` 不印指令，改為核對 `data/nearer_wcc.tsv` 與這次偏向 WCC386 的函式，不一致時以 1 結束。
- `units.py probe 前檔 後檔 函式…` 在 src/ 的副本上，把後檔單獨編譯，以及接在前檔之後合成一個單位編譯，比較函式的指令數、距離與結尾。

### 小型測試檔

```
python tools/compiler_id/micro.py loops             # 編譯：每個偵測器在幾組選項下命中
python tools/compiler_id/micro.py arith --show      # 編譯：印出正式建置旗標下兩個編譯器的指令
python tools/compiler_id/datalay.py micro           # 編譯：strings.c 的重複字串在各組選項下的份數
python tools/compiler_id/datalay.py strings KAS QAS # tag：每個模組的字串與原版的份數
python tools/compiler_id/datalay.py consts KAS QAS  # tag：公開資料的區段與原版位址
```

`micro.py` 接受 `micro/` 中的檔名（不含 `.c`），在 36 組選項下編譯；`--versions` 指定 Watcom 版本，`--detectors` 只列指定的偵測器，`--no-build` 讀上次的結果。`datalay.py micro` 也接受 `--no-build`。

| 小型測試檔 | 編譯它的程式 | 用在哪份文件 |
| --- | --- | --- |
| `loops`、`compare`、`arith`、`enums`、`strings` | `micro.py`（`strings` 也由 `datalay.py`） | `original_compiler.md`；`enums` 也用於 `src_conventions.md` |
| `runon`、`runlate` | `test_compiler_id.py`，也可以用 `micro.py` | `original_compiler.md` |
| `layout`、`anon`、`anonst`、`dimok`、`dimneg` | 同上 | `equivalence/watcom_abi.md` |
| `mathi`、`mathn`、`bss`、`bssdecl` | 同上 | `equivalence/rules.md` |
| `auxlate`、`auxearly` | 同上 | `src_conventions.md` |
| `fixwidth` | 同上 | `link/omf_386.md` |
| `noprobe` | `noprobe.py micro` | `original_compiler.md` |
| `model` | `memmodel.py` | `original_compiler.md` |
| `fpcode`、`fpdata`、`fpnone` | `fpmodel.py options` | `original_compiler.md` |
| `mixdecl`、`hello`、`dupsym`、`args`、`flagchk` | `quirks.py` | `build_test/toolchain_quirks.md` |

表中的文件都在 `rebuild_info/`。`anonst` 與 `mixdecl` 故意各有一個編譯器編不過，`dimneg` 兩個都編不過，`auxearly` 是 WPP386 編不過。

### 手寫組語與沒有堆疊探測的函式

```
python tools/compiler_id/noprobe.py list                    # 每個函式怎麼被進入
python tools/compiler_id/noprobe.py dump                    # 全部指令，寫 noprobe_dump.txt
python tools/compiler_id/noprobe.py live ebx                # 呼叫者把值留在哪些暫存器跨越呼叫；給暫存器名就逐處列出
python tools/compiler_id/noprobe.py forms BAS P15 P16 P17 --micro   # tag：編譯器的輸出中沒有的指令形式
python tools/compiler_id/noprobe.py dir BAS P15 P16 P17     # tag：暫存器間指令用哪一種編碼
python tools/compiler_id/noprobe.py dist BAS P15 P16 P17    # tag：與同名函式的距離
python tools/compiler_id/noprobe.py micro                   # 編譯：micro/noprobe.c；--no-build 讀上次的結果
python tools/compiler_id/noprobe.py rollcall                # 核對 data/no_probe.tsv
python tools/compiler_id/asmdecl.py fd2_update_palette_cycle_anim fd2_rle_blit_sprite   # 編譯：五種宣告各建置一次
python tools/compiler_id/asmdecl.py --each                  # 編譯：每個被 C 函式呼叫的手寫組語函式各實驗一次，寫 asmdecl_each.tsv
python tools/compiler_id/asmdecl.py --rollcall              # 核對 data/asm_decl.tsv 與 src/include 的宣告
```

- `forms` 加 `--micro` 時要先執行過 `noprobe.py micro`。
- 兩個 `rollcall` 有問題時以 1 結束。
- `asmdecl.py` 加 `--no-build` 時只重新計算上次的結果；`--each` 後面可以給函式名，只做那幾個。`--each` 要兩個編譯器都編得過 src/ 的遊戲檔，現在會停在 `field/chend2.c`（見「判讀時要知道的事」）。

### 個別主題

```
python tools/compiler_id/dllload.py                 # 編譯：照建置的方式；不是全部距離 0 時以 1 結束
python tools/compiler_id/memmodel.py micro          # 編譯：兩種記憶體模型的輸出；--no-build 讀上次的結果
python tools/compiler_id/memmodel.py matrix         # 編譯：-ms 加各組選項時，有幾個函式載入 ES
python tools/compiler_id/memmodel.py orig           # 原版的字串指令與載入 ES 的指令
python tools/compiler_id/fpmodel.py options         # 編譯：各浮點選項下引用的符號與程式庫
python tools/compiler_id/fpmodel.py order           # 建置：程式庫模組被帶進來的順序，與原版的順序
python tools/compiler_id/quirks.py                  # 編譯：工具鏈陷阱的實測
python tools/compiler_id/driver.py --versions 0ABC  # 編譯：WCL386 對 .c、.cpp、.cc、.cxx 執行哪個編譯器
python tools/compiler_id/strings_scan.py            # FD2.LE 與 FD2.EXE；也可以給其他執行檔的路徑
python tools/compiler_id/traces.py runtime          # 或 init、tables、repeats
```

- `dllload.py`：`--versions 0ABC` 指定版本，`--opt=-3s` 換掉這個檔自己的選項（可重複；`--opt=` 是不加），`--pp` 改用 WPP386。
- `traces.py repeats`：`--length` 是片段的指令數（預設 16），`--min` 是至少出現在幾個函式（預設 3）。

## 判讀時要知道的事

- **用哪個 tag 比較**：整份 src/ 比較兩個編譯器用 `K` 與 `Q`；看重建版與原版的距離用 `BAS`。WCC386 在 flat 模型下把 `const` 資料與區域陣列的初值放在程式碼區段的開頭，`omf.py` 切出函式時分不清這些資料與程式碼，會拒絕這種目的檔，所以比較整份 src/ 函式的工具不能用 `C` 開頭的 tag。
- **編不過的檔**：src/ 只保證正式建置的編譯器能編譯。
  - `field/chend2.c` 在區塊中間宣告變數，WCC386 編不過。`survey.py` 把它列在「files … does not compile」，`asmdecl.py --each` 與讀 `K` 建置的 `noprobe.py` 遇到它就停下；`asmdecl.py` 指定函式時不會停，把它列在最後的「did not compile」。
  - `ail/dllload.c` 以 WPP386 編不過。它沒有遊戲函式，`survey.py` 同樣列出它，`asmdecl.py --each` 與 `noprobe.py` 略過它，`asmdecl.py` 指定函式時也把它列在最後。
  - `anim/anidec.c`、`gfx/blitspr.c`、`table/table.c` 的內嵌組語，Watcom 9.5 的兩個編譯器都編不過（`K0S`、`Q0S` 缺這三個檔）；9.5a 到 9.5c 都可以。
- **以兩個編譯器比較整份 src/**：用 `git worktree add` 取出 `c7ec6828`，以那個版本自己的 `compile.py` 編譯，再以現在的 `cid.object_functions` 讀目的檔、以那個版本的快照（`cid.Original(functions=…)`）讀原版。`rebuild_info/original_compiler.md` 中比較兩個編譯器的數字就是這樣量的。
- **數字隨 src/ 改變**：距離量的是「src/ 以某個編譯器編譯」與原版的差，src/ 的寫法本身就會讓它偏向某一邊。`data/nearer_wcc.tsv` 是寫下它時的紀錄，`explain.py --rollcall` 會列出之後多出或消失的函式。
- **`data/asm_decl.tsv` 的距離**量自 `26981e16` 的 src/。那份 src/ 有 17 個檔以 WPP386 編不過，要先套用 `4455108f` 的 `tools/compiler_id/data/cpp_fixes.json`（42 處宣告與型別的改法）。`4455108f` 的 `asmdecl.py --each` 會自己套用，它產生的目的檔再以現在的 `cid.object_functions` 讀。
- **沒有堆疊探測開頭的函式**不是一般編譯出來的完整函式（手寫組語，或編譯器合併出來的尾段），兩個編譯器的距離對它們沒有意義，所以彙總把有與沒有分開列。
- **函式的範圍**：一個函式的程式碼不一定連續，工具比較的是屬於它的每一段。以呼叫另一個編譯函式結束、直接接進它入口的函式，兩邊都只算到那個入口為止（原版的 `fd2_check_battle_end_default_handler`、`fd2_load_and_fade_in_cinematic_image`）；重建版的兩個函式不在同一個檔時不會接進去，多出來的 `JMP` 算在距離裡。
- **偵測器的「哪一邊」**是在這份原始碼上的觀察。`micro.py` 才回答另一個編譯器在這些寫法與選項下產不產生得出。
- **`noprobe.py live` 的誤報**：它把 `CALL` 當成只寫入 `EAX`、其他暫存器原樣通過，所以看到的是呼叫者的行為，不預設被呼叫者的慣例。以 32 位元指令運算 16 位元的值時，高半部的讀取也會算成留值，即使結果只取低 16 位元。給暫存器名逐處查看是哪一條指令讀取。

## 測試

```
python tools/compiler_id/test_compiler_id.py             # 全部；要 DOSBox-X 與 Watcom，十幾分鐘
python tools/compiler_id/test_compiler_id.py -k Unit     # 不需要 DOSBox-X，也包含 JumpsAndUnits
```

`-k` 依名稱選擇。需要 DOSBox-X 的都在 `Dosbox`；`Unit`、`JumpsAndUnits`、`LeadingData`、`Stretches`、`LinkOrder` 不需要。`LinkOrder` 讀正式建置，沒有建置就略過。整份測試要用 DOSBox-X，以 [`detached.py`](../rewrite_run/workflow.md#detachedpy) 在獨立的行程執行。
