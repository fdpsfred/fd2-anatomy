# tools/dosbox_slots/ -- DOSBox-X 同時數的共用上限

所有 git worktree 合起來，同時最多執行**上限**個 DOSBox-X（預設 4），超過的排隊等名額。這台 8 核機器同時 8 個 DOSBox-X
時，每個執行比同時 4 個慢 3.9 倍、總吞吐量只有約一半，整局差分的快照變稀疏而判定不出來，還有案例超過牆鐘上限被中止，
所以上限定為 4。啟動 DOSBox-X 的工具先取得名額、再經由名額啟動；名額機制以外不啟動 DOSBox-X。

## 元件

| 檔案 | 用途 |
|---|---|
| `dosbox_slots.py` | 名額機制與 CLI。程式介面：`slot(工具名)` 回傳一個名額，`with` 進入時排隊取得、離開時釋放；`s.popen(參數)` 在名額下啟動 DOSBox-X（自動加上執行檔，`PATH` 上的 `dosbox-x`，沒有時用 `C:\DOSBox-X\dosbox-x.exe`）；`s.spawn(命令)` 啟動一個自己會啟動 DOSBox-X、沿用這個名額的子程序。另有 `limit()`、`set_limit(n)`、`held_slots()`、`read_waits()`、`summarize()`，以及 `executable_digest()`：`popen` 會啟動的 DOSBox-X 執行檔的 sha256（不啟動它），供保存結果的指紋記下 DOSBox-X 的版本（`tools/wgd/origcache.py`）。CLI：`status`、`limit [N]`、`waits`、`probe`。 |
| `exempt.tsv` | 豁免清單：不經名額直接啟動 DOSBox-X 的檔案與理由。只收日常的建置、測試與差分流程不會呼叫的一次性腳本。 |
| `test_dosbox_slots.py` | 單元測試（`-k Unit`，不需要 DOSBox-X）、DOSBox-X 程序計數（`DosboxCap`）、各啟動點排隊後仍完成（`Launchers`，要 Watcom）、兩個 worktree 同時執行（`Worktrees`，檢查已 commit 的 HEAD）。每個測試用自己的暫存快取目錄，不動真正的名額與等待紀錄。 |

## 範圍

經名額啟動的地方，括號內是寫進等待紀錄的工具名：

| 啟動點 | 工具名 | 用到它的工作 |
|---|---|---|
| `tools/wgd/dosrun.py` | `wgd` | 整局差分、`emu`／`timing`／`func_io` 的快照、`tools/fd2_diff/run_original.py` |
| `tools/key_timing/key_timing.py` | `key_timing` | 整局計時的逐鍵比對 |
| `tools/fd2_build/build_fd2.py` | `build_fd2` | 正式建置，以及經由 `build()` 建置的涵蓋率版、`emu`／`timing`／`func_io`／`header_split`／`asm_align`／`code_compare` 的建置 |
| `tools/fd2_play/build_replay.py` | `build_replay` | replay 建置 |
| `tools/fd2_play/run_play.py` | `run_play` | golden |
| `tools/code_emit/build_test.py` | `build_test` | 單元測試 |
| `tools/shared_cache/shared_cache.py` | `mainline_build` | 主線建置：持有名額，以 `spawn` 執行匯出的 commit 的 `build_fd2.py` |
| `tools/compiler_id/compile.py` | `compiler_id` | 原版編譯器的驗證：以各版本的 WCC386／WPP386／WCL386 編譯 src/ 的副本與小型測試檔 |
| `tools/t108_86box/build.py`、`test_build.py` | `t108_86box` | 白光柱特效當機的 86Box 檢查檔 |

