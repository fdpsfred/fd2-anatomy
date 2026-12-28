# fd2_play 的用法

檔案清單與常用指令見 [`_index.md`](_index.md)。

## 建置：build_replay.py

以正式建置（`tools/fd2_build/build_fd2.py`）的編譯器與旗標編譯 `src/`，加上 `-DFD2_REPLAY`，再把 `tests/play/*.c` 一起編譯連結，輸出
`workspace/fd2_play/exe/out/FD2RP.EXE` 與 link map `FD2RP.MAP`。與正式建置的差別見
[`rebuild_info/verification.md`](../../rebuild_info/verification.md#fd2_replay--gated-replay-建置)。

| 旗標 | 作用 |
| --- | --- |
| `--cov` | 建涵蓋率版，場景結束時另外寫出 `COV.BIN` |
| `--timeout N` | 等待建置的秒數，預設 300，從取得 DOSBox-X 名額（`tools/dosbox_slots/`）後起算 |

- 結束碼 0 是成功，1 是失敗。編譯或連結的錯誤與警告、未定義的符號、公開符號有 C++ 的名稱、`src/` 的模組在程式碼物件中有資料符號，
  以及組語逐條比對關卡（`tools/asm_align/`）不過，都算失敗。
- `tests/play/` 的公開函式要宣告在 `FD2_EXTERN_C_BEGIN` 與 `FD2_EXTERN_C_END` 之間（見 `tests/play/playharn.h`），否則會因 C++ 的名稱而失敗。
- 涵蓋率版以 `-ep` 編譯，每個函式入口多一個 `CALL __PRO`（`__PRO` 由 `tools/fd2_diff/make_pro_obj.py` 產生），並定義 `FD2_PORTABLE_C`，
  把手寫組語函式換成可攜 C 版。原因是 `-ep` 會替組語版的外層函式加上 frame，從 `[ebp+8]` 讀參數的組語本體就會把返回位址當成
  第一個參數。它沒有組語版可比，所以不跑組語逐條比對關卡。
- 兩種版本寫到同一個位置，後建的蓋掉先建的。
- 程式介面是 `build(cov, timeout, gate, extra_cf)`：`gate` 是 `False` 時不跑組語關卡，也可以給另一組（函式表, 例外紀錄）；`extra_cf` 附加到
  兩支編譯器的旗標。來源與輸出位置取自模組變數 `SRC`、`EXE_DIR`、`OUT`、`OBJ`。

## 跑一個場景：run_play.py

把遊戲檔、`FD2RP.EXE`、起始存檔與 `SCRIPT.TXT` 放進 `workspace/fd2_play/run/<執行目錄>/`，啟動 DOSBox-X 執行，結束後把結果寫成該目錄的
`run.json` 並印出來。執行前會刪除上一次的擷取檔與遊戲產生的暫存檔，並換回起始存檔，所以可以重複使用同一個目錄。

| 旗標 | 作用 |
| --- | --- |
| `--scenario` | `tests/play/scenarios/` 中的場景名稱，或一個 `.json` 檔的路徑 |
| `--out` | 執行目錄的名稱，預設是場景名稱；要保留兩次執行來互相比對時使用 |
| `--timeout N` | 秒數上限，預設 120，從取得 DOSBox-X 名額後起算 |
| `--hang-stall N` | `HB.TXT` 多少秒沒有變化就當成停住，預設 20 |
| `--poll N` | 檢查間隔的秒數，預設 2 |

結束碼 0 是腳本跑完，2 是沒有跑完，1 是找不到 `FD2RP.EXE` 或場景檔（不寫 `run.json`）；畫面與狀態對不對由 `compare.py` 判斷。`run.json` 的 `failure_mode`：

| 值 | 意思 |
| --- | --- |
| `completed` | 腳本跑完 |
| `script_fail` | 腳本指令自己放棄，原因在 `script_fail` |
| `hang` | `HB.TXT` 停住，最後的內容在 `hung_step` |
| `fault` | DOSBox-X 的紀錄中有保護模式錯誤，內容在 `dosbox_fault` |
| `aborted` | DOSBox-X 提早結束 |
| `timeout` | 超過 `--timeout` |

## 比對：compare.py、expect.py

`compare.py` 預設比對執行目錄與 `tests/play/golden/<場景>/`，兩邊的檔案清單也必須相同，全部相同時結束碼 0，否則 1。

| 旗標 | 作用 |
| --- | --- |
| `--scenario` | 場景名稱 |
| `--out` | 執行目錄的名稱，預設是場景名稱 |
| `--against DIR` | 改與另一個目錄比對，例如同一場景的另一次執行 |
| `--fb-tol R` | 畫面容許的不同像素比例，預設 0；狀態一律要逐 byte 相同 |
| `--bless` | 不比對，把擷取檔複製成 golden。不會刪除 golden 中多出來的舊檔 |

`expect.py` 只處理帶 `oracle` 區塊的場景：從攻擊前的擷取取得攻守雙方的數值與亂數種子，依 `fd2_execute_combat_hit_cinematic`（0x2939D）與
`fd2_calculate_combat_hit_outcome`（0x29F72）的公式預算傷害，與攻擊後的 HP 減少量比對，相同時結束碼 0，否則 1。武器特效、職業爆擊率與地形修正表
從 `fd2_game_files/FD2.LE` 讀取。`--golden` 改用 golden 的擷取檔，`--out` 指定執行目錄。它有兩個限制，寫新的 `oracle` 場景時要避開：

- 擷取檔沒有地圖資料，所以任何一種地形修正會改變攻擊者的 AP 或防守者的 DP 時，一律判定失敗。
- 攻擊者裝備「連擊」武器（道具特效 3）時拒絕預測，因為沒有計算多出的那一擊。

## 跑多個場景：run_all.py

逐一執行 `run_play.py` 與 `compare.py`，帶 `oracle` 的場景再執行 `expect.py`，都通過才算 `PASS`。

| 寫法 | 跑哪些場景 |
| --- | --- |
| 不給參數 | 全部有 golden 的場景 |
| `<場景>...` | 指定的場景，每個都要有 golden |
| `--for <函式>...` | 進入這些函式的場景 |
| `--changes <compare.json>` | 進入受影響函式的場景 |

- `--build` 先重建。`--cov` 一律先建涵蓋率版並在它上面跑，通過的場景把進入的函式寫進 `workspace/fd2_play/golden_results/`，沒通過的場景在那裡
  不留結果。兩者都不給就使用現有的 `FD2RP.EXE`，也可能是上次留下的涵蓋率版。`--timeout` 是每個場景的秒數上限，預設 180。
- 依函式挑選而沒有場景要跑時，不建置也不執行，結束碼 0。
- 結束碼 0 是全部通過，1 是有場景沒過或建置失敗，2 是參數錯誤、比對結果或名單讀不出來。

## golden 函式名單

涵蓋率版跑一個場景時進入過的遊戲函式，記在 `tests/play/functions/<場景>.txt`。名單只到函式層級，只用來挑這次要跑哪幾個場景；改變的
區塊有沒有被執行到，由整局差分的區塊涵蓋率版回答（`tools/wgd/blockcov.md`）。

| 指令 | 作用 |
| --- | --- |
| `golden_cov.py map <執行目錄>...` | 印出涵蓋率版的執行進入了哪些遊戲函式；要用當時的那一份 `FD2RP.MAP` |
| `golden_cov.py select [<函式>...] [--file <名單>] [--changes <compare.json>] [--json <輸出>]` | 列出每個函式被哪些場景進入，以及要跑的場景 |
| `golden_cov.py merge [<結果目錄>]` | 把 `run_all.py --cov` 的結果寫進名單，預設取 `workspace/fd2_play/golden_results/` |
| `golden_cov.py rename <舊名> <新名>` | 改寫每份名單中的函式名稱 |

名單不合格或檔案讀不出來時結束碼 2。

**名單的格式**：以 `#` 開頭的註解、一行 `# scenario <sha256>`，之後每行一個函式。sha256 取自場景的 `script`、`jump_chapter` 與 `sav` 存檔的內容，
不含說明文字。它與場景現況不同，或 golden 場景沒有名單時，這個場景當成「不明」。沒有 golden 的場景不能有名單，場景退役時要一起刪除，否則讀取失敗。

**`COV.BIN` 的格式**：前 4 bytes 是 `fd2_advance_rng_state` 執行時的位址，用來換算載入位移；之後是 64 KB 的位元圖，第 i 個位元代表有函式從
`__PRO` 返回的位址（函式入口加 8）落在 4i 到 4i + 3。每個位元都必須恰好對到 `FD2RP.MAP` 的一個函式入口，否則判定失敗。只有 `src/` 的模組中名稱為
`fd2_*` 或 `main` 的函式會寫進名單，`tests/play/` 的函式不算。

**挑選**：

- 列出進入該函式的全部場景，因為每個場景比對的是自己的畫面。沒有場景進入的函式不必跑。
- 只要有要查的函式，「不明」的場景一律要跑。
- `--changes` 取比對結果中受影響的遊戲函式：機器碼不同、只有新建置有，或引用了內容不同的資料區段。配成改名對的函式也用舊名查名單。
- 改動只碰 `FD2_REPLAY` 區段或 `tests/play/` 的程式時，正式建置的比對看不到，要跑全部場景。

**寫入**：

- worktree 只產生結果，不 commit 名單。合併佇列在合併時執行 `merge`，里程碑跑完全部場景後也執行一次，時機見
  [`rebuild_info/verification.md`](../../rebuild_info/verification.md#改動-src-後的驗證關卡)。
- `merge` 先檢查每份結果（場景有 golden、格式正確、sha256 與場景現況相同），有一份不合格就整批不寫；通過後只改寫結果中有的場景，並刪除已寫入的結果。
- 只改名的改動機器碼相同，不會重跑 golden，所以要用 `rename` 改寫名單，原本的 sha256 會保留。`tools/rewrite_run/rename.py` 會代為執行。名單中已經同時有
  新舊兩個名稱時拒絕。

**測試**：

```
python tools/fd2_play/test_golden_cov.py [-k Unit|Mapping|Lists|RunAll]
```

`Unit` 不需要 DOSBox-X；其餘會重建涵蓋率版並蓋掉現有的 `FD2RP.EXE`，要有 DOSBox-X 與 Watcom。

## 看擷取的內容：fb2png.py、st_dump.py

- `fb2png.py --scenario <場景> [--out <執行目錄>]` 或 `--dir <資料夾>`：把每個 `FBnn.BIN` 配上 `PALnn.BIN`，在同一個資料夾寫出 `PNGnn.png`。
  不需要另外安裝 Python 套件。golden 資料夾沒有調色盤，不能直接轉換。
- `st_dump.py <STnn.BIN> [--raw IDX]`：印出狀態全域，以及每個單位的位置、隊伍、職業、等級、HP、MP、AP、DP、命中、迴避等欄位；`--raw` 另外印出
  該單位的 0x50 bytes。

## 合成跳章存檔：gen_scenario.py、sweep_chapters.py

這裡的章都用 chapter_id，比章號小 1。

- `gen_scenario.py --validate` 檢查內建存檔的檢查碼與加解密，`--chapter N --sav-out <檔案>` 寫出跳章存檔。場景寫 `"jump_chapter": N` 時由 `run_play.py`
  執行時合成，不必另外準備存檔。
- `sweep_chapters.py [--chapters 0-29] [--timeout N]` 以標題選單的 CONTINUE 載入各章的跳章存檔，檢查腳本跑完、沒有保護模式錯誤，而且載入的是該章。
  它走的是 `fd2_load_save_and_init_engine`（0x10010），不執行各章的 init handler。全部通過時結束碼 0，否則 1。
- 第 8、23 章（chapter_id 7、22）的跳章存檔載入時會停住，原版也一樣，所以跑全部章節時結束碼一定是 1；原因見
  [`tests/play/harness.md`](../../tests/play/harness.md#跳章存檔的限制)。
- 執行期間會寫入 `tests/play/scenarios/_sweep.json`，結束時刪除；中途中斷時要自己刪掉。

## 產生戰場起點存檔：gen_battle_saves.py

```
python tools/fd2_play/gen_battle_saves.py [--only 3,7] [--build] [--timeout 600]
```

以重建版實際玩到戰場第 1 回合，再用系統選單存檔。第 1 章從新遊戲開始，其餘各章讀取 `tests/saves/town/` 中該章的存檔欄位，經城鎮選單，或沒有城鎮的章
（第 23～25、28～30 章）的存檔提示，到出戰編成與戰場。

- `--only` 用章號，不給就是 30 章；`--build` 先重建；`--timeout` 是每次執行的秒數上限。
- 出戰編成因為缺少必須出戰的角色而被拒絕時，改從那個角色開始選再跑一次，每章最多跑 3 次。
- 檢查碼、章與回合都正確的存檔才會寫到 `workspace/fd2_play/battle_saves/`（`chNN.sav`、`chNN.keys.txt`，總表 `report.json`）。程式不會更動 `tests/saves/battle/`；
  要換掉那裡的檔案時自己複製，複製前的驗證見 [`tests/saves/_index.md`](../../tests/saves/_index.md)。
- 全部成功時結束碼 0，否則 1。
