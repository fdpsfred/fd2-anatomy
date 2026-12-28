# 重建 FD2.LE 的 wlink 連結設定

`src/` 已可編譯連結成可玩的 FD2.EXE，是 ground truth。本文件是實際連結所用 `fd2.lnk`
directive 與編譯旗標的唯一正典（`fd2.lnk` 由 `tools/fd2_build/build_fd2.py` 產生，
完整建置流程與實機 playtest 見 `../build_test/`）。連結用的 toolchain 是 Watcom 9.5a，與原
binary 同版，避免引入 `_iobuf` layout 等 ABI 差異。

## fd2.lnk（實測，已驗證 0 undefined）

專案採 Layer-2 src-only 連結：把 `src/` 的 C source 編成 `.obj`、加 vendor lib 連出可跑的
FD2.EXE，讓 linker 自由擺放資料（不下 FAR_DATA / object layout directive）。directive 的
邏輯結構（省略環境相關的絕對路徑）：

```
system dos4g                 # format LE + cstart.obj + dos4gw bind stub
name FD2.EXE                 # 輸出含 DOS bind stub 的 FD2.EXE
file lifemain.obj            # 含 main，擺第一 -> 決定模組內部名
file <...>.obj               # 其餘全部 src .obj
reference AIL_startup        # 決定取用程式庫模組的次序，見下
reference sqrt
library ailv3.lib            # Miles AIL（從 libs/ailv3 連入）
library CLIB3S.LIB           # Watcom 9.5a 標準 C runtime（stack-call ABI，配 -3s）
library MATH387S.LIB         # x87 數學 + 387 模擬器的安裝與移除 + softfp
library EMU387.LIB           # x87 FPU 模擬器
option map=fd2.map           # symbol map，不影響 EXE；組語逐條比對關卡以它解析符號
option statics               # map 也列出 static 符號（標記 s），不影響 EXE
option verbose               # map 多一節 Module Segments（每個模組在每個區段的位址與大小），不影響 EXE
```

執行（在 DOSBox-X 內跑 Watcom 9.5a `wlink`）：`wlink @fd2.lnk`。

幾個 load-bearing 的實測結論：

- **`system dos4g` 不自動連 C runtime**。它只負責 format LE + cstart + dos4gw stub；
  CLIB3S / MATH387S / EMU387 這三個 CRT lib 必須顯式 `library` 列出。遊戲只透過 `crt_*`
  wrapper、不直接呼叫 libc 時，`.obj` 內的 default-library 記錄在沒有 libpath 的環境下不會
  被解析，缺這三個 lib 就會全部 undefined。Miles AIL lib 又會引用真 libc（`strcpy` /
  `memset` / `sprintf` / `malloc`），遊戲含浮點運算的目的檔引用 MATH387S 的 `__CHP`、`sqrt` 與 EMU387 的
  `__init_387_emulator`，所以這三個 CRT lib 一定要連。
- **GRAPH.LIB 不需要**：Layer-2 src-only 建置只需 CLIB3S / MATH387S / EMU387 三個 CRT lib
  即達 0 undefined，沒有未解析的 GRAPH 符號。
- **`ailv3.lib` 的外部符號由 src/ 解析**：程式庫引用的 `DLLLOAD.C` 模組函式（`MEM_*`、`VMM_*`、`FILE_*`）與
  兩個配置函式指標不在程式庫內，由 `src/ail/dllload.c` 的 obj 定義（清單見 `../ail/calling_convention.md`「由 src/ 定義的符號」）。
- **`reference` 決定程式庫模組的次序**。wlink 依符號成為 undefined 的先後取用程式庫的模組，每個模組引用的符號排到隊伍的尾端，
  各模組在 `_TEXT`、`_DATA` 等區段的次序就是取用的次序。`AIL_internal_register_mix_globals` 鎖定的範圍比 mixer 的變數多一個 byte，
  原版那個 byte 屬於 MATH387S 的 `math2err`，所以在有 `_DATA` 的模組中，`math2err` 必須緊接在 mixer 之後。這靠兩個 `reference`，次序也不能對調，
  不可當成多餘的刪掉：
  - `reference AIL_startup`：讓音效程式庫的模組最先進入隊伍，mixer 是其中最後取用的一個。少了它，`math2err` 會排到 mixer 之前。
  - `reference sqrt`：讓 `sqrt387` → `math87e` → `math2err` 這一串緊跟在音效程式庫的各層引用之後，`math2err` 才會是 mixer 之後第一個有
    `_DATA` 的模組。少了它，兩者之間會排進別的模組。

  兩個都是程式本來就引用的符號，不會多連任何東西，遊戲目的檔的次序也不變。結果由 `tools/ail_extract/verify_lib.py --exe` 檢查。