其餘直接啟動 DOSBox-X 的檔案列在 `exempt.tsv`。測試掃描 repo 中所有已追蹤與未追蹤
（不含被忽略的檔案與 `legacy/`）的 `.py`、`.bat`、`.cmd`、`.ps1`、`.js`、`.sh`，不分大小寫：Python 檔中有字串常數就是執行檔
（`"dosbox-x"`，或以 `\dosbox-x.exe` 結尾的路徑）、以執行檔名稱加選項開頭的命令列（`"dosbox-x -silent ..."`），或含有
`dosbox-x.exe`；`.js` 檔在註解以外的行有同樣的寫法；其他檔案在註解以外的行寫了執行檔名稱，就算直接啟動。只是提到 DOSBox-X 的訊息（`"DOSBox-X exited"`、
`"dosbox-x exit=1"`）不算。直接啟動的檔案必須正好是豁免清單上的檔案，多出或少了都失敗；這支模組與它的測試不算在內。另外，
其他 script 不得取用模組的執行檔查找（`dosbox_slots._exe`、`dosbox_slots.FALLBACK_EXE`）與沿用名額的環境變數
（`dosbox_slots.HELD_ENV`、`FD2_DOSBOX_SLOT_HELD`），也不得用 `from dosbox_slots import`。
新增啟動 DOSBox-X 的工具要經由 `s.popen` 啟動，不能自己寫執行檔名稱，也不能從別的模組取得執行檔路徑。

## 規則

- **名額**：快取位置（`tools/shared_cache/` 的 `cache_root()`）底下 `dosbox_slots/slot-<編號>.lock` 的檔案鎖。取得名額就是鎖住
  編號小於上限的其中一個檔；都被鎖住時每 0.25 秒再試一次。所有 worktree 用同一個快取位置，所以看到同一組名額。
- **異常結束**：檔案鎖由作業系統在持有的程序結束時解除，被中止或當掉都一樣，不會留下要人工清的鎖。經由名額啟動的程序放在一個
  Windows job object 裡，job 的最後一個 handle 關閉時其中的程序全部被結束：持有名額的程序一結束，它啟動的 DOSBox-X 也跟著結束，
  所以名額釋放後不會有 DOSBox-X 留著。程序以暫停狀態建立、放進 job 之後才開始執行，來不及在 job 外再開程序。
- **一個名額一個程序**：同一個名額下前一個程序還在執行時，`popen`／`spawn` 被拒。
- **釋放**：離開 `with` 時先結束名額下還在執行的程序並等它們結束，再解除檔案鎖，下一個取得名額的工具開始時，上一個的 DOSBox-X
  一定已經不在。
- **逾時**：各啟動點的逾時從取得名額之後才起算（`dosrun.run` 的牆鐘上限、`build_fd2.build()` 與 `build_replay.build()` 的
  `timeout`、`run_play.py` 與 `build_test.py` 的 `--timeout`），排隊的時間不算。`build_test.py` 在取得名額之後才把 `--only` 過濾後的
  `tests/testmain.c` 寫出，排隊時檔案保持 commit 的內容。
- **沿用父程序的名額**：`s.spawn` 給子程序環境變數 `FD2_DOSBOX_SLOT_HELD`，子程序的 `slot(...)` 看到它就不另取名額、不寫等待
  紀錄；子程序裡同時要名額的地方輪流使用這一個名額。主線建置用它：匯出的 commit 裡沒有這個資料夾，比它舊的 commit 也不會取名額，所以由
  `shared_cache` 持有名額，並把這個 checkout 的 `tools/dosbox_slots/` 放進子程序的 `PYTHONPATH`，讓有 import 這支模組的
  `build_fd2.py` 找得到它。這個環境變數只由 `spawn` 設定。
- **上限**：`dosbox_slots/limit.txt` 的正整數，沒有這個檔時是 4；所有 worktree 讀同一份，每次排隊時重新讀。以
  `limit N` 改；工具不另外放寬。調低時已經在執行的不受影響，新的照新上限排隊。

## 等待紀錄

