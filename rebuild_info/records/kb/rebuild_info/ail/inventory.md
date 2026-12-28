# rebuild_info/ail/inventory.md

判斷者：agent
commit：57c44b3fd

## L3-7 4:00d7c2959f28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音效程式庫是 Miles Design 的 AIL（Audio Interface Library） | data MDI.INI+0x0-0x40；run 掃描 `SETSOUND.EXE` 的字串，有「Copyright (C) 1995 Miles Design, Incorporated」與「Miles Design Audio Interface Library」 | 修改 | 原寫「Sonic Foundry 的 Miles Sound System」。檔案中的廠商名稱是 Miles Design，沒有 Sonic Foundry |
| 靜態連結在 FD2.LE 中，函式以 `AIL_` 開頭 | ghidra 0x379EE AIL_startup；ghidra 0x3783C-0x3C6F8 | 修改 | 原寫「從 AIL3DIG／AIL3MDI 靜態 library 連進」；這兩個是驅動程式檔的識別字串 |
| log 標題寫的版本是 3.02 | ghidra 0x50380-0x50384；ghidra 0x37AC0 AIL_startup | 修改 | 新增，說明程式庫的版本依據 |
| 遊戲自己的音效程式見 audio.md | repo program_info/audio.md | 改成連結 | 原來是純文字路徑 |

## L11-15 4:1c5be7e4885d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ailv3.lib` 收進全部 `AIL_` 函式與資料，不管遊戲有沒有用到 | run `python tools/ail_extract/verify_lib.py`，exit 0：423 個函式範圍與 273 筆資料都在程式庫中，0 差異；repo tools/ail_extract/dump_ail_set.py | 修改 | 原來中英夾雜，又寫「不是 functional-identical 到 FD2.LE」，容易誤會成行為可以不同；改成直接說範圍 |
| 有些公開函式與少數內部函式沒有任何引用，例如兩個 | run 掃描 FD2.LE 程式碼物件每個 byte 的 rel32 分支與全部 LE fixup，沒有目標是這兩個函式的進入點；ghidra 0x39522 AIL_resume_sample；ghidra 0x3AECC AIL_sequence_status | 修改 | 原來只說 0 xref 也收，補上實例 |

## L19-26 7:60e8c25b968a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 公開函式以 `AIL_` 開頭，除了五個都會寫 log | run 反組譯全部公開函式：105 個引用 log 字串，五個沒有；repo libs/ailv3/ailv3.h | 修改 | 原寫「多數含 log」，改成確切的說法 |
| 本體名稱是 `AIL_internal_<名稱>_inner`，只有 `AIL_startup` 與 `AIL_delay` 沒有獨立的本體 | run 比對每個公開函式的 CALL／JMP 目標，108 個呼叫同名本體；ghidra 0x379EE AIL_startup；ghidra 0x380A1 AIL_delay | 修改 | 原寫本體名稱是 `AIL_<name>_inner`，實際都有 `internal_`；原寫「多半」，補上沒有本體的兩個 |
| 其他內部函式依用途命名，有些帶位址後綴 | ghidra 0x3FE70 AIL_internal_driver_start_output_3fe70 | 修改 | 原來列了一串命名原則，精簡 |
| mixer callback 的名稱 | ghidra 0x47A38 AIL_internal_mix_finalize_00；ghidra 0x48676 AIL_internal_mix_loop_00 | 保留 |  |
| 兩個 `_inner` 結尾的內部函式沒有對應的公開函式 | ghidra 0x42B50 AIL_internal_sequence_release_channel_inner；ghidra 0x45348 AIL_internal_wave_synth_dispatch_midi_status_inner；run 逐一比對 110 個 `_inner` 名稱與公開函式名稱 | 修改 | 原寫所有 `_inner` 都有公開函式配對 |

