# dosbox_slots 的用法與規則

指令見 [`_index.md`](_index.md)。

## 新增啟動 DOSBox-X 的工具

```python
with dosbox_slots.slot("工具名") as s:       # 排隊，直到取得名額
    proc = s.popen(["-silent", "-conf", str(conf)])
    start = time.time()                     # 逾時從這裡起算
```

- `slot(工具名)` 回傳一個名額，`with` 進入時排隊取得、離開時釋放。工具名只能用英文字母、數字、`_`、`.`、`-`，寫進等待紀錄。
- `s.popen(參數)` 在名額下啟動 DOSBox-X。執行檔由它加上：`PATH` 上的 `dosbox-x`，沒有時用 `C:\DOSBox-X\dosbox-x.exe`。
- `s.spawn(命令)` 啟動一個自己會啟動 DOSBox-X 的子程序，讓它沿用這個名額。
- 不能自己寫執行檔名稱，也不能從別的模組取得執行檔路徑（見「直接啟動的檢查」）。

其他函式：`limit()`、`set_limit(n)` 讀取與設定上限；`held_slots()` 是目前被持有的名額編號；`read_waits()`、`summarize()` 讀取與彙總等待紀錄；`executable_digest()` 是 `popen` 會啟動的執行檔的 sha256（不啟動它），供保存結果的指紋記下 DOSBox-X 的版本，例如 `tools/wgd/origcache.py`。

## 啟動點

| 啟動點 | 工具名 | 用到它的工作 |
|---|---|---|
| `tools/wgd/dosrun.py` | `wgd` | 整局差分、`tools/emu/`、`tools/timing/`、`tools/func_io/`、`tools/state_snap/` 的快照、`tools/fd2_diff/run_original.py` |
| `tools/key_timing/key_timing.py` | `key_timing` | 整局計時的逐鍵比對 |
| `tools/fd2_build/build_fd2.py` | `build_fd2` | 正式建置，以及其他工具與測試經由 `build()` 或命令列做的建置（例如區塊涵蓋率版、`tools/timing/` 的兩種重建版） |
| `tools/fd2_play/build_replay.py` | `build_replay` | replay 建置 |
| `tools/fd2_play/run_play.py` | `run_play` | golden |
| `tools/code_emit/build_test.py` | `build_test` | 單元測試 |
| `tools/shared_cache/shared_cache.py` | `mainline_build` | 主線建置：持有名額，以 `spawn` 執行匯出的 commit 的 `build_fd2.py` |
| `tools/compiler_id/compile.py` | `compiler_id` | 以各版本的 Watcom 工具編譯小型測試檔與 `src/` 的檔案：原版編譯器的驗證、`tools/header_split/assert_probe.py`、`tools/fd2_build/test_build_fd2.py` |
| `tools/ail_extract/sound_run.py` | `ail` | 帶音效卡執行原版與重建版，比較 AIL 程式庫的行為 |
| `tools/t108_86box/build.py`、`test_build.py` | `t108_86box` | 白光柱特效當機的 86Box 檢查檔 |

## 規則