每次取得名額時在 `<快取>/dosbox_slots/waits.tsv` 加一列（Tab 分隔，第一列是欄名；寫入時鎖住同資料夾的 `waits.lock`，多個程序同時
寫不會交錯）：

| 欄 | 內容 |
|---|---|
| `acquired` | 取得名額的本地時間，ISO 8601 到秒 |
| `worktree` | 取得名額的 checkout 根目錄（`dosbox_slots.py` 所在 repo 的絕對路徑） |
| `tool` | 工具名（見「範圍」） |
| `wait_s` | 從開始排隊到取得名額的秒數 |
| `slot` | 名額編號 |
| `limit` | 取得時的上限 |
| `pid` | 取得名額的程序 |

`waits` 依指定欄彙總（預設依 worktree 與工具）：取得次數、等待總秒數、最長等待；`--since` 只算某個時間之後的。量一段工作的耗時時，
用它把「等 DOSBox-X 名額」的時間與工作本身的時間分開。沿用父程序名額的子程序不寫紀錄，等待算在父程序那一列。

## 跑法

```bash
python tools/dosbox_slots/dosbox_slots.py status                 # 上限與目前被持有的名額
python tools/dosbox_slots/dosbox_slots.py limit 4                # 設定上限（不給數字就只顯示）
python tools/dosbox_slots/dosbox_slots.py waits                  # 依 worktree 與工具彙總等待時間
python tools/dosbox_slots/dosbox_slots.py waits --by tool --since 2026-12-01T00:00:00
python tools/dosbox_slots/dosbox_slots.py probe --seconds 10     # 以閒置的 DOSBox-X 佔一個名額 10 秒（測試用）
python tools/dosbox_slots/test_dosbox_slots.py -k Unit           # 單元測試
python tools/dosbox_slots/test_dosbox_slots.py                   # 全部（要 DOSBox-X、Watcom，且沒有其他 DOSBox-X 在執行）
```

## 測試涵蓋

- 單元：上限的預設、設定與格式錯誤；同一程序的多個名額排隊、釋放後等待者接手、等待紀錄的欄位與秒數；6 個程序搶 2 個名額時
  任何時刻最多 2 個持有、總時間至少三輪；調高上限時等待者馬上取得新名額；`taskkill /F` 結束持有者後名額馬上可取得；釋放時結束
  名額下的子程序；持有者被強制結束時它經由名額啟動的孫程序也被結束；`spawn` 的子程序沿用名額、不寫紀錄；沿用父程序名額時兩個名額輪流取得；同一名額下前一個程序還在執行時再啟動被拒；沒持有就啟動被拒；
  彙總依 worktree 與工具分組、CLI 的 `waits` 與 `--since`；直接啟動 DOSBox-X 的檔案與豁免清單一致、偵測規則對各種寫法（大小寫、整條命令字串、路徑、`dosbox-x.exe` 字樣）的判斷與不算啟動的訊息、其他 script 沒有取用模組內部，
  以及「範圍」中的啟動點都經由名額啟動。
- DOSBox-X：5 個 `probe` 搶 2 個名額時以程序清單取樣，同時存在的 DOSBox-X 最多 2 個、最後一個等滿兩輪；強制結束持有名額的
  `probe` 後，它的 DOSBox-X 跟著結束、名額不需人工處理就釋放。
- 啟動點：上限 1、另一個程序先持有名額比逾時多 20 秒，`build_fd2.py`、`build_replay.py`、`run_play.py`、`build_test.py` 與
  `dosrun`（經 `run_original.py`）各自的逾時都比排隊時間短，仍然正常完成，等待紀錄的等待秒數大於逾時。
- 兩個 worktree：兩個暫存 worktree 各同時跑一次 `build_fd2.py` 與三個 `probe`，上限 4，以程序清單取樣同時存在的 DOSBox-X 從不超過
  4 而且有達到 4；等待紀錄依 worktree 與工具分開彙總，每個 worktree 各有 1 次 `build_fd2`、3 次 `probe`。
