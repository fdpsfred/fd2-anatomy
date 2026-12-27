# Watcom 9.5a / DOS / DOSBox-X 通用 toolchain 陷阱

重建任何 FD2 object（src-only FD2.EXE、TEST build、AIL `.obj` 重組）共通會踩到的低階 toolchain 已知
陷阱。AIL audio driver 專屬的陷阱（BLASTER IRQ / AIL_DEBUG / wlib OMF record buffer）見
`../ail/build_quirks.md`。

每一條都以正式建置的工具（遊戲檔的編譯器 WPP386、`ail/dllload.c` 的編譯器 WCC386、WLINK、WLIB）在 DOSBox-X
2026.08.02（`-silent`）內實測，量法是 `tools/compiler_id/quirks.py`，預期值由 `tools/compiler_id/test_compiler_id.py`
的 `Dosbox` 測試 `test_toolchain_traps` 固定。

## 宣告的位置：WPP386 不限，WCC386 是嚴格的 C89

遊戲檔由 C++ 編譯器 WPP386 編譯，區塊中間的宣告與 `for (int i = 0; ...)` 都能編譯，沒有訊息。
C 編譯器 WCC386 要求區塊內的宣告都在第一個敘述之前，違反時從 `E1077: Missing '}'` 開始報一連串錯誤、不產生目的檔；
正式建置中交給它的只有 `ail/dllload.c`（小型測試 `micro/mixdecl.c`）。src/ 的寫法規定見 `../src_conventions.md`「C++ 編譯器接受的寫法」。

## 檔名只能是 8.3

建置用的 DOSBox-X 設定沒有開長檔名支援，主幹超過 8 個字元的名稱一律被 DOS 截成前 8 個字元：

| 情形 | 結果 |
|---|---|
| 主機上主幹超過 8 個字元的原始檔，以原名寫在 WPP386 或 WCC386 的命令列 | 打不開（WPP386 `E059: unable to open`、WCC386 `Unable to open`），不產生目的檔 |
| `-fo=` 給主幹超過 8 個字元的目的檔名 | 寫出的檔名只有前 8 個字元（`longobjectname.obj` 變成 `longobje.obj`） |
| WLINK 的指令檔或命令列以這個長名稱引用上一列的目的檔 | 連結成功：名稱同樣被截成前 8 個字元 |
| WLIB 的命令列或 command file 以這個長名稱引用它 | `Error! Could not open file`，程式庫是空的 |

所以 `src/` 的 `.c`／`.h` 與每個目的檔的主幹一律不超過 8 個字元（目的檔名由 `tools/fd2_build/build_fd2.py` 的
`src_obj_list()` 產生）。AIL lib 打包時 `pack_libs.py` 把 `objs/*.obj` 複製成 `A0001.OBJ` 這類 8.3 名稱；
程式庫中的模組名稱取自目的檔的 THEADR 紀錄（編譯器寫的是原始檔的路徑，例如 `C:\hello.c`）。

## DOS COMMAND.COM batch 限制

**沒有多行的 `if ( ) else ( )` 區塊**：括號不被當成區塊，兩個分支與後面的每一行全部執行。必須用 `goto :label`。

**外部程式拿到的命令列尾端最多 126 個字元**（程式名稱之後的部分，`%VAR%` 展開後計算）：

- 編譯器：第 127 個字元以後不報錯地消失。旗標以 `%CF%` 展開在呼叫行上、整行超過上限時，尾端的旗標或
  `-fo=<obj>` 被截掉，編譯器照著殘缺的命令列執行。
- 以 `system dos4g` 連結的程式（開頭的 stub 把自己的路徑連同尾端交給 DOS4GW）：路徑加尾端超過 126 個字元時不啟動，
  印出 `Stub exec failed: … Argument list too big`。
- 內部命令（例如 `set`）的行不受這個上限限制（實測 295 個字元）。

