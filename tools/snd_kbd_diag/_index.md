# tools/snd_kbd_diag/ — 音效初始化與播放的診斷

在 DOSBox-X 中以小程式重現遊戲的 AIL 初始化與音效播放，用錄音判斷音效程式庫有沒有真的發出聲音，不需要執行 `FD2.EXE`，也不必有人聽。

| 檔案 | 用途 |
|---|---|
| `run_sfxdiag.py` | 編譯並執行 `sfxdiag.c`、錄音，印出執行紀錄與錄音的分析 |
| `sfxdiag.c` | 測試程式：依遊戲的順序安裝音樂與音效的驅動程式，再依序播放 `FDOTHER.DAT[0x1F]` 的 8 個音效 |

## 跑法

```bash
python tools/snd_kbd_diag/run_sfxdiag.py       # BLASTER 的 IRQ 寫 I5，與模擬的音效卡相同
python tools/snd_kbd_diag/run_sfxdiag.py 7     # 改寫成 I7，模擬的音效卡仍是 IRQ 5
```

- 需要 DOSBox-X、Watcom 9.5a（路徑可用環境變數 `WATCOM` 覆寫）、遊戲檔，以及 `workspace/ail_extract/out/` 的 `ailv3.lib` 與 `ailv3.h`（由 [`tools/ail_extract/`](../ail_extract/_index.md) 的步驟 6、7 產生）。
- 會開 DOSBox-X 視窗，最多等 150 秒。它不經 [DOSBox-X 的共用名額](../dosbox_slots/_index.md)：名額滿的時候仍會多開一個，所以不要與大量使用 DOSBox-X 的工作同時執行。
- 看輸出的最後一行：`SOUND PRESENT` 是錄到聲音，`SILENT` 是錄音沒有聲音，`NO WAV captured` 是沒有錄音。只有錄到聲音時結束碼是 0，其他情形（包括編譯失敗）是 1。
- 輸出在 `workspace/snd_kbd_diag/sfxdiag_stage/`，每次執行都先清空：編譯紀錄 `build.log`、執行紀錄 `SFXDIAG.LOG`、`captures/` 下的錄音。

音效卡的設定見 [音效程式庫的建置與執行陷阱](../../rebuild_info/ail/build_quirks.md#模擬音效卡的設定)；已經解過的音效與鍵盤問題見 [實機 playtest 解過的 rebuild bug](../../rebuild_info/build_test/playtest_bugs.md)。
