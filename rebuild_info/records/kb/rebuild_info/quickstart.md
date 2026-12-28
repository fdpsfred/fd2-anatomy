# rebuild_info/quickstart.md

判斷者：agent
commit：61068403e

## L3-3 1:25672c4e158e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本文由準備工具寫到建置與確認環境，細節在連結的文件 | repo rebuild_info/quickstart.md | 修改 | 原寫「用 golden playthrough 驗證它與原版行為一致」；golden 是重建版自己先前的結果，不能證明這件事 |

## L7-10 4:9c10ed773bab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Watcom 的預設位置與環境變數 `WATCOM`，不必加進 `PATH` | repo tools/fd2_build/build_fd2.py；run 查主機的環境變數，`PATH` 沒有 Watcom 的資料夾，`WATCOM` 沒有設定；run `python tools/fd2_build/build_fd2.py`，exit 0 | 修改 | 原寫「`BIN` 在 PATH」；腳本只在 DOSBox-X 內設定 PATH，主機不需要 |
| 重建版直接連結 9.5a 的執行期程式庫，原版用的也是 9.5a | repo rebuild_info/crt/fid_match.md | 改成連結 | 原文另外說明遊戲檔與 `ail/dllload.c` 各用哪個編譯器，正本是 `original_compiler.md` 與 `wlink_settings.md`，最後的表有連結 |
| DOSBox-X 在 `PATH` 上或位於 `C:\DOSBox-X\dosbox-x.exe` | repo tools/dosbox_slots/dosbox_slots.py | 修改 | 原來只寫 `PATH`，沒有提到固定位置也找得到 |
| 編譯與連結在 DOSBox-X 內以 `-silent` 執行 | repo tools/fd2_build/build_fd2.py；repo tools/fd2_play/build_replay.py；repo tools/fd2_play/run_play.py | 修改 | 原寫「建置／測試腳本一律 `-silent`」；重建音效程式庫的播放測試要有音效卡，會開視窗，所以限定在本文的建置與測試 |

## L11-14 4:5f92be4b3f34

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 Python 3.12 以上 | repo tools/dialog_speakers/evidence.py:49；repo tools/shared_cache/test_shared_cache.py；repo tools/asm_align/test_asm_align.py；run 以 Python 3.12.11 編譯 `tools/` 與 `tests/` 的全部 `.py`，沒有語法錯誤；run 以 vermin 逐檔檢查，最低版本是 3.12 | 修改 | 原寫 Python 3；f-string 中重複使用同一種引號與 `shutil.rmtree` 的 `onexc` 都要 3.12 |
| 需要 Python 套件 `capstone` | repo tools/asm_align/asm_align.py；repo tools/compiler_id/omf.py | 修改 | 原來沒有提，缺少它時建置最後的關卡無法執行 |
| 遊戲檔放在 `fd2_game_files/`，原版檔名是 `FD2.EXE`，repo 不含 | data FD2.EXE+0x0；repo .gitignore | 修改 | 原寫原版檔名是 `~FD2.EXE`，資料夾中沒有這個檔 |
| 需要 `FD2.LE`，它是 `FD2.EXE` 的 LE 模組，由關卡與 Ghidra 使用 | data FD2.LE+0x0；data FD2.EXE+0x28b8；repo tools/asm_align/asm_align.py；repo rebuild_info/link/le_layout.md | 修改 | 原來沒有提到這個檔要自己準備 |
| Ghidra 開著 `FD2.LE`，在 127.0.0.1:8089 服務，供組語關卡讀取 | repo tools/asm_align/asm_align.py；run `python tools/fd2_build/build_fd2.py`，組語關卡 68 個函式 fail=0，exit 0 | 修改 | 原寫「供建置 worklist 與符號即時查證」；`analyze_undefined.py` 不用 Ghidra，需要它的是組語逐條比對關卡 |

## L16-17 2:b596289f0f59

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯與連結只用到 Watcom、DOSBox-X 與 Python | repo tools/fd2_build/build_fd2.py；repo tools/fd2_build/wlink_map.py | 修改 | 新增，分清楚哪些是關卡與測試才需要的 |
| 資料夾由腳本掛載成磁碟 | repo tools/fd2_build/build_fd2.py；repo tools/fd2_play/build_replay.py | 保留 | |
| 共通陷阱見 toolchain_quirks.md | repo rebuild_info/build_test/toolchain_quirks.md | 改成連結 | 原來是獨立的一步並列出各項陷阱；它不是要執行的步驟 |

