# CRT 符號的命名與歸屬

這份文件說明 `FD2.LE` 中 Watcom 9.5a 執行期程式庫（CRT）的函式怎麼命名、Ghidra 沒有使用程式庫原名的函式是什麼、啟動與結束時的常式表，
以及哪些模組是因為編譯器加上的引用才連結進來的。

- 每個位址對應程式庫的哪個符號與模組：[`matched_function_sources.md`](matched_function_sources.md)，資料檔是 [`lookup_9.5a.json`](lookup_9.5a.json)。
- 函式的四類分類：[`pool_classification.md`](../equivalence/pool_classification.md)。

## CRT 命名約定

原版的 CRT 函式全部來自 Watcom 9.5a 的程式庫模組。重建版連結同一版的程式庫，不需要在 `src/` 重寫。Ghidra 中的名稱分成下列幾種：

| 名稱 | 用在哪裡 |
| --- | --- |
| Watcom 原名，例如 `malloc`、`_nmalloc`、`__filbuf`、`IF@COS`、`__CHK` | 目的檔中有公開名稱（PUBDEF）的函式；例外是 `__FpAbort`，它沒有公開名稱 |
| `L$N_<模組>_<用途>`，例如 `L$1_stk_save_ss`、`L$1_sprintf_put_char`、`L$1_ioexit_close_streams_with_mask` | 沒有公開名稱、但收錄在 `lookup_9.5a.json` 的模組內常式 |
| `crt_*`，例如 `crt_fopen_into_stream` | 其他沒有公開名稱的常式，見「模組內的 static 常式」 |
| `L_CmpBigInt_*` | `i64tos` 模組中 `__CmpBigInt` 取得常數表位址的兩小段程式（0x4DA53、0x4DB08） |
| `crt_equivalent_*` | 四個預設的處理常式，也來自程式庫，但 Ghidra 用自訂的名稱，見下一節 |

下列兩組函式位在 CRT 函式的附近，但不屬於 CRT：

- 0x36107～0x36AE6 的 18 個函式（`MEM_*`、`VMM_*`、`DLL_*`、`FILE_*`）是音效程式庫隨附的支援模組 `DLLLOAD.C`，重建版定義在 `src/ail/dllload.c`，
  見 [`original_compiler.md`](../original_compiler.md)「音效程式庫的 `DLLLOAD.C` 模組」。
- `AIL_disable_interrupts @ 0x37F86` 屬於音效程式庫，見 [`inventory.md`](../ail/inventory.md)「沒有 log 的公開函式」。

程式的進入點 `_cstart_ @ 0x3C964` 是 Watcom 9.5a 的啟動碼（`CSTART3S.ASM`，在 `CLIB3S.LIB` 的 `cstart` 模組），指令逐條相同。
它由含 `main` 的目的檔所引用的 `_cstart_` 帶進來。

## `crt_equivalent_*` 具名清單

