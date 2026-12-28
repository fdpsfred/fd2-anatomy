# rebuild_info/link/code_coverage.md

判斷者：agent
commit：93a3aa607

## L3-6 4:fadd05881050

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| object 1 是唯一帶 0x0004 旗標的 object | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，objects.tsv 三個 object 的旗標是 0x2045、0x2043、0x2043 | 保留 |  |
| 本文件的範圍與檢查工具 | repo tools/coverage/coverage.py；repo tools/coverage/_index.md | 修改 | 純文字路徑改成 Markdown 連結 |

## L8-9 2:9f94a8fedcde

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 的區塊都不可執行 | run Ghidra script 列出四個記憶體區塊，execute 旗標全是 false | 保留 |  |
| `find_code_gaps` 只掃可執行區塊，回傳 0 筆 | run Ghidra MCP `find_code_gaps`，total 0，工具說明寫明只找 executable memory | 保留 |  |

## L13-28 16:9161c0672c82

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲函式本體只有指令；跳出的流程都落在函式內的指令起點；指向遊戲程式碼的 fixup 全是入口 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，228 筆 fixup 都是 entry=1 | 保留 |  |
| 不屬於任何函式的 byte 沒有遊戲程式碼 | ghidra 0x10000-0x4EBD8；run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，逐段判斷見下表 | 保留 |  |
| 每一條指令都屬於某個函式；函式以外只有資料與少數未定義的填充 byte | ghidra 0x360FF-0x36106；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；repo src/ail/dllload.c:335 | 修改 | 補上 `DLLLOAD.C` 的 8 byte 初值，原文的分類沒有列它；這 8 byte 在 Ghidra 中是兩個 `char[4]` |
| 遊戲函式沒有指向程式碼的 fixup 或缺少 fixup 的參考 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，報告中這兩節是空的，fixups.tsv 沒有來源是遊戲函式的列 | 保留 |  |
| 取用程式位址都經由 object 2 的分派表，例如 0x51B19 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，沒有已知目標的 33 個計算呼叫，表位址都在 object 2；ghidra 0x1197B fd2_game_main_loop | 保留 |  |
| 間接呼叫存有流程參考的只有 0x25F10 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，flows.tsv 中來源是遊戲函式、有目標的計算呼叫只有這一筆；ghidra 0x25F10 fd2_main_menu_dispatcher | 修改 | 原寫「少數間接呼叫」；實際只有一處，直接寫出位置，並把純文字引用改成連結 |
| 指向遊戲程式碼的 fixup 全是入口；程式存放的位址都有 fixup 是前提，工具不檢查 | repo tools/coverage/coverage.py；run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過 | 保留 |  |
| 共用尾碼落在另一個遊戲函式的指令起點，例子是兩個尾段 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，落入 13 筆、跳到中段 270 筆；ghidra 0x10B43 fd2_noop_stub_b43；ghidra 0x114FB fd2_set_runtime_char_evade | 保留 |  |
| 遊戲函式進入非遊戲程式碼的流程都到函式入口；以 `JMP` 進入的只有兩處 | ghidra 0x10060 fd2_load_save_and_init_engine；ghidra 0x215F6 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x36DE4 exit；run `python tools/coverage/coverage.py`，exit 0，flows.tsv 中從遊戲函式進入非遊戲函式、指令是跳躍的只有這兩筆 | 修改 | 原寫除了呼叫之外沒有跳進非遊戲程式碼的流程，漏了這兩個 `JMP` |

## L32-33 2:bd14eab0a341

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用的定義；沒有遊戲函式的流程或 fixup 指向這些範圍 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，每段列出的來源都不是遊戲函式 | 保留 |  |

