# rebuild_info/build_test/

把 `src/` 編譯並連結成可以在 DOS 執行的 `FD2.EXE`、放進遊戲環境與原版對照遊玩的流程，以及過程中解過的問題與工具陷阱。

| 檔案 | 內容 |
|---|---|
| [`workflow.md`](workflow.md) | 正式、replay、測試三種建置的分工，兩個 `main` 的處理，怎麼建置與放進遊戲環境實跑，以及行為與原版不同時的定位方法：目的檔反組譯比對、單元測試的判讀與診斷工具 |
| [`playtest_bugs.md`](playtest_bugs.md) | 實跑才發現、已經修正的重建版問題，依根因分成 A～H 八類，每類寫症狀、根因、修法、教訓與修正的 commit。症狀與根因描述的是修正前的程式，不是 `src/` 的現況 |
| [`toolchain_quirks.md`](toolchain_quirks.md) | 編譯與連結任何目的檔都可能踩到的 Watcom、DOS 與 DOSBox-X 陷阱：宣告的位置、8.3 檔名、批次檔與命令列長度的限制、WLINK 啟動失敗的設定、DOS/4GW 的載入、符號重複定義。AIL 音效專屬的陷阱見 [`build_quirks.md`](../ail/build_quirks.md) |

## 相關文件

- 正式建置：[`tools/fd2_build/_index.md`](../../tools/fd2_build/_index.md)
- 改動 `src/` 後要過的關卡：[`verification.md`](../verification.md#改動-src-後的驗證關卡)
- 單元測試的建置與執行：[`tools/code_emit/build_test.md`](../../tools/code_emit/build_test.md)
- 音效初始化與播放的診斷：[`tools/snd_kbd_diag/_index.md`](../../tools/snd_kbd_diag/_index.md)
- 找出觸發 "Stack Overflow!" 的函式：[`tools/stkdiag/_index.md`](../../tools/stkdiag/_index.md)
