# 建置、連結與實機 playtest 的流程

本檔說明怎麼把 `src/` 編譯並連結成可以在 DOS 執行的 `FD2.EXE`、放進完整的遊戲環境與原版對照遊玩，以及發現行為不同時怎麼定位。
每支工具的用法與輸出寫在該工具的 `_index.md`；實際解過的問題見 [`playtest_bugs.md`](playtest_bugs.md)。

## 三種建置

同一份 `src/` 主要有三種建置，編譯器與基本的編譯旗標都和正式建置相同（[編譯旗標](../link/wlink_settings.md#編譯旗標實測)），輸出的資料夾各自獨立：

| 建置 | 內容 | C 的進入點 | 用途 |
|---|---|---|---|
| 正式建置 `FD2.EXE` | `src/` 與程式庫 | `src/life/main.c` 的 `main` | 可以取代原版執行檔的重建版（[`tools/fd2_build/`](../../tools/fd2_build/_index.md)） |
| replay 建置 `FD2RP.EXE` | 另加 `tests/play/`，並定義 `FD2_REPLAY` | 同上 | 以腳本按鍵驅動的整合測試（[`tools/fd2_play/`](../../tools/fd2_play/_index.md)） |
| 測試建置 `TEST.EXE` | 另加 `tests/` 的單元測試與替身 | `tests/testmain.c` 的 `main` | 亂數、存檔加解密與查表的單元測試（[`tests/_index.md`](../../tests/_index.md)） |

### 兩個 `main` 的處理

遊戲的進入點（0x25BF4）由 CRT 啟動程式的 `__CMain` 呼叫（0x45D8C），名稱必須是 `main`，所以它是唯一沒有 `fd2_` 前綴的遊戲函式。
`tests/testmain.c` 也有一個 `main`，因此測試建置編譯 `life/main.c` 時另加 `-Dmain=fd2_main`，把遊戲的進入點改名。
正式建置與 replay 建置不加這個選項。

## 建置 FD2.EXE

```bash
python tools/fd2_build/build_fd2.py              # 編譯 src/ 並連結，產生 workspace/fd2_build/exe/out/FD2.EXE
python tools/fd2_build/analyze_undefined.py      # 有 undefined symbol 時，把它們分類
```

編譯與連結都不使用 `tests/` 的檔案；只有連結之後的組語逐條比對關卡會讀 `tests/asm_align/` 的判斷者紀錄。
結束碼 0 代表產生了 `FD2.EXE`，而且沒有錯誤、警告與 undefined symbol，連結後的檢查也都通過。

`src/` 引用了卻沒有定義的函式或資料，連結器會回報成 undefined symbol。這份清單就是 `src/` 還缺少的東西；沒有任何程式引用的缺漏不會出現在裡面。
`analyze_undefined.py` 讀上一次建置的輸出，把符號分成程式庫函式、遊戲資料、遊戲函式、`crt_`／`AIL_` 開頭的符號與其他。程式庫函式以外的符號與引用它的目的檔，寫到 `workspace/fd2_build/game_worklist.tsv`。

連結的設定、三個 Watcom 程式庫為什麼要明確列出、`ailv3.lib` 的外部符號由誰定義，見 [`wlink_settings.md`](../link/wlink_settings.md#fd2lnk)。

## 放進遊戲環境實跑

把 `fd2_game_files/` 整個複製到另一個資料夾，再用建置出來的 `FD2.EXE` 取代複本中的同名檔案，由使用者在 DOSBox-X 中從複本執行。
不要直接取代 `fd2_game_files/FD2.EXE`：它是未修改的原版，差分測試以它的執行結果為正解。遊戲執行時也會在所在的資料夾寫入存檔與暫存檔。

要有音效，模擬的音效卡必須是 Sound Blaster 16、I/O 位址 0x220，見 [模擬音效卡的設定](../ail/build_quirks.md#模擬音效卡的設定)。

## 目的檔反組譯比對（找 codegen / layout bug 的主力）

重建版的行為與原版不同時，主要的定位方法是把建置出來的目的檔反組譯，與原版的指令逐條比對。兩種做法都不在主機上執行 Watcom 的程式：

- **比對指令**：`fndiff.py` 直接讀正式建置的目的檔，列出指名的函式與原版不同的指令，原版的指令附 Ghidra 位址。
  它不比較跳躍與呼叫的目的地，也不比較 fixup 指向哪個符號。其他比對工具見 [`tools/compiler_id/`](../../tools/compiler_id/_index.md)。

  ```bash
  python tools/compiler_id/fndiff.py fd2_cursor_move_down
  ```

- **看 fixup 指向的符號**：在 DOSBox-X 內執行 `D:\BINB\WDISASM.EXE <obj> > <listing>`（`D:` 是 Watcom 的資料夾），列表中的呼叫與全域以符號名稱顯示。
  它可以與編譯放在同一個批次檔，但要先切換到 `src/` 以外的磁碟，以免它的工作檔留在 `src/`。
  `tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py` 的 `compile_cases()` 是現成的例子。

原版那一邊的指令以 Ghidra 的反組譯為準。哪些問題能這樣看出來，見 [通用教訓](playtest_bugs.md#通用教訓)。

懷疑問題出在資料的位置時，看正式建置每次都會輸出的 map（`workspace/fd2_build/exe/out/fd2.map`）。它列出每個符號的位址，可以確認全域的次序與是否相鄰；
實例見 [未初始化全域不保證順序與相鄰](playtest_bugs.md#b-未初始化全域不保證順序與相鄰)。

## 單元測試的執行與判讀

單元測試由 `tools/code_emit/build_test.py` 編譯、連結並執行，結果以 JSON 印出。旗標、各欄位與判定方法見 [`build_test.md`](../../tools/code_emit/build_test.md)。判讀時要知道三件事：

- **怎麼算結束**：`DONE.TXT` 出現、DOSBox-X 結束，或記錄目前測試名稱的 `HB.TXT` 停止更新，三者之一發生就結束；都沒有發生時，到 `--timeout` 的秒數為止。
  輸出不完整時要找出原因，不要加上等待、重試或分段執行。
- **當掉（hang）可能其實是記憶體存取錯誤**：存取錯誤可能讓 DOSBox-X 跳出錯誤視窗而停住，看起來就像無窮迴圈。
  結果中的 `dosbox_fault` 欄取自 DOSBox-X 的紀錄檔，欄裡有存取錯誤的訊息就是這種情形。
- **會讀遊戲檔的函式必須用真實的遊戲檔測試**：`build_test.py` 執行前把需要的遊戲檔從 `fd2_game_files/` 複製到測試的工作目錄 `tests/OUT/`。
  測試要讀這些檔案並檢查真實的解析結果，不能自己造假檔，也不能刪除它們。

## 其他診斷工具

- [`tools/snd_kbd_diag/`](../../tools/snd_kbd_diag/_index.md)：音效初始化與播放的診斷。
- [`tools/stkdiag/`](../../tools/stkdiag/_index.md)：找出哪個函式的堆疊探測觸發了 "Stack Overflow!"，背景見 [堆疊探測的分布](playtest_bugs.md#g-堆疊探測的分布音效初始化時顯示-stack-overflow-後結束)。
- [`toolchain_quirks.md`](toolchain_quirks.md)：Watcom、DOS 與 DOSBox-X 的共通陷阱。