- **其他 CRT 模組的次序不重現**：已決定不處理，理由見 `../ail/inventory.md`「ailv3.lib build artifact」。

src-only 連結還身兼**神諭**：資料 / 函式沒補齊時它 link 不過，回報的 undefined symbol 就是
「FD2.EXE 還缺哪些東西在 `src/`」的權威 worklist（以 linker 符號引用為準，比 name-grep 可靠）。

## 編譯旗標（實測）

`src/` 每個 `.c` 都用同一組旗標編譯。建置工具支援兩支編譯器（WCC386 與 WPP386），每個檔用哪一支由 `tools/fd2_build/build_fd2.py` 的 `FILE_CC` 與 `DEFAULT_CC` 決定，兩支的旗標（`CC_CF`）各自透過同名的環境變數 `WCC386`、`WPP386` 傳入；遊戲檔都是 WPP386（原版的遊戲函式是 C++ 編譯器的輸出），兩組旗標相同。唯一的例外是 `ail/dllload.c`：它用 WCC386，命令列上另加 `-4s`（原版的這個模組是音效程式庫隨附、另外編譯的 `DLLLOAD.C`，見 `../original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」；表在 `tools/fd2_build/build_fd2.py` 的 `FILE_CF`）：

```sh
wpp386 -bt=dos4g          # build target = DOS/4G（LE format）
       -fp5 -fpi          # 原版 FP 模型：直接輸出 x87 指令，並引用 387 模擬器的初始化
       -3s                # 386 stack-call ABI（對應 CLIB3S）
       -zp4               # struct pack 4 byte
       -i=include -i=...  # header search path（src/include + vendor AIL header）
```

- **不給 `-m` 選項**，也就是 flat 記憶體模型（`-mf`，兩個編譯器的預設），與原版的遊戲函式和音效程式庫的 `DLLLOAD.C` 模組相同
  （證據見 `../original_compiler.md`「記憶體模型」）。
- **`-fpi` 不能換成 `-fpi87`**。兩者的程式碼相同，但只有 `-fpi` 讓含浮點運算的目的檔引用 `__init_387_emulator`，把
  387 模擬器連進來；原版有連結它。依據與模擬器的作用見 `../original_compiler.md`「浮點選項」。
- **不加任何 `-o*` 最佳化旗標**。全部 emit 函數的 asm review 都以此組態（預設最佳化）與原版
  逐指令對照通過。9.5a 不接受 `-oh` / `-ol+`（那是後續 Watcom 版本語法，會報 "Invalid
  optimization option"）。
- **不用 `-s`**（stack-check 旗標）。原版遊戲 function prologue 都有 `PUSH n` / `CALL __CHK`
  stack probe（Watcom 的 C 與 C++ 編譯器預設的 stack-overflow check）；加 `-s` 會拿掉它。4K stack 底下緊鄰
  DGROUP 資料，未偵測的溢位會無聲改寫全域，所以 stack check 維持開啟以對齊原版。
  例外：CRT-equivalent 函式與音效程式庫的 `DLLLOAD.C` 模組在原版全部無探測，在 `src/crt/crt.c` 與
  `src/ail/dllload.c` 用整檔 `#pragma off (check_stack)` 對齊。AIL 的計時器與 audio-mix ISR 在 AIL 私有 DGROUP 堆疊
  （低於 `_STACKLOW`、SS 同 flat selector）上執行，它們呼叫到的函式帶探測就會誤發 "Stack Overflow!" 終止
  （CLIB3S 的 SS 逃生門在 flat model 下永不生效）。手寫組語函式的組語版也以
  `#pragma off/on (check_stack)` 包住、沒有探測（見下）。
- **math 函式以具名的 CRT 函式呼叫**。原版遊戲碼一律呼叫具名的 `sqrt` / `sin` / `cos`（引數走堆疊、double 以
  EDX:EAX 回傳），對 `IF@*` 內部入口零直接 xref。重建版靠 WPP386 得到同樣的呼叫，不需要任何旗標或巨集；WCC386 會改呼叫 `IF@D*`，
  要定義 `__NO_MATH_OPS` 才呼叫具名函式（`-fpi` 與 `-fpi87` 皆然），規則與原因見 `../equivalence/rules.md`「math intrinsic 呼叫形式」。8 個 `IF@*` 中只有 `IF@SQRT`
  與 `IF@DABS` 真正 0 xref；其餘六個（`IF@SIN` / `IF@COS` / `IF@TAN` / `IF@LOG` / `IF@LOG10` /
  `IF@LOG2`）各帶 1 個來自同 module stack-arg sibling wrapper 的 xref，其中 `sin` / `cos` wrapper
  被遊戲碼呼叫，故 `IF@SIN` / `IF@COS` runtime 實際會執行（`tan` / `log*` wrapper 本身 0 game
  xref、不執行）。
