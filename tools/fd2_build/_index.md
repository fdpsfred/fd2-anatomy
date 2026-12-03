# tools/fd2_build/ -- src-only FD2.EXE 正式建置

把 `src/` 自己（加 vendor lib、不含 `tests/`）建置成 `FD2.EXE`。完全與 test 建置分開，編譯與連結**零 `tests/`
依賴**。`build_fd2.py` 自編全部 src + link，產出實機 `FD2.EXE`，並同時報告 undefined symbol（若有，
就是「fd2.exe 還缺哪些在 src/」的權威 worklist，以 linker 符號引用為準）。連結成功後跑組語逐條比對關卡
（`tools/asm_align/`），關卡失敗就是建置失敗；關卡讀的判斷者紀錄 `tests/asm_align/` 是唯一讀到的 `tests/` 檔。

## 元件

| 檔案 | 用途 |
|---|---|
| `build_fd2.py` | **正式 FD2.EXE 建置（編譯連結零 `tests/` 依賴，完全自包含）**：自掃 `src/*.c` 編譯（`life/main.c` **不帶** `-Dmain`，進入點保持 `main`）+ link，輸出 `workspace/fd2_build/exe/out/FD2.EXE`。個別檔案另加的旗標定義在 `FILE_CF`（目前只有 `util/dpmi.c` 的 `-4s`，依據見 `rebuild_info/original_compiler.md`），寫在該檔的命令列上、排在環境變數的旗標之後；編譯 src/ 的其他工具（`tools/fd2_play/build_replay.py`、`tools/compiler_id/compile.py`）都經 `file_cf()` 取用，`tests/genbuild.py` 產生 `tests/build.bat` 時也取用，`tools/code_emit/build_test.py` 再核對一次。CF、mount、obj 命名規則（leaf stem 去底線取 8；唯一 curated 例外 `life/main.c -> lifemain`）、`fd2.lnk` 格式全部定義在自身，編譯連結**不讀 `tests/` 任何檔**。CF 比 test build 少 `-i=E:\include`（那是 test fixture override 目錄，正式 build 不該見）。不編/不跑 test、不碰 `tests/OUT`。確定性建置（同設定 byte-identical）。一律輸出 map `out/fd2.map`（不影響 EXE 內容；`--map` 仍接受，給舊的呼叫端）。Watcom 在 DOSBox-X 裡執行，DOSBox-X 經由 `tools/dosbox_slots/` 的名額啟動（工具名 `build_fd2`），`--timeout`（`build()` 的 `timeout`）從取得名額後起算。退出碼 0 = EXE 產出、0 undefined、編譯與連結 0 警告且組語逐條比對關卡通過。同一套建置以 `build()` 提供給變體使用：指定輸出目錄、附加到 CF 的編譯旗標（`tools/timing/` 的可攜 C 版）、連結在 src 之後的額外 .obj（`tools/wgd/blockcov.py` 的區塊涵蓋率版）、`gate`（預設 `True` 跑關卡；`(函式名單, 例外紀錄)` 改用指定的檔；`False` 只給程式碼本來就不是比對對象的建置，見 `tools/asm_align/_index.md`）、`src` 與 `libs`（來源目錄與 vendor lib 目錄，不給時取呼叫當下的模組變數 `SRC`／`LIBS`，預設是這個 checkout 的；建置 src/ 修改複本的呼叫端改的是 `build_fd2.SRC`）。CLI 的 `--src`、`--libs`、`--out`、`--no-gate` 把另一棵來源樹建置到指定目錄的 `out/`、不跑關卡；`tools/shared_cache/` 用匯出的 commit 自己的這支 script 這樣重建主線建置，所以這四個選項是跨 commit 的約定，不能改名或移除。 |
| `test_build_fd2.py` | 個別檔案旗標的測試（不需要 DOSBox-X）：`FILE_CF` 列的都是 src/ 的檔、`file_cf()` 接受兩種斜線；正式建置與 replay 建置的批次檔中每個 src 檔的命令列正好帶著它自己的旗標、replay 的 harness 檔沒有；`compiler_id` 的編譯工作帶著同樣的旗標；`tests/genbuild.py` 產生的 src 編譯行帶著同樣的旗標、而且讀得回自己產生的行；`tests/build.bat` 與表一致，拿掉旗標會被 `build_test.file_cf_problems` 報出。`python tools/fd2_build/test_build_fd2.py` |
| `analyze_undefined.py` | 把 `build_fd2.py` 輸出（`workspace/fd2_build/exe/out/build.out`）的 undefined 分類（vendor libc/math、`data_fd2_*`、`fd2_*`、`crt_*/AIL_*`、plain-named）並帶「誰引用」脈絡（home-file 提示）；對帳 `workspace/data_emit/worklist.tsv`，輸出 `workspace/fd2_build/game_worklist.tsv`。0 undefined 時為空。 |

## 跑法

```bash
python tools/fd2_build/build_fd2.py            # 自編 src + link -> workspace/fd2_build/exe/out/FD2.EXE
python tools/fd2_build/analyze_undefined.py    # （可選）有 undefined 時分類成 worklist
python tools/fd2_build/build_fd2.py --src DIR/src --libs DIR/libs --out DIR/build --no-gate   # 建置另一棵來源樹
```

`build_fd2.py` 一步到位、完全獨立於 test：不經 `build_test.py`、不碰 `tests/OUT`；除了關卡的判斷者紀錄 `tests/asm_align/`，不讀 `tests/` 任何檔。

## 連結設定（`build_fd2.py` 自產的 fd2.lnk）

- **Vendor CRT wiring**：`system dos4g` 不會在「遊戲只用 `crt_*` wrapper、不直接呼叫 libc」時自動
  pull CLIB3S（`.obj` 的 default-library 記錄沒 libpath 不解析）；且 Miles AIL lib 引用真 libc
  （`strcpy`/`memset`/`sprintf`/`malloc`…）+ math387s/emu387 的 `__8087`/`__hook387`。所以 `fd2.lnk`
  顯式列 `CLIB3S`/`MATH387S`/`EMU387`（全路徑指向掛載的 Watcom 樹 `D:`），連結達 0 undefined（實測，
  見 `rebuild_info/link/wlink_settings.md`）。Layer-2：不下 FAR_DATA / object layout directive，讓
  linker 自由擺放。
- **AIL lib / header 落點**：`ailv3.lib` + `ailv3.h` 置於 `libs/ailv3/`，DOSBox 掛成 `F:`。Link 直接
  `library F:\ailv3\ailv3.lib`；compile 以 `-i=F:\ailv3` 找 `ailv3.h`（`src/include/` 不放 `ailv3.h`）。
- **`fd2common.lib` 不參與連結**：它的 8 個 `fd2_dpmi_*` / `crt_equivalent_get_eflags` 已由
  `src/util/dpmi.c` + `src/crt/crt.c` 以裸名 PUBDEF 定義，`file` obj 排在 `library` 之前先滿足
  ailv3.lib 的引用，library 不被 pull（實測：不連 `fd2common.lib` 時 FD2.EXE 仍 0 undefined）。
  `fd2common.lib` 只供「獨立使用 ailv3.lib、自身無 dpmi/crt 定義」的 client（AIL 測試 `tau.c`、
  `snd_kbd_diag`）。
