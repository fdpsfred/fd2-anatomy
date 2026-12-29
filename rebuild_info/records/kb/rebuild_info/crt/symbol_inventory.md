# rebuild_info/crt/symbol_inventory.md

判斷者：agent
commit：3ef0fe425

## L3-7 4:bbabd954731b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文件的範圍 | repo rebuild_info/crt/symbol_inventory.md | 修改 | 原寫含有「必須在 src/ 內以 C 重寫」的函式清單；那些函式其實是程式庫的模組，不必重寫 |
| 符號與模組的對照 | repo rebuild_info/crt/matched_function_sources.md；repo rebuild_info/crt/lookup_9.5a.json | 改成連結 | 原來只寫檔名，改成連結並說明用途 |
| 四類分類 | repo rebuild_info/equivalence/pool_classification.md | 改成連結 | 原來只寫路徑，改成連結 |

## L11-28 14:18f6295b9053

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版的 CRT 函式全部來自 9.5a 的模組，重建版連結同一版 | run 逐筆比對 lookup 的 204 筆與 9.5a 目的檔，程式碼與 FD2.LE 相同（略過重定位欄位），沒有一筆缺 9.5a；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386；run `python tools/fd2_build/crt_modules.py` 沒有輸出、exit 0；run `python tools/fd2_build/test_crt_modules.py` 4 項 OK | 修改 | 原寫其中的 crt_equivalent_* 不符合任何版本的目的檔、要在 src/ 重寫；它們的 byte 與 9.5a 的 exit、crwdata、__mtherr、matherr 模組相同 |
| 有公開名稱的函式用 Watcom 原名 | repo rebuild_info/crt/lookup_9.5a.json；ghidra 0x36D16 malloc；ghidra 0x36CD7 __CHK；ghidra 0x46B41 __FpAbort；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 原寫「byte 相同或語意 1:1 對應」，實際上全部是目的檔相同；補上沒有公開名稱的例外 __FpAbort |
| L$N_<模組>_<用途> 是收錄在 lookup 的無公開名稱常式 | ghidra 0x36CD0；ghidra 0x377C3；ghidra 0x46957；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 原寫 Watcom 會直接連結同名函式；這些名稱是合成的，程式庫沒有，常式是隨模組連結的 |
| L_CmpBigInt_* 是 i64tos 模組的兩小段程式 | ghidra 0x4D93E, 0x4DA53, 0x4DB08；run 列出 ghidra_snapshot/functions.txt 中位在程式庫模組範圍內、不在 lookup 也不以 crt_ 開頭的函式，只有這兩個；ext WATCOM 9.5a 的 LIB386 | 修改 | 原來的命名分類漏列這一種 |
| crt_* 是其他沒有公開名稱的常式 | ghidra 0x36EBC crt_fopen_into_stream；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 原來的命名分類漏列這一種 |
| 四個 crt_equivalent_* | ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x3D26E crt_equivalent_fpe_default_handler；ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero | 修改 | 原寫 wlink 無法用程式庫解析而必須重寫，不成立；0x3D26E 在目的檔中沒有公開名稱，所以寫成 Ghidra 用自訂的名稱 |
| 0x36107～0x36AE6 的 18 個函式屬於 DLLLOAD.C | ghidra 0x36107-0x36AE6；src src/ail/dllload.c:76-76 DLL_read；repo rebuild_info/original_compiler.md | 改成連結 | 原來引用兩份文件，只留正本的連結 |
| AIL_disable_interrupts 屬於音效程式庫 | ghidra 0x37F86 AIL_disable_interrupts；repo rebuild_info/ail/inventory.md；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 改成連結 | 原寫它的行為與 Watcom 的 _disable 相同；_disable 只有 CLI、RET，不回傳 EFLAGS，兩者不同。細節留在正本 |
| _cstart_ 與 CSTART3S.ASM 逐條相同 | ghidra 0x3C964 _cstart_；ext WATCOM 9.5a 的 SRC/STARTUP/386/CSTART3S.ASM | 保留 |  |
| _cstart_ 由含 main 的目的檔帶進來 | run 讀目前建置的全部目的檔的 EXTDEF，只有 LIFEMAIN.OBJ 引用 _cstart_；ext WATCOM 9.5a 的 BINB/WLSYSTEM.LNK | 修改 | 原寫由 system dos4g 連入；那個設定只有程式庫路徑、stub 與格式 |

