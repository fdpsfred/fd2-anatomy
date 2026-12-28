# rebuild_info/ail/build_quirks.md

判斷者：agent
commit：a5515c60d

## L3-4 2:5c9b8e8478af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這份文件的範圍；共通的陷阱在另一份 | repo rebuild_info/build_test/toolchain_quirks.md | 修改 | 原來在括號中列出另一份文件的各節，內容重複也會過時；改成連結 |

## L8-17 9:19edb4360bed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `DIG.INI` 指定 `SB16.DIG` 與 0x220 | data DIG.INI+0x77-0xCE | 修改 | 原文沒有說 I/O 位址與音效卡種類為什麼要這樣設 |
| 要模擬 Sound Blaster 16：DSP 版本低於 4.00 不通過 | data SB16.DIG+0x840-0x848 | 修改 | 同上 |
| 設定的內容 | repo tools/snd_kbd_diag/run_sfxdiag.py；run `python tools/snd_kbd_diag/run_sfxdiag.py 5`，錄到的波形有聲音（PEAK=25821） | 修改 | 原來把所有項目寫在同一行，不是 DOSBox-X 設定檔的寫法；`BLASTER` 那一行移除，因為不需要 |

## L19-21 3:775722d0ed97

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `SB16.DIG` 從音效卡讀出 IRQ 與 DMA | data SB16.DIG+0x84B-0x8BE | 修改 | 原寫 INI 的 IRQ 是 −1 時由 `BLASTER` 決定，`I` 與模擬的 IRQ 不同就沒有聲音；驅動程式不使用 `BLASTER` 的 `I` |
| INI 的設定通過檢查時不讀 `BLASTER` | ghidra 0x40A8E-0x40ADB AIL_internal_dig_driver_setup_full | 修改 | 同上；只有傳入的設定不通過時才取環境變數 |
| IRQ 5 配 `I5`、`I7` 都有聲音 | run `python tools/snd_kbd_diag/run_sfxdiag.py 7`，SOUND PRESENT（PEAK=25821）；run `python tools/snd_kbd_diag/run_sfxdiag.py 5`，SOUND PRESENT（PEAK=25821） | 修改 | 原寫不一致時沒有聲音 |
| 完整的來源與檢查方式 | repo rebuild_info/ail/public_api_semantics.md | 改成連結 | 原寫 API 層的 IRQ 自動偵測見該文件 |

## L23-23 1:13032faa2e67

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `-silent` 時沒有音效卡，兩個安裝函式都傳回 0 | run 用 `run_sfxdiag.py` 的程式另加環境變數，加 `-silent` 時兩個安裝函式都傳回 0，訊息是 Digital sound hardware not found，不加時都安裝成功並錄到聲音 | 修改 | 新增；原文沒有提到，照原來的設定以 `-silent` 執行會誤以為是設定錯誤 |

## L27-28 2:c6ad6d16b2f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個環境變數的作用與寫入的條件 | repo rebuild_info/ail/inventory.md | 改成連結 | 原來沒有說明這個功能的用途 |
| 在 DOSBox-X 中安裝與播放都正常 | run 用 `run_sfxdiag.py` 的程式另加環境變數，只設 `AIL_DEBUG`、再加 `AIL_SYS_DEBUG`，兩次都執行到結束，SOUND PRESENT，紀錄檔 2927 與 9195 bytes；ghidra 0x37A24-0x37B7E AIL_startup | 修改 | 原寫會在 DOSBox-X 觸發 GP fault，所以不能設 `AIL_DEBUG`；實測沒有發生 |

## L30-32 3:1f9004708021

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種情形都呼叫初始化函式，由它跳到安裝中斷的函式 | ghidra 0x37A1A AIL_startup；ghidra 0x37B05 AIL_startup；ghidra 0x3FA5A AIL_internal_init_runtime_defaults | 保留 | |
| 安裝計時器中斷的處理函式 | ghidra 0x3E9D9-0x3E9EC AIL_internal_install_timer_isr；ghidra 0x3E73E AIL_internal_timer_isr_master | 保留 | |
| 設定了而且檔案打得開時，多了寫檔與 100 Hz 的計時器 | ghidra 0x37A45-0x37A54 AIL_startup；ghidra 0x37B26-0x37B49 AIL_startup | 修改 | 原來沒寫檔案打不開時與沒有設定相同 |
| 計時器的函式計算紀錄中的時間 | ghidra 0x378E0-0x3794B AIL_internal_log_timer_tick | 保留 | |

## L36-43 6:d760f203a492

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| EXTDEF 的長度與結果 | run 用 `omf_writer.py` 產生 1500 個名稱、紀錄內容長度不同的目的檔，在 DOSBox-X 以 WLIB 9.5a 打包，內容 500～4200 bytes 都成功，5000、6000、8000、12000、16000、24000 bytes 都是 Unexpected end of file | 修改 | 原寫上限約 1 KB；1024 bytes 前後與 4200 bytes 都能打包 |
| PUBDEF32 的長度與結果 | run 用 `omf_writer.py` 產生 1500 個名稱、紀錄內容長度不同的目的檔，在 DOSBox-X 以 WLIB 9.5a 打包，內容 500～4100 bytes 都成功而且列出 1500 個名稱，6000 bytes 失敗 | 修改 | 同上 |
| `omf_writer.py` 每筆最多 1000 bytes | repo tools/ail_extract/omf_writer.py:300-343 | 修改 | 原寫 1000 bytes 以上自動切開；實際是切成內容不超過 1000 bytes |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 86Box 等其他模擬器的 IRQ 可能不同，要調整 `BLASTER` 的 `I` | data SB16.DIG+0x84B-0x8BE；run `python tools/snd_kbd_diag/run_sfxdiag.py 7`，SOUND PRESENT | 刪除 | 驅動程式向音效卡讀 IRQ，不必調整 |
| 解法是不設 `AIL_DEBUG` | run 用 `run_sfxdiag.py` 的程式另加環境變數，設了兩種環境變數都執行到結束，SOUND PRESENT | 刪除 | 原文要避開的 GP fault 沒有發生 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| AIL_DEBUG | 程式庫讀取的環境變數名稱，不是識別字；字串在 0x50313 |
| AIL_SYS_DEBUG | 程式庫讀取的環境變數名稱，不是識別字；字串在 0x5031D |
