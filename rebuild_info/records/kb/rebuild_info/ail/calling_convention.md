# rebuild_info/ail/calling_convention.md

判斷者：agent
commit：54f0aa113

## L3-4 2:a1ac2561282d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文件說明二進位介面與標頭的宣告；函式清單在另一份 | repo rebuild_info/ail/inventory.md | 改成連結 | 原來是純文字路徑，又稱這些是「例外」；公開函式的呼叫慣例是一致的，只有 EBX 需要特別說明 |

## L8-12 4:120d208b6667

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 公開函式有 110 個，都從堆疊取引數、以 `RET` 返回 | run 以唯讀 Ghidra 腳本沿跳躍走訪全部 110 個公開函式：返回指令都是不帶數字的 `RET`，進入時沒有讀暫存器中的引數；repo libs/ailv3/ailv3.h:37-365；ghidra 0x39344-0x393C1 AIL_set_sample_address；ghidra 0x25B20-0x25B2F fd2_play_sfx_with_handle | 修改 | 原寫 105 個；那是會寫 log 的公開函式數，標頭與程式庫中的公開函式是 110 個 |
| 標頭的原型不寫呼叫慣例關鍵字，原因見 src_conventions.md | repo rebuild_info/src_conventions.md | 改成連結 | 原來重複寫了 WPP386 的 W211 與符號名稱變成 `_AIL_*` 的理由，正本已有同樣內容；標頭中確實沒有這個關鍵字，改動出自 commit 495ccbd7d |
| 遊戲與 `tau.c` 用 `-3s`，`dllload.c` 用 `-4s`，都經這份標頭 | repo tools/fd2_build/build_fd2.py:91-96,147；repo tools/ail_extract/build_test.bat；src src/include/fd2.h:24-26；src src/include/audio.h:13 | 修改 | 原文只寫 `-3s`；補上 `dllload.c` 的 `-4s`，它同樣是堆疊傳遞 |
| 以 `-3r` 編譯的程式不能用這份標頭 | repo libs/ailv3/ailv3.h:7-9；ghidra 0x391D1-0x39239 AIL_init_sample | 保留 | |

## L16-18 3:8a9a0cec4a24

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 公開函式返回時 ESI、EDI、EBP 不變 | run 同一支腳本：110 個函式與它們直接、間接呼叫的程式庫函式合起來，返回時沒有留下改變的 ESI、EDI、EBP；ghidra 0x37F05-0x37F11；ghidra 0x48685-0x48696 AIL_internal_mix_loop_00；ghidra 0x49344-0x49345 AIL_internal_mix_dispatch_sample | 修改 | 原文沒有寫；這是標頭不必列出這三個暫存器的理由。只對公開函式成立：mixer 的 callback 改寫 ESI、EDI 而不保存，由呼叫它們的分派函式保存 |
| 81 個本體改寫 EBX，另有 12 個經呼叫的函式改寫，17 個不改動 | run 同一支腳本對 EBX 的統計：直接 81、含直接與間接呼叫共 93、不改動 17（這 17 個沒有間接呼叫） | 修改 | 原寫「AIL 的 helper 內部 clobber EBX」，沒有範圍；改成逐一統計的結果 |
| `AIL_init_sample` 本身不碰 EBX，間接呼叫的函式在 0x3FEF6 覆寫 | ghidra 0x391D1-0x39239 AIL_init_sample；ghidra 0x41234 AIL_internal_init_sample_inner；ghidra 0x3FEF0-0x3FEF6 AIL_internal_build_pan_volume_table；ghidra 0x4015B-0x40161 AIL_internal_build_pan_volume_table | 修改 | 原文沒有實例 |
| 計時器的函式會保存 EBX | ghidra 0x3EEE9 AIL_internal_register_timer_inner；ghidra 0x3EF2A AIL_internal_register_timer_inner | 修改 | 原文沒有寫，讀起來像所有內部函式都不保存 |

## L20-21 2:9cb7c21f845e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 推論：來自 `cdecl` 呼叫慣例 | repo rebuild_info/equivalence/watcom_abi.md:23；ghidra 0x3628B VMM_lock_range | 修改 | 原寫「vendor optimizer 移除了 wrapper 不用到的 push」，沒有證據；Watcom 的 `cdecl` 本來就允許改動 EBX，標明是推論 |
| `AIL.H` 3.03 版把公開函式宣告成 `cdecl` | ext <https://github.com/expenses/thief2_src/blob/master/h/ail.h>，「Low-level support services」起的函式宣告都帶 `cdecl` | 修改 | 新增，作為推論的依據 |

