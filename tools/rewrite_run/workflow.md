# 排單位與執行 workflow

佇列的指令見 `queues.md`，問題與重看見 `problems.md`。

## plan.py

```
python tools/rewrite_run/plan.py [--out DIR]
```

每次啟動 workflow 之前都要重跑（需要 Ghidra，約 8 分鐘）。輸出在 `workspace/rewrite_run/plan/`，每次先清空：

- `units.wf.js`：workflow 的資料檔（單位、層級、票、已合併、已對齊、待重看）。
- `packages/<單位>.md`：工作包，由改寫者自己讀，編排者不必經手。內容是成員與判斷、後續事項、殘留提醒、相關的紀錄與專有名詞出現位置，以及要重看的問題與先前的回報。
- `unassigned.tsv`：沒有進任何工作包的後續事項與提醒。有任何一列時結束碼 1，要在來源清單補上正確的單位或函式名再重跑。

票依函式層級判斷（`rebuild_info/records/functions/`）決定：有手寫組語成員的屬於第 63 張，其餘有時序敏感成員的屬於第 64 張，剩下的屬於第 36 張。

下列情形會停下並列出每一處不符，都要修正紀錄，不是改工具：

- 點名失敗，或已 commit 的單位不在這次的工作清單（成員不再是遊戲函式時記進退出紀錄，見 `problems.md`「退出紀錄」）。
- 暫存器共用狀態紀錄 `rebuild_info/records/register_state/functions.tsv`（同一組的函式併成一個單位）格式不符，或沒有正好涵蓋第 63 張的每個成員。
- 族的清單 `.scratch/src-ghidra-refine-run/phase3_asm_families.tsv` 沒有正好涵蓋第 63 張的每個單位，或 `phase3_asm_family_notes.tsv` 的族沒有單位。
- 已合併的第 63 張單位有手寫組語成員還沒有組語版：單位在合併之後才併入新的成員，以 `problems.py revisit` 要求重看後重跑。

## rewrite.wf.js

以 Workflow 執行。啟動前先設定署名（`queues.md`「署名」）並重跑 `plan.py`。參數：

| 參數 | 意義 |
| --- | --- |
| `plan` | `units.wf.js` 的絕對路徑，必填 |
| `tickets` | 要做哪幾張票的單位，預設 `[36, 63, 64]` |
| `only`、`limit` | 只做指名的單位；這次最多派出的單位數 |
| `concurrency` | 同時改寫的單位數，預設 4（DOSBox-X 的同時數另由 `tools/dosbox_slots/` 管） |
| `milestone` | 每合併多少個單位跑一次里程碑，預設 100，`0` 不跑 |
| `halt` | `strict`（預設）第一個問題就停止派工，`repeat` 第二個才停 |
| `model`、`effort` | 每個 agent 的模型與思考強度，不寫就沿用 session 的設定 |
| `dry` | 測試模式，不派 agent；欄位見腳本開頭 |

### 派工與續跑

- 依層級由葉往根派工，caller 不等 callee 合併。
- 已完成的單位跳過，已合併而沒有對齊的直接排進 Ghidra 對齊佇列，做到一半的單位由下一位改寫者在原來的 worktree 接續。改寫者沒有送件就停下時，現況寫在 worktree 的 `workspace/rewrite_run/handoff.md`。
- 改寫者中途停止（`partial`）最多交接 6 次，成員多於 6 個的單位以成員數為上限；回報失敗或沒有回應時重派一次。超過就放棄這個單位。
- 改寫者只用唯讀的 Ghidra 呼叫，也不自行增改全域詞彙：需要時提出詞彙補充請求，單位暫停並讓出名額，審核後續做。

### 佇列與審核

- 合併佇列不等 Ghidra 對齊佇列。被退回的單位附原因交回改寫者，處理後再送件。
- 對齊者不改 src/（合併佇列同時在主工作目錄建置）。src/ 要改才對得齊時，對齊者回報問題並失敗。
- 每個請求由一位新的審核者獨立讀 asm 審核，排在 Ghidra 對齊佇列；審核會改主工作目錄的檔案，所以與合併輪流進行。header 的改動不能單獨在主線成立時，審核者只在請求紀錄中授權提出的單位，由它在自己的 worktree 一併改。
- 審核推翻既有的意義時，審核者改正不屬於任何函式的檔，並把受影響的單位記進問題帳本要求重看：已完成的重新改寫、走兩條佇列，在佇列中的走完之後再重做，還沒送件的在下次派工時得知。