## L19-28 7:dd86a8001e40

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置指令與產物的位置 | run `python tools/fd2_build/build_fd2.py`，exit 0，`FD2.EXE` 354631 bytes；repo tools/fd2_build/build_fd2.py | 修改 | 原來沒有寫出指令 |
| 結束碼 0 的條件 | repo tools/fd2_build/build_fd2.py；repo tools/fd2_build/usage.md | 修改 | 原寫「EXE 產出且 0 undefined」；還要沒有錯誤與警告，map 的兩項檢查與組語關卡也要通過 |
| 選項、連結設定與旗標 | repo tools/fd2_build/usage.md；repo rebuild_info/link/wlink_settings.md | 改成連結 | 原文摘錄了一部分連結指示檔的內容 |

## L30-31 2:36f3242a16f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ailv3.lib` 與 `ailv3.h` 隨 repo 提供，平常不必重新產生 | run `git ls-files libs`，列出 `libs/ailv3/ailv3.h` 與 `libs/ailv3/ailv3.lib`；repo libs/ailv3/ailv3.lib；repo tools/fd2_build/build_fd2.py | 修改 | 原來把重新產生程式庫列為必做的第二步 |
| 重新抽取的步驟 | repo tools/ail_extract/_index.md | 改成連結 | 原來列出流程的各個階段 |

## L33-40 6:45e0f9810ec1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `hash_check.py` 比對正式建置與 baseline，`PASS` 是逐 byte 相同 | run `python tools/src_refine/hash_check.py`，印出 `PASS byte-identical-to-baseline`，exit 0；repo tools/src_refine/hash_check.py | 修改 | 新增；原文沒有確認環境是否正確的步驟 |
| `FAIL` 時先檢查 Watcom 的版本 | repo tools/fd2_build/build_fd2.py；repo tools/src_refine/hash_check.py | 修改 | 新增；來源相同時，影響產物的是編譯器、連結器與程式庫 |

## L42-49 6:ae06c43a2514

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置加上測試掛鉤的 `FD2RP.EXE` | repo tools/fd2_play/build_replay.py；run `python tools/fd2_play/build_replay.py`，exit 0 | 修改 | 原寫正式版因此 byte-identical 等內部細節，正本是 `verification.md` |
| 指令 `run_all.py --build` 先建置再跑場景 | repo tools/fd2_play/run_all.py；run `python tools/fd2_play/run_all.py --changes <compare.json> --build`，先建置一般版的 `FD2RP.EXE`，挑出的 2 個場景 2/2 passed，exit 0；run 接著以同一份 `FD2RP.EXE` 執行 `python tools/fd2_play/run_all.py`，5/5 passed，exit 0 | 修改 | 原來沒有寫出指令。不挑場景的 `--build` 就是這兩次執行合起來的動作 |
| 跑每個有 golden 的場景，比對畫面與狀態，全部 `PASS` 才通過 | repo tools/fd2_play/run_all.py；repo tools/fd2_play/compare.py；repo tests/play/golden | 修改 | 比對的演算法與傷害公式的核對留在 `tools/fd2_play/` 的文件 |

## L51-53 3:980313c6b2fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| golden 不能證明與原版行為一致，與原版比對的是差分工具 | repo tools/fd2_play/compare.py；repo tools/wgd/cases.py；repo tools/wgd/_index.md | 修改 | 原來把 golden 說成與原版行為一致的驗證 |
| 各種驗證手段見 verification.md | repo rebuild_info/verification.md | 改成連結 | 原來列舉「四種驗證手段」，與正本現在的內容不符 |
| 自己遊玩見 workflow.md | repo rebuild_info/build_test/workflow.md | 改成連結 | 原來沒有指向這一節 |

## L55-67 12:b6d0bddac577

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各主題對應的文件 | repo rebuild_info/verification.md；repo rebuild_info/link/wlink_settings.md；repo rebuild_info/original_compiler.md；repo rebuild_info/link/le_layout.md；repo rebuild_info/equivalence/rules.md；repo rebuild_info/equivalence/pool_classification.md；repo rebuild_info/equivalence/watcom_abi.md；repo rebuild_info/build_test/playtest_bugs.md；repo rebuild_info/src_map.md | 修改 | 加上連結，新增關卡與編譯器兩列；原寫「七類根因」，正本是八類，這裡不再寫數目；`FD2.EXE` offset 對照已不在 `le_layout.md`，改寫成它實際的內容 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音效標頭的 `#pragma aux` 與缺少它時音效全部靜音 | repo rebuild_info/ail/calling_convention.md；repo rebuild_info/build_test/playtest_bugs.md | 刪除 | 正本已有完整說明，重現環境時用不到 |
| `analyze_undefined.py` 把未定義的符號分類 | repo tools/fd2_build/usage.md | 刪除 | 只在 `src/` 缺少定義時才用得到，用法在工具的文件 |