## L23-33 9:36d7b2963410

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `-3s` 預設認為 EBX 會被保留 | repo rebuild_info/equivalence/watcom_abi.md:21；commit e8dc10e07 | 保留 | |
| 每個公開函式一行 `#pragma aux`，由產生器寫出（涵蓋 L26-29 的程式碼區塊） | repo tools/ail_extract/gen_ailv3_h.py；repo libs/ailv3/ailv3.h:37-365；run 標頭中 `extern` 函式 110 個，格式相同的 `#pragma aux` 也是 110 行 | 保留 | |
| `"*"` 讓符號名稱與程式庫相同，不加底線 | run 解析目的檔紀錄：`AUDIO.OBJ` 的外部符號是 `AIL_init_sample` 等，`ailv3.lib` 的公開符號同名 | 保留 | |
| `modify` 取代預設集合，少列會把錯誤換到別的暫存器 | commit e8dc10e07；commit d2dcdfcb6；repo rebuild_info/equivalence/rules.md:100-101 | 修改 | 原寫「已用三個 pragma 變體實測」，當時的紀錄只說實測過，沒有變體的內容；拿掉這個數字。另一次實測只寫 `modify [ebx]` 時，呼叫端把值留在 ECX 跨過呼叫，結論相同 |

## L35-37 3:8ddc941dff6c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `audio.h` 引用 `ailv3.h`，遊戲的每個 AIL 呼叫都適用 | src src/include/audio.h:13；src src/include/fd2.h:26 | 保留 | |
| 位址與長度先算好再呼叫 `AIL_init_sample`，兩個值放在堆疊，重建版相同 | ghidra 0x25AE7-0x25B18 fd2_play_sfx_with_handle；src src/audio/audio.c:181-210 fd2_play_sfx_with_handle；run 反組譯 `FD2.EXE` 的這個函式，指令序列與原版相同 | 修改 | 原寫跨呼叫存活的是取樣的位移；實際上是位址與長度兩個值 |
| 缺少宣告時音效全部靜音 | repo rebuild_info/build_test/playtest_bugs.md；commit e8dc10e07 | 改成連結 | 症狀與原因的正本在 `playtest_bugs.md` |

## L41-51 10:eec9c159d178

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 7 個 handle 型別與底層型別 | repo libs/ailv3/ailv3.h:28-34 | 保留 | |
| 傳回各型別的函式 | repo tools/ail_extract/gen_ailv3_h.py；repo libs/ailv3/ailv3.h:37-365 | 修改 | 原表以 `AIL_install_DIG_*` 代替清單，又漏了傳回 `HSAMPLE` 的 `AIL_allocate_file_sample` |

## L53-59 6:170f930a8428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個名稱與 `AIL.H` 相同，`HDRIVER`、`HWAVESYNTH` 不是 | ext <https://github.com/expenses/thief2_src/blob/master/h/ail.h>，`HTIMER`、`HSAMPLE`、`HDIGDRIVER`、`HSEQUENCE`、`HMDIDRIVER`、`HWAVE` 的 typedef 與 `AIL_call_driver` 的宣告 | 修改 | 原寫 7 個都是 Miles SDK 的慣例；原廠標頭沒有 `HDRIVER` 與 `HWAVESYNTH` |
| 六個 `void *` 型別都是結構的位址 | ghidra 0x409AB-0x409DA AIL_internal_dig_driver_setup_full；ghidra 0x4378B-0x437BA AIL_internal_mdi_driver_setup_full；ghidra 0x4115E-0x41177 AIL_internal_allocate_sample_handle_inner；ghidra 0x4402C-0x4404C AIL_internal_allocate_sequence_handle_inner；ghidra 0x3F603-0x3F62F AIL_internal_install_driver_inner；ghidra 0x45ADD-0x45C43 AIL_internal_create_wave_synthesizer_inner | 修改 | 原寫「多數 handle」並只舉取樣為例，改成六個逐一確認的結果 |
| 取樣結構 0x894 bytes；設定位址的函式寫 +8 與 +0x10 | ghidra 0x4115E AIL_internal_allocate_sample_handle_inner；ghidra 0x41250-0x41274 AIL_internal_set_sample_address_inner | 保留 | |
| 遊戲的 handle 全域是 `void *` | src src/include/audio.h:83-90 | 保留 | |
| `HTIMER` 是 byte 位移，失敗時 0xFFFFFFFF，0 有效 | ghidra 0x3EEF1-0x3EF27 AIL_internal_register_timer_inner；ghidra 0x3F053-0x3F05F AIL_internal_set_timer_period_inner；ghidra 0x3EFAE-0x3EFBC AIL_internal_start_timer_inner | 修改 | 原寫是計時器的索引；傳回的是編號乘 4，直接加在陣列的位址上使用。補上失敗值 |

