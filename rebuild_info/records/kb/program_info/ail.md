# program_info/ail.md

判斷者：agent
commit：6b6cc166e

## L3-10 7:1722bfda60b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 是音效程式庫隨附的 `DLLLOAD.C`，原廠 header 是 `DLL.H`，不是遊戲原始碼，由使用者自己編譯 | repo rebuild_info/original_compiler.md:319-344；src src/ail/dllload.c:1-22 | 保留 | |
| 重建版把它編進執行檔，不從 `ailv3.lib` 連結；用原廠名稱 | repo rebuild_info/ail/inventory.md:254-257；src src/include/ail.h:198-238 | 保留 | |
| 判定依據、編譯設定與距離見 original_compiler.md | repo rebuild_info/original_compiler.md | 改成連結 | 原來是純文字路徑，改成連到那一節 |
| 程式庫本體、`ailv3.lib` 的產生方式與引用見 rebuild_info/ail/ | repo rebuild_info/ail/_index.md | 改成連結 | 原來在開頭與文末「交叉引用」各寫一次，合併到這裡 |

## L12-25 10:bc0289f3bb36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 定義在 dllload.c，宣告在 ail.h，`fd2.h` 已 include | src src/ail/dllload.c:40,52-55；src src/include/ail.h:195-238；repo src/include/fd2.h | 保留 | 標題由「驗證對象」改成「函式與全域的位置」 |
| `disk_err` 0x52754 是 static，`FILE_error` 回傳它 | src src/ail/dllload.c:52 disk_err；ghidra 0x368FA-0x368FF FILE_error | 保留 | |
| `MEM_alloc` 0x52758 初值是 `malloc`，`MEM_free` 0x5275C 初值是 `free` | ghidra 0x52758 MEM_alloc；ghidra 0x5275C MEM_free；ghidra 0x36D16 malloc；ghidra 0x37416 free | 保留 | |
| 0x36107～0x36AE6 共 18 個函式，src/ 內依位址順序 | ghidra 0x36107-0x3615D DLL_read；ghidra 0x36A71-0x36AE6 FILE_append；src src/ail/dllload.c:76-746 | 保留 | |

## L26-44 19:b7cdf53db83e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `DLL_read` 從檔案或記憶體讀一段 | ghidra 0x36107-0x3615D DLL_read | 保留 | |
| `MEM_use_malloc`、`MEM_use_free` 換掉指標並回傳原值 | ghidra 0x3615E-0x3616D MEM_use_malloc；ghidra 0x3616E-0x3617D MEM_use_free | 保留 | |
| `MEM_alloc_lock`、`MEM_free_lock` | ghidra 0x3617E-0x361A4 MEM_alloc_lock；ghidra 0x361A5-0x361CB MEM_free_lock | 保留 | |
| `MEM_alloc_DOS` 用功能 0x0100、`MEM_free_DOS` 用 0x0101 | ghidra 0x361CC-0x36254 MEM_alloc_DOS；ghidra 0x36255-0x36283 MEM_free_DOS | 保留 | |
| `VMM_lock_range` 用 0x0600、`VMM_unlock_range` 用 0x0601 | ghidra 0x36284-0x362F0 VMM_lock_range；ghidra 0x362F1-0x36314 VMM_unlock_range | 保留 | |
| `VMM_lock`、`VMM_unlock` 以起點加長度 | ghidra 0x36316-0x3632C VMM_lock；ghidra 0x3632D-0x36343 VMM_unlock | 保留 | |
| `DLL_size` 算出載入 LX 模組需要的大小 | ghidra 0x36344-0x3647A DLL_size | 保留 | |
| `DLL_load` 載入 LX 模組並套用 fixup | ghidra 0x3647B-0x368F9 DLL_load；data SBLASTER.DIG+0x0-0x7；data ADLIB.MDI+0x0-0x7 | 修改 | 原寫 LX 模組就是音效驅動程式；遊戲附帶的驅動程式檔以 AIL3DIG、AIL3MDI 開頭，不是 LX |
| `FILE_error`、`FILE_size`、`FILE_read`、`FILE_write`、`FILE_append` 的作用 | ghidra 0x368FA-0x368FF FILE_error；ghidra 0x36900-0x36954 FILE_size；ghidra 0x36955-0x36A01 FILE_read；ghidra 0x36A02-0x36A70 FILE_write；ghidra 0x36A71-0x36AE6 FILE_append | 保留 | |