## L28-35 6:714d224dee6f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列出全部函式的查詢與比對方式 | run `mcp__ghidra__search_functions(name_pattern="AIL_")` 有結果，`limit=1000` 時一次列完，另含一個名稱中間有 `ail_` 的遊戲函式；run 原來的 `search_functions(name_pattern="^AIL_")` 式樣（正規表示式）回報 No functions matching | 修改 | 原來的兩條指令用正規表示式，實跑查不到任何函式；這個工具比對的是名稱中的一段文字 |
| `categorise()` 把 `AIL_` 與 `DLLLOAD.C` 的函式歸入 `ail` | repo tools/program_analysis/build_call_graph.py:84-85 | 修改 | 原來沒說 `DLLLOAD.C` 的函式也歸這一類，會誤以為 `ail` 就等於程式庫 |

## L39-48 7:fc45307c4288

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `AIL_DEBUG` 指定 log 檔，`AIL_startup` 開檔並打開旗標 | ghidra 0x37A07-0x37B5C AIL_startup；ghidra 0x50313 | 修改 | 原寫「檢查 `AIL_DEBUG` flag」；它是環境變數，內容是 log 的檔名，函式檢查的是 `data_ail_log_enabled_flag` |
| 公開函式先印時間與縮排，再以 `fprintf` 印名稱與引數 | ghidra 0x396E8-0x39759 AIL_set_sample_pan；ghidra 0x3794C AIL_internal_log_print_timestamp_prefix | 保留 |  |
| 中斷中不寫；巢狀呼叫只在 `AIL_SYS_DEBUG` 設定時寫 | ghidra 0x39700-0x39715 AIL_set_sample_pan；ghidra 0x37A24-0x37A35 AIL_startup | 修改 | 新增，原來沒寫條件 |
| 105 個公開函式的字串都是自己的名稱，內部函式沒有 | run 反組譯全部函式並讀出引用的字串：105 個相符，0 個不符，內部函式 0 個含 `AIL_` 字串 | 修改 | 原寫部分內部函式也有 log，實際沒有 |
| 逆向時只需要知道公開函式做什麼 | repo rebuild_info/ail/public_api_semantics.md | 改成連結 | 原寫「vendor SDK 文件可查」，改成連到本專案的說明 |

## L52-57 5:f632b8d124b7

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個模組主要部分的函式都對齊到 16 byte，填充建成 `binary_artifact_align_nop_*`，跳躍表後面的兩段建成 `data_align_*` 資料，`ailv3.lib` 照樣保留 | ghidra 0x3FDB0-0x417A3；ghidra 0x41DC0-0x4511F；run 逐一檢查 43 個與 64 個進入點都是 16 的倍數，94 個填充函式全部在這兩段；ghidra 0x40354-0x4035F；ghidra 0x41558-0x4155F；repo ghidra_snapshot/data.txt；run `python tools/ail_extract/verify_lib.py`，exit 0：填充 0 差異 | 修改 | 原寫「Watcom 9.5a 把某些 hot function（多為 ISR／driver entry）對齊」；實際是這兩段的每一個函式，與是不是中斷處理無關，用哪個編譯器也沒有證據 |
| 其他部分的函式之間沒有填充 | run 掃描模組內相鄰函式與資料的間隔，這兩段以外都是 0 | 修改 | 新增 |
| 編碼表見 pool_classification.md，修正步驟見工具文件 | repo rebuild_info/equivalence/pool_classification.md；repo tools/ail_extract/ghidra_align_nop.md | 改成連結 | 原來重抄了編碼、判定方法與拆開的做法 |

## L61-70 9:2a315c2d9c98

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個公開函式不寫 log；除 `AIL_restore_interrupts` 外都是 5 byte 的 `JMP` | ghidra 0x37D1A AIL_lock；ghidra 0x37D1F AIL_unlock；ghidra 0x37F86 AIL_disable_interrupts；ghidra 0x37F8B-0x37F98 AIL_restore_interrupts；ghidra 0x3810E AIL_background | 保留 |  |
| 五個本體的位址與行為 | ghidra 0x3E724 AIL_internal_lock_inner；ghidra 0x3E731 AIL_internal_unlock_inner；ghidra 0x3ED58 AIL_internal_disable_interrupts_inner；ghidra 0x3ED5C AIL_internal_restore_interrupts_inner；ghidra 0x3EEDA AIL_internal_background_inner | 保留 |  |
| 重入計數大於 0 表示正在中斷裡 | ghidra 0x3E766 AIL_internal_timer_isr_master；ghidra 0x3E841 AIL_internal_timer_isr_master | 保留 |  |