### 停止派工

下列任一件算一個「問題」，數目到 `halt` 的門檻就不再派新的單位：

- agent 回報 `process` 範圍的問題（可能也影響其他單位）；
- 單位在任何一步被放棄。

停止後，進行中的改寫者做完手上這一次，已送件的照常合併與對齊，佇列清空後結束。還沒送件的單位標成 `stopped`，不是放棄：worktree 保留，問題修正、重跑 `plan.py` 後由下一次啟動接續。

對齊被放棄是特例：它的修改留在 Ghidra 而沒有存檔，再存檔會混進別的 commit，所以這次執行不再對齊也不再審核，後面的單位維持已合併。下一次啟動先以 `only` 指名被放棄的那個單位；佇列本身依單位的順序對齊，不會自動讓它先做。

里程碑失敗、Ghidra 重啟失敗也會停止派工。

### 重看

待重看的單位照一般單位派工，提示與工作包列出要它重看的問題。已合併過的單位確認不需要改動時回傳 `verified`，由合併佇列的時段記錄並收回 worktree；要改就重新走關卡與兩條佇列。還沒合併過的單位一併處理後照常送件。

### 里程碑

合併數到達 `milestone` 的倍數時停止派工，等進行中的單位送件、兩條佇列清空，再派一個 agent 依 `rebuild_info/verification.md`「里程碑」執行，通過才繼續。

### Ghidra 卡死

agent 回報 `ghidra_down` 時，等對齊中的單位做完，再由一個 agent 檢查，確實不能服務才重啟；同時的多則回報只重啟一次。不要在 workflow 執行中自己重啟 Ghidra。

### 回傳

`units` 每個單位一行狀態，`failed` 是放棄的單位與原因，`stopped` 是停下的原因，`problems` 是全部回報，`troubles` 是算進門檻的問題。`times` 只是 agent 自報的秒數，實際耗時以 `run_report.py` 為準。

腳本不能讀時鐘或取亂數（續跑時要重放）。`run_report.py` 依 agent 的 label（腳本的 `LABEL`）認角色與單位，改 label 時兩邊一起改。

## run_report.py

```
python tools/rewrite_run/run_report.py <transcript 目錄> [--out DIR]
```

從一次執行的 transcript 目錄（含 `journal.jsonl` 與 `agent-*.jsonl`）算出每個 agent 與每個單位的 token、工作時間與各種等待，寫到 `workspace/rewrite_run/report/` 的 `agents.tsv`、`units.tsv`、`steps.tsv`，並印出每個單位的表。等待包括 DOSBox-X 名額、Ghidra 腳本名額、鎖與佇列；同一個 checkout 自己占著名額時，它其餘工作的排隊算工作。

## census.py

```
python tools/rewrite_run/census.py [--plan FILE] [--only U1,U2] [--skip-ghidra] [--out DIR]
```

全量開跑前的普查，不派 agent、不改 Ghidra 與 repo。先跑 `plan.py`；需要 Ghidra，全部單位約一小時。對每個還沒對齊的單位試跑 `ghidra_sync.py apply --dry`，並數出每個成員被幾個整局差分案例與 golden 場景進入（0 的成員可能只能做靜態 review）。先看 `workspace/rewrite_run/census/summary.txt`，再查 `units.tsv`、`members.tsv` 與 `detail/<單位>.txt`。它只列事實，怎麼處理由讀的人決定。

## detached.py

```
python tools/rewrite_run/detached.py run  --log LOG [--timeout 秒] -- <指令> [參數...] [++ <指令> [參數...]]...
python tools/rewrite_run/detached.py wait --log LOG [--timeout 秒]
```

需要 DOSBox-X、Watcom 或 Ghidra 的建置、關卡與測試都以它執行，不放在 Claude Code 的行程底下。`run` 清空 LOG，在目前的目錄啟動獨立的 process，等它結束後印出 LOG 的最後幾行，並以指令的結束碼結束；LOG 的最後一行是 `exit=<結束碼>`。以 `++` 隔開的指令依序執行，前一個結束碼 0 才執行下一個。

- 結束碼 124：超過 `--timeout`（預設 540 秒，低於前景 shell 的 600 秒上限），指令還在執行，改用 `wait` 接著等。
- 結束碼 125：行程沒有寫下結束碼就消失，通常是 cmd.exe 讀不懂指令。