## L46-57 11:f54895e05829

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲只在一處呼叫：載入樂曲後 `VMM_lock`，再 `AIL_init_sequence` | ghidra 0x259EB-0x25A24 fd2_set_bgm_track_with_fade；src src/audio/audio.c:58-68 fd2_set_bgm_track_with_fade | 保留 | 「驗證對象」中重複的一句合併到這裡 |
| 換曲流程見 audio.md | repo program_info/audio.md | 改成連結 | 原來是純文字檔名 |
| 音樂資料由計時器函式逐一讀取 | ghidra 0x43055-0x43062 AIL_internal_sequence_timer_isr；ghidra 0x43C15-0x43C1A AIL_internal_mdi_driver_setup_full；ghidra 0x3846C AIL_register_timer | 修改 | 原來只寫「在計時器中斷中被讀取」；補上函式名與位址 |
| 鎖定是為了讓那時不會發生分頁錯誤 | infer 計時器函式讀這塊資料，而 DPMI 功能 0x0600 的作用是不讓分頁被換出，原始碼沒有寫明用意 | 修改 | 原寫成確定的事；改成標明是推論 |
| 程式庫呼叫的 10 個函式 | ghidra 0x3F605 AIL_internal_install_driver_inner；ghidra 0x3F6ED AIL_internal_install_driver_inner；ghidra 0x3F641 AIL_internal_install_driver_inner；ghidra 0x3F6E2 AIL_internal_install_driver_inner；ghidra 0x37854 AIL_internal_init_globals_once；ghidra 0x3FAA0 AIL_internal_dpmi_unlock_state_arrays_3fa8c；ghidra 0x37863 AIL_internal_init_globals_once；ghidra 0x3FAAF AIL_internal_dpmi_unlock_state_arrays_3fa8c；ghidra 0x40FDF AIL_internal_install_DIG_driver_file_inner；ghidra 0x40FB9 AIL_internal_install_DIG_driver_file_inner | 保留 | |
| 程式庫直接經兩個指標配置與釋放 | ghidra 0x43B24 AIL_internal_mdi_driver_setup_full；ghidra 0x40FF4 AIL_internal_install_DIG_driver_file_inner；ghidra 0x43E74 AIL_internal_install_MDI_driver_file_inner | 保留 | |
| `FILE_size`、`FILE_read` 用來讀驅動程式檔，再複製到 DOS 記憶體 | ghidra 0x40FB0-0x41027 AIL_internal_install_DIG_driver_file_inner；ghidra 0x43E30-0x43EA7 AIL_internal_install_MDI_driver_file_inner；ghidra 0x38C48 AIL_install_driver；ghidra 0x3F62B-0x3F679 AIL_internal_install_driver_inner | 修改 | 新增；原來沒有寫這兩個函式的用途 |
| 沒有呼叫者的六個函式，以及只被它們用到的 `DLL_size`、`DLL_read` | ghidra 0x3615E MEM_use_malloc；ghidra 0x3616E MEM_use_free；ghidra 0x3647B DLL_load；ghidra 0x368FA FILE_error；ghidra 0x36A02 FILE_write；ghidra 0x36A71 FILE_append；ghidra 0x364CC DLL_load；ghidra 0x363A6 DLL_size；run Ghidra 對這六個位址的交叉引用都是 0 筆，解 FD2.LE 的 fixup 表也沒有一筆指向它們 | 修改 | 原來只列 `MEM_use_malloc`、`MEM_use_free`、`DLL_load`，漏了 `FILE_error`、`FILE_write`、`FILE_append` |
| 兩個指標的寫入點只有一處，所以一直是 `malloc` 與 `free` | ghidra 0x36167 MEM_use_malloc；ghidra 0x36177 MEM_use_free | 修改 | 原來只寫 `MEM_alloc`；`MEM_free` 也一樣，補上 |

