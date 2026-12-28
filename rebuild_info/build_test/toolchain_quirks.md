# Watcom 9.5a / DOS / DOSBox-X 通用 toolchain 陷阱

編譯、連結 FD2 的任何目的檔與執行檔（正式建置、測試建置、AIL 程式庫重組）都可能踩到的低階工具陷阱。AIL 音效專屬的陷阱見
[`../ail/build_quirks.md`](../ail/build_quirks.md)。

各節的行為除了另外註明的以外，都以正式建置的工具（遊戲檔的編譯器 WPP386、`ail/dllload.c` 的編譯器 WCC386、WLINK、WLIB）在 DOSBox-X
2026.08.02（`-silent`）內實測。量測的程式是 `tools/compiler_id/quirks.py`，預期值由 `tools/compiler_id/test_compiler_id.py`
的 `Dosbox` 測試 `test_toolchain_traps` 固定。

## 宣告的位置：WPP386 不限，WCC386 是嚴格的 C89

遊戲檔由 C++ 編譯器 WPP386 編譯，區塊中間的宣告與 `for (int i = 0; ...)` 都能編譯，沒有警告或錯誤。
C 編譯器 WCC386 要求區塊內的宣告都在第一個敘述之前，違反時從 `E1077: Missing '}'` 開始報一連串錯誤、不產生目的檔；
正式建置中交給它的只有 `ail/dllload.c`。小型測試是 `tools/compiler_id/micro/mixdecl.c`，src/ 的寫法規定見
[`../src_conventions.md`](../src_conventions.md#c-編譯器接受的寫法)「C++ 編譯器接受的寫法」。

## 檔名只能是 8.3

正式建置的 DOSBox-X 設定沒有開長檔名支援，主幹超過 8 個字元的名稱不能照原樣使用：

| 情形 | 結果 |
|---|---|
| 主機上主幹超過 8 個字元的原始檔，以原名寫在 WPP386 或 WCC386 的命令列 | 打不開（WPP386 `E059: unable to open`、WCC386 `Unable to open`），不產生目的檔 |
| `-fo=` 給主幹超過 8 個字元的目的檔名 | 寫出的檔名只有前 8 個字元（`longobjectname.obj` 變成 `longobje.obj`） |
| WLINK 的指令檔或命令列以這個長名稱引用上一列的目的檔 | 連結成功，找到的是截短後的檔 |
| WLIB 的命令列或 command file 以這個長名稱引用它 | `Error! Could not open file`，程式庫是空的 |

所以 `src/` 的 `.c`／`.h` 與正式建置的每個目的檔，主幹一律不超過 8 個字元（目的檔名由 `tools/fd2_build/build_fd2.py` 的
`src_obj_list()` 產生）。AIL 程式庫打包時，`tools/ail_extract/pack_libs.py` 先把 `ail_*.obj` 複製成 `A0001.OBJ` 這類 8.3 名稱再交給 WLIB。
程式庫中的模組名稱不受這個檔名影響：它取自目的檔的 THEADR 紀錄（編譯器寫的是原始檔的路徑，例如 `C:\hello.c`）。

## DOS COMMAND.COM batch 限制

**沒有多行的 `if ( ) else ( )` 區塊**：括號不被當成區塊，兩個分支與後面的每一行全部執行。必須用 `goto :label`。

**外部程式拿到的命令列尾端最多 126 個字元**（程式名稱之後的部分，包含開頭的空格，`%VAR%` 展開後計算）：

- 編譯器（以 WPP386 實測）：第 127 個字元以後的部分直接消失，沒有「命令列太長」的訊息。旗標以 `%CF%` 這類變數展開在呼叫行上、尾端超過上限時，最後的旗標或
  `-fo=<obj>` 被截掉，編譯器照著殘缺的命令列執行。
- 以 `system dos4g` 連結的程式（開頭的 stub 把自己的路徑連同尾端交給 DOS4GW）：路徑加尾端超過 125 個字元時不啟動，
  印出 `Stub exec failed:`、DOS4GW 的路徑與 `Argument list too big`。
- 內部命令（例如 `set`）的行不受這個上限限制（實測 295 個字元）。

對策：旗標改由 Watcom 原生的環境變數承載（每支編譯器讀與自己同名的變數：`WCC386`、`WPP386`），呼叫行上只剩檔名、個別檔案另加的選項與
`-fo=`；實測環境變數帶 195 個字元的旗標時全部生效。`tools/compiler_id/compile.py` 的 `batch()` 另外檢查批次檔的每一行，
展開前超過 120 個字元就停下；其他產生批次檔的工具沒有這項檢查。

**`rename` 不覆蓋已存在的檔**：目的檔名已存在時 `rename` 什麼都不做，來源檔還在、目的檔的內容不變，批次檔照常往下執行。
要取代舊檔時，先用 `if exist <新檔名> del <新檔名>` 刪掉它。

## DOSBox-X network redirector 讓 WLINK 啟動失敗

`network redirector=true`（DOSBox-X 的預設值）時，WLINK 報 `Error(2010): I/O error processing stdaux` 並中止，不產出 EXE。
同樣的設定下 WLIB（命令列與 command file）與 WPP386 正常執行。

依 DOSBox-X 2026.08.02 的原始碼，Windows 版處理 INT 21h/3Eh 關檔時，`DOS_CloseFile` 先以 `NetworkHandleList[entry] == RealHandle(entry)`
判斷 handle 是否屬於網路資源（`Network_IsActiveResource`）。這張表的初值全為 0，所以指到系統檔案表第 0 項的 handle 會被誤判；
程式繼承來的 handle 3（AUX）正好指到第 0 項。它因此進入 `Network_CloseFile`，而這個函式對第 0 項直接回報失敗（錯誤碼 0）。
由 WLINK 的錯誤訊息推論，它啟動時會關閉 stdaux，關檔失敗就中止。

對策：所有在 DOSBox-X 內跑 Watcom 工具的 conf 一律加上

```
[dos]
network redirector=false
```

repo 中產生這類 conf 的程式與範本 `tests/dosbox.conf` 都已寫入；新寫的工具也要加（在 `tools/`、`tests/` 搜尋 `network redirector` 可以找到現有的寫法）。

## DOS/4G LE binary 啟動需求

WLINK 以 `system dos4g` 產生 LE 執行檔，開頭的 stub 在執行時載入 `DOS4GW.EXE`：它在 PATH 上或目前目錄就能執行，
兩處都沒有時印出 `Stub exec failed:`、`dos4gw.exe` 與 `No such file or directory`。依 Watcom 附的 stub 原始碼 `WSTUB.C`，設了環境變數 `DOS4GPATH` 時先找它再找 PATH（沒有實測）。

DOSBox-X 自己在 `Z:\BIN` 帶了一份 `DOS4GW.EXE`（與 Watcom 附的不是同一個檔），而且把 PATH 中的 `Z:\` 展開成 `Z:\;Z:\SYSTEM;Z:\BIN;…`。
建置的 conf 把 `Z:\` 排在 Watcom 的 `D:\BIN` 之前，所以目前目錄沒有 DOS4GW 時，找到的是 DOSBox-X 的那一份
（stub 的錯誤訊息印出的路徑是 `Z:\BIN\dos4gw.exe`）。
跑遊戲的工具（`tools/fd2_play/run_play.py`、`tools/wgd/dosrun.py`）把遊戲附的 `DOS4GW.EXE` 一起複製到執行目錄。

## 同一個符號定義兩次

兩個目的檔定義同一個公開符號時，WLINK 只報
`Warning(1027): file <obj>(<module>): redefinition of <symbol> ignored`，照樣產出執行檔，採用先連結的那一個定義。
正式建置把任何警告都當成失敗（`tools/fd2_build/build_fd2.py` 的 `build()`），所以這種情形會被擋下。

測試建置是例外：`tests/testglob.c` 有些替身與 `src/` 的函式或全域同名，連結時會出現這個警告，`tools/code_emit/build_test.py` 不把它算進警告數。
`tests/test.lnk` 把 `testglob.obj` 排在 `src/` 的目的檔之後，所以被忽略的是替身，生效的是 `src/` 的定義。

AIL 程式庫的目的檔由 Ghidra 的函式名稱與 label 產生公開符號，跨模組的引用也以名稱連結（`tools/ail_extract/bin_to_omf.py` 的 `emit_module()`），
所以 Ghidra 中 AIL 的每個位址都要有不同的名稱。例如 `AIL_internal_driver_timer_isr` 使用的兩個變數，
0x53604 是 `data_ail_driver_timer_isr_reentry_guard`、0x54354 是 `data_ail_driver_timer_isr_saved_eflags`。
