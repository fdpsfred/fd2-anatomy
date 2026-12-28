# rebuild_info/ail/public_api_semantics.md

判斷者：agent
commit：a9440f727

## L3-4 2:1054e350e58c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容由原版 asm 確認，驅動程式的部分由 `.DIG` 檔反組譯確認；清單與呼叫慣例在另外兩份文件 | repo rebuild_info/ail/inventory.md；repo rebuild_info/ail/calling_convention.md | 修改 | 原寫「vendor binary disasm audit 確認的 API 行為，client 必須照辦否則 playback 異常」；改成說明證據來源的中文 |

## L8-9 2:b28bd0a49e15

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先呼叫 `AIL_startup` | ghidra 0x25C01 main；ghidra 0x3F959 AIL_internal_init_runtime_defaults | 修改 | 原文沒有寫；偏好設定的初值與驅動程式清單的清空都在這裡做，所以必須在安裝之前 |
| 成功傳回 handle，失敗傳回 0，訊息寫在 0x541F4 | ghidra 0x40FA1-0x40FA9 AIL_internal_dig_driver_setup_full；ghidra 0x41006-0x41027 AIL_internal_install_DIG_driver_file_inner；ghidra 0x541F4 data_ail_diagnostic_message_scratch_buffer | 修改 | 原文沒有寫失敗時怎麼得知 |

## L13-18 5:9d9f38eaeba4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 路線 A 的兩行程式與傳回的型別（涵蓋 L13-16） | ghidra 0x25C06 main；ghidra 0x25C2B main；repo libs/ailv3/ailv3.h:28-29,100-110 | 修改 | 去掉不需要的轉型；程式庫標頭中函式的傳回型別就是這兩個型別 |
| 分別讀 `MDI.INI` 與 `DIG.INI` 並安裝指定的驅動程式 | ghidra 0x41070-0x410C2 AIL_internal_install_DIG_INI_inner；ghidra 0x43EF0-0x43F42 AIL_internal_install_MDI_INI_inner | 保留 | |

## L22-30 7:945fc3cceeb9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 280 bytes，檔名在 +0x80，設定在 +0x100（涵蓋 L22-27） | ghidra 0x410A2-0x410B2 AIL_internal_install_DIG_INI_inner；ghidra 0x3F5C8-0x3F5D6 AIL_internal_API_read_INI_inner | 修改 | 原來的範例沒有檢查 `AIL_API_read_INI` 的傳回值；失敗時它不寫入緩衝區，直接安裝會用到沒有初始化的內容 |
| `AIL_install_DIG_INI` 內部就是這兩步 | ghidra 0x41082 AIL_internal_install_DIG_INI_inner；ghidra 0x410B2 AIL_internal_install_DIG_INI_inner | 修改 | 原文只說路線 A「推薦」，沒有說兩者的關係 |

## L33-41 6:f6edc8bad02d

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依序試傳入的設定、環境變數、內建的每一組，第一組通過的採用 | ghidra 0x40A8E-0x40BC3 AIL_internal_dig_driver_setup_full；ghidra 0x43914-0x43A4B AIL_internal_mdi_driver_setup_full | 修改 | 原寫 INI 的 −1 觸發驅動程式從 `BLASTER` 解析；環境變數只在傳入的設定檢查不通過時才用 |
| 每一組沒有指定的欄位都換成內建的第一組預設值；數位音效是負值，音樂是小於 1 | ghidra 0x4082B-0x40887 AIL_internal_dig_apply_io_parms；ghidra 0x4368A-0x436EC AIL_internal_mdi_apply_io_parms；ghidra 0x40AAE, 0x40AFB, 0x40B79 AIL_internal_dig_driver_setup_full；ghidra 0x43936, 0x43983, 0x43A01 AIL_internal_mdi_driver_setup_full | 修改 | 同上，−1 不是換成 `BLASTER` 的值；三種來源都經過同一個函式，所以每一組都會補 |
| 內建的各組要偏好設定 16 是 1 才嘗試，`AIL_startup` 設成 1，遊戲沒有更改 | ghidra 0x40B29 AIL_internal_dig_driver_setup_full；ghidra 0x439B1 AIL_internal_mdi_driver_setup_full；ghidra 0x3FA27-0x3FA2B AIL_internal_init_runtime_defaults；run 用腳本掃描 0x10010～0x37830 對公開函式的呼叫，沒有 `AIL_set_preference` | 修改 | 原來沒有寫這個前提 |
| 環境變數的名稱由驅動程式指定，Sound Blaster 系列是 `BLASTER` | ghidra 0x3F8E3-0x3F958 AIL_internal_get_IO_environment_inner；data SB16.DIG+0x506；data SBPRO.DIG+0x506；data SBLASTER.DIG+0x506 | 保留 | |
| 全部不通過時的訊息；遊戲照常進行而沒有音效 | ghidra 0x40BC9-0x40BF9 AIL_internal_dig_driver_setup_full；ghidra 0x51310；ghidra 0x25C37-0x25C63 main | 修改 | 原寫 IRQ 不符時沒有任何錯誤（silent fail）；實際上安裝失敗、傳回 0，並寫下錯誤訊息 |

