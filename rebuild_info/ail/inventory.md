# 音效程式庫 AIL 的函式與資料

FD2 的音效系統使用 Miles Design 的音效程式庫 AIL（Audio Interface Library）。原版的 `FD2.LE` 靜態連結了它，
函式在 Ghidra 中以 `AIL_` 開頭。log 的標題寫的版本是 3.02（0x50380）。

本檔記錄程式庫有哪些函式與資料、怎麼命名、原版怎麼分成模組、鎖定哪些記憶體，以及 `ailv3.lib` 的內容。
遊戲自己的音效程式（播放音樂與音效）見 [`program_info/audio.md`](../../program_info/audio.md)。

## 重建目標

`ailv3.lib` 要重現整個程式庫，不是只有遊戲用到的部分：

- Ghidra 中所有 `AIL_` 開頭的函式都收進程式庫。原版中有許多公開函式與少數內部函式沒有任何指令或資料引用
  （例如 `AIL_resume_sample`、`AIL_sequence_status`），也一樣收。
- 資料項目也一樣，不管遊戲會不會用到。

## 函式的命名

| 群組 | 名稱 | 說明 |
|---|---|---|
| 公開函式 | `AIL_*`，不含 `AIL_internal_*` | 使用程式庫的程式可以呼叫，宣告在 `ailv3.h`。除了「沒有 log 的公開函式」列的五個，都會寫 log |
| 公開函式的本體 | `AIL_internal_<公開函式的名稱去掉 AIL_>_inner` | 公開函式寫完 log 就呼叫它。只有 `AIL_startup` 與 `AIL_delay` 沒有獨立的本體 |
| 其他內部函式 | `AIL_internal_<用途>` | 計時器中斷、mixer、音序等，有些帶位址後綴 |
| mixer 的 callback | `AIL_internal_mix_finalize_<編號>`、`AIL_internal_mix_loop_<編號>` | 經兩張函式指標表呼叫，見「mixer 的兩張表」 |

`AIL_internal_sequence_release_channel_inner` 與 `AIL_internal_wave_synth_dispatch_midi_status_inner` 也以 `_inner` 結尾，但沒有對應的公開函式。

要列出現在的全部函式，用 Ghidra MCP 查詢。`name_pattern` 比對的是名稱中的一段文字，不是正規表示式，所以結果要再挑出開頭是 `AIL_` 的：

```
mcp__ghidra__search_functions(name_pattern="AIL_", limit=1000)
```

`tools/program_analysis/build_call_graph.py` 的 `categorise()` 依名稱把 `AIL_` 開頭的函式歸入 `ail`；`DLLLOAD.C` 模組的函式也歸在這一類，
但它們不在程式庫裡（見「程式庫的邊界」）。

## 公開函式的 log

環境變數 `AIL_DEBUG` 指定 log 檔時，`AIL_startup` 會開啟這個檔並打開 `data_ail_log_enabled_flag`。之後公開函式每次被呼叫，都先呼叫
`AIL_internal_log_print_timestamp_prefix` 印出時間與縮排，再以 `fprintf` 印出 `AIL_<名稱>(<引數>)`。下列情形不寫：

- 正在計時器中斷裡（`AIL_internal_background_inner` 的回傳值不是 0）。
- 程式庫的公開函式被另一個公開函式呼叫。環境變數 `AIL_SYS_DEBUG` 也有設定時照樣寫。

這些字串就是公開函式名稱的依據：會寫 log 的 105 個公開函式，每一個引用的第一個以 `AIL_<名稱>(` 開頭的字串都是它自己的名稱。內部函式沒有這種字串，
名稱依它呼叫的函式與讀寫的資料取。

程式庫是第三方程式，逆向時只需要知道遊戲呼叫的公開函式做什麼（[`public_api_semantics.md`](public_api_semantics.md)），不必深究內部。

## 函式之間的對齊填充

`ail_dig` 與 `ail_mdi` 兩個模組（見「原版的模組」）的主要部分，也就是 0x3FDB0～0x417A3 與 0x41DC0～0x4511F，每個函式的進入點都對齊到 16 byte，
函式之間以沒有作用的指令填滿。這些填充在 Ghidra 中建成獨立的函式 `binary_artifact_align_nop_<位址>`，不屬於程式庫的函式清單；兩個函式之間夾著跳躍表時，表後面的填充（0x40354、0x41558）建成資料 `data_align_*`。`ailv3.lib` 照原樣保留全部填充。
其他部分的函式一個接一個，中間沒有填充。