## L72-87 13:9e625d858ce2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AIL.H 3.03 版的宣告次序與原版位址次序相同，參數相符 | ext https://github.com/expenses/thief2_src/blob/master/h/ail.h（`AIL_VERSION` 是 3.03，「Low-level support services」一組）；ghidra 0x37D1A-0x38112 | 保留 |  |
| 各函式的位址；`AIL_switch_stack`、`AIL_restore_stack` 在這裡沒有 | ghidra 0x37D24 AIL_get_real_vect；ghidra 0x37E0F AIL_set_real_vect；ghidra 0x37E88 AIL_set_USE16_ISR；ghidra 0x37F12 AIL_restore_USE16_ISR；ghidra 0x37F99 AIL_call_driver；ghidra 0x380A1 AIL_delay | 保留 |  |
| 0x37F86 與 0x3ED58 前後沒有空隙 | ghidra 0x37F12-0x37F85 AIL_restore_USE16_ISR；ghidra 0x37F8B AIL_restore_interrupts；ghidra 0x3ED13-0x3ED57 AIL_internal_restore_USE16_ISR_inner；ghidra 0x3ED5C AIL_internal_restore_interrupts_inner | 保留 |  |
| Watcom 9.5a 的程式庫中找不到 `9C 58 FA C3` | run 掃描 Watcom 9.5a 全部 37 個 `.LIB` 與 `.OBJ`，0 處 | 保留 |  |
| `_inner` 是本專案取的名稱 | run 掃描 FD2.LE 的 log 字串，沒有本體的名稱 | 保留 |  |

## L91-104 12:ca3e3411c311

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六段的範圍、段間是 CRT 函式或補的 0，沒有別的程式 | run `python tools/ail_extract/test_modules.py`，8 項通過；ghidra 0x3783C-0x3C6F8；ghidra 0x3E724-0x3F11A；ghidra 0x3F190-0x3FB0E；ghidra 0x3FDB0-0x41DB6；ghidra 0x41DC0-0x45CC2；ghidra 0x47638-0x4962D；run 列出各段之間的函式，全部是 CRT，第四、五段之間是 9 個 0 | 保留 |  |
| 第四、五段各有兩組鎖定／解鎖函式 | ghidra 0x3FDB0 AIL_internal_dpmi_lock_dig_mixer；ghidra 0x417A4 AIL_internal_dpmi_lock_voc_dispatcher_417a4；ghidra 0x41DC0 AIL_internal_dpmi_lock_mdi_state_arrays；ghidra 0x45320 AIL_internal_dpmi_lock_wave_synth | 保留 |  |
| `ail_low`、`ail_mix` 是組語 | ghidra 0x3ED5D AIL_internal_restore_interrupts_inner；ghidra 0x49341 AIL_internal_mix_dispatch_sample | 保留 |  |
| 資料依同樣先後分在三個區段；切分方法見 R-7 | repo tools/ail_extract/bin_to_omf.py:81-83；repo rebuild_info/ail/omf_emit_rules.md；run `python tools/ail_extract/test_modules.py`，8 項通過 | 保留 |  |

