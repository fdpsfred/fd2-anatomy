# tools/fd2_play — FD2 playthrough 整合測試工具

決定論 replay/capture 測試系統的 host 端工具。驅動重建版遊戲(FD2RP.EXE)在
DOSBox-X silent 跑腳本、在邏輯檢查點擷取輸出、對 golden / 期望值比對。

## Scripts

| Script | 用途 |
| ------ | ---- |
| `build_replay.py` | 以 `build_fd2.py` 為範本，加 `-DFD2_REPLAY` 並把 `tests/play/*.c` 一起編譯連結，產出 `workspace/fd2_play/exe/out/FD2RP.EXE`。ABI flag 與生產版一致：兩支編譯器的旗標是正式建置的 `build_fd2.CC_CF` 各加上 `REPLAY_CF`（`-DFD2_REPLAY -i=G:`），src 檔用正式建置給它的編譯器與個別旗標（`build_fd2.file_cc()`、`file_cf()`），harness 檔用 `build_fd2.DEFAULT_CC`；輸出隔離。`--cov` 另加 `-ep`、`-DFD2_PORTABLE_C` 與 `tools/fd2_diff/make_pro_obj.py` 產生的 `__PRO`（手寫組語函式改用可攜 C 版：正式建置把它們寫成沒有 frame 的 C 外殼包著自己建 frame、從 `[ebp+8]` 讀參數的 `#pragma aux` 組語，`-ep` 會替外殼加上 frame，組語就把返回位址當成第一個參數讀；`continue_load` 的 `--cov` replay 與 golden 全部一致，涵蓋的函式含讀檔的 `fd2_save_crypt_buffer`、`fd2_save_compute_checksum`），replay 結束時寫 `COV.BIN`（參考函式執行時位址 + 函式入口位元圖）。一律輸出 link map `FD2RP.MAP`（不影響 EXE 內容）；連結成功後與正式建置一樣檢查 map 中沒有公開符號是 C++ 的名稱（harness 的公開函式因此宣告在 `tests/play/playharn.h` 的 `FD2_EXTERN_C_BEGIN`／`FD2_EXTERN_C_END` 之間），也檢查程式碼物件中由 src/ 編譯的模組沒有資料符號（harness 的模組不在檢查範圍），編譯器與連結器的警告都算建置失敗；非 `--cov` 時再跑組語逐條比對關卡（`tools/asm_align/`），關卡失敗即建置失敗；`--cov` 不跑（`-ep` 讓每個函式入口多一個 `CALL __PRO`）。程式介面 `build(cov, timeout, gate, extra_cf)`（`extra_cf` 附加到兩支編譯器的旗標，給變體建置用）依模組變數 `SRC`／`EXE_DIR`／`OUT`／`OBJ` 建置。DOSBox-X 經由 `tools/dosbox_slots/` 的名額啟動（工具名 `build_replay`），`timeout` 從取得名額後起算。 |
| `run_play.py` | 跑一個 scenario:把遊戲環境 + `SCRIPT.TXT` + 起始 `FD2.SAV` + `FD2RP.EXE` staging 進 `workspace/fd2_play/run/<out>/`，經由 `tools/dosbox_slots/` 的名額 launch DOSBox-X（工具名 `run_play`，`--timeout` 從取得名額後起算），以三訊號(DONE.TXT / proc exit / HB.TXT 停滯)判完成，掃 protected-mode fault，收集 `FBnn/STnn` dump，寫 `run.json`。`--out` 可指定 run 目錄名(雙跑做 determinism 用)。`--scenario` 也可給 scenario `.json` 路徑(工具產生的 scenario)。harness 寫出 `FAIL.TXT` 時 `failure_mode` 為 `script_fail`、原因記在 `script_fail`。 |
| `compare.py` | 比對 dump:framebuffer 走 Hamming distance、state 走 byte-equality。預設比 `tests/play/golden/<scenario>`;`--against DIR` 比另一 run 目錄(determinism);`--bless` 把 run dump 複製成 golden。 |
| `fb2png.py` | 把 `FBnn.BIN`(調色盤索引)+ `PALnn.BIN`(DAC 256 色)還原成 `PNGnn.png`(自帶 zlib PNG 編碼器,不依賴 PIL)。**編寫/除錯腳本時用來實際看畫面**。 |
| `run_all.py` | regression 套件入口:跑 golden 場景(有 `tests/play/golden/<名稱>/` 者)並逐一比對,印每個場景的判定與總結。要跑哪些場景:有給場景名稱就跑那些(每個都要有 golden,否則結束碼 2);給 `--for 函式...` 或 `--changes compare.json`(`tools/code_compare/` 的比對結果)時由 `golden_cov.py` 挑選,挑不到任何場景就不建置也不執行、結束碼 0(比對結果或名單讀不出時結束碼 2);都沒給就跑全部。`--build` 先重建。`--cov`:一律先建目前 src/ 的涵蓋率版再在它上面跑(名單不會來自舊的建置),通過(golden 與 oracle 都過)的場景把它進入的遊戲函式寫進這個 checkout 的結果目錄 `workspace/fd2_play/golden_results/`,供 `golden_cov.py merge` 寫入名單;沒通過的場景刪除自己先前的結果。 |
| `golden_cov.py` | golden 場景的函式名單(`tests/play/functions/<場景>.txt`)與依改動挑場景。`map RUN_DIR` 把涵蓋率版一次執行的 `COV.BIN` 對回遊戲函式;`select [函式...] [--file] [--changes compare.json]` 列出每個函式被哪些場景進入、沒有場景進入的函式(不必跑)與要跑的場景;`merge [結果目錄]` 把結果目錄寫進名單;`rename 舊名 新名` 把名單中的函式改名。規則見下方「golden 函式名單」。 |
| `test_golden_cov.py` | `golden_cov.py` 與 `run_all.py` 挑場景的測試(見下方「golden 函式名單」)。 |
| `gen_scenario.py` | 移植遊戲存檔 codec(crypt XOR involution + checksum,save.c)。`--validate` round-trip 內建存檔自我驗證;`--chapter N` 合成跳章存檔。scenario 用 `"jump_chapter": N` 即由 run_play 即時合成(免版控 sav)。 |
| `gen_battle_saves.py` | 產生 30 章戰場起點存檔(`tests/saves/battle/chNN.sav` 的來源,NN 為章號):第 1 章走新遊戲、第 2..30 章從 `tests/saves/town/` 的對應 slot 讀檔,經城鎮/戰鬥章選單、出戰編成、開場劇情到戰場第 1 回合,再用系統選單存檔。劇情/戰鬥章分類即時讀自 `fd2_game_files/FD2.LE`;出戰編成遭必帶角色拒絕時從 `PARAM.TXT` 學到該角色,改從其位置起勾後重跑(每章最多 3 輪)。產出經驗證後放進 `tests/saves/battle/`。`--only 3,7` 只跑指定章號。 |
| `sweep_chapters.py` | P2 章節 init smoke sweep:0..29 章逐一 jump+CONTINUE+擷取,驗證每章 loader headless 不 fault + chapter_id 正確。 |
| `expect.py` | 戰鬥傷害 oracle:讀 scenario 的 `oracle` 區塊(attacker/defender idx、before/after 擷取點),從 before 擷取取攻防 runtime_char + seed,port `fd2_calculate_combat_hit_outcome`(雙擊判定 + 命中/爆擊/jitter)用同一 LFSR 預算傷害,斷言目標 hp_current 減少量 == 預算值。weapon class / crit rate / terrain modifier 表即時從原 binary `fd2_game_files/FD2.LE`(自解 LE vaddr->檔案偏移)讀,不硬編。`--golden` 比 golden 擷取。 |
| `st_dump.py` | 把 `STnn.BIN` 解成可讀欄位:16 個 int32 header(chapter/turn/gold/cursor/rng_seed/AI score)+ 每單位一列(pos/team/portrait/job/lvl/HP/MP/AP/DP/hit/evade)。`--raw IDX` 印某單位 0x50 byte hex dump。編寫戰鬥腳本必用。 |