- **名額**：快取位置（`tools/shared_cache/` 的 `cache_root()`）底下 `dosbox_slots/slot-<編號>.lock` 的檔案鎖。取得名額就是鎖住編號小於上限的其中一個檔；都被鎖住時每 0.25 秒再試一次，不保證先到先得。所有 worktree 用同一個快取位置，所以看到同一組名額。
- **上限**：`dosbox_slots/limit.txt` 的正整數，沒有這個檔時是 4，內容不是正整數時報錯。以 `limit N` 改；工具不自行更改它。排隊的工具每次再試都重新讀，所以調高時馬上有新名額；調低時已經在執行的不受影響。上限大於 4 時，整局差分、快照這類要保存原版結果的工具拒絕產生結果（`tools/wgd/origcache.py` 的 `check_cap`）。
- **一個名額一個程序**：同一個名額下前一個程序（含它的子程序）還在執行時，`popen`、`spawn` 丟出例外。
- **釋放**：離開 `with` 時先結束名額下還在執行的程序，等它們都結束，再解除檔案鎖，所以下一個取得名額的工具開始時，上一個的 DOSBox-X 已經不在。等了 30 秒還沒結束就丟出例外，檔案鎖仍會解除。
- **異常結束**：檔案鎖由作業系統在持有的程序結束時解除，被中止或當掉都一樣，不會留下要人工清的鎖。經由名額啟動的程序放在一個 Windows job object 裡，持有名額的程序一結束，其中的程序也全部被作業系統結束。程序以暫停狀態建立、放進 job 之後才開始執行，來不及在 job 外再開程序。
- **逾時**：各啟動點的逾時從取得名額之後才起算，排隊的時間不算。
- **沿用父程序的名額**：`spawn` 給子程序環境變數 `FD2_DOSBOX_SLOT_HELD`，子程序的 `slot(...)` 看到它就不另取名額、不寫等待紀錄；子程序裡同時要名額的地方輪流使用這一個名額。這個環境變數只由 `spawn` 設定。主線建置用它，因為匯出的 commit 只有 `src/`、`libs/` 與 `tools/fd2_build/`，沒有這個資料夾，更舊的 commit 也不會取名額。`shared_cache.py` 因此自己持有名額，並把這個 checkout 的 `tools/dosbox_slots/` 放進子程序的 `PYTHONPATH`，讓有 import 這支模組的 `build_fd2.py` 找得到它。

## 等待紀錄

每次取得名額時在 `<快取>/dosbox_slots/waits.tsv` 加一列（Tab 分隔，第一列是欄名；寫入時鎖住同資料夾的 `waits.lock`，多個程序同時寫不會交錯）：

| 欄 | 內容 |
|---|---|
| `acquired` | 取得名額的本地時間，ISO 8601 到秒 |
| `worktree` | 取得名額的 checkout 根目錄（`dosbox_slots.py` 所在 repo 的絕對路徑） |
| `tool` | 工具名 |
| `wait_s` | 從開始排隊到取得名額的秒數 |
| `slot` | 名額編號，從 0 起算 |
| `limit` | 取得時的上限 |
| `pid` | 取得名額的程序 |

`waits` 依 `--by` 指定的欄（逗號分隔，預設 `worktree,tool`）彙總取得次數、等待總秒數與最長等待；`--since` 只算某個本地時間之後的。量一段工作的耗時時，用它把等名額的時間與工作本身的時間分開。沿用父程序名額的子程序不寫紀錄，等待算在父程序那一列。

`probe` 另有 `--tool`（寫進等待紀錄的工具名，預設 `probe`）；它的設定檔放在 `workspace/dosbox_slots/probe/`，結束時刪除。

## 直接啟動的檢查

單元測試掃描 repo 中已追蹤與未追蹤（不含被忽略的檔案與 `legacy/`）的 `.py`、`.bat`、`.cmd`、`.ps1`、`.js`、`.sh`，找出直接啟動 DOSBox-X 的檔案。結果必須正好是 `exempt.tsv` 列出的檔案，多了或少了都失敗；這支模組與它的測試不算在內。判斷不分大小寫，下列情形算直接啟動：

- `.py`：有字串常數就是執行檔（`"dosbox-x"`、`"dosbox-x.exe"`，或以它們結尾的路徑）、是以執行檔名稱加選項開頭的命令列（`"dosbox-x -silent ..."`），或含有 `dosbox-x.exe`。
- `.js`：不是註解的行有同樣的寫法。
- 其他檔案：不是註解的行寫了執行檔名稱。

只是提到 DOSBox-X 的訊息（`.py` 的 `"DOSBox-X exited"`、`"dosbox-x exit=1"`）不算。

另外，其他 script 不得取用模組的執行檔查找（`dosbox_slots._exe`、`dosbox_slots.FALLBACK_EXE`）與沿用名額的環境變數（`dosbox_slots.HELD_ENV`、`FD2_DOSBOX_SLOT_HELD`），也不得用 `from dosbox_slots import`。