## L59-79 19:1228a6e2bede

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `MEM_use_malloc`／`MEM_use_free` 不檢查也不呼叫 `fn` | ghidra 0x3615E-0x3616D MEM_use_malloc；ghidra 0x3616E-0x3617D MEM_use_free | 保留 | |
| `MEM_alloc_lock` 成功時鎖定、不看鎖定結果，失敗回傳 `NULL` | ghidra 0x36184-0x361A4 MEM_alloc_lock | 保留 | |
| `MEM_free_lock` 不是 `NULL` 時先解鎖再釋放 | ghidra 0x361A6-0x361C7 MEM_free_lock；src src/ail/dllload.c:152-158 MEM_free_lock | 保留 | |
| `MEM_alloc_DOS` 配置 16 byte 段落，real mode 也能存取 | ghidra 0x361D4-0x361EF MEM_alloc_DOS；ext DPMI 規格 INT 31h 功能 0100h | 修改 | 原寫「供 real mode 的驅動程式存取」；程式庫也用它配置驅動程式以外的緩衝區（0x40C47），改寫記憶體本身的性質 |
| 三個輸出：線性位址、real mode far pointer、selector，並鎖定整個區塊 | ghidra 0x36202-0x3622A MEM_alloc_DOS；ghidra 0x36235-0x36246 MEM_alloc_DOS | 保留 | |
| 成功回傳 1，失敗回傳 0 而且不寫輸出，不反映鎖定結果 | ghidra 0x361F7-0x36200 MEM_alloc_DOS；ghidra 0x3622C-0x36254 MEM_alloc_DOS | 保留 | |
| `MEM_free_DOS` 只用 `selector`，不看結果 | ghidra 0x36258-0x36283 MEM_free_DOS；src src/ail/dllload.c:210-217 MEM_free_DOS | 保留 | |
| 前兩個參數讓呼叫者把三個值原樣傳回 | ghidra 0x3F6D7-0x3F6E2 AIL_internal_install_driver_inner | 保留 | |
| 範圍兩端都含在內、順序不拘、無號比較、長度加 1 | ghidra 0x36287-0x3629F VMM_lock_range；ghidra 0x362F4-0x3630C VMM_unlock_range | 保留 | |
| 基底在 BX:CX、長度在 SI:DI，成功回傳 1 | ghidra 0x362A7-0x362ED VMM_lock_range | 保留 | |
| `VMM_unlock_range` 跳進 0x362A7 共用其餘指令 | ghidra 0x3630D-0x36314 VMM_unlock_range | 保留 | |
| `VMM_lock`、`VMM_unlock` 傳 `start + size`，實際多 1 byte | ghidra 0x36316-0x3632C VMM_lock；ghidra 0x3632D-0x36343 VMM_unlock；ghidra 0x3629D-0x3629F VMM_lock_range | 保留 | |
| 發出 DPMI 呼叫的是四個函式，經 `int386` | ghidra 0x361EF MEM_alloc_DOS；ghidra 0x36278 MEM_free_DOS；ghidra 0x362D8 VMM_lock_range；ghidra 0x36D98 int386 | 修改 | 原寫「這些函式都經 `int386`」；同一節的 `MEM_use_malloc`、`MEM_alloc_lock` 等不直接呼叫它 |
| 只寫入該功能會讀的欄位 | ghidra 0x361D4-0x361DF MEM_alloc_DOS；ghidra 0x36258-0x36268 MEM_free_DOS；ghidra 0x362A0-0x362C8 VMM_lock_range | 保留 | |
| 提供 DPMI 的 DOS/4GW | repo rebuild_info/link/le_layout.md | 改成連結 | 原來是純文字路徑，並提到堆積配置，與本模組無關，刪去 |