## L43-50 6:6ec99e7f6ffe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `DIG.INI` 指定 `SB16.DIG`，三個欄位是 −1 | data DIG.INI+0x7F-0xCE | 保留 | |
| 重設音效卡，DSP 低於 4.00 不通過 | data SB16.DIG+0x82C-0x848 | 修改 | 原文沒有寫檢查的方式 |
| 從 mixer 暫存器 0x80、0x81 讀出 IRQ 與 DMA，蓋過傳入的值 | data SB16.DIG+0x84B-0x8BE | 修改 | 原寫 `BLASTER` 的 IRQ 必須與音效卡相同；`SB16.DIG` 的 IRQ 是向音效卡讀的 |
| 播放無聲資料，35 次回掃內沒有中斷就不通過 | data SB16.DIG+0x8D8-0x964；data SB16.DIG+0x303-0x327 | 修改 | 原寫 IRQ 不符時沒有錯誤；驅動程式會實際測試中斷 |
| `SB16.DIG` 從 `BLASTER` 只讀 `A` | data SB16.DIG+0x7D5-0x82B | 修改 | 原寫 `IN` 必須匹配；這個驅動程式不讀 `I` |
| `SBPRO.DIG` 與 `SBLASTER.DIG` 讀 `A`、`I`、`D`；DSP 4.00 以上仍以 mixer 為準 | data SBPRO.DIG+0x7A0-0x8BC；data SBLASTER.DIG+0x7EF-0x922 | 修改 | 原文把三個驅動程式當成相同的行為 |

## L54-67 12:48784022d105

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各欄位的位移、大小與 INI 欄位名稱、進位 | ghidra 0x3F451-0x3F581 AIL_internal_API_read_INI_inner；ghidra 0x511C8-0x511F6 | 保留 | |
| +0x108 的 16 bytes 不解析，是 0xFF | ghidra 0x3F323-0x3F32F AIL_internal_API_read_INI_inner | 保留 | |
| 共 0x118 bytes；最後 24 bytes 先填 0xFF，沒寫的欄位是 −1 | ghidra 0x3F30F-0x3F334 AIL_internal_API_read_INI_inner；ghidra 0x3F5C8-0x3F5D6 AIL_internal_API_read_INI_inner | 修改 | 原寫 `memset(-1)` 填的是 16 bytes 的保留區；實際上填的是從 0x100 起的全部 24 bytes，其餘先清成 0 |
| 設定的位址是兩個安裝函式的第二個參數 | ghidra 0x410A2-0x410B2 AIL_internal_install_DIG_INI_inner；ghidra 0x43F22-0x43F32 AIL_internal_install_MDI_INI_inner | 保留 | |
| 名稱不分大小寫，`;` 開頭是註解 | ghidra 0x46BFF strnicmp；ghidra 0x3F44C AIL_internal_API_read_INI_inner | 修改 | 原文沒有寫 |
| 失敗傳回 0 而且不寫入緩衝區，成功傳回 1 | ghidra 0x3F34E-0x3F356 AIL_internal_API_read_INI_inner；ghidra 0x3F58F-0x3F5D8 AIL_internal_API_read_INI_inner | 修改 | 原文沒有寫 |