## L35-70 36:798ac4601380

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 列：object 1 開頭 16 byte，與 `cstart.obj` 的 BEGTEXT 段相同，`___begtext` 在偏移 3 | ghidra 0x10000-0x1000F data_crt_obj1_head_int3_trap_nop_pad；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x3C9D4；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），相同 | 保留 |  |
| 第 2 列：兩份初值，各是 `char[4]`，由 `DLL_size`、`DLL_load` 讀取 | ghidra 0x360FF data_dllload_dll_size_cword_init_360ff；ghidra 0x36103 data_dllload_dll_load_cword_init_36103；ghidra 0x3634D DLL_size；ghidra 0x3648B DLL_load；repo src/ail/dllload.c:335,429；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 修改 | 原寫「未定義」；它是 `cword` 的兩份初值，補上標籤與型別。引用也改成連結 |
| 第 3 列：填充，沒有引用 | ghidra 0x36CCF data_align_36ccf；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 4 列：填充，沒有引用 | ghidra 0x375B7-0x375BF data_align_375b7；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 5 列：填充，沒有引用 | ghidra 0x377A1-0x377A3 data_align_377a1；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 6 列：填充，沒有引用 | ghidra 0x3C6F9-0x3C6FB data_align_3c6f9；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 7 列：填充、三個延伸精度常數與八分圓跳躍表 | ghidra 0x3C776-0x3C7B5；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x3C86A crt_fpu_reduce_trig_arg | 修改 | 引用者漏了 `crt_fpu_reduce_trig_arg`（0x3C86A 讀 0x3C778） |
| 第 8 列：填充，沒有引用 | ghidra 0x3C962-0x3C963 data_align_3c962；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 9 列：cstart 模組中的資料與引用者 | ghidra 0x3C966-0x3C9DD；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），`cstart` 的 `_TEXT` 616 byte 全部相同 | 修改 | 原寫版權字串 114 byte；這 114 byte 還含 3 個 0x90 與指向 0x10003 的指標 |
| 第 10 列：填充，沒有引用 | ghidra 0x3CF6F data_align_3cf6f；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 11 列：填充，沒有引用 | ghidra 0x3D26F data_align_3d26f；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 12 列：填充，沒有引用 | ghidra 0x3DD08-0x3DD0F data_align_3dd08；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 13 列：填充，沒有引用 | ghidra 0x3E722-0x3E723 data_align_3e722；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 14 列：填充，沒有引用 | ghidra 0x3FDA5-0x3FDAF data_align_3fda5；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 15 列：兩張 AIL 跳躍表與 LEA 形式的填充 | ghidra 0x40334-0x4035F；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x40409, 0x405D9 AIL_internal_dig_driver_configure | 保留 |  |
| 第 16 列：填充與 AIL 跳躍表 | ghidra 0x41547-0x4155F；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x41574 AIL_internal_minimum_sample_buffer_size_inner | 保留 |  |
| 第 17 列：VOC 跳躍表 | ghidra 0x4180C-0x41833 data_ail_voc_dispatcher_chunk_type_jump_table；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x4185A AIL_internal_voc_dispatcher | 保留 |  |
| 第 18 列：填充，沒有引用 | ghidra 0x41DB7-0x41DBF；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 19 列：音高彎曲頻率表，`uint[128]` | ghidra 0x45120-0x4531F data_ail_dig_pitch_bend_freq_scale_table；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x4562A-0x45640 AIL_internal_dig_apply_pitch_bend | 保留 |  |
| 第 20 列：未定義的填充，沒有引用 | ghidra 0x45E35；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 21 列：填充，沒有引用 | ghidra 0x4651F data_align_4651f；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 22 列：`utoa` 的數字字串 | ghidra 0x46AA4-0x46AC8；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x46AEE utoa | 保留 |  |
| 第 23 列：`ultoa` 的數字字串 | ghidra 0x46B4D-0x46B71；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x46B9A ultoa | 保留 |  |
| 第 24 列：填充與兩張混音器分派表 | ghidra 0x47635-0x47A37；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x4947C AIL_internal_mix_dispatch_sample；ghidra 0x495C5 AIL_internal_mix_dispatch_format；ghidra 0x4961B AIL_internal_register_mix_globals | 保留 |  |
| 第 25 列：填充與 `emu387.obj` 開頭的資料；`__int7` 在段內 0x39C，段起點 0x499FC | ghidra 0x499FA-0x49D73；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），`emu387` 的 `_TEXT` 12754 byte 全部相同，`__int7` 在 0x39C | 保留 |  |
| 第 26 列：`87 DB 90` 填充 | ghidra 0x49D95-0x49D97 data_align_49d95；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 27 列：未定義的填充，沒有引用 | ghidra 0x4CBCF；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 28 列：填充，沒有引用 | ghidra 0x4D33D-0x4D33F data_align_4d33d；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 29 列：填充，沒有引用 | ghidra 0x4D44F data_align_4d44f；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 30 列：未定義的填充，沒有引用 | ghidra 0x4D461-0x4D463；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 31 列：`cvt.obj` 與 `amodf.obj` 之間的填充 | ghidra 0x4D7BA-0x4D7BB data_align_4d7ba；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），`__cvt` 在 MATH387S 的 `cvt`、`__ModF` 在 CLIB3S 的 `amodf` | 保留 |  |
| 第 32 列：填充，沒有引用 | ghidra 0x4D939-0x4D93B data_align_4d939；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |
| 第 33 列：`__CmpBigInt` 的比較表，22 筆 | ghidra 0x4DA58-0x4DB07 data_crt_pow10_uint64_table；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過；ghidra 0x4D93C-0x4D975 __CmpBigInt；ghidra 0x4DA53；ghidra 0x4DB08；run Ghidra script 讀出 22 筆的值 | 修改 | 原寫 22 筆都是 10 的次方；第一筆是 0，最後一筆是 0xFFFFFFFFFFFFFFFF，中間 20 筆才是 10 的 0 到 19 次方 |
| 第 34 列：填充，沒有引用 | ghidra 0x4DB62-0x4DB63 data_align_4db62；run `python tools/coverage/coverage.py --out workspace/t47_cov_after`，exit 0，七項檢查全部通過 | 保留 |  |

