# tools/snd_kbd_diag/ — 實機 playtest debug 的診斷工具

把 src-only 連出的 FD2.EXE 放進完整遊戲環境跑、對照原版發現的問題（鍵盤、音效、開場
scene）的診斷腳本。中間檔一律寫 `workspace/snd_kbd_diag/`。BSS/COMDEF layout map（看 symbol 實際擺放）由
`tools/fd2_build/build_fd2.py` 每次建置輸出（`out/fd2.map`，見 `tools/fd2_build/_index.md`）。

| 檔案 | 用途 |
|---|---|
| `lib_probe.py` | 在 DOSBox 用 wlib/wdisasm dump fd2common.lib / ailv3.lib（DOS 版工具在 `D:\BINB`）。**更快的做法是直接用 host 版 `WATCOM_9.5a\BINNT\WLIB.EXE` / `WDISASM.EXE`**（免 DOSBox；路徑含 `-` 會被當 option，先 `cd` 進目錄用相對檔名）。 |
| `sfxdiag.c` + `run_sfxdiag.py` | 用 FD2 編譯參數（`-bt=dos4g -3s -ms -zp4`）+ 同一套 ailv3.lib / fd2common.lib 重現 FD2 的 AIL 初始化（`install_DIG_INI`），印 driver handle / error / `alloc_fnptr`、播一個 FDOTHER[0x1F] SFX 並輪詢 `AIL_sample_status`。`run_sfxdiag.py` 複用 ail_extract 的 SB16/BLASTER 環境（`irq=5` + `BLASTER ... I5`）。 |
| `run_fd2_audbg.py` | 把（臨時 instrument 過的）FD2.EXE 放遊戲目錄 headless 跑，讀 main 一次性寫出的 `AUDDBG.TXT`（dig handle / sfx flag / sample handles / sfx bank / enabled），跑完還原原 FD2.EXE。用來取 runtime audio 狀態值（屬「看數值」診斷）。 |

## 已得結論

- 鍵盤失效 + sfx_driver_flag 被清零 = union REGS scratch 被拆散 → 已修（`globals.h`/`main.c`/`input.c`）。
- "File not found" 開場退出 = 9 處 `fd2_load_dat_resource` 用 hardcoded 字串位址 → 已修（改 symbol）。
- 音效全靜音（SFX 啞、BGM 正常）根因 = 跨 vendor 呼叫的暫存器 clobber：AIL 宣告缺 clobber pragma，`-3s` 下 `AIL_init_sample` 破壞 EBX → `AIL_set_sample_address` 拿到垃圾 bank 位址 → 全 SFX 靜音；已修（commit `e8dc10e`，詳 `rebuild_info/build_test/playtest_bugs.md` A 條）。另 DOSBox-X 需 `BLASTER` env 的 `I` 匹配 `[sblaster] irq`，否則 PCM silent fail（`rebuild_info/ail/build_quirks.md`）。