## L32-41 9:d9f894459ece

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 都是函式指標的預設目標，內容與程式庫模組相同；模組與名稱見正本 | ghidra 0x527D8-0x527E3；ghidra 0x5283C；ghidra 0x539A0-0x539AB；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386；repo rebuild_info/crt/matched_function_sources.md | 改成連結 | 模組與原名的正本在那份文件。原來列出的 search_functions_enhanced 查詢實跑得到 0 筆（regex 沒有作用），刪除 |
| 0x36DE3 是三個結束指標的初值，exit、_exit 各呼叫兩個，沒有指令改寫 | ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x36DE7, 0x36DED, 0x36DF9, 0x36DFF, 0x527D8, 0x527DC, 0x527E0 | 保留 |  |
| 0x3D26E 是浮點例外指標的初值，兩處呼叫，沒有指令改寫 | ghidra 0x3D26E crt_equivalent_fpe_default_handler；ghidra 0x5283C, 0x4D3D7, 0x49FEB | 修改 | 原寫「未安裝 signal(SIGFPE) 時」；原版沒有任何寫入這個指標的指令 |
| 0x4CBCE 是浮點狀態指標的初值，原版執行時不會被改寫，也沒有指令讀取 | ghidra 0x4CBCE crt_fpu_state_noop；ghidra 0x539A0, 0x539A4, 0x460A2-0x460B5, 0x460CB-0x460D4, 0x460DF-0x460F6, 0x4610C, 0x527F5 | 修改 | 原來只寫是初值；補上 `__init_8087` 的改寫條件，以及啟動時 `__chk8087` 先清掉旗標、`_fpreset` 沒有引用，所以改寫的指令不會執行 |
| 0x4D340 是數學錯誤指標的初值，回傳 0 時 _matherr 印訊息並設定 errno | ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x4CCF9, 0x4CD02-0x4CD5E, 0x4D3BE, 0x539A8 | 修改 | 原寫「續走預設行為」，改寫成實際的行為 |
| 0x4D8EA 回傳 0 | ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero | 保留 |  |

## L43-44 2:7d00044dc327

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版已連結程式庫的函式，crt.c 的四個是沒有引用的多餘程式碼 | src src/crt/crt.c:41-44 crt_equivalent_atexit_default_stub；run 讀目前建置的 wlink map：exit、crwdata、save8087、__mtherr、matherr 模組都在，crt_equivalent_* 四個符號標 * 或 +（沒有外部引用） | 修改 | 原寫 crt.c 的四個函式是必要的重寫，並描述 src/ 以 #pragma aux 編出 JMP；兩者都不影響執行，改寫成現況 |

## L48-65 14:b901c3b5698f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個變數與初值、寫入者 | ghidra 0x539A0 data_crt_fpu_state_save_restore_fnptrs；ghidra 0x539A8 data_crt_matherr_user_handler_fnptr；ghidra 0x539AC data_crt_ftos_max_precision；ghidra 0x4CCE7 _set_matherr；ghidra 0x4CD79 _SetMaxPrec | 保留 |  |
| 紀錄的格式與旗標 | ghidra /crt_xi_init_entry；ghidra 0x45DB0-0x45DD6, 0x45DF3-0x45E19 | 保留 |  |
| 以固定位址界定、沒有終止紀錄，表後是 _BSS | ghidra 0x45D9E, 0x45DA3, 0x45DE1, 0x45DE6, 0x539EC, 0x3CB57 | 修改 | 原寫表後是 FD2 的全域變數；那一段也有 CRT 與 AIL 的資料 |
| 由各模組的 XI、YI 區段合併 | run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 保留 |  |

## L67-79 12:d070049a3aa5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| __InitRtns 挑優先度最小的，相同時挑位址最大的 | ghidra 0x45D9A __InitRtns；ghidra 0x45DB5-0x45DC2 | 修改 | 原來沒有說明優先度相同時的次序；比較用 JA，相等時換成後面那一筆 |
| 8 筆紀錄的優先度與常式 | ghidra 0x539B0-0x539DF data_crt_xi_init_table；ghidra 0x36CD0；ghidra 0x3DC9F __delay_init；ghidra 0x45E20 __setEFGfmt；ghidra 0x3CBCC __init_387_emulator；ghidra 0x460D5 __chk8087；ghidra 0x46114 __Init_Argv；ghidra 0x468F8 __InitFiles；ghidra 0x4CBFD __setenvp | 保留 |  |
| 執行次序 | ghidra 0x539B0-0x539DF, 0x45DB5-0x45DC2 | 修改 | 新增，由表的內容與挑選規則得出 |

