# CRT 符號 inventory

FD2.LE 內 Watcom 9.5a C runtime 的命名約定，以及必須在 `src/` 內以 C
重寫（不從 vendor lib 連結）的 CRT 角色函式 `crt_equivalent_*` 的具名清單。完整的 Watcom 真符號 inventory（address ↔
lib symbol）在同層 `lookup_9.5a.json`，人類可讀版見 `matched_function_sources.md`。
四 pool 分類與 emit routing 的機制見 `rebuild_info/equivalence/pool_classification.md`。

## CRT 命名約定

`src/` 直接連結 Watcom 9.5a CLIB3S（與原 binary 同版），因此命名以「能被
Watcom linker 直接解析」為目標，分兩類：

- **Watcom 真符號** — 行為 byte-match Watcom 9.5/9.5a/9.5b/9.5c 的 lib obj，或
  語意 1:1 對應。一律沿用 Watcom 原名（`malloc` / `memset` / `fopen` /
  `_nmalloc` / `__filbuf` / `IF@COS` / `__CHK` 等）。lib 端匿名 static（`L$1`）
  合成為 `L$N_<obj>_<purpose>`（如 `L$1_stk_save_ss` / `L$1_sprintf_put_char` /
  `L$1_ioexit_close_streams_with_mask`）。這一整組由 `lookup_9.5a.json` 維護，
  re-emit 後 Watcom 直接連結同名函式（emit_class = link_vendor_lib）。
- **`crt_equivalent_*`** — 行為等價 Watcom CRT 但 byte 不 match 任一 lib obj
  版本，wlink 無法用 lib 解析，因此在 `src/` 端以 behaviour-equivalent 的 C
  函式重寫（全部落在 `src/crt/crt.c`）。

「重寫」清單就是本檔的主體，逐一列於下。原版 `0x36107`～`0x36AE6` 的 18 個函式（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`）
不屬於 CRT，也不是遊戲函式：它們是音效程式庫隨附的支援模組 `DLLLOAD.C`，在 `src/ail/dllload.c` 以原廠名稱定義
（見 `program_info/ail.md` 與 `../original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」）。DOS LE 入口暨 cstart 啟動碼
`_cstart_ @ 0x3C964` 是與 Watcom 9.5a `CSTART3S.ASM` 逐指令相同的 stock vendor
code，走 lookup（由 `system dos4g` 連入 cstart.obj），不屬下列重寫清單。

## `crt_equivalent_*` 具名清單

Ghidra 以 `search_functions_enhanced(name_pattern="^crt_equivalent_", regex=true)`
即得完整清單，逐一如下（依 CRT 角色分組），全部在 `src/crt/crt.c` 以 C 重寫：

**EFLAGS / `_disable` primitive**：
- `crt_equivalent_get_eflags @ 0x3ED58` — `pushfd; pop eax; cli; ret`
  （Watcom `_disable`）。捕捉當前 EFLAGS 到 EAX 並清 IF，供 AIL ISR 進入
  critical section。
- `crt_equivalent_get_eflags_thunk @ 0x37F86` — FD2.LE 中此符號是 5-byte JMP
  進上者的 4-byte primitive。兩個 AIL ISR 以 near CALL 到達，取回先前 EFLAGS 後於離開
  critical section 時 PUSH+POPFD 還原。

**FPE / matherr / linker padding stub**：
- `crt_equivalent_atexit_default_stub @ 0x36DE3` — 結束時呼叫的三個函式指標
  `data_crt_exit_hook_1_fnptr`～`_3_fnptr`（0x527D8、0x527DC、0x527E0）的初值，1-byte RET no-op。
  `exit` 呼叫前兩個、`_exit` 呼叫後兩個（0x36DE7、0x36DED、0x36DF9、0x36DFF），沒有指令改寫它們。
  位址被取用（DATA ref），必須是真正可呼叫的函式，不能被摺除。
- `crt_equivalent_fpe_default_handler @ 0x3D26E` — SIGFPE / FPU 例外的預設
  1-byte RET no-op；FPE dispatch slot（0x5283C）初值指向它，未安裝
  signal(SIGFPE) 時的例外落在此 RET 即無害返回。位址被 DATA ref，須保留為真函式。
- `crt_fpu_state_noop @ 0x4CBCE` — 1-byte RET，FPU 狀態存取指標 0x539A0、0x539A4 的初值；
  由程式庫連結進來，不由 src/ 定義。