## L71-74 3:96bc66ad2152

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待 n 次垂直回掃，0 立刻返回 | ghidra 0x3EE9D-0x3EED9 AIL_internal_busy_wait_vsync；ghidra 0x380FF-0x38104 AIL_delay | 保留 | |
| 文字模式與 320×200 約 70 Hz，640×480 約 60 Hz；1 秒約 `AIL_delay(70)` | ext 標準 VGA 時序：25.175 MHz ÷ 800 點 ÷ 449 行 = 70.1 Hz，28.322 MHz ÷ 900 點 ÷ 449 行 = 70.1 Hz，25.175 MHz ÷ 800 點 ÷ 525 行 = 59.9 Hz；ghidra 0x25D66-0x25D7B main | 修改 | 原寫每次約 16.67 ms（60 Hz）、1 秒是 `AIL_delay(60)`；遊戲用的模式 0x13 是 70 Hz |
| 遊戲不呼叫，只有程式庫內部使用 | ghidra 0x43DE4 AIL_internal_mdi_driver_setup_full；ghidra 0x42B37 AIL_internal_sequence_silence_active_notes；ghidra 0x4093C AIL_internal_dig_driver_teardown | 修改 | 原文沒有寫；這三處就是全部的呼叫者 |

## L78-85 7:6a762de2ff15

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1 是沒有配置出去 | ghidra 0x43B87 AIL_internal_mdi_driver_setup_full；ghidra 0x43FF7 AIL_internal_allocate_sequence_handle_inner；ghidra 0x44072 AIL_internal_release_sequence_handle_inner | 修改 | 原表只列原廠風格的名稱，這些名稱在本專案的程式與標頭中都沒有，改寫成意義 |
| 2 是已配置而沒有在播放 | ghidra 0x44038 AIL_internal_allocate_sequence_handle_inner；ghidra 0x4409F AIL_internal_init_sequence_inner；ghidra 0x43156 AIL_internal_sequence_timer_isr；ghidra 0x445F8 AIL_internal_end_sequence_inner | 修改 | 原寫 SEQ_DONE，看起來只有播完；剛配置與剛初始化也是 2 |
| 4 是播放中 | ghidra 0x44461 AIL_internal_start_sequence_inner；ghidra 0x42F6F AIL_internal_sequence_timer_isr | 保留 | |
| 8 是停止，可以繼續 | ghidra 0x4449F AIL_internal_stop_sequence_inner；ghidra 0x44562-0x445D0 AIL_internal_resume_sequence_inner | 保留 | |
| handle 是 0 時傳回 0 | ghidra 0x44710-0x4471B AIL_internal_sequence_status_inner | 修改 | 原文沒有寫 |
| `AIL_sample_status` 意義相同 | ghidra 0x41240-0x4124B AIL_internal_sample_status_inner；ghidra 0x40E7F AIL_internal_dig_driver_setup_full；ghidra 0x4119C AIL_internal_init_sample_inner；ghidra 0x413D3 AIL_internal_start_sample_inner；ghidra 0x4142E AIL_internal_stop_sample_inner；ghidra 0x4144E AIL_internal_resume_sample_inner | 修改 | 原文沒有寫 |
| 遊戲不呼叫這兩個函式 | ghidra 0x3AECC AIL_sequence_status；ghidra 0x397D4 AIL_sample_status | 修改 | 原文沒有寫；前者沒有任何引用，後者只有程式庫內部呼叫 |

## L89-93 4:3366915d21d7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 1 是一次，n 是 n 次，0 是一直循環 | ghidra 0x430F9-0x43145 AIL_internal_sequence_timer_isr；ghidra 0x44610-0x4461F AIL_internal_set_sequence_loop_count_inner | 修改 | 原以 plate 註解為依據，改以播完時的處理程式為依據 |
| `AIL_start_sequence` 設回 1，要在它之後呼叫 | ghidra 0x44459 AIL_internal_start_sequence_inner；ghidra 0x42EB3 AIL_internal_sequence_reset_state；ghidra 0x25A32-0x25A8C fd2_set_bgm_track_with_fade | 修改 | 原文沒有寫這個次序上的限制 |
| 轉職、復活與復活之後的音樂傳 1，其餘傳 0 | src src/ui_menu/promote.c:558 fd2_run_class_promotion_menu_main；ghidra 0x30FF1-0x31006 | 保留 | |