## L81-87 6:ece70103ba26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| __FiniRtns 挑優先度最大的，相同時挑位址最大的 | ghidra 0x45DDD __FiniRtns；ghidra 0x45DF8-0x45E05 | 修改 | 補上相同時的次序 |
| 2 筆紀錄與執行次序 | ghidra 0x539E0-0x539EB data_crt_yi_fini_table；ghidra 0x3CBD1 __fini_387_emulator；ghidra 0x4693D __full_io_exit | 保留 |  |

## L89-90 2:d1c5f302381a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 386inite 的兩個公開函式各是一條 JMP，並在兩張表各提供一筆 | ghidra 0x3CBCC __init_387_emulator；ghidra 0x3CBD1 __fini_387_emulator；ghidra 0x45E36 __sys_init_387_emulator；ghidra 0x45FB6 __sys_fini_387_emulator；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 保留 |  |

## L94-99 5:db6096cf3a18

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個例子的模組與沒有公開名稱 | ghidra 0x36EBC crt_fopen_into_stream；ghidra 0x3E2C9 crt_format_dispatch_one_spec；ghidra 0x45E67 crt_emu387_install；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 補上所屬模組；刪去「只由同一模組呼叫」以外的重複說明 |
| 多半各是一個 crt_* 函式，__int7 內部的常式除了 0x4C630 都算在它的本體裡 | ghidra 0x49D98 __int7；ghidra 0x4C630 crt_emu387_int7_trig_worker_4c630；ghidra 0x4C66C, 0x4C69A, 0x4C755；repo ghidra_snapshot/functions.txt | 修改 | 原寫每個都是一個 `crt_*` 函式；0x4B502、0x4C1D3、0x4CB34 這些被呼叫的常式沒有另建成函式 |
| body_size 的算法 | repo rebuild_info/crt/matched_function_sources.md | 改成連結 | 原寫一律量到下一個公開名稱；有三個例外，改連到正本 |

## L103-104 2:cdd8687927c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版全部都有連結，只含資料的模組不在比對內 | run `python tools/fd2_build/crt_modules.py` 沒有輸出、exit 0；run `python tools/fd2_build/test_crt_modules.py` 4 項 OK；repo tools/fd2_build/crt_modules.py；repo tools/fd2_build/test_crt_modules.py | 保留 |  |

## L106-116 9:d8090b524fcf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 由編譯器加上的引用帶進來 | run 讀目前建置的全部目的檔的 EXTDEF：6 個遊戲目的檔引用 __init_387_emulator，LIFEMAIN.OBJ 引用 _argc；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 保留 |  |
| -fpi 才引用 __init_387_emulator | repo rebuild_info/original_compiler.md | 改成連結 | 原來只寫檔名，改成連結 |
| 五個模組的函式與引用者 | ghidra 0x3CBCC, 0x3CBD1, 0x45F14, 0x45F20, 0x4600E, 0x46017, 0x45EC9, 0x45F2F, 0x45F70, 0x45F80, 0x4996E, 0x49975；ghidra 0x498D6 __hook387；ghidra 0x499A5 __unhook387；ghidra 0x49D74 __int7_pl3；ghidra 0x49D98 __int7；ghidra 0x4D306 _dos_setvect；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 保留 |  |

## L118-120 3:838cb85c8c8b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| main 有參數才引用 _argc，經 argcargv 帶進 initargv | run 讀目的檔的 EXTDEF：宣告 `void main(int argc, char **argv)` 的 LIFEMAIN.OBJ 引用 _argc，宣告 `void main(void)` 的舊建置不引用；run 以 WCC386 與 WPP386 的正式旗標編譯 main 有零到三個參數的小檔，兩個編譯器都是一到三個參數時引用 _argc、沒有參數時不引用；run `python tools/fd2_build/crt_modules.py` 對舊建置的 map 列出缺 initargv；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386；commit c47448654 | 修改 | 原寫兩個編譯器都如此，而且一到三個參數都會引用；沒有留下能重現的紀錄，只保留看得到證據的部分 |
| 原版的 main 有參數 | ghidra 0x46114 __Init_Argv；ghidra 0x539D0；src src/life/main.c:55-56 main | 保留 |  |

