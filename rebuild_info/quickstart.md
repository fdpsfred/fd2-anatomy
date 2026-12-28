# 從零重現建置與測試環境

從準備工具開始，把 `src/` 建置成可以在 DOS 執行的 `FD2.EXE`，再確認這個環境正確。每一步只列出要做的事與指令，細節在連結的文件。

## 前置條件

| 項目 | 說明 |
|---|---|
| Watcom C/C++ 9.5a | 預設位置是 `%USERPROFILE%\Documents\WATCOM_9.5_series\WATCOM_9.5a`，放在別處時把環境變數 `WATCOM` 設成它的路徑。不必加進 Windows 的 `PATH`。必須是這一版，因為重建版直接連結它的 C 執行期程式庫，而原版用的就是 9.5a 的（[`fid_match.md`](crt/fid_match.md)）。 |
| DOSBox-X | 執行檔 `dosbox-x` 要在 `PATH` 上，或位於 `C:\DOSBox-X\dosbox-x.exe`。編譯與連結都在它裡面執行，下面的建置與測試以 `-silent` 執行，不必操作。 |
| Python 3.12 以上 | 另外要安裝套件 `capstone`，建置最後的組語逐條比對關卡會用到。 |
| 遊戲檔 | 合輯版的完整遊戲檔放在 `fd2_game_files/`，包括未修改的原版 `FD2.EXE`。repo 不含這些檔案。 |
| `fd2_game_files/FD2.LE` | 從原版 `FD2.EXE` 取出的 LE 模組，遊戲本身沒有附這個檔；兩者的關係見 [`le_layout.md`](link/le_layout.md#fd2exe-包裝)。Ghidra 載入的是它，組語逐條比對關卡也讀它。 |
| Ghidra | 開著 `FD2.LE`，並由 Ghidra MCP 在 127.0.0.1:8089 服務。組語逐條比對關卡從這裡讀原版函式的名稱與範圍。 |

編譯與連結只用到 Watcom、DOSBox-X 與 Python，其餘是關卡與測試需要的。資料夾由腳本自己掛載成 DOSBox-X 的磁碟，不需要手動設定。
建置出錯時，先看 Watcom、DOS 與 DOSBox-X 的共通陷阱（[`toolchain_quirks.md`](build_test/toolchain_quirks.md)）。

## 步驟一：建置 FD2.EXE

在 repo 根目錄執行：

```bash
python tools/fd2_build/build_fd2.py
```

產物是 `workspace/fd2_build/exe/out/FD2.EXE`。結束碼 0 才算成功，條件不只是產生了執行檔，還包括沒有錯誤與警告，以及通過連結後的各項檢查。
結束碼的條件與各個選項見 [`usage.md`](../tools/fd2_build/usage.md)；連結設定與編譯旗標見 [`wlink_settings.md`](link/wlink_settings.md)。

音效程式庫 `ailv3.lib` 與它的標頭 `ailv3.h` 已經在 `libs/ailv3/`，隨 repo 提供，平常不必重新產生。要從 `FD2.LE` 重新抽取時，步驟見
[`tools/ail_extract/_index.md`](../tools/ail_extract/_index.md)。

## 步驟二：確認建置環境正確

```bash
python tools/src_refine/hash_check.py
```

它比對剛才建置的 `FD2.EXE` 與 repo 記錄的 baseline。沒有改過 `src/` 與 `libs/` 時應該印出 `PASS`，表示兩者逐 byte 相同；
印出 `FAIL` 時，先檢查 Watcom 的版本。

## 步驟三：以腳本遊玩做回歸測試

```bash
python tools/fd2_play/run_all.py --build
```

它另外建置加上測試掛鉤的 `FD2RP.EXE`，以腳本按鍵跑完每個有 golden 的場景，再把畫面與遊戲狀態與先前凍結的結果比對；每個場景都是 `PASS` 才算通過。
用法見 [`tools/fd2_play/_index.md`](../tools/fd2_play/_index.md)。

golden 是重建版自己先前的結果，通過只表示與上一次相同，不能證明與原版行為一致。與原版比對的是整局差分（[`tools/wgd/_index.md`](../tools/wgd/_index.md)）
與其他差分工具，各種驗證手段能證明什麼見 [`verification.md`](verification.md)。要自己遊玩建置出來的 `FD2.EXE`，見
[放進遊戲環境實跑](build_test/workflow.md#放進遊戲環境實跑)。

## 接下來要找什麼

| 要找 | 去 |
|---|---|
| 改動 `src/` 之後要通過的關卡 | [`verification.md`](verification.md#改動-src-後的驗證關卡) |
| 連結設定與編譯旗標，以及每一項的理由 | [`wlink_settings.md`](link/wlink_settings.md) |
| 原版用哪個編譯器、原版的指令對應哪一種寫法 | [`original_compiler.md`](original_compiler.md) |
| 原版執行檔的結構與位址範圍 | [`le_layout.md`](link/le_layout.md) |
| 等價的層級與鐵則、函式之間的順序落入 | [`rules.md`](equivalence/rules.md) |
| 函式的四個 pool、對齊填充 | [`pool_classification.md`](equivalence/pool_classification.md) |
| 三種呼叫慣例、堆疊探測 `__CHK` | [`watcom_abi.md`](equivalence/watcom_abi.md) |
| 實機遊玩時發現並修正過的問題 | [`playtest_bugs.md`](build_test/playtest_bugs.md) |
| `src/` 的模組、對應的 Ghidra 名稱與說明文件 | [`src_map.md`](src_map.md) |