填充指令的編碼見 [`pool_classification.md`](../equivalence/pool_classification.md)「Compiler alignment NOP」；Ghidra 把填充誤併進函式時的修正步驟見
[`tools/ail_extract/_index.md`](../../tools/ail_extract/_index.md)「Ghidra alignment-NOP 邊界修正 SOP」。

## 沒有 log 的公開函式

下列公開函式不寫 log，直接轉到組語模組（下方「原版的模組」的 `ail_low`）裡名稱帶 `_inner` 的本體。除了 `AIL_restore_interrupts`
（推入參數、呼叫、返回，14 byte），都只有一條 5 byte 的 `JMP`。

| 位址 | 名稱 | 本體 | 行為 |
|---|---|---|---|
| 0x37D1A | `AIL_lock` | `AIL_internal_lock_inner`（0x3E724） | 計時器 callback 的鎖定計數加 1 |
| 0x37D1F | `AIL_unlock` | `AIL_internal_unlock_inner`（0x3E731） | 計數減 1 |
| 0x37F86 | `AIL_disable_interrupts` | `AIL_internal_disable_interrupts_inner`（0x3ED58） | 回傳 EFLAGS 並關中斷（`PUSHFD; POP EAX; CLI; RET`） |
| 0x37F8B | `AIL_restore_interrupts` | `AIL_internal_restore_interrupts_inner`（0x3ED5C） | 還原傳入的 EFLAGS |
| 0x3810E | `AIL_background` | `AIL_internal_background_inner`（0x3EEDA） | 回傳計時器中斷的重入計數，大於 0 表示正在中斷裡 |

名稱的依據是 AIL 3 的標頭檔 `AIL.H`（公開流傳的 3.03 版，<https://github.com/expenses/thief2_src/blob/master/h/ail.h>）的
「Low-level support services」一組。它的宣告次序與原版公開函式的位址次序相同，參數與行為也相符：

| 標頭檔的次序 | 原版的位址 |
|---|---|
| `AIL_lock`、`AIL_unlock` | 0x37D1A、0x37D1F |
| `AIL_get_real_vect`、`AIL_set_real_vect` | 0x37D24、0x37E0F |
| `AIL_set_USE16_ISR`、`AIL_restore_USE16_ISR` | 0x37E88、0x37F12 |
| `AIL_disable_interrupts`、`AIL_restore_interrupts` | 0x37F86、0x37F8B |
| `AIL_switch_stack`、`AIL_restore_stack` | 在這個位置沒有公開函式 |
| `AIL_call_driver`、`AIL_delay`、`AIL_background` | 0x37F99、0x380A1、0x3810E |

`AIL_disable_interrupts` 與它的本體是程式庫的函式，不是 CRT 的：除了上面的次序，0x37F86 沒有對齊到 4，與前後的程式庫函式之間沒有空隙，
所以屬於同一個目的檔；0x3ED58 夾在組語模組的中間，與前後的函式之間也沒有空隙；Watcom 9.5a 的程式庫裡找不到連續的 `9C 58 FA C3`。

原廠的檔名與本體的原廠名稱沒有證據，`_inner` 是這裡取的名稱。

## 原版的模組

原版程式碼中，程式庫的函式分成六段，段與段之間是 CRT 的函式，或連結器補的 0。每一段的函式與資料是一起連結的，
所以重建版的程式庫就分成這六個目的檔。目的檔的名稱是這裡取的；第四、第五段內各有兩組鎖定／解鎖函式，可能原本各是兩個檔案，
但中間沒有別的東西，分不分開結果都相同。

| 目的檔 | 程式碼 | 內容 |
|---|---|---|
| `ail_api` | 0x3783C～0x3C6F8 | 公開函式與 log |
| `ail_low` | 0x3E724～0x3F11A | 組語：計時器中斷、中斷向量、延遲 |
| `ail_drv` | 0x3F190～0x3FB0E | 驅動程式的載入、INI、初始化 |
| `ail_dig` | 0x3FDB0～0x41DB6 | 數位音效 |
| `ail_mdi` | 0x41DC0～0x45CC2 | XMIDI 與音色 |
| `ail_mix` | 0x47638～0x4962D | 組語：mixer 與它的兩張表 |

