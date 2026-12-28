# 音效程式庫的建置與執行陷阱

重組 AIL 程式庫的目的檔，以及在 DOSBox-X 中執行使用 AIL 的程式時要注意的事。編譯、連結任何目的檔都會遇到的陷阱見
[`toolchain_quirks.md`](../build_test/toolchain_quirks.md)。

## 模擬音效卡的設定

遊戲的 `DIG.INI` 指定 `SB16.DIG` 與 I/O 位址 0x220，所以 DOSBox-X 要模擬 Sound Blaster 16，位址也是 0x220：

```
[sblaster]
sbtype=sb16
sbbase=220
irq=5
dma=1
hdma=5
```

`irq`、`dma`、`hdma` 不必配合 `BLASTER` 環境變數：`SB16.DIG` 直接從音效卡讀出 IRQ 與 DMA，而且上面的 I/O 位址通過檢查時，程式庫不會去讀
`BLASTER`。模擬的 IRQ 是 5 時，`BLASTER` 寫 `I5` 或 `I7` 都實測有聲音（`python tools/snd_kbd_diag/run_sfxdiag.py 7`，參數是 `BLASTER` 的 `I`）。
設定的完整來源與檢查方式見 [`public_api_semantics.md`](public_api_semantics.md#硬體設定的來源)。

DOSBox-X 以 `-silent` 執行時沒有音效卡，兩個安裝函式都傳回 0。要測試音效就不能加這個參數。

## `AIL_DEBUG` 的呼叫紀錄

把環境變數 `AIL_DEBUG` 設成檔名，程式庫就會把公開函式的呼叫寫進這個檔案；再設 `AIL_SYS_DEBUG` 會連內部的呼叫也寫。寫入的條件見
[`inventory.md`](inventory.md#公開函式的-log)。兩種設定都實測過：在 DOSBox-X 中安裝驅動程式、播放音效都正常，可以用來查音效的問題。

有沒有設定，`AIL_startup` 都會呼叫 `AIL_internal_init_runtime_defaults`（0x3F959），由 `AIL_internal_install_timer_isr`（0x3E92C）安裝計時器中斷的處理函式
`AIL_internal_timer_isr_master`（0x3E73E）。有設定而且檔案打得開時，只多了寫檔，以及一個 100 Hz 的計時器：它呼叫 `AIL_internal_log_timer_tick`（0x378E0），
計算紀錄中的時間。

## WLIB 的紀錄長度上限

WLIB 9.5a 不能處理太長的 OMF 紀錄。以內容長度不同的紀錄實測：

| 紀錄 | 成功的最大長度 | 失敗的最小長度 | 失敗時 |
|---|---|---|---|
| EXTDEF | 4200 bytes | 5000 bytes | `Error! Unexpected end of file encountered`，不產生程式庫 |
| PUBDEF32 | 4100 bytes | 6000 bytes | 先出現 `Redefinition of symbol` 警告，也不產生程式庫 |

兩個長度之間沒有測。`tools/ail_extract/omf_writer.py` 把這兩種紀錄的內容切成每筆最多 1000 bytes，遠低於上限。