- `crt_equivalent_matherr_default_thunk @ 0x4D340` — matherr 使用者 handler slot
  （0x539A8）的預設值；此 slot 值在 FD2.LE 中是 5-byte `JMP 0x4D8EA`。`_matherr` 讀 slot 並 CALL
  它；回傳 0 代表「未處理」，`_matherr` 續走預設行為。位址被 DATA ref，須保留為
  真函式。
- `crt_equivalent_matherr_default_return_zero @ 0x4D8EA` — 上者 JMP 的目標，
  「return 0」primitive（`push ebp; mov ebp,esp; xor eax,eax; pop ebp; ret`）。

CRT 初始化／結束常式表 `@ 0x539A0..0x539EB`（`_DATA` 尾端，見 `../link/le_layout.md`）：
前 16 byte 是三個獨立的變數：`data_crt_fpu_state_save_restore_fnptrs`（0x539A0，儲存與還原 FPU 狀態的兩個
函式指標，初值都是 `0x4CBCE`）、matherr handler slot `@0x539A8`（預設值 = 上述
`_matherr_default_thunk @ 0x4D340`）、`data_crt_ftos_max_precision`（0x539AC，`_SetMaxPrec` 寫入，初值
`0x11`）。接著是兩張由 6-byte 紀錄組成的表。
每筆紀錄：+0 byte 已執行旗標（走訪時跳過值為 2 者，呼叫後設成 2）、+1 byte 優先度、+2 dword 常式
指標（LE fixup；0 表示不呼叫）。兩張表都以固定位址界定，沒有終止紀錄；表後的 0x539EC 起是 FD2 的
全域變數。

- **XI 初始化表** `data_crt_xi_init_table @ 0x539B0..0x539DF`（8 筆）：`__InitRtns @ 0x45D9A` 在啟動時
  每次挑尚未執行、優先度最小的一筆呼叫。依序為 `L$1_stk_save_ss`（0x20）、
  `__delay_init`（0x20）、`__setEFGfmt`（0x20）、`__init_387_emulator @ 0x3CBCC`
  （0x01）、`__chk8087`（0x02）、`__Init_Argv`（0x20）、`__InitFiles`（0x20）、`__setenvp`（0x20）。
- **YI 結束表** `data_crt_yi_fini_table @ 0x539E0..0x539EB`（2 筆）：`__FiniRtns @ 0x45DDD` 在結束時每次挑
  尚未執行、優先度最大的一筆呼叫。依序為 `__fini_387_emulator @ 0x3CBD1`（0x01）、`__full_io_exit`（0x20）。

`__init_387_emulator` / `__fini_387_emulator` 是 EMU387 `386inite.obj` 的公開符號（5-byte JMP thunk，分別
跳到 `__sys_init_387_emulator` / `__sys_fini_387_emulator`），該模組同時提供兩張表各一筆紀錄。各常式依位址
對回 `matched_function_sources.md`。emit_action = link_vendor_lib（紀錄由各 `.obj` 的 XI／YI 段經 wlink
合併，不 emit C source）。

上述兩個 thunk（`_get_eflags_thunk` / `_matherr_default_thunk`）在原 binary 是
tail-JMP 進另一個獨立符號，其相對位移無法用純 `#pragma aux` 位元組編碼；`src/`
以只被呼叫、不被取址的 in-line `#pragma aux` helper 承載原始 opcode / JMP，再由
真正 out-of-line 的 wrapper 提供 PUBDEF。這屬 Layer 2（功能等價）——byte-exact
去重的 JMP-to-shared-target 結構是 Layer 3 細節，本專案不追求。細節見
`src/crt/crt.c` 每個函式的註解。

## 模組內的 static 常式

CRT 模組中沒有 PUBDEF、只由同一模組呼叫的常式，在 Ghidra 各是一個 `crt_*` 函式（例如
`crt_fopen_into_stream @ 0x36EBC`、`crt_format_dispatch_one_spec @ 0x3E2C9`、
`crt_emu387_install @ 0x45E67`）；名稱依 asm 的行為取，不是 Watcom 的原名。它們由連結所屬模組得到，
不 emit C source。`lookup_9.5a.json` 的 `body_size` 量到下一個 PUBDEF 為止，包含緊接在後面的 static 常式，
所以比 Ghidra 的函式本體大。

## 重建版沒有連結的模組

原版有、重建版的 wlink map 沒有的程式庫模組如下，都由 387 模擬器帶進來。其餘 CRT 函式所在的模組重建版都有連結。
只含資料、沒有函式的模組不在這個比對內；下表五個模組引用的符號，除了彼此的以外，重建版都有定義，所以它們沒有
另外帶進只含資料的模組。清單由 `tools/fd2_build/crt_modules.py` 列出，同資料夾的 `test_crt_modules.py` 檢查它與
下表一致。