資料依同樣的先後分布在三個區段（`CONST`、`_DATA`、`_BSS`）。切分的方法見 [`omf_emit_rules.md`](omf_emit_rules.md)「R-7」。

## 鎖定的記憶體

程式庫以 `VMM_lock_range`、`VMM_lock` 鎖定中斷期間會用到的程式碼與資料。解鎖函式只解開其中一部分，範圍與鎖定時相同；log 的變數、`ail_low` 與 `ail_mix` 的範圍沒有解鎖。範圍以兩個符號、或起點加大小指定，
兩端都算在內（[`program_info/ail.md`](../../program_info/ail.md)），所以多半會多鎖下一個變數的第一個 byte，實際鎖到什麼由連結後的排列決定。

重建版 80 個呼叫的範圍，內容與原版逐 byte 相同（指令與指標中隨連結改變的位址除外，指向的對象相同）：起點與終點落在同一個函式或變數的同一個位置，長度相同，中間的函式、資料與對齊填充
的次序相同。`tools/ail_extract/verify_lib.py --exe` 逐一列出並比對，是改動程式庫或連結排列時的關卡（[`verification.md`](../verification.md)）。

`AIL_internal_register_mix_globals` 鎖定的 mixer 變數 0x538A0～0x538C0，最後一個 byte 是 CRT 的
`data_crt_math_function_name_ptr_table` 的第一個 byte。重建版也是如此，靠的是連結時取用程式庫模組的次序（[`wlink_settings.md`](../link/wlink_settings.md)）。

程式庫以外的呼叫者是 `src/ail/dllload.c` 的 `MEM_alloc_lock`、`MEM_free_lock`、`MEM_alloc_DOS`，與 `src/audio/audio.c` 載入音樂時的
`fd2_set_bgm_track_with_fade`。它們鎖定當場配置的緩衝區；計算起點與長度的指令與原版相同，範圍與連結的排列無關。

DPMI 以 4 KB 的頁為單位鎖定，所以範圍頭尾兩頁中的其他內容也會一起鎖住，那些內容由載入位址決定。鎖定的呼叫合起來，兩邊都蓋到
程式碼物件的 17 頁與資料物件的 3 頁（以連結位址計算；載入時物件對齊到頁），但是同一段程式碼在頁中的位移不同，頭尾兩頁裡的鄰居也就不同。
與原版相同的是指定的範圍，不是整頁的內容。

計時器中斷與它呼叫的 callback 用到的程式庫函式，本體都在指定的範圍內；鎖定函式用來當終點的函式只有第一個 byte 在範圍內，中斷中不會執行到它們。
兩邊同樣用到、但沒有指定鎖定的有：

- CRT 的 `memmove`，以及一個錯誤訊息字串（0x514AC），由 `AIL_internal_sequence_timer_isr` 使用。
- `data_ail_log_call_depth`（0x54178）：會寫 log 的公開函式每次被呼叫都會增減它，中斷中也一樣。前一個變數的鎖定只多蓋到它的第一個 byte。
- 波表合成器換算音高的頻率表 `data_ail_dig_pitch_bend_freq_scale_table`（0x45120）。遊戲沒有使用波表合成器。

## 內部函式的分工

下表是閱讀時的指引，只列主要的函式。