對策：旗標改由 Watcom 原生的環境變數承載（每支編譯器讀與自己同名的變數：`WCC386`、`WPP386`），呼叫行上只剩檔名與
`-fo=`；實測環境變數帶 195 個字元的旗標時全部生效。產生批次檔的工具另外檢查每一行的長度
（`tools/compiler_id/compile.py` 的 `batch()`）。

**`rename` 不覆蓋已存在的檔**：目的檔名已存在時 `rename` 什麼都不做，來源檔還在、目的檔的內容不變，批次檔照常往下執行。
build script 每次 rename 前 `if exist new del new`。

## DOSBox-X network redirector 讓 WLINK 啟動失敗

DOSBox-X 2026.08.02 的 Windows 版在 `network redirector=true`（預設值）時，處理 INT 21h/3Eh 關檔
會先用 `NetworkHandleList[entry] == RealHandle(entry)` 判斷 handle 是否屬於網路資源；這張表初值全
為 0，所以指到 SFT 索引 0 的 handle 會被誤判，轉去呼叫宿主端的 `close()` 而失敗（CF=1、錯誤碼 0）。
程式繼承來的 handle 3（AUX）剛好命中。WLINK 啟動時會關閉 stdaux，
失敗就報 `Error(2010): I/O error processing stdaux` 並中止，不產出 EXE。同樣的設定下 WLIB（命令列與 command file）與 WPP386 正常執行。
「2026.05.02 版沒有這個問題」與「用名稱開啟的 AUX / COM1 / NUL / PRN / CON 都能正常關閉」是對照舊版時的觀察，沒有以目前的工具重測。

對策：所有在 DOSBox-X 內跑 Watcom 工具的 conf 一律加上

```
[dos]
network redirector=false
```

目前由 `tools/fd2_build/build_fd2.py`、`tools/fd2_play/build_replay.py`、`tests/dosbox.conf`
（`tools/code_emit/build_test.py` 的範本）、`tools/compiler_id/compile.py`、`tools/ail_extract/run_test.py`、
`tools/ail_extract/pack_libs.py`、`tools/snd_kbd_diag/run_sfxdiag.py` 產生的 conf 帶上這個設定。

## DOS/4G LE binary 啟動需求

`wlink system dos4g` 產 LE binary，開頭的 stub 在執行時載入 `DOS4GW.EXE`：它在 PATH 上或目前目錄就能執行，
兩處都沒有時印出 `Stub exec failed: dos4gw.exe No such file or directory`。

DOSBox-X 自己在 `Z:\BIN` 帶了一份 `DOS4GW.EXE`，而且把 PATH 中的 `Z:\` 展開成 `Z:\;Z:\SYSTEM;Z:\BIN;…`，
排在 Watcom 的 `D:\BIN` 之前；所以在 DOSBox-X 內不特別安排也找得到 DOS4GW，找到的是 DOSBox-X 的那一份（stub 的錯誤訊息印出的路徑是 `Z:\BIN\dos4gw.exe`）。
跑遊戲的工具把遊戲目錄的 `DOS4GW.EXE` 一起複製到執行目錄（`tools/fd2_play/run_play.py`）。

## 同一個符號定義兩次

兩個目的檔定義同一個公開符號時，WLINK 只報
`Warning(1027): file <obj>(<module>): redefinition of <symbol> ignored`，照樣產出執行檔。
正式建置把任何警告都當成失敗（`build_fd2.build()`），所以這種情形會被擋下。

由 Ghidra label 重組出的 vendor 目的檔，不同 address 的 label 同名時連結就會出現這個警告，所以每個 address 的 label 必須各不相同；例如
0x53604 是 `data_ail_driver_timer_isr_reentry_guard`、0x54354 是 `data_ail_driver_timer_isr_saved_eflags`。

（注意這與 emit pipeline merge 期間 stub + real 並存的 W1027 redefinition 是兩回事 —— 後者是預期
產物、real 勝出、合法留存，見 `tools/code_emit/_index.md`。）