| 模組 | 原版的函式 | 為什麼原版有 |
| --- | --- | --- |
| `386inite` | `__init_387_emulator @ 0x3CBCC`、`__fini_387_emulator @ 0x3CBD1` | 推論：原版至少有一個含浮點運算的目的檔以 `-fpi` 編譯。同一段程式以 `-fpi` 編譯會引用 `__init_387_emulator`，以 `-fpi87` 編譯不會，重建版的編譯旗標是 `-fpi87`；原版是哪些目的檔沒有逐檔確認 |
| `d_setvec` | `_dos_setvect @ 0x4D306` | 只有 `__hook387` 呼叫（0x49975） |
| `dosinite` | `__sys_init_387_emulator @ 0x45E36`、`__sys_fini_387_emulator @ 0x45FB6` | 只有 `386inite` 的兩個函式跳來或呼叫（0x3CBCC、0x3CBD1） |
| `emu387` | `__int7_pl3 @ 0x49D74`、`__int7 @ 0x49D98` | 位址由 `dosinite` 的程式（0x45EC9、0x45F2F、0x45F70、0x45F80）與 `__hook387`（0x4996E）取用，裝成 7 號中斷的處理程式 |
| `hook387` | `__hook387 @ 0x498D6`、`__unhook387 @ 0x499A5` | 只有 `dosinite` 的程式呼叫（0x45F14、0x45F20、0x4600E、0x46017） |

`initargv`（`__Init_Argv @ 0x46114`）兩邊都有。編譯器只在 main 有參數時引用 `_argc`，把定義它的 `argcargv` 與其 XI 紀錄引用的
`initargv` 帶進來（9.5a 的 WCC386 與 WPP386 都是如此；不論回傳型別，參數一個、兩個或三個都會引用，沒有參數就不會），所以
原版的 main 有參數，`src/life/main.c` 也宣告了參數。

## 三角函數 worker 歸屬（正典）

`crt_emu387_int7_trig_worker_4c630 @ 0x4C630`（503 bytes）是 x87 `FSIN`、`FCOS`、
`FSINCOS`、`FPTAN` 共用的軟體模擬 worker（ESI = 0 正弦、2 餘弦、1 正切，入口 0x4C827、0x4C831、
0x4C83E），位在 `__int7`（EMU387 software-FPU emulator，`emu387.obj`）
已 byte-match 的 PUBDEF body（0x49D98..0x4CBCD）內部。它無獨立 PUBDEF，是 `__int7`
的內部 subroutine（Ghidra 只是額外把它 carve 成一個 Function entity），靠連結同一
`__int7` module 解析（emit_class = link_vendor_lib），**不 emit C source，也不屬
`crt_equivalent_*`**。它與走硬體 FPTAN 的 trig387 public entry `IF@TAN @ 0x3C8AB`
無關（無硬體 387 時 FPTAN 觸發 INT 7 → `__int7` opcode dispatch）。

## Static-link duplicates

少數 helper 因 Watcom RTL 內多個 .obj 各帶一份而在 FD2.LE 出現多個 address。
Ghidra 以 name+address 為 unique key，接受同名 function，KB 不另加 suffix：

- `delay @ 0x375B2`（CLIB3S 的 `delay` 進入點，5 byte 的 `JMP`，轉入 `__delay`；遊戲程式碼有
  184 個呼叫點直接呼叫它）/ `__delay @ 0x3DCCD`（0 direct caller，唯一 xref 是該進入點的 JMP）
  — Watcom CRT delay：一份實作（`__delay`）加一個進入點，非兩份完整 copy。參數是呼叫者推入的
  毫秒數：`__delay` 把它乘上 `data_crt_delay_calibration_counter`（0x541B0）的校正值、加 0x1F4
  後除以 0x3E8，得到 `INT 21h AH=2Ch` 的呼叫次數，值為 0 時不等待。
- `__exit @ 0x3CB91` / `__exit_with_msg @ 0x3CB93` — terminate wrapper 系列，
  連結 Watcom CRT 後對 binary 影響為 0。
- `crt_equivalent_get_eflags @ 0x3ED58`（0 caller）/
  `crt_equivalent_get_eflags_thunk @ 0x37F86`（2 callers）— `_disable` primitive
  加 thunk，兩份都行為等價，在 `src/` 端以 C 重寫。