- **`FD2_PORTABLE_C` 預設不定義**。src/ 中有兩份實作的手寫組語函式預設編成整個本體寫成
  `#pragma aux` 的組語版，執行的指令與原版逐條相同、沒有 `__CHK` 探測（ADR 0001，建置時由
  組語逐條比對關卡檢查）；加 `-DFD2_PORTABLE_C` 改編可攜 C 版，只用在不跑關卡的 C 版建置
  （`tools/timing/`、`tools/func_io/` 的 `c` 邊，與 `tools/src_ghidra_refine/proto_asmalign_build.py c`）。正式建置
  （`tools/fd2_build/build_fd2.py`）與 replay 建置（`tools/fd2_play/build_replay.py`）必須
  同時定義或同時不定義。

等價鐵則（Layer 1/2/3、時序敏感函式、math intrinsic 例外、手寫組語函式）見
`../equivalence/rules.md`。

## 大型遊戲 data table 放進 object 3（FAR_DATA）

原版 object 3 混了 30 byte 的小 state 變數與 5 KB 的 item table，**無法用單一 size threshold
（`-zdt=N`）解釋**，最合理的原版做法是 source-level 顯式把 segment 改名到 `FAR_DATA` class，
wlink 自動把所有 `FAR_DATA` class segment group 起來變成獨立 LE object（object 3 的形成見
`le_layout.md`）。這屬於 byte-exact 還原原版 layout 才需要的手段；Layer-2 src-only 建置不下
任何 FAR_DATA / object layout directive，直接讓 linker 擺放資料即可（見 `../equivalence/rules.md`
的 Layer-2 政策）。

## 證據鏈：directive <-> binary 對照

每條 wlink directive 對 binary 內哪個特徵負責：

### `system dos4g`

| 來自 binary | 證據 |
|---|---|
| LE format（`'LE'` signature）| `system dos4g` 預設 format LE |
| module_flags `0x200`（PM-compatible bit）| wlink dos4g 預設旗標 |
| obj 1 base = `0x10000` | wlink dos4g 預設 code base |
| EIP = `0x3C964` 指向 `_cstart_`（stock Watcom cstart）| 對應 Watcom 9.5a `cstart.obj _cstart_`，由 `system dos4g` 預設連入 |
| 引用 `data_crt_emu387_*` / `__sys_init_387_emulator` / `__hook387` | 用到 math387s、emu387 與 clib3s 的 `hook387`（須顯式 `library` 連入，非 `system dos4g` 自帶），由遊戲目的檔的 `__init_387_emulator` 引用帶進來|
| 字串 `"RATIONAL DOS/4G"` @ `0x51760`（被 `__hook387` 引用）| DOS/4G 認證字串，在 CLIB3S 的 `hook387` 內 |
| FD2.EXE 含 Watcom DOS bind stub（10424 byte）| `system dos4g` 預設打包 stub |

### `option stack=4K`

| 來自 binary | 證據 |
|---|---|
| Object 2 頂端 `0x556B0` 同時是 ESP 初值與 cmdline_buffer `[0x546B0..0x556AF]` 上限 | stack 區大小 = 0x556B0 - 0x546B0 = 0x1000 = 4 KB |
| Object 2 virtual_size 22192 = 16384 file image + 5808 byte zero-fill | 5808 byte = `_BSS` 落在 file image 之外的後段 (1712 B) + stack (4096 B)；`_BSS` 全長 3268 B，見 `le_layout.md` |

Watcom dos4g 預設 stack 是 8K；FD2 比預設小，所以一定有顯式 `option stack=4K`（或 `=4096` /
`=0x1000`，三者等效）。註：src-only Layer-2 建置不顯式下 `option stack`，讓 linker 用預設值；
`option stack=4K` 屬還原原版 stack size 才需要的 directive。

### `name FD2.EXE`

| 來自 binary | 證據 |
|---|---|
| 包裝過的輸出檔是 FD2.EXE（含 stub + LE）| wlink 預設把 `system dos4g` 的輸出包成 .EXE |
| 內部模組名 = `"f2"`（resident name @ ordinal 0）| 模組名取自 `file` 列表第一個 obj 的 basename，不是 `name` 參數 |