| 部分 | 函式 | 做什麼 |
|---|---|---|
| 初始化 | `AIL_internal_init_runtime_defaults` | 設定預設的偏好值，最後以 `JMP` 接到 `AIL_internal_install_timer_isr` 安裝計時器中斷 |
| 鎖定記憶體 | `AIL_internal_init_globals_once`、`AIL_internal_register_state_globals`、`AIL_internal_dpmi_lock_state_arrays`、`AIL_internal_dpmi_lock_dig_mixer`、`AIL_internal_dpmi_lock_voc_dispatcher_417a4`、`AIL_internal_dpmi_lock_mdi_state_arrays`、`AIL_internal_dpmi_lock_wave_synth`、`AIL_internal_register_mix_globals` | 各鎖定一部分的程式碼與資料，見「鎖定的記憶體」 |
| INI | `AIL_internal_API_read_INI_inner` | 讀 INI 檔中的驅動程式與 IO 設定 |
| 計時器 | `AIL_internal_timer_isr_master`、`AIL_internal_set_pit_divisor`、`AIL_internal_recompute_pit_divisor`、`AIL_internal_uninstall_timer_isr` | 中斷處理、設定 8254 的除數、取各計時器中最短的週期、還原中斷向量 |
| 計時器 | `AIL_internal_set_timer_frequency_inner`、`AIL_internal_set_timer_divisor_inner` | 把頻率或除數換算成以微秒為單位的週期，再交給 `AIL_set_timer_period` |
| 延遲 | `AIL_internal_busy_wait_vsync` | `AIL_delay` 用它等待螢幕的垂直回掃 |
| 數位音效 | `AIL_internal_dig_driver_setup_full` | 設定數位音效驅動程式 |
| 數位音效 | `AIL_internal_build_pan_volume_table` | 依音量與左右位置建立 256 格的音量表，立體聲輸出時左右各一張 |
| 數位音效 | `AIL_internal_audio_mix_isr` | 計時器的 callback：清空混音緩衝區（`AIL_internal_clear_build_buffer`），逐一混入播放中的音效（`AIL_internal_mix_dispatch_sample`），再轉成輸出格式（`AIL_internal_mix_dispatch_format`） |
| 音樂 | `AIL_internal_mdi_driver_setup_full` | 設定音樂驅動程式 |
| 音樂 | `AIL_internal_sequence_timer_isr` | 計時器的 callback：逐一推進播放中的曲子，處理速度、拍號與曲尾的 meta event，曲尾依播放次數重播或停止 |
| 音樂 | `AIL_internal_sequence_handle_midi_event`、`AIL_internal_sequence_controller_write` | 執行一個 MIDI 事件；記下頻道的控制值、音色與彎音，供之後還原 |
| 音樂 | `AIL_internal_midi_send_message`、`AIL_internal_midi_flush_pending` | 把 MIDI 訊息放進緩衝區；把緩衝區交給驅動程式 |
| XMIDI | `AIL_internal_xmidi_find_chunk`、`AIL_internal_init_sequence_inner`、`AIL_internal_xmidi_read_vlq` | 找出第幾首曲子的 `FORM XMID`；找出曲子裡的 `TIMB`、`RBRN`、`EVNT`；讀可變長度的數值 |

### 計時器的格數

計時器的表有 16 格，但 `AIL_internal_register_timer_inner`（0x3EEE6）只分配前 15 格。最後一格留給程式庫自己：
`AIL_internal_install_timer_isr` 把它設成啟用，週期 0xD68D 微秒，也就是 BIOS 計時器原本的間隔。
`AIL_internal_timer_isr_master`（0x3E73E）累計時間時掃 16 格，呼叫 callback 時只掃 15 格；最後一格到期時（0x52B90 不為 0），
減 1 後改跳到原本的 INT 8 處理常式（0x3E7FE～0x3E840），讓系統的時鐘照常走。

### mixer 的兩張表

兩張表各有 128 個函式指標，編號都是 `data_ail_mix_format_flags` 的低 7 位元；沒有對應函式的格子是 `NULL`。每張表呼叫前各自重算這個變數，位元的意義不同。

| 表 | 名稱 | 指向 | 由誰呼叫 |
|---|---|---|---|
| A | `data_ail_dig_mixer_format_finaliser_dispatch_table_a` | `AIL_internal_mix_finalize_<編號>`：把 32 位元的混音緩衝區轉成驅動程式的輸出格式，寫進輸出緩衝區 | `AIL_internal_mix_dispatch_format` |
| B | `data_ail_dig_mixer_run_dispatch_table_b` | `AIL_internal_mix_loop_<編號>`：讀音效的取樣，轉成有號 16 位元或套用音量表，加進混音緩衝區；每次處理一整段連續的取樣 | `AIL_internal_mix_dispatch_sample` |

函式名稱中的編號是兩位數的十六進位，等於它在表中的位置。各函式的差別是輸入或輸出是 8 或 16 位元、單聲道或立體聲、有沒有音量表、要不要重新取樣、
輸出前要不要限制在 16 位元的範圍內。

`AIL_internal_register_mix_globals` 以 `VMM_lock_range` 鎖定從表 A 的起點到它自己的第一個 byte：兩張表在前，callback 與兩個分派函式在中間。
[`tools/ail_extract/sound_run.py`](../../tools/ail_extract/_index.md) 可以開著音效卡執行原版與重建版，對照兩張表、鎖定的位址與中斷中實際呼叫到的 callback。