## L124-136 10:4654c6204336

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 503 byte，三個入口與 ESI | ghidra 0x4C630 crt_emu387_int7_trig_worker_4c630；ghidra 0x4C827-0x4C84A | 保留 |  |
| 各指令使用的入口 | ghidra 0x4ACC8, 0x4ACD8, 0x4AD48, 0x4ADD2, 0x4ADE6, 0x4ADF2, 0x4ADF6, 0x4AE88, 0x4AEC6, 0x4AED4, 0x4AEE1 | 修改 | 原來沒有寫 FSINCOS 同時用正弦與餘弦；由跳躍表的項次對應到指令 |
| 在 __int7 的範圍內、只由它使用 | ghidra 0x49D98 __int7；ghidra 0x4C82A, 0x4C837, 0x4C844；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 保留 |  |
| IF@TAN 直接執行 FPTAN，模擬時才經 7 號中斷 | ghidra 0x3C8AB；ghidra 0x3C8B4, 0x3C8FE, 0x45E67 | 保留 |  |

## L140-145 6:bdea0700b1b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| delay 與 __delay 的關係、模組與呼叫者 | ghidra 0x375B2 delay；ghidra 0x3DCCD __delay；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 原寫 184 個呼叫點，現在的呼叫參考是 185 個；數字沒有用處，刪去 |
| 毫秒數換算與至少一次 | ghidra 0x3DCD2-0x3DD04, 0x541B0 | 修改 | 原來沒有說明換算結果是 0 時仍呼叫一次 |
| 校正值的意義 | ghidra 0x3DC9F __delay_init；ghidra 0x3DCA1-0x3DCC4 | 修改 | 新增；先等秒數改變，再數到下一次改變 |
| __exit 與 __exit_with_msg | ghidra 0x3CB91 __exit；ghidra 0x3CB93 __exit_with_msg；ghidra 0x36E08, 0x36D11, 0x46B48；run 以 OMF 解析程式讀 9.5a 的 CLIB3S.LIB、EMU387.LIB、MATH387S.LIB，列出模組的 PUBDEF、EXTDEF 與區段內容；ext WATCOM 9.5a 的 LIB386 | 修改 | 原寫成「多個 .obj 各帶一份的重複函式」；它們是同一模組的兩個進入點 |

## L149-153 4:6e94c1d76d7e

commit：0ebf56284

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 描述子的位置與大小，原版只使用 +8 以後的欄位 | ghidra 0x36D26 _nmalloc；ghidra 0x527B0-0x527D7；run 列出 FD2.LE 中目標在 0x527B0～0x527B7 的 fixup，只有 `_nmalloc`（0x36D4A）與 `_nfree`（0x37432）取用起點位址當參數；run 反組譯 `memalloc` 模組，`__MemAllocator` 與 `__MemFree` 以 EBX 存取的位移是 +8～+0x24；run 列出 `grownear` 模組對 `__nheapblk` 的引用，是 +8、+0xC、+0x10、+0x14、+0x20 | 修改 | 新增 |
| 前 8 byte 是 0 | ghidra 0x527B0-0x527B7；data FD2.LE+0x4fcf8-0x4fcff | 修改 | 新增；初值是 0，沒有指令寫入 |
| +0 只有 nheapmin 使用，原版沒有連結它 | run 列出 9.5a 的 CLIB3S.LIB 中所有引用 `__nheapblk` 的模組並反組譯，只有 `nheapmin` 以 `SUB [__nheapblk+0],EBX` 改寫 +0，EBX 是縮小的長度，之後呼叫 `__brk`；run 在 FD2.LE 搜尋 `nheapmin` 的程式碼片段，沒有找到；ext WATCOM 9.5a 的 LIB386/DOS/CLIB3S.LIB | 修改 | 新增 |
| +4 沒有程式使用 | run 同上，沒有模組引用 `__nheapblk`+4，以指標存取描述子的 `memalloc` 也沒有用到 +4；ext WATCOM 9.5a 的 LIB386/DOS/CLIB3S.LIB | 修改 | 新增 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同名的 helper 因多個目的檔各帶一份而出現在多個位址，Ghidra 接受同名函式 | run 統計 ghidra_snapshot/functions.txt，沒有同名的函式 | 刪除 | 原在「Static-link duplicates」；列出的兩組都不是重複的函式 |
| emit_class、emit_action 的值 | repo tools/program_analysis/build_call_graph.py | 刪除 | 內部的分類代號，已改用「隨模組連結、不需要在 src/ 定義」說明 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| CSTART3S.ASM | Watcom 9.5a 附的啟動碼原始檔，不在 repo 內 |