這四個函式與 `crt_fpu_state_noop` 都是函式指標的預設目標，內容與 9.5a 程式庫的模組相同。它們在程式庫中的模組與名稱見
[`matched_function_sources.md`](matched_function_sources.md#沒有列入的程式庫函式)「沒有列入的程式庫函式」。

| 位址 | Ghidra 的名稱 | 內容 | 用途 |
| --- | --- | --- | --- |
| 0x36DE3 | `crt_equivalent_atexit_default_stub` | `RET` | 結束時呼叫的三個函式指標 `data_crt_exit_hook_1_fnptr`（0x527D8）、`data_crt_exit_hook_2_fnptr`（0x527DC）、`data_crt_exit_hook_3_fnptr`（0x527E0）的初值。`exit` 呼叫前兩個（0x36DE7、0x36DED），`_exit` 呼叫後兩個（0x36DF9、0x36DFF）。原版沒有指令改寫這三個指標 |
| 0x3D26E | `crt_equivalent_fpe_default_handler` | `RET` | 浮點例外處理函式指標 `data_crt_sigfpe_handler_fnptr`（0x5283C）的初值，由 `__FPE_exception_`（0x4D3D7）與 `__int7`（0x49FEB）呼叫。原版沒有指令改寫這個指標，所以浮點例外到這裡直接返回 |
| 0x4CBCE | `crt_fpu_state_noop` | `RET` | 儲存與還原浮點單元狀態的兩個函式指標（0x539A0、0x539A4）的初值。旗標 `data_crt_real_coprocessor_type`（0x527F5）不是 0 時，`__init_8087` 會把它們改寫成真正的常式（0x460AB、0x460B5），但 `__chk8087` 呼叫它之前先把這個旗標清成 0（0x460E1），另一個會進入它的 `_fpreset`（0x460CB）沒有任何引用，所以原版執行時不會改寫。也沒有指令讀取這兩個指標 |
| 0x4D340 | `crt_equivalent_matherr_default_thunk` | `JMP 0x4D8EA` | 數學錯誤處理函式指標 `data_crt_matherr_user_handler_fnptr`（0x539A8）的初值。`_matherr` 呼叫它（0x4CCF9），回傳 0 表示沒有處理，`_matherr` 就印出錯誤訊息並設定 `errno` |
| 0x4D8EA | `crt_equivalent_matherr_default_return_zero` | 回傳 0 | 上一列跳到的目標 |

重建版目前與原版不同：程式庫的這些函式都已連結，但 `src/crt/crt.c` 另外定義了四個 `crt_equivalent_*`，除了 0x4D340 那一份跳到 0x4D8EA 那一份之外沒有任何引用，是多出來的程式碼。
`crt_fpu_state_noop` 沒有這種情形。

## 啟動與結束的常式表

`_DATA` 區段的最後 16 byte（0x539A0～0x539AF，擺放見 [`le_layout.md`](../link/le_layout.md)）是三個獨立的變數：

| 位址 | 名稱 | 內容 |
| --- | --- | --- |
| 0x539A0 | `data_crt_fpu_state_save_restore_fnptrs` | 儲存與還原浮點單元狀態的兩個函式指標，初值都是 0x4CBCE |
| 0x539A8 | `data_crt_matherr_user_handler_fnptr` | 數學錯誤處理函式指標，初值是 0x4D340，`_set_matherr` 寫入 |
| 0x539AC | `data_crt_ftos_max_precision` | 初值 0x11，`_SetMaxPrec` 寫入 |

接著（0x539B0～0x539EB）是兩張由 6 byte 紀錄組成的表。每筆紀錄是：

| 位移 | 大小 | 內容 |
| --- | --- | --- |
| +0 | 1 | 已執行旗標：值是 2 的跳過，處理完設成 2 |
| +1 | 1 | 優先度 |
| +2 | 4 | 常式的位址，0 表示不呼叫 |

兩張表都以固定位址界定範圍，沒有終止紀錄。表後的 0x539EC 起是沒有初值的資料（`_BSS`）。每筆紀錄由各模組的 `XI`、`YI` 區段提供，wlink 合併成表，
不需要在 `src/` 定義。

**初始化表** `data_crt_xi_init_table @ 0x539B0`（8 筆，到 0x539DF）由 `__InitRtns @ 0x45D9A` 在啟動時走訪。它每次從尚未執行的紀錄中挑優先度數字最小的一筆，
數字相同時挑位址最大的。

| 第幾筆 | 優先度 | 常式 | 常式的位址 | 執行次序 |
| --- | --- | --- | --- | --- |
| 1 | 0x20 | `L$1_stk_save_ss` | 0x36CD0 | 8 |
| 2 | 0x20 | `__delay_init` | 0x3DC9F | 7 |
| 3 | 0x20 | `__setEFGfmt` | 0x45E20 | 6 |
| 4 | 0x01 | `__init_387_emulator` | 0x3CBCC | 1 |
| 5 | 0x02 | `__chk8087` | 0x460D5 | 2 |
| 6 | 0x20 | `__Init_Argv` | 0x46114 | 5 |
| 7 | 0x20 | `__InitFiles` | 0x468F8 | 4 |
| 8 | 0x20 | `__setenvp` | 0x4CBFD | 3 |

**結束表** `data_crt_yi_fini_table @ 0x539E0`（2 筆，到 0x539EB）由 `__FiniRtns @ 0x45DDD` 在結束時走訪。它每次從尚未執行的紀錄中挑優先度數字最大的一筆，
數字相同時同樣挑位址最大的。

| 第幾筆 | 優先度 | 常式 | 常式的位址 | 執行次序 |
| --- | --- | --- | --- | --- |
| 1 | 0x01 | `__fini_387_emulator` | 0x3CBD1 | 2 |
| 2 | 0x20 | `__full_io_exit` | 0x4693D | 1 |

`__init_387_emulator @ 0x3CBCC` 與 `__fini_387_emulator @ 0x3CBD1` 是 `EMU387.LIB` 的 `386inite` 模組的公開函式，各只有一條 5 byte 的 `JMP`，
分別跳到 `__sys_init_387_emulator` 與 `__sys_fini_387_emulator`。這個模組在兩張表各提供一筆紀錄。

## 模組內的 static 常式

CRT 模組中有些常式沒有公開名稱，也沒有收錄在 `lookup_9.5a.json`，在 Ghidra 多半各是一個 `crt_*` 函式，例如 `fopen` 模組的 `crt_fopen_into_stream @ 0x36EBC`、
`prtf` 模組的 `crt_format_dispatch_one_spec @ 0x3E2C9`、`dosinite` 模組的 `crt_emu387_install @ 0x45E67`。名稱依 asm 的行為取，
不是 Watcom 的原名。`__int7` 內部的常式除了 0x4C630 以外都沒有另外建成函式，算在 `__int7` 的本體裡。這些常式隨所屬的模組連結，不需要在 `src/` 定義。

`lookup_9.5a.json` 的 `body_size` 把緊接在公開函式後面的 static 常式也算進去，所以可能比 Ghidra 的函式本體大；算法與例外見
[`matched_function_sources.md`](matched_function_sources.md) 的欄位說明。

## 由編譯結果帶進來的模組

原版 CRT 函式所在的程式庫模組，重建版全部都有連結；只含資料、沒有函式的模組不在這個比對內。比對的工具是 `tools/fd2_build/crt_modules.py`，
同資料夾的 `test_crt_modules.py` 檢查結果。

下列兩組模組沒有任何遊戲函式呼叫，是編譯器在目的檔中加上的引用帶進來的，改變編譯選項或 `main` 的宣告就可能消失。

**387 模擬器**：含浮點運算的目的檔以 `-fpi` 編譯時引用 `__init_387_emulator`，見 [`original_compiler.md`](../original_compiler.md#浮點選項)「浮點選項」。

| 模組 | 原版的函式 | 由誰帶進來 |
| --- | --- | --- |
| `386inite` | `__init_387_emulator @ 0x3CBCC`、`__fini_387_emulator @ 0x3CBD1` | 遊戲的目的檔 |
| `dosinite` | `__sys_init_387_emulator @ 0x45E36`、`__sys_fini_387_emulator @ 0x45FB6` | `386inite` 的兩個函式（0x3CBCC、0x3CBD1） |
| `hook387` | `__hook387 @ 0x498D6`、`__unhook387 @ 0x499A5` | `dosinite`（0x45F14、0x45F20、0x4600E、0x46017） |
| `emu387` | `__int7_pl3 @ 0x49D74`、`__int7 @ 0x49D98` | `dosinite`（0x45EC9、0x45F2F、0x45F70、0x45F80）與 `__hook387`（0x4996E）取用位址，裝成 7 號中斷的處理程式 |
| `d_setvec` | `_dos_setvect @ 0x4D306` | `__hook387`（0x49975） |

**命令列參數**：`main` 有參數時（不論一個、兩個或三個），`WCC386` 與 `WPP386` 都會在它的目的檔引用 `_argc`，把定義 `_argc` 的 `argcargv` 模組帶進來；這個模組的 XI 紀錄再引用
`__Init_Argv @ 0x46114`，帶進 `initargv` 模組。`main` 沒有參數時不引用 `_argc`，這兩個模組就不會連結。原版有 `__Init_Argv`，
所以原版的 `main` 有參數，`src/life/main.c` 也宣告了參數。

## 387 模擬器的三角函數常式

`crt_emu387_int7_trig_worker_4c630 @ 0x4C630`（503 byte）是 387 模擬器中 `FSIN`、`FCOS`、`FSINCOS`、`FPTAN` 共用的計算常式。
它以 ESI 選擇函數，由三個入口設定：

| 入口 | ESI | 函數 | 使用的指令 |
| --- | --- | --- | --- |
| 0x4C827 | 0 | 正弦 | `FSIN`、`FSINCOS` |
| 0x4C831 | 2 | 餘弦 | `FCOS`、`FSINCOS` |
| 0x4C83E | 1 | 正切 | `FPTAN` |

它位在 `emu387` 模組的 `__int7` 範圍（0x49D98～0x4CBCD）之內，沒有公開名稱，只由 `__int7` 使用，Ghidra 把它另外建成一個函式。
它隨 `emu387` 模組連結，不需要在 `src/` 定義，也不屬於 `crt_equivalent_*`。

`IF@TAN @ 0x3C8AB`（`trig387` 模組）是另一個函式，直接執行 `FPTAN` 指令。沒有浮點單元而安裝了模擬器時，這條指令觸發 7 號中斷，由 `__int7` 執行到上面的常式。

## 同一功能的多個進入點

- **等待毫秒數**：`delay @ 0x375B2`（`delayxib` 模組）只有一條 5 byte 的 `JMP`，跳到 `__delay @ 0x3DCCD`（`delay` 模組）。遊戲呼叫的是 `delay`，
  `__delay` 沒有其他呼叫者。參數是呼叫者推入的毫秒數，值是 0 時立刻返回。其餘情形把毫秒數乘上 `data_crt_delay_calibration_counter`（0x541B0）、
  加 0x1F4、除以 0x3E8（也就是除以 1000 並四捨五入），得到 `INT 21h AH=2Ch`（讀取時間）的呼叫次數，至少 1 次。校正值是 `__delay_init` 在啟動時
  量出的一秒內能呼叫幾次。
- **結束程式**：`__exit @ 0x3CB91` 跳到 `__exit_with_msg @ 0x3CB93` 的後半段（0x3CBB6），只執行 `__FiniRtns` 並以結束碼返回 DOS；`__exit_with_msg` 先印出訊息。
  兩者都在 `cstart` 模組。`_exit` 呼叫 `__exit`；堆疊溢位（`__STKOVERFLOW`）與缺少浮點支援（`__FpAbort`）呼叫 `__exit_with_msg`。

## 近堆積描述子的前 8 byte

`_nmalloc` 與 `_nfree` 使用的描述子從 0x527B0 開始，共 0x28 byte。配置、釋放與擴充的程式只使用 +8 以後的欄位，前 8 byte 在原版中一直是 0。
它們在 9.5a 的程式庫中的用途是：

- **+0**：只有 `nheapmin` 模組（`_heapshrink`、`_heapmin` 等）使用，縮小堆積時從它減去縮小的長度。原版沒有連結這個模組。
- **+4**：`CLIB3S.LIB` 中沒有任何程式使用。