## 使用

```
python tools/fd2_play/build_replay.py                          # 改 src/harness 後重建
python tools/fd2_play/run_play.py --scenario boot              # 跑單一 scenario
python tools/fd2_play/fb2png.py   --scenario boot              # 還原 PNG 來看畫面
python tools/fd2_play/st_dump.py  workspace/fd2_play/run/boot/ST00.BIN   # 看狀態欄位
python tools/fd2_play/compare.py  --scenario boot --bless      # 首次凍結 golden
python tools/fd2_play/expect.py   --scenario combat_attack     # 戰鬥傷害 oracle 斷言
python tools/fd2_play/run_all.py                               # 跑整個 regression 套件
python tools/fd2_play/run_all.py boot combat_move              # 只跑指定的場景
python tools/fd2_play/run_all.py --changes <compare.json> --build      # 只跑進入受影響函式的場景(compare.json 是 code_compare 的輸出)
python tools/fd2_play/golden_cov.py select fd2_calculate_combat_hit_outcome            # 查函式被哪些場景進入
```

`run_all.py` 對帶 `oracle` 區塊的 scenario(如 `combat_attack`)會在 golden 比對外**再跑 `expect.py`**:golden 保證擷取 byte 穩定,oracle 保證擷取的數值符合遊戲公式。兩者皆過才算該 scenario PASS。

## golden 函式名單