## L74-79 6:3824aa066a23

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 非指令 byte 只出現在 `__int7`，九張跳躍表、係數表、遮罩表與填充，其餘是指令 | run `python tools/coverage/coverage.py --out workspace/t47_code_coverage`，exit 0，七項檢查全部通過，`__int7` 內 20 筆資料共 820 byte | 修改 | 常數表的清單漏了 0x4C61E 的 9 個 word（由 0x4C70D 讀取），已補上 |
| `__int7` 的本體分成兩段 | ghidra 0x49D98 __int7；ghidra 0x4C630-0x4C826 crt_emu387_int7_trig_worker_4c630 | 修改 | 原寫本體是連續的 0x49D98..0x4CBCD；0x4C630..0x4C826 是另一個函式 |
| 兩段走不到的指令 | ghidra 0x4BA32-0x4BA86, 0x4CB14-0x4CB33；run Ghidra script 由入口與本體以外的來源沿流程走訪，並搜尋存著這兩段位址的 dword，都沒有 | 修改 | 原寫只有 0x4BA37..0x4BA86；0x4BA32..0x4BA36 與 0x4CB14..0x4CB33 也沒有任何來源 |

## L81-83 3:e641f1451209

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| EBP 由 0x49E1A、0x49EA5 設成 0x53924 | ghidra 0x49E1A, 0x49EA5 __int7 | 修改 | 原寫「EBP 的值在執行時才設定」；它在這兩處設成固定位址 |
| 一部分存取沒有引用，列出的三處都是 | ghidra 0x49F57, 0x4A114, 0x4AFA7-0x4AFC2 __int7；ghidra 0x4A8C8, 0x4A281 __int7 | 修改 | 原寫這些指令都沒有引用；0x4A8C8、0x4A281 等處有，只有一部分沒有 |

## L87-88 2:0e8a7b09c6fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有直接呼叫，身分由程式庫模組逐 byte 確認 | ghidra 0x3CBCC __init_387_emulator；ghidra 0x3CBD1 __fini_387_emulator；ghidra 0x49D74 __int7_pl3；ghidra 0x4D7BC __ModF；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），四個函式都相同；repo rebuild_info/crt/lookup_9.5a.json | 修改 | 原寫四個函式都夾在資料或對齊填充之間；0x3CBCC、0x3CBD1 的前後都是函式，所以標題與這一句改成只說沒有直接呼叫 |

## L90-95 6:32d2c4859b95

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__init_387_emulator`：跳到 `__sys_init_387_emulator`，XI 表 0x539C4 存它的位址 | ghidra 0x3CBCC-0x3CBD0 __init_387_emulator；ghidra 0x539C4；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），在 `386inite` 偏移 0 | 修改 | 純文字路徑改成連結，並寫明表中存的是位址 |
| `__fini_387_emulator`：跳到 `__sys_fini_387_emulator`，YI 表 0x539E2 存它的位址 | ghidra 0x3CBD1-0x3CBD5 __fini_387_emulator；ghidra 0x539E2；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），在 `386inite` 偏移 5 | 保留 |  |
| `__int7_pl3`：以 `IRETD` 返回，[0x52832] 至少 3 時安裝 | ghidra 0x49D74-0x49D94 __int7_pl3；ghidra 0x45F5E-0x45F76 crt_emu387_install_dos_vector | 保留 |  |
| `__ModF`：拆出整數與小數部分，沒有呼叫者，隨 `__ZBuf2F` 連結進來 | ghidra 0x4D7BC-0x4D84B __ModF；ghidra 0x4D27D strtod；run 以自己的腳本解析 9.5a 的程式庫，與 FD2.LE 逐 byte 比對（跳過 fixup 欄位），兩個函式都在 `amodf` | 修改 | 補上 `__ZBuf2F` 的使用者 `strtod` |