## L108-118 8:d5c1ff73fe18

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍以兩個符號或起點加大小指定，兩端都算在內 | src src/ail/dllload.c:239-255 VMM_lock_range；src src/ail/dllload.c:296-299 VMM_lock；ghidra 0x495FF-0x4962D AIL_internal_register_mix_globals | 保留 |  |
| 解鎖函式只解開一部分，範圍與鎖定時相同；log 的變數、`ail_low` 與 `ail_mix` 沒有解鎖 | ghidra 0x3C6D3 AIL_internal_dpmi_unlock_main_3c6d3；ghidra 0x3F0F6 AIL_internal_register_state_globals；ghidra 0x495FF AIL_internal_register_mix_globals；run 列出程式庫全部 46 個鎖定與 34 個解鎖呼叫的範圍並比對 | 修改 | 原寫「解鎖函式用同樣的範圍」，好像全部都會解鎖；有 12 個範圍從未解鎖 |
| 80 個呼叫的內容與原版相同，由 `verify_lib.py --exe` 比對 | run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0：比對 80 個呼叫，有差異的 0 個，沒有未列入的呼叫；repo rebuild_info/verification.md | 保留 |  |
| mixer 變數範圍的最後一個 byte 屬於 CRT | ghidra 0x49604-0x4960E AIL_internal_register_mix_globals；ghidra 0x538C0 data_crt_math_function_name_ptr_table；repo rebuild_info/link/wlink_settings.md；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0：這個範圍相同 | 保留 |  |
| 程式庫以外的四個呼叫者與它們的算法 | ghidra 0x25A07-0x25A0E fd2_set_bgm_track_with_fade；src src/audio/audio.c:63-65 fd2_set_bgm_track_with_fade；src src/ail/dllload.c:134-140 MEM_alloc_lock；src src/ail/dllload.c:177-194 MEM_alloc_DOS；run 反組譯兩邊的 EXE，指令序列相同，只有位址不同 | 保留 |  |

## L120-129 8:9000f8a5b49d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DPMI 以 4 KB 的頁鎖定；兩邊都蓋到程式碼 17 頁、資料 3 頁 | ext DPMI 0.9 規格，功能 0x0600；run 以 `verify_lib.py` 列出的範圍算頁數，兩邊都是 17 與 3 | 保留 |  |
| 中斷用到的程式庫函式本體都在範圍內，終點函式只有第一個 byte 在內而且中斷中不執行 | ghidra 0x3E73E AIL_internal_timer_isr_master；ghidra 0x40170 AIL_internal_audio_mix_isr；ghidra 0x3F215 AIL_internal_driver_timer_isr；ghidra 0x42F20 AIL_internal_sequence_timer_isr；run 從各個中斷 callback 逐指令追蹤呼叫與跳躍，走到的函式都在鎖定範圍內 | 保留 |  |
| 沒有指定鎖定的：`memmove` 與 0x514AC | ghidra 0x432C6 AIL_internal_sequence_timer_isr；ghidra 0x43403 AIL_internal_sequence_timer_isr | 保留 |  |
| 沒有指定鎖定的：`data_ail_log_call_depth`，只有第一個 byte 被蓋到 | ghidra 0x54178 data_ail_log_call_depth；ghidra 0x3785C-0x37863 AIL_internal_init_globals_once；ghidra 0x37F9C-0x37FA3 AIL_call_driver；ghidra 0x37D1A AIL_lock；ghidra 0x37F86 AIL_disable_interrupts | 修改 | 增減它的是會寫 log 的公開函式，沒有 log 的五個不碰它。原寫「可寫變數都在指定的範圍內」，不對：這個變數在中斷中會被公開函式增減，鎖定卻只多蓋到第一個 byte |
| 沒有指定鎖定的：波表合成器的頻率表；遊戲沒有使用波表合成器 | ghidra 0x45632 AIL_internal_dig_apply_pitch_bend；ghidra 0x45120 data_ail_dig_pitch_bend_freq_scale_table；run 搜尋 `src/`，沒有呼叫 `AIL_create_wave_synthesizer` | 修改 | 原來的清單漏了這張表 |