## 驅動程式與音色庫的檔案

這些檔案隨遊戲附送，不是程式庫的一部分。`AIL3DIG` 與 `AIL3MDI` 是驅動程式檔開頭的識別字串，不是程式庫的名稱。

- 驅動程式 `.MDI` 與 `.DIG` 的清單與用途見 [`program_info/audio.md`](../../program_info/audio.md#隨遊戲附的音效驅動程式)。
- 音色庫、`AILDRVR.LST`、設定程式 `SETSOUND.EXE` 與 INI 檔見 [`resource_info/overview.md`](../../resource_info/overview.md#miles-音效程式庫的檔案)。

## 程式庫的邊界

程式庫在原版中的六段位置見「原版的模組」，每一段之內沒有別的程式。判斷一個函式是不是程式庫的，看它的名稱是否以 `AIL_` 開頭。

程式庫隨附的支援模組 `DLLLOAD.C`（原版 `0x36107`～`0x36AE6` 的 18 個函式：`MEM_*`、`VMM_*`、`DLL_*`、
`FILE_*`，與全域 `MEM_alloc`、`MEM_free`、`disk_err`）不在這個邊界內。原廠以 C 原始碼提供它、由使用程式庫的程式
自己編譯，所以它不用 `AIL_` 前綴、不進 `ailv3.lib`，重建版以 `src/ail/dllload.c` 編譯
（模組做什麼見 [`program_info/ail.md`](../../program_info/ail.md)，判定依據見
[`original_compiler.md`](../original_compiler.md#音效程式庫的-dllloadc-模組)）。

## ailv3.lib 與原版的次序

重建的程式庫是一份靜態程式庫 `ailv3.lib`，包含「重建目標」所說的全部函式與資料。每個函式與資料項目都有公開符號（PUBDEF），
包括 `AIL_internal_*`。資料項目取自 Ghidra 中 `data_ail_*` 與 `ail_*` 的標籤；同一個模組的兩筆之間，原版的對齊填充照樣保留。

下列兩處緊鄰程式庫的資料或只被程式庫引用，但屬於 CRT，不進程式庫：

- 字元分類表 `_IsTable`（`data_crt_IsTable`，0x51840，257 byte）：與 CLIB3S 的 `istable` 模組逐 byte 相同。程式庫有五條指令
  讀它，重建版以外部符號引用。
- `data_ail_startup_asctime_buffer`（0x5417C，32 byte）之後的 0x5419C、0x5419D：是 CLIB3S 的 `heapmod` 模組的 `__nheap_clean` 與 `__fheap_clean`，
  該模組的 `_BSS` 正好是這兩個 byte。

逐一比對後，程式庫的內容與排列沒有差異。連結後與原版不同的只有兩件事，都不影響鎖定的內容與執行結果，也不處理：

- 資料與 8 的倍數的相對位置：與 4 的倍數的相對位置每筆都和原版相同，與 8 的倍數的則不保證，由前面的遊戲與 CRT 資料的總長度決定。
  程式庫的資料區段只對齊 4，程式庫也沒有需要 8 byte 對齊的指令。
- 程式庫的六個模組之間夾著的 CRT 模組，次序與大小和原版不同。已決定不重現：它不影響鎖定範圍、遊戲機器碼或已知的行為，而專案只要求行為一致，不追求版面相同。
  鎖定範圍都不含這些模組。範圍跨出一個模組的呼叫有五個，都是資料，只多出後面那個變數的第一個 byte，而那個變數與原版相同。
  其中 mixer 的那一個要靠連結設定的兩個 `reference`（[`wlink_settings.md`](../link/wlink_settings.md)）。

連結時外部符號由誰解析：

- 程式庫內部的引用在 `ailv3.lib` 內解析。指到函式中間或資料結尾的絕對引用使用 `L_<名稱>_alt_<位移>` 符號（[`omf_emit_rules.md`](omf_emit_rules.md)）。
- 對 `DLLLOAD.C` 模組的引用由 `src/ail/dllload.c` 解析（清單見 [`calling_convention.md`](calling_convention.md)「由 src/ 定義的符號」）。
- 對 CRT 的函式與資料的引用由 Watcom 9.5a 的 CLIB3S 解析。

建置的步驟、輸出位置與檢查見 [`tools/ail_extract/_index.md`](../../tools/ail_extract/_index.md)。
