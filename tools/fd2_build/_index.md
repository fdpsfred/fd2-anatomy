# tools/fd2_build/ -- src-only FD2.EXE 正式建置

把 `src/` 自己（加 vendor lib、不含 `tests/`）建置成 `FD2.EXE`。完全與 test 建置分開，編譯與連結**零 `tests/`
依賴**。`build_fd2.py` 自編全部 src + link，產出實機 `FD2.EXE`，並同時報告 undefined symbol（若有，
就是「fd2.exe 還缺哪些在 src/」的權威 worklist，以 linker 符號引用為準）。連結成功後先檢查 map 中沒有公開符號是
C++ 的名稱、程式碼物件中由 src/ 編譯的模組沒有資料符號，再跑組語逐條比對關卡（`tools/asm_align/`），任何一項不過就是建置失敗；關卡讀的判斷者紀錄
`tests/asm_align/` 是唯一讀到的 `tests/` 檔。

## 元件

| 檔案 | 用途 |
|---|---|
| `build_fd2.py` | **正式 FD2.EXE 建置（編譯連結零 `tests/` 依賴，完全自包含）**：自掃 `src/*.c` 編譯（`life/main.c` **不帶** `-Dmain`，進入點保持 `main`）+ link，輸出 `workspace/fd2_build/exe/out/FD2.EXE`。建置有兩支編譯器：C 編譯器 WCC386 與 C++ 編譯器 WPP386（命令列上指定的 `.c` 檔由 WPP386 當 C++ 編譯）。每個檔用哪一支由 `file_cc()` 決定：`FILE_CC` 列出的檔用表中的編譯器（`ail/dllload.c` 固定是 WCC386，依據見 `rebuild_info/original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」），其餘用 `DEFAULT_CC`（WPP386：原版的遊戲函式是 C++ 編譯器的輸出）；不在 src/ 底下的檔（單元測試、replay 的 harness）也用 `DEFAULT_CC`。兩支編譯器的旗標在 `CC_CF`，各自經同名的環境變數 `WCC386`、`WPP386` 傳入（`cc_cf()`、`cc_env_lines()`），兩組可以不同（目前相同，都不給 `-m` 選項，也就是原版的 flat 記憶體模型）；編譯行由 `compile_line()` 產生。個別檔案另加的旗標定義在 `FILE_CF`（目前只有 `ail/dllload.c` 的 `-4s`，依據見 `rebuild_info/original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」），寫在該檔的命令列上、排在環境變數的旗標之後；編譯 src/ 的其他工具（`tools/fd2_play/build_replay.py`、`tools/compiler_id/compile.py`、`tools/ail_extract/src_pool.py`）都經 `file_cc()` 與 `file_cf()` 取用，`tests/genbuild.py` 產生 `tests/build.bat` 時也取用，`tools/code_emit/build_test.py` 再核對一次。CF、mount、obj 命名規則（leaf stem 去底線取 8；唯一 curated 例外 `life/main.c -> lifemain`）、`fd2.lnk` 格式全部定義在自身，編譯連結**不讀 `tests/` 任何檔**。CF 比 test build 少 `-i=E:\include`（那是 test fixture override 目錄，正式 build 不該見）。不編/不跑 test、不碰 `tests/OUT`。確定性建置（同設定 byte-identical）。一律輸出 map `out/fd2.map`（不影響 EXE 內容；`--map` 仍接受，給舊的呼叫端）。Watcom 在 DOSBox-X 裡執行，DOSBox-X 經由 `tools/dosbox_slots/` 的名額啟動（工具名 `build_fd2`），`--timeout`（`build()` 的 `timeout`）從取得名額後起算。編譯器的警告（`Warning!`）與連結器的警告（`Warning(編號)`）都算警告（`parse_warnings()`）。編譯器報錯時仍可能寫出 `.obj`、連結照樣成功，所以 `build.out` 中的 `Error!` 行與每個檔結尾計數不是 0 的 `N errors` 都算建置失敗（`parse_errors()`，`tools/fd2_play/build_replay.py` 共用）。有 map 的建置在連結後檢查 map（`report_cxx_public()`）：公開符號以 C++ 的寫法出現就是建置失敗，代表有全域或函式沒有在 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END` 內的 header 宣告；同一時間也檢查程式碼物件（`report_code_object_data()`）：由 src/ 編譯的模組在程式碼物件中有不是函式的符號就是建置失敗，代表 src/ 定義了不是陣列的 `const` 全域（WPP386 在 flat 記憶體模型下把它放進程式碼段，原版沒有這種資料；寫法見 `rebuild_info/src_conventions.md`「唯讀資料的 `const` 與擺放」），`FILE_CC` 列的 vendor 模組不檢查。`--no-gate` 不略過這兩項檢查。退出碼 0 = EXE 產出、0 undefined、編譯與連結 0 錯誤 0 警告、沒有 C++ 名稱的公開符號、程式碼物件中沒有遊戲的資料符號且組語逐條比對關卡通過。同一套建置以 `build()` 提供給變體使用：指定輸出目錄、附加到兩支編譯器旗標的編譯旗標（`tools/timing/` 的可攜 C 版）、連結在 src 之後的額外 .obj（`tools/wgd/blockcov.py` 的區塊涵蓋率版）、`gate`（預設 `True` 跑關卡；`(函式名單, 例外紀錄)` 改用指定的檔；`False` 只給程式碼本來就不是比對對象的建置，見 `tools/asm_align/_index.md`）、`src` 與 `libs`（來源目錄與 vendor lib 目錄，不給時取呼叫當下的模組變數 `SRC`／`LIBS`，預設是這個 checkout 的；建置 src/ 修改複本的呼叫端改的是 `build_fd2.SRC`）。CLI 的 `--src`、`--libs`、`--out`、`--no-gate` 把另一棵來源樹建置到指定目錄的 `out/`、不跑關卡；`tools/shared_cache/` 用匯出的 commit 自己的這支 script 這樣重建主線建置，所以這四個選項是跨 commit 的約定，不能改名或移除。 |
| `wlink_map.py` | wlink map 符號行的共用讀法，取名稱的工具都用它（`tools/asm_align/`、`tools/code_compare/`、`tools/func_io/`、`tools/data_design/apply.py`、`tools/header_split/hsplit.py`）。符號行是「段:位移、一個旗標（空白＝公開、`*`＝沒有被引用、`+`、`s`＝static）、符號」。符號有兩種寫法：C 的寫法是單一個連結名稱；C++ 的寫法是 wlink 替 C++ 名稱的符號印出的整個宣告（資料 `char unsigned near * near g_ani_cursor`、陣列 `… cutscene_event_script_data[]`、函式 `void near f( long unsigned )`、函式指標 `void (near * const near t[])( long unsigned )`），讀法取出其中的識別字。`parse_line()` 讀一行（不是符號行回傳 `None`；以段:位移開頭卻讀不懂的行丟 `MapError`，不略過），`symbols()` 連同所在的 `Module:` 行逐筆列出，`cxx_public_problems()` 列出以 C++ 寫法出現的公開符號（建置的檢查），`code_object_data_problems()` 列出程式碼物件（段 1）中、由 src/ 的 `.c` 編譯的模組裡不是函式的符號（建置的另一項檢查）：建置把 src/ 掛成 `C:`，模組的原始檔在 `C:` 或是相對路徑的才算（replay 的 harness 在別的磁碟），程式庫模組、沒有 `.c` 原始檔的目的檔與呼叫端列出的 vendor 原始檔不算；以 C++ 寫法出現的符號看它是不是函式宣告，以 C 寫法出現的看名稱是不是遊戲函式的名稱（`fd2_*`、`main`、`crt_equivalent_*`）。放在這個資料夾是因為建置自己要用，而 `tools/shared_cache/` 重建某個 commit 時匯出的正是這個資料夾。只讀公開符號、不讀 static 的 `tools/emu/symbols.py` 與 `tools/wgd/snapshot.py` 各有自己的讀法（static 行與 C++ 寫法的行都不符合它們的樣式，直接略過）。 |
| `test_wlink_map.py` | 上一支的測試（不需要 DOSBox-X）：C 寫法的各種旗標、WPP386 建置的 map 中實際出現的 C++ 寫法（static 的資料、陣列與函式，以及不加 `extern "C"` 時公開符號的各種宣告）都取出正確的識別字；不是符號行的行回傳 `None`；讀不懂的行是錯誤；公開符號是 C++ 寫法時逐筆報出、只有 static 是 C++ 寫法時通過；`build_fd2.report_cxx_public()` 對讀不到或讀不懂的 map 算一筆問題。程式碼物件的檢查：函式（C 寫法的三種名稱、C++ 寫法的 static 函式）與資料物件中的符號通過；程式碼物件中的資料符號（公開的 `data_fd2_*`、C++ 寫法的 static 純量與陣列、名稱不是遊戲函式的符號）逐筆報出；程式庫模組、沒有 `.c` 原始檔的目的檔、別的磁碟上的 `.c`、列為 vendor 的原始檔與沒有模組的符號不報；`build_fd2.report_code_object_data()` 的筆數與讀不到的 map；這個 checkout 的正式建置的 map 沒有問題、不給 vendor 名單時報得出 vendor 模組（證明檢查看得到遊戲模組）。`python tools/fd2_build/test_wlink_map.py` |
| `crt_modules.py` | 列出原版有、這次建置沒有連結的 Watcom 程式庫模組（原版的模組取自 `rebuild_info/crt/lookup_9.5a.json`，建置的取自 wlink map；只含資料的模組看不到）。正式建置應該一個都沒有；哪些模組只靠編譯器加上的引用帶進來，見 `rebuild_info/crt/symbol_inventory.md`「由編譯結果帶進來的模組」 |
| `test_crt_modules.py` | 上一支的測試（要先建置，不需要 DOSBox-X） |
| `test_build_fd2.py` | 個別檔案的編譯器與旗標的測試（不需要 DOSBox-X）。編譯器：`FILE_CC` 列的都是 src/ 的檔、`ail/dllload.c` 是 WCC386；把表暫時改成另一種組合（預設編譯器對調、多一個檔交給另一支、兩組旗標不同）後，正式建置、replay 建置與 `tests/genbuild.py` 產生的批次檔每一行都用該檔的編譯器（測試檔與 harness 用預設的），兩個環境變數各帶自己的旗標，`genbuild.py` 讀得回自己產生的行，`build_test.build_bat_problems` 報出用錯編譯器的行，`tests/dosbox.conf` 每支編譯器各有一行標記、少一行時 `build_test.py` 停下，`compiler_id` 的 `B` 建置、`wppcheck.not_cpp()` 與 `ail_extract/src_pool.stage()` 都跟著表走；最長的一組旗標（replay 涵蓋率版）不超過 DOS 命令列的長度。警告：編譯器與連結器兩種寫法的警告行都算。旗標：`FILE_CF` 列的都是 src/ 的檔、`file_cf()` 接受兩種斜線；正式建置與 replay 建置的批次檔中每個 src 檔的命令列正好帶著它自己的旗標、replay 的 harness 檔沒有；`compiler_id` 的編譯工作帶著同樣的旗標；`tests/genbuild.py` 產生的 src 編譯行帶著同樣的旗標、而且讀得回自己產生的行；`tests/build.bat` 與表一致，拿掉旗標會被 `build_test.build_bat_problems` 報出。`python tools/fd2_build/test_build_fd2.py` |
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
  （`strcpy`/`memset`/`sprintf`/`malloc`…），遊戲含浮點運算的目的檔引用 math387s 的 `__CHP`、`sqrt` 與 emu387 的 `__init_387_emulator`。所以 `fd2.lnk`
  顯式列 `CLIB3S`/`MATH387S`/`EMU387`（全路徑指向掛載的 Watcom 樹 `D:`），連結達 0 undefined（實測，
  見 `rebuild_info/link/wlink_settings.md`）。Layer-2：不下 FAR_DATA / object layout directive，讓
  linker 自由擺放。
- **AIL lib / header 落點**：`ailv3.lib` + `ailv3.h` 置於 `libs/ailv3/`，DOSBox 掛成 `F:`。Link 直接
  `library F:\ailv3\ailv3.lib`；compile 以 `-i=F:\ailv3` 找 `ailv3.h`（`src/include/` 不放 `ailv3.h`）。
- **`ailv3.lib` 的外部符號**：程式庫引用的 `DLLLOAD.C` 模組函式、兩個配置函式指標與
  `crt_equivalent_get_eflags`/`_thunk` 由 `src/ail/dllload.c` 與 `src/crt/crt.c` 的 obj 定義（名單在
  `tools/ail_extract/src_pool.py`）。獨立使用 `ailv3.lib` 的程式（AIL 測試 `tau.c`、
  `snd_kbd_diag` 的 `sfxdiag.c`）也自己編譯這兩個 C 檔。