## L133-150 17:25fca1f7de79

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 初始化與鎖定的函式 | ghidra 0x3F959-0x3FA5E AIL_internal_init_runtime_defaults；ghidra 0x3783C AIL_internal_init_globals_once；ghidra 0x3F0F6 AIL_internal_register_state_globals；ghidra 0x3F190 AIL_internal_dpmi_lock_state_arrays；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0：列出每個函式鎖定的範圍 | 修改 | 原寫 `AIL_internal_init_globals_once` 是「只跑一次的初始化保護」，它做的是鎖定公開函式那一段的程式碼與 log 變數 |
| INI 與計時器的函式 | ghidra 0x3F306 AIL_internal_API_read_INI_inner；ghidra 0x3E864 AIL_internal_set_pit_divisor；ghidra 0x3E8C7 AIL_internal_recompute_pit_divisor；ghidra 0x3EA1A AIL_internal_uninstall_timer_isr | 保留 |  |
| 頻率或除數換算成微秒週期 | ghidra 0x3F078 AIL_internal_set_timer_frequency_inner；ghidra 0x3F0A8 AIL_internal_set_timer_divisor_inner | 修改 | 原寫 `AIL_internal_set_timer_divisor_inner` 把頻率換算成除數，方向與單位都不對 |
| 垂直回掃 | ghidra 0x3EE9D AIL_internal_busy_wait_vsync；ghidra 0x380A1 AIL_delay | 保留 |  |
| 數位音效的函式 | ghidra 0x409A0 AIL_internal_dig_driver_setup_full；ghidra 0x3FEF0 AIL_internal_build_pan_volume_table；ghidra 0x40170 AIL_internal_audio_mix_isr；ghidra 0x495D3 AIL_internal_clear_build_buffer | 修改 | 原寫「DMA buffer 清 0」，清的是 32 位元的混音緩衝區；原寫音量表是 8／16-bit，實際是 256 格的 dword |
| 音樂的函式 | ghidra 0x43780 AIL_internal_mdi_driver_setup_full；ghidra 0x42F20-0x43645 AIL_internal_sequence_timer_isr；ghidra 0x42630 AIL_internal_sequence_handle_midi_event；ghidra 0x42470-0x42622 AIL_internal_sequence_controller_write；ghidra 0x42C00 AIL_internal_sequence_restore_channel_state；ghidra 0x41F70 AIL_internal_midi_send_message；ghidra 0x41F20 AIL_internal_midi_flush_pending | 修改 | 原來把 meta event 歸在 XMIDI 解析、寫成 tempo／loop；實際在計時器 callback 中處理速度（0x51）、拍號（0x58）與曲尾（0x2F）。`AIL_internal_sequence_controller_write` 除了控制值（0xB0），也記下音色（0xC0）與彎音（0xE0） |
| XMIDI 的函式 | ghidra 0x421D0 AIL_internal_xmidi_find_chunk；ghidra 0x44080 AIL_internal_init_sequence_inner；ghidra 0x42160 AIL_internal_xmidi_read_vlq | 修改 | 原寫有搜尋 EVNT chunk 的函式；`AIL_internal_xmidi_find_chunk` 找的是第幾首曲子的 `FORM XMID`，EVNT 由 `AIL_internal_init_sequence_inner` 找 |

## L154-157 4:2828ad15d952

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分配前 15 格 | ghidra 0x3EEF1-0x3EF05 AIL_internal_register_timer_inner | 保留 |  |
| 最後一格由安裝函式啟用，週期 0xD68D 微秒 | ghidra 0x3E9EF-0x3EA00 AIL_internal_install_timer_isr | 修改 | 新增，說明最後一格從哪裡來 |
| 累計掃 16 格、呼叫掃 15 格，到期時跳到原本的 INT 8 | ghidra 0x3E789-0x3E840 AIL_internal_timer_isr_master | 保留 |  |