每個 golden 場景一份 `tests/play/functions/<場景>.txt`(進 git):涵蓋率版(`build_replay.py --cov`)跑該場景時進入過的遊戲函式。只到函式層級:golden 只用來挑「這次要跑哪幾個場景」,改變的區塊有沒有被執行到由整局差分的區塊涵蓋率版回答,而 golden 進入的函式整局差分都有涵蓋。

- **對回函式**:`COV.BIN` 開頭是 `fd2_advance_rng_state` 的執行時位址(`tests/play/replay.c` 的 `dump_cov`),之後是 `__PRO` 位元圖:第 i 個位元代表有函式從 `__PRO` 返回的位址(入口 + 8)落在 `[4i, 4i+3]`(`tools/fd2_diff/make_pro_obj.py`)。以 `FD2RP.MAP` 的位址與參考函式的執行時位址求出載入位移,每個位元都必須恰好對到一個函式入口,否則判定失敗。遊戲函式是名稱為 `fd2_*` 或 `main`、而且所在模組是 `src/` 中的檔案者(`tests/play/` 的 harness 函式雖然也叫 `fd2_*`,不算)。
- **格式**:註解行、`# scenario <sha256>`,之後每行一個函式。sha256 取自場景的 `script`、`jump_chapter` 與起始存檔的內容(不含說明文字);名單的 sha256 與場景現在的不同,或 golden 場景沒有名單時,該場景視為「不明」。
- **挑選**:`select` 對每個受影響函式列出全部進入它的場景(不是最短覆蓋:每個場景比對的是自己的畫面),沒有場景進入的函式回報不必跑;有任何要查的函式時,「不明」的場景一律要跑。`--changes` 取 `code_compare` 結果中受影響的遊戲函式(機器碼不同、只有新建置有、引用內容不同的資料區段)。`--changes` 的比對結果中配成改名對的函式,也用舊名查名單。改動只碰 `FD2_REPLAY` 區段或 `tests/play/` 的 harness 時,正式建置的比對看不到,要跑全部場景。
- **改名**:名單以函式名稱為鍵,而只改名的改動機器碼相同、不會跑 golden 去改寫名單,所以改名時以 `golden_cov.py rename 舊名 新名` 改寫每份有該函式的名單(保留原本的 sha256);名單已同時有兩個名稱時拒絕。
- **寫入**:只有合併佇列寫入名單。worktree 以 `run_all.py --cov` 跑挑出的場景,結果只寫到自己的結果目錄、不 commit 名單;合併佇列在跑過 golden 後以 `golden_cov.py merge <結果目錄>` 寫入主線:先檢查每份結果(場景有 golden、格式正確、sha256 是場景現在的),任一不成立就整批拒絕;之後只覆寫結果中的場景,寫完刪除已合併的結果,兩個 worktree 先後寫入不會蓋掉對方的場景。每個里程碑以 `run_all.py --cov --build` 跑全部場景後 `merge`,整份重新產生;某個 golden 場景退役時,它的名單要一起刪除(名單沒有對應 golden 時讀取會失敗)。
- **測試**:`python tools/fd2_play/test_golden_cov.py [-k Unit|Mapping|Lists|RunAll]`(以 WMI 開獨立的 process 執行;`Unit` 以外要 DOSBox-X 與 Watcom,會重建涵蓋率版)。`Unit`:名單格式與拒絕、合併只寫自己的場景且兩次合併互不覆蓋、有一份不合格就整批不寫、挑選列出全部進入的場景與不明場景、改名對以舊名查名單、`rename` 改寫名單、sha256 不受說明文字影響、主線名單與 golden 場景一一對應。`Mapping`:編造的位元圖(含載入位移)對回的函式、對不到入口的位元與長度錯誤會失敗、harness 函式不算遊戲函式。`Lists`:每份主線名單與「單獨跑該場景、以原型工具 `tools/src_ghidra_refine/proto_cov_map.py` 對回函式名稱」的結果相同。`RunAll`:參數錯誤與讀不出的比對結果(結束碼 2)、挑不到場景時不建置也不執行、只被部分場景進入的函式只跑那些場景並只寫它們的結果、沒通過的場景刪除先前的結果。

scenario 定義與 guest harness 在 `tests/play/`。中間/輸出產物在 `workspace/fd2_play/`(scratch)。

## 決定論關鍵(實作要點)

- **虛擬時鐘**:replay 下 `BIOS_TICK_*`(common.h,gated)改成每讀遞增的計數器,讓
  palette/blink/typewriter 等 tick 推導的動畫相位變決定論(否則 framebuffer 隨 wall-clock 飄)。
- **選單/對話確認鍵看 ASCII**:送 `KEY 1C 0D`(Enter)或 `KEY 39 20`(Space);只送 scancode 無效。
- **每次 run pristine 起始**:`run_play.py` 清掉遊戲生成的 FD2.TMP/AUDDBG.TXT 並一律覆寫 FD2.SAV,
  否則重用 run 目錄會被上一輪殘留污染。