`name FD2.LE` 會輸出 raw LE 不含 stub（與 binary 證據衝突）；`name FD2.EXE` 才會觸發 stub
binding。

### 沒有 `system dos32a` / `system pmodew` / `system causeway`

| 來自 binary | 證據 |
|---|---|
| `__hook387` 引用 `"RATIONAL DOS/4G"` | DOS/4G family（非 PMODE/W、非 CauseWay、非 DOS/32A）|
| FD2.EXE stub 用 `DOS4GPATH` env var、找 `dos4gw.exe` / `dos4g.exe` | DOS/4G family 專用 stub |

### 沒有 `debug all` / `debug watcom`

| 來自 binary | 證據 |
|---|---|
| LE header `debug_info_off = 0`, `debug_info_len = 0` | 完全無 debug section（連結時關掉或事後 `wstrip`）|

### 其他不下的 directive

- **`option map=`、`option statics`**：無證據可推；map 只是文字輸出，不影響 LE binary（實測：加不加 map、加不加
  `statics`，FD2.EXE 與 FD2RP.EXE 都逐 byte 相同）。重建的 `fd2.lnk` 仍一律下這兩個 directive：組語逐條比對關卡
  （`tools/asm_align/`）以 map 解析重建版的符號，`statics` 讓 map 也列出編譯器寫進 `.obj` 的 static 符號（行首位址後
  標記 `s`），組語版引用 static 時才能與原版同名比對；map 也供 `_BSS` 的 layout 檢查。
- **`option verbose`**：同樣只影響 map（實測：FD2.EXE 加不加都逐 byte 相同）。`fd2.lnk` 一律下它：map 多出
  「Module Segments」一節，列出每個模組（含程式庫的模組）在每個區段佔的位址與大小，`tools/code_compare/` 依它把
  沒有名稱的資料歸給自己的模組。
- **`option dosseg`**：16-bit MSC DOSSEG 相容 directive，對 32-bit flat 模型無意義。
- **`runtime windows xxx`**：LE 是 DOS protected mode，不是 Windows VxD / NT。

## 關鍵 compile 旗標的 binary 證據

| 旗標 | 證據 |
|---|---|
| `-bt=dos4g` | LE format + dos4g cstart |
| 不給 `-m` 選項（flat memory model）| 原版的遊戲函式與 `DLLLOAD.C` 模組都是 flat 模型（`-mf`）的輸出（`../original_compiler.md`「記憶體模型」）。small 模型（`-ms`）沒有 binary 證據支持。兩種模型要求的程式庫相同（CLIB3S；`memcpy.obj` 的 42 byte 版本與它逐 byte 相同），目的檔可以混合連結 |
| `-fpi`（或不給，兩者相同）| 遊戲函式直接用 x87 指令，所以不是 `-fpc`；連結了 emu387，`-fpi87` 的目的檔不會帶進它（`../original_compiler.md`「浮點選項」）|
| `-d0` | LE debug_info=0（src-only 建置不顯式加，debug 預設關）|
| `-zp4` | struct pack 4 byte |

## 對原版 .obj 分組的推論（非重建目標）

原版把 source 分成哪些 `.obj`、用什麼檔名分組，LE binary 不保留 source filename，只能從
function / data 的主題推估（chapter / battle / ui / resource / save / dialog / animation /
graphics / audio 等主題群）。Miles AIL 究竟是 AIL3DIG + AIL3MDI 預先 merge 成單一 lib 還是
分兩個 `library` directive 各別讀，兩種寫法產出 byte-identical，無法區分。這些屬「還原原版
連結細節」的推論，**不是本專案 Layer-2 重建的目標**；重建只需上面實測的 src-only fd2.lnk。

## 與其他 KB 交互

- LE binary 細部 layout：`le_layout.md`
- Watcom Easy OMF-386 格式 quirks：`omf_386.md`
- CRT lib 構成與符號 lookup：`../crt/fid_match.md`、`../crt/symbol_inventory.md`
- Miles AIL lib inventory：`../ail/_index.md`
- 四 pool 分類與 emit 路由：`../equivalence/pool_classification.md`
- 等價鐵則與 emission 規則：`../equivalence/rules.md`
- 驗證手段（eqcheck / playthrough golden / 原版差分 等）：`../verification.md`
- 完整建置流程、雙 main 處置、AIL lib staging、實機 playtest：`../build_test/`、`tools/fd2_build/_index.md`