## L161-172 9:38a4edf8d693

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩張表各 128 格，以 `data_ail_mix_format_flags` 為編號，空格是 `NULL`，每次呼叫前重算 | ghidra 0x47638 data_ail_dig_mixer_format_finaliser_dispatch_table_a；ghidra 0x47838 data_ail_dig_mixer_run_dispatch_table_b；ghidra 0x49348-0x4947C AIL_internal_mix_dispatch_sample；ghidra 0x49549-0x495C5 AIL_internal_mix_dispatch_format | 保留 |  |
| 兩張表的函式做什麼 | ghidra 0x47A38 AIL_internal_mix_finalize_00；ghidra 0x48244 AIL_internal_mix_finalize_74；ghidra 0x48676 AIL_internal_mix_loop_00；ghidra 0x48F22 AIL_internal_mix_loop_40；ghidra 0x48ABF AIL_internal_mix_loop_23 | 保留 |  |
| 名稱中的編號等於表中的位置 | run 以 LE fixup 讀出兩張表的 256 格，有值的每一格都指向同編號的函式 | 保留 |  |
| 鎖定範圍從表 A 起點到 `AIL_internal_register_mix_globals` 的第一個 byte | ghidra 0x49616-0x49620 AIL_internal_register_mix_globals | 修改 | 原來說整段都鎖住，實際終點只含那個函式的第一個 byte |
| `sound_run.py` 對照的項目 | repo tools/ail_extract/sound_run.py:1-18 | 修改 | 原寫某次執行的結果；結論由 asm 與 `verify_lib.py` 已能確定，這裡只說工具對照什麼 |

## L176-179 3:39241078b42f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `AIL3DIG`、`AIL3MDI` 是驅動程式檔開頭的識別字串 | ghidra 0x51250；ghidra 0x51258；data SB16.DIG+0x0-0x6；data SBLASTER.MDI+0x0-0x6 | 修改 | 原來整份文件把這兩個當成靜態程式庫的名稱 |
| 驅動程式清單見 audio.md | repo program_info/audio.md | 改成連結 | 原來是純文字路徑 |
| 音色庫與設定程式見 overview.md | repo resource_info/overview.md | 改成連結 | 原來在開頭另寫一次 `SETSOUND.EXE` 的說明，併到這裡，內容以 overview.md 為正本 |

## L183-189 6:e48affb48acd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六段的位置見「原版的模組」；段內沒有別的程式，依名稱判斷歸屬 | ghidra 0x3783C-0x3C6F8；run `python tools/ail_extract/test_modules.py`，8 項通過 | 修改 | 原寫程式庫的函式與遊戲、CRT 交錯，不能用位址判斷，並引用不存在的筆記；實際每段連續，沒有遊戲函式夾在中間。段與段之間是什麼只在「原版的模組」寫一次 |
| `DLLLOAD.C` 模組不在程式庫內，由 src/ 編譯 | ghidra 0x36107-0x36AE6；src src/ail/dllload.c:1-22；repo tools/ail_extract/src_pool.py | 保留 |  |
| 模組做什麼見 ail.md，判定依據見 original_compiler.md | repo program_info/ail.md；repo rebuild_info/original_compiler.md | 改成連結 | 原來是純文字路徑 |

## L193-201 7:3385e2f6b14f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部函式與資料都有公開符號，填充保留 | run `python tools/ail_extract/test_modules.py`，8 項通過；run `python tools/ail_extract/verify_lib.py`，exit 0：0 差異；repo tools/ail_extract/dump_ghidra_supplements.py | 保留 |  |
| `_IsTable` 屬於 CRT，與 `istable` 模組相同，五條指令讀它 | ghidra 0x51840 data_crt_IsTable；ghidra 0x3F29A AIL_internal_parse_int_with_base；ghidra 0x3F36B AIL_internal_API_read_INI_inner；run 讀建置的 map，`_IsTable` 來自 `istable` 模組，257 byte 與原版相同 | 保留 |  |
| 0x5419C、0x5419D 屬於 `heapmod` | ghidra 0x5419C data_crt_nheap_clean；ghidra 0x5419D data_crt_fheap_clean；run 讀建置的 map，兩個符號在 `heapmod` 的 `_BSS`，長度 2 | 保留 |  |