## L97-111 13:1010faeb1f9b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `AIL_init_sample` 設定格式 0、速率 11025、位置 64、次數 1 | ghidra 0x41190-0x4123C AIL_internal_init_sample_inner | 修改 | 原寫這些來自「AIL preferences default」；只有音量取自偏好設定，其餘是固定值 |
| 格式 0 是 8 位元無號單聲道 | ghidra 0x49361-0x49388 AIL_internal_mix_dispatch_sample；ghidra 0x4867E-0x48686 AIL_internal_mix_loop_00；ghidra 0x40129-0x40159 AIL_internal_build_pan_volume_table | 保留 | |
| 音量 100，由 `AIL_startup` 設定，最大 127 | ghidra 0x41220-0x41231 AIL_internal_init_sample_inner；ghidra 0x3F9A0-0x3F9A4 AIL_internal_init_runtime_defaults；ghidra 0x3FEFD-0x3FF02 AIL_internal_build_pan_volume_table | 修改 | 原文沒有寫音量 |
| 遊戲不呼叫設定格式、速率、音量的函式 | ghidra 0x393C6 AIL_set_sample_type；ghidra 0x395FC AIL_set_sample_playback_rate；ghidra 0x39672 AIL_set_sample_volume | 修改 | 原來只寫格式與速率；引用全部來自程式庫內部，音量也是如此 |
| 五個函式的次序 | ghidra 0x25AC7-0x25B3D fd2_play_sfx_with_handle | 保留 | |
| 次數 0 一直循環；`AIL_init_sample` 設回 1，要在它之後設定 | ghidra 0x494A9-0x494BB AIL_internal_mix_dispatch_sample；ghidra 0x411E9 AIL_internal_init_sample_inner | 修改 | 原文沒有寫 |
| 取樣是沒有檔頭的原始資料 | ghidra 0x25ADC-0x25B18 fd2_play_sfx_with_handle；run 解出 FDOTHER.DAT 第 0x1F、0x30、0x4D、0x50 筆的全部取樣，開頭都沒有檔頭，各取樣的 byte 平均值在 122～132，符合無號 8 位元 | 保留 | |
| 音效庫的格式 | repo resource_info/fdother.md | 改成連結 | 原文自成一節，只提到第 0x1F 筆；音效庫有很多個，格式的正本在 `fdother.md`「音效庫」 |

## L115-126 10:0549ce9c433a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `main` 呼叫的公開函式 | ghidra 0x25C01-0x25C56 main；ghidra 0x25E97 main | 保留 | |
| 兩個音效函式各用一個 sample handle，呼叫相同 | ghidra 0x25AC7-0x25B3D fd2_play_sfx_with_handle；ghidra 0x25B76-0x25BE7 fd2_play_sfx_sample_from_bank | 保留 | |
| `fd2_set_bgm_track_with_fade` 呼叫的公開函式 | ghidra 0x259B0-0x25A8C fd2_set_bgm_track_with_fade | 修改 | 原來只寫音量用於淡入；停止音樂時的淡出也用它 |
| 設定選單以 1 秒改變音量 | ghidra 0x1737A-0x1739A fd2_game_options_menu_loop | 保留 | |
| 只有這五個函式呼叫 | run 查 21 個公開函式的全部引用（Ghidra get_bulk_xrefs），程式庫以外的呼叫者就是表中的五個；run `grep -rn "AIL_" src` 的呼叫也只出現在這五個函式 | 修改 | 原文沒有說清單是否完整 |
| 結束時只呼叫 `AIL_shutdown`，它解除所有驅動程式並釋放計時器 | ghidra 0x25E97 main；ghidra 0x3FA5F-0x3FA8B AIL_internal_shutdown_inner | 修改 | 原文沒有寫為什麼不必先解除安裝 |
