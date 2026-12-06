# Watcom 9.5a / DOS / DOSBox-X 通用 toolchain 陷阱

重建任何 FD2 object（src-only FD2.EXE、TEST build、AIL `.obj` 重組）共通會踩到的低階 toolchain 已知
陷阱。AIL audio driver 專屬的陷阱（BLASTER IRQ / AIL_DEBUG / wlib OMF record buffer）見
`../ail/build_quirks.md`。

## Watcom 9.5a `wcc386` 嚴格 C89

block 內 declaration 必須在第一個 statement 前。混 declaration/statement
→ `E1077: Missing '}'` 連鎖 error。

## File name 限制（LFN 不通用）

| Tool | LFN cmdline | LFN cmdfile | 對策 |
|---|---|---|---|
| `wcc386` (BIN) | ✓ | n/a | source .c 用 ≤8 char basename |
| `wlink` (BIN) | ✓ | ✗ | `.lnk` directive 用 8.3 |
| `wlib` (BINB) | ✓ | ✗ | `.rsp` + `.obj` 預先 copy 為 8.3 alias |

所有 `src/` 的 `.c` / `.h` basename 一律 ≤ 8.3（Watcom 9.5a 無 LFN）。AIL lib 打包時
`pack_libs.py` 把 `objs/*.obj` copy 為 `A0001.OBJ` 等 8.3 alias；lib 內 module name 取自 THEADR
（仍 LFN）。

## DOS COMMAND.COM batch 限制

不支援 multi-line `if () else ()` block。必須用 `goto :label`。

命令列長度上限約 176 字元：當 batch 把編譯旗標經環境變數（如 `%CF%`）展開到 `wcc386` 的呼叫行、
整行超過此上限時，COMMAND.COM 會**靜默截斷**尾端（曾把 `-fo=<obj>` 的 obj 名截毀，導致 replay+asm
建置失敗）。修法：改用 Watcom 原生的環境變數承載旗標（每支編譯器讀與自己同名的變數：`WCC386`、`WPP386`），讓命令列本身恆短（旗標不落在呼叫行上）。
機制切換前後 production obj 逐 byte 相同。

## DOSBox-X network redirector 讓 wlink / wlib 啟動失敗

DOSBox-X 2026.08.02 的 Windows 版在 `network redirector=true`（預設值）時，處理 INT 21h/3Eh 關檔
會先用 `NetworkHandleList[entry] == RealHandle(entry)` 判斷 handle 是否屬於網路資源；這張表初值全
為 0，所以指到 SFT 索引 0 的 handle 會被誤判，轉去呼叫宿主端的 `close()` 而失敗（CF=1、錯誤碼 0）。
程式繼承來的 handle 3（AUX）剛好命中。Watcom 9.5 系列的 wlink / wlib 啟動時會關閉 stdaux，
失敗就報 `Error(2010): I/O error processing stdaux` 並中止，不產出 EXE / LIB。
2026.05.02 版沒有這個問題；用名稱開啟的 AUX / COM1 / NUL / PRN / CON 也都能正常關閉。

對策：所有在 DOSBox-X 內跑 Watcom 工具的 conf 一律加上

```
[dos]
network redirector=false
```

目前由 `tools/fd2_build/build_fd2.py`、`tools/fd2_play/build_replay.py`、`tests/dosbox.conf`
（`tools/code_emit/build_test.py` 的範本）、`tools/ail_extract/run_test.py`、
`tools/ail_extract/pack_libs.py`、`tools/snd_kbd_diag/run_sfxdiag.py` 產生的 conf 帶上這個設定。

## Watcom `rename` 不允許 dst 已存在

DOSBox-X COMMAND.COM 的 `rename` 若 dst 已存在會 silent fail。
build script 每次 rename 前 `if exist new del new`。

## DOS/4G LE binary 啟動需求

`wlink system dos4g` 產 LE binary。執行時需 `DOS4GW.EXE` 在 PATH 或 cwd。

## Ghidra label-duplication 陷阱

vendor binary 可能有不同 address 共用同名 Ghidra label。wlink 的
"redefinition of \<symbol\> ignored" warning 是偵測條件。已修正案例：

- 0x53604 `data_ail_driver_timer_isr_reentry_guard` 與 0x54354 原本同名
  → 0x54354 rename 為 `data_ail_driver_timer_isr_saved_eflags`

（注意這與 emit pipeline merge 期間 stub + real 並存的 W1027 redefinition 是兩回事 —— 後者是預期
產物、real 勝出、合法留存，見 `tools/code_emit/_index.md`。）