## L203-209 6:08d7f53ce4f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式庫的內容與排列沒有差異 | run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0：內容、引用、次序、對齊與填充都是 0 差異 | 保留 |  |
| 與 4 的倍數的相對位置相同，與 8 的不保證；程式庫沒有需要 8 byte 對齊的指令 | run 比對每筆資料的連結位址，除以 4 的餘數全部相同，除以 8 的有些不同；run 列出程式庫用到的全部指令種類，沒有浮點、MMX 或 `CMPXCHG8B`；repo tools/ail_extract/bin_to_omf.py:81-83 | 保留 |  |
| 模組之間的 CRT 模組次序與大小不同，已決定不重現 | run 讀建置的 map 的 Module Segments，與原版各段之間的函式對照，不同；commit 57c44b3fd | 保留 |  |
| 範圍跨出一個模組的呼叫有五個，都是資料，多出的變數與原版相同 | ghidra 0x53604 data_ail_driver_timer_isr_reentry_guard；ghidra 0x543D0 data_ail_audio_mix_isr_current_half_buf_idx；ghidra 0x538A0 data_ail_mix_format_flags；run 以 `bin_to_omf.py` 的模組邊界檢查 80 個範圍，剛好五個跨出 | 保留 |  |
| mixer 的範圍靠兩個 `reference` | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來在這裡重述連結設定 |

## L211-217 5:8428decf8cfd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式庫內部的引用與 `L_*_alt_*` | repo rebuild_info/ail/omf_emit_rules.md；run 數程式庫目的檔的 `_alt_` 標籤：26 個都是同一目的檔內的絕對引用，25 個指到函式中間、1 個指到資料結尾 | 修改 | 原寫跨目的檔、跳到函式中間的引用；補上連到規約 |
| 對 `DLLLOAD.C` 的引用由 src/ 解析 | repo rebuild_info/ail/calling_convention.md | 改成連結 | 原來是純文字路徑 |
| 對 CRT 的引用由 CLIB3S 解析 | repo tools/ail_extract/ail_fixups_synth.jsonl；repo rebuild_info/link/wlink_settings.md | 保留 |  |
| 建置步驟見工具文件 | repo tools/ail_extract/_index.md | 改成連結 | 原來是純文字路徑 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Warcraft II、Fallout、Command & Conquer 等遊戲用同一套 | infer repo 與遊戲檔中沒有任何證據，也與本專案無關 | 刪除 | 原在開頭 |
| 四軸判定函式是否為 dead | repo tools/ail_extract/_index.md | 刪除 | 原是一整節。結果不影響程式庫的內容，也沒有工具使用它；所寫的 mid-fn 明細「可重生」也不對，那份是手動判定、不可自動重建。只留「沒有引用也收」 |
| 每對公開函式與本體的 plate comment 都互相註明 log 樣板與位址；mixer callback 的 plate 註明 table、idx 與鎖定範圍 | ghidra 0x48676 AIL_internal_mix_loop_00；ghidra 0x41390 AIL_internal_set_sample_loop_count_inner | 刪除 | 現在的 plate 沒有這些內容 |
| 內部函式由 Watcom linker 直接連結 AIL3DIG／AIL3MDI 解析 | repo rebuild_info/link/wlink_settings.md | 刪除 | 連結的是 `ailv3.lib`，沒有那兩個程式庫 |
| 列出 28 個 `reference` 可以讓模組次序與原版相同的推算，以及 `fltused`、`dosseg` 無法定位 | infer 沒有任何紀錄或工具能重現這個推算，原文也說沒有實測 | 刪除 | 決定（不重現）與理由保留 |
| 不留 `_helper_<addr>` 形式的名稱 | ghidra 0x3FE70 AIL_internal_driver_start_output_3fe70 | 刪除 | 流水帳，對讀者沒有用 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| AIL_SYS_DEBUG | 環境變數的名稱（字串在 0x5031D），不是程式的識別字 |
| AIL_switch_stack | 標頭檔 `AIL.H` 宣告、原版沒有的函式，正文就是在說它不存在 |
| AIL_restore_stack | 標頭檔 `AIL.H` 宣告、原版沒有的函式，正文就是在說它不存在 |
| AIL_DEBUG | 程式庫讀取的環境變數名稱，不是識別字；字串在 0x50313 |