## L81-106 22:78ff4cec8330

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `DLL_load` 載入 LX 模組、`DLL_size` 算大小，遊戲中不執行 | ghidra 0x3647B-0x368F9 DLL_load；ghidra 0x36344-0x3647A DLL_size | 修改 | 原寫模組是「程式庫的音效驅動程式」，見下一列 |
| 遊戲附帶的驅動程式不是 LX，由程式庫檢查 AIL3DIG、AIL3MDI 後安裝 | data SBLASTER.DIG+0x0-0x7；data SB16.DIG+0x0-0x7；data ADLIB.MDI+0x0-0x7；data MPU401.MDI+0x0-0x7；run 逐一讀遊戲檔的 25 個 `.DIG`、`.MDI` 檔，開頭 7 byte 都是 AIL3DIG 或 AIL3MDI；ghidra 0x3F68B-0x3F6C1 AIL_internal_install_driver_inner；ghidra 0x51250-0x5125F | 修改 | 新增，更正原來的說法 |
| `DLLSRC_MEM` 決定來源；檔案以唯讀二進位開啟 | ghidra 0x3635B-0x3637B DLL_size；ghidra 0x364A0-0x364B4 DLL_load | 保留 | |
| `DLL_read` 的兩條路與回傳值，不檢查結果 | ghidra 0x3610A-0x3615D DLL_read | 保留 | |
| `DLL_size` 是虛擬大小總和加每個物件 15 byte | ghidra 0x36443-0x3646F DLL_size | 保留 | |
| 讀 0x3C 的位移、比較 LX、讀表頭與物件表 | ghidra 0x36391-0x3644F DLL_size；ghidra 0x502F0 | 保留 | |
| 失敗回傳 0；簽章不符時不看來源就 `close` | ghidra 0x36385-0x3638C DLL_size；ghidra 0x363E6-0x363F3 DLL_size | 保留 | |
| `DLLMEM_ALLOC` 時忽略 `dll` 自行配置 | ghidra 0x364D6-0x364EA DLL_load | 保留 | |
| 步驟 1：清為 0，讀表頭 | ghidra 0x3650F-0x3659D DLL_load | 保留 | |
| 每個物件都從物件頁表的第一筆讀起，不看 `page_table_index` | ghidra 0x365DD-0x365E4 DLL_load；src src/ail/dllload.c:480-487 DLL_load | 修改 | 新增；原來沒有寫這個限制 |
| 對齊的條件與移動量，移動量取自輸出區塊位址 | ghidra 0x36610-0x36644 DLL_load | 保留 | |
| 每頁讀入較小的長度 | ghidra 0x3667B-0x366A6 DLL_load | 保留 | |
| 物件起點表 10 格、以編號為索引；頁 100 筆；不檢查 | ghidra 0x3664B-0x36674 DLL_load；src src/include/ail.h:64-65；src src/ail/dllload.c:430 DLL_load | 保留 | |
| 步驟 3：fixup 紀錄的欄位與寫入的值，位移大於頁大小時略過 | ghidra 0x36754-0x368D0 DLL_load | 保留 | |
| 三種紀錄讓載入以 `NULL` 結束 | ghidra 0x367DA-0x36805 DLL_load | 保留 | |
| 帶 32 位元加數的紀錄會被接受，但不處理也不跳過加數 | ghidra 0x367E8-0x367F7 DLL_load；ghidra 0x3680B-0x36851 DLL_load；ghidra 0x368AB-0x368AD DLL_load | 修改 | 新增；原來只寫會拒絕哪些紀錄 |
| 回傳值；開檔後的失敗會關檔但不釋放區塊 | ghidra 0x364F5-0x3650A DLL_load；ghidra 0x368D6-0x368E9 DLL_load | 保留 | |
| 表頭與旗標定義在 ail.h | src src/include/ail.h:35-58,71-190 | 保留 | |

## L108-121 11:5d8c1da8346a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式先清 `disk_err`，失敗時寫入原因 | ghidra 0x36903 FILE_size；ghidra 0x36959 FILE_read；ghidra 0x36A05 FILE_write；ghidra 0x36A74 FILE_append | 保留 | 原寫「四個函式」，改成寫出名稱，因為 `FILE_*` 共有五個 |
| `FILE_size` 的回傳值與原因 | ghidra 0x3691D-0x36954 FILE_size；src src/include/ail.h:24-32 | 保留 | |
| `FILE_read` 的回傳值與原因 | ghidra 0x3696C-0x36A01 FILE_read | 保留 | |
| `FILE_write` 的回傳值與原因 | ghidra 0x36A24-0x36A70 FILE_write | 保留 | |
| `FILE_append` 的回傳值與原因 | ghidra 0x36A8E-0x36AE6 FILE_append | 保留 | |
| `dest` 是 `NULL` 時配置緩衝區，否則讀進 `dest` | ghidra 0x36982-0x3699A FILE_read | 保留 | |
| 第二次開檔失敗或讀取不足時釋放緩衝區；讀取不足時不關檔 | ghidra 0x369BE-0x369F2 FILE_read | 保留 | |
| `FILE_write` 建立或清空檔案，`FILE_append` 只開既有檔案 | ghidra 0x36A0B-0x36A1A FILE_write；ghidra 0x36A7A-0x36A84 FILE_append；src src/ail/dllload.c:688,726 | 保留 | |
| 兩者寫入失敗或不足時不關檔 | ghidra 0x36A4A-0x36A5F FILE_write；ghidra 0x36AB4-0x36AD5 FILE_append | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 文末「交叉引用」一節的三則指引 | repo rebuild_info/original_compiler.md；repo rebuild_info/ail/_index.md；repo program_info/audio.md | 刪除 | 與開頭、「誰在使用」的連結重複 |