## L61-62 2:bf239b0fe1fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有兩個函式的緩衝區參數是 `unsigned int` | repo libs/ailv3/ailv3.h:97,106,115,118,127,265；repo tools/ail_extract/gen_ailv3_h.py | 修改 | 原寫緩衝區參數一律是 `unsigned int`；其他函式的緩衝區參數是 `void *` |
| 遊戲以 `uint32` 表示資源的位址 | src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource；src src/audio/audio.c:59-70 fd2_set_bgm_track_with_fade | 修改 | 拿掉不宣告成 `unsigned int` 就會出現 W113 警告的說法，那是 C 編譯器的訊息，沒有重新確認 |

## L66-72 6:d8cef4b71cb7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 模組不在程式庫內，由 `dllload.c` 定義，在目的檔中是外部符號 | src src/ail/dllload.c:1-750；repo tools/ail_extract/src_pool.py；run 解析 `ailv3.lib`：這些名稱只出現在外部符號 | 保留 | |
| 公開符號 19 個，名單與行為在別處 | repo program_info/ail.md | 改成連結 | `DLLLOAD.OBJ` 的公開符號正好 19 個，與 `src_pool.py` 的名單相同。原來的表格重列全部名稱，與 `src_pool.py`、`program_info/ail.md` 重複 |
| 程式庫引用其中 12 個 | run 解析 `ailv3.lib` 的外部符號，扣掉 CRT 的 20 個之後就是這 12 個；ghidra 0x45AE2 AIL_internal_create_wave_synthesizer_inner；ghidra 0x43B24 AIL_internal_mdi_driver_setup_full；ghidra 0x43E74 AIL_internal_install_MDI_driver_file_inner | 保留 | |

## L74-79 5:9474dde37579

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 連結程式庫的程式要自己編譯這個 C 檔 | repo tools/ail_extract/taudio.lnk；repo tools/ail_extract/run_test.py；repo tools/ail_extract/src_pool.py | 保留 | |
| `MEM_alloc`、`MEM_free` 的初值是 `malloc`、`free` | src src/ail/dllload.c:54-55；ghidra 0x52758 MEM_alloc；ghidra 0x5275C MEM_free | 保留 | |
| 以 `cdecl` 的方式呼叫，可以改動 EBX；原型各帶一行 `#pragma aux`，名稱不加底線 | src src/include/ail.h:205-238；ghidra 0x45AE2-0x45AE9 AIL_internal_create_wave_synthesizer_inner；ghidra 0x3628B VMM_lock_range；run `DLLLOAD.OBJ` 的公開符號沒有底線 | 保留 | |
| 編譯設定與依據見 original_compiler.md | repo rebuild_info/original_compiler.md | 改成連結 | 與 `build_fd2.py` 的 `FILE_CC`、`FILE_CF` 相符。原來是純文字路徑；補上是 C 編譯器 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `int` 與 `void *` 都是 32-bit，底層表示可以互換 | ghidra 0x3EF07 AIL_internal_register_timer_inner | 刪除 | 只是附帶說明，對使用標頭沒有幫助，又容易讓人以為 `HTIMER` 可以當位址用 |
| static 的 `DLL_read` 模組外無法引用 | repo program_info/ail.md | 刪除 | 原在符號表的說明欄；`program_info/ail.md` 的函式表已標明它是 static |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| AIL_DRIVER | 原廠標頭 `AIL.H` 的型別名稱，用來說明 `HDRIVER` 不是原廠的名稱；本專案沒有這個名稱 |
