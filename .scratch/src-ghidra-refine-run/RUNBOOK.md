# 逐函式改寫：編排者手冊

新 session 讀這份和當前那張票（`issues/`）就能開工。票寫「做什麼」，這份寫「怎麼跑」；現況（合併數、停在 worktree 的單位、等使用者回覆的事）看票與交接文件。交接文件只寫現況，不重抄這份的內容，也不指向更早的交接。

讀文件的原則：先用 Grep 找到需要的段落再讀那一段，不整份讀；TSV 與 log 先篩選欄位和列再輸出。工具說明先看 `tools/rewrite_run/_index.md`，要細節才開 `workflow.md`（plan.py、rewrite.wf.js、run_report、detached、census）、`queues.md`（merge_queue、ghidra_sync）、`problems.md`（problems、rename、完成的判定）。關卡在 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

## 使用者的指示

- 一個 session 只做一張票，做完就停。
- workflow 的 agent 一律用 Opus 5.6、思考強度 medium（2026-12-22）。參數寫完整的模型 ID，不寫別名 `opus`（別名實際跑成 5.5）。
- 因流程問題停下時，在同一個 session 修正後續跑。同一個 session 累積三次，把第三次處理完就停；新 session 從 0 算起。使用者說 context 太多時不必等滿三次；這類指示立刻記進執行紀錄檔。
- 該停時：修正、帳本、票與執行紀錄都寫好並 commit，先以 `PushNotification` 通知（deferred tool；寫合併與對齊的數目、停下的原因），再請使用者輸入 `/mattpocock-skills:handoff`。這個 skill 只能由使用者啟動。
- 刪除檔案（包括 `workspace/`）之前先問。
- 流程內的定義或規則缺口依證據自己決定。會改變驗證強度或每單位成本的取捨交使用者決定，提問前先白話說明背景、選項與建議。
- 不因 token 耗用停下，但每批都要記耗用，明顯偏高的單位查 transcript 並寫明原因。
- 回傳值或參數寬度這類「行為相同、指令不同」的寫法差別不另加機械檢查；發現後以 `problems.py revisit` 要求重看，不必再問（帳本第 51 則）。

## 開工步驟

1. 確認 Ghidra：MCP 只有 `list_instances`、`connect_instance` 時先 `connect_instance("reverse_fd2")`，再以 `get_current_program_info` 確認 FD2.LE。
2. 確認 DOSBox-X 與 Watcom：

   ```
   python tools/rewrite_run/detached.py run --log workspace/rewrite_run/toolcheck.log -- python tools/fd2_build/build_fd2.py ++ python tools/src_refine/hash_check.py
   ```

3. 設定這個 session 的署名：

   ```
   python tools/rewrite_run/merge_queue.py attribution set --line "Co-Authored-By: ..." --line "Claude-Session: ..."
   ```

4. 重跑 `plan.py`（約 8～10 分鐘；每次啟動 workflow 之前都要）：

   ```
   python tools/rewrite_run/detached.py run --log workspace/rewrite_run/plan_t<票號>.log --timeout 1500 -- python tools/rewrite_run/plan.py
   ```

   末段印出的 `merged`、`aligned` 是扣掉待重看單位後的淨數，核對它與交接相符。
5. 看票的「What to build」：要求先定案寫法、先試跑或先做某一批時，不能直接啟動全量。
6. 啟動 workflow（下一節）。

## 啟動 workflow

啟動前先載入 `workflow-authoring` skill。以 Workflow 執行，`scriptPath` 是 `tools/rewrite_run/rewrite.wf.js` 的絕對路徑：

```json
{"plan": "<repo 絕對路徑>/workspace/rewrite_run/plan/units.wf.js", "tickets": [<票號>], "concurrency": 4, "limit": 25, "milestone": 100, "halt": "strict", "model": "claude-opus-5-6", "effort": "medium"}
```

- 放量：`limit` 依序 25、50、100；前兩批 `halt` 用 `strict`，之後用 `repeat`。每批結束看過回報才放下一批。
- 只跑指名的單位加 `"only": [...]`。要重看別張票的單位時，`tickets` 也要含那張票。
- 啟動後把 task ID、run ID、transcript 路徑、這個 session 因流程問題停下的次數寫進 `workspace/rewrite_run/t<票號>_run.txt`。
- 第一批 agent 開跑後核對模型，應該只有 `claude-opus-5-6`：`grep -ohE '"model": ?"[^"]*"' <transcript 目錄>/*.jsonl | sort | uniq -c`。
- 合併數每滿 100 會自動跑里程碑（約 4 小時）。有差異時，從上一次里程碑之後合併的單位找起。

## 每批結束時

1. 看結果的 `stopped`、`problems`、`troubles`，並讀每位 agent 回傳 message 的開頭（transcript 的 `journal.jsonl`；不要讀全文，很佔 context）。值得留下的寫法寫進 `rebuild_info/src_conventions.md` 或對應的規格文件。
2. `python tools/rewrite_run/problems.py kb`（抄下知識庫範圍的回報，自己 commit）。
3. `python tools/rewrite_run/run_report.py <transcript 目錄> --out workspace/rewrite_run/report_t<票號>_b<批號>`。
4. 票的 Comments 只加一則短的：完成的單位數、耗用（agent 數、token、每單位平均、最高的幾個）、仍影響後續的事。經過寫在 commit 訊息與帳本。

因流程問題停下時，在第 4 步之前先處理問題（指令細節見 `problems.md`）：

1. 回報只是線索，自己依證據確認：重現、讀 transcript、比 bytes、讀 asm。
2. 從根本修正，先寫會失敗的測試；改了 src/ 就建置並過關卡；commit。
3. `problems.py add` → `fix --n N --commit C` → `affected --fix C`，逐一判斷已合併的單位要不要重看，要就 `revisit`。
4. 以 `problems.py report --role 編排者 --scope unit` 留說明給受影響或接手的單位。
5. 重跑 `plan.py` 後續跑；第三次則停在這裡。

不是流程問題的情形：

- 用量上限造成的失敗會被記成「放棄」，不記帳本，額度恢復後續跑。
- 同檔或同族的單位先合併，後面的被合併佇列以 `rerun` 交回，這是正常流程。
- 改寫者因缺規格或沒登記而送件被拒，或建置被 `BUILD.OUT` 的 `Error!` 擋下，由改寫者自己處理。
- `ghidra_align.py` 不加 `--only` 時，還沒改寫的函式會有差異，由各單位處理；`global-no-src` 與函式指標表的 `global-type` 是已知差異。

## 操作上的注意事項

- 建置、測試、`plan.py` 都用 `detached.py run`，以背景的 Bash 呼叫；結果看 log 末尾的 `exit=N`。指令不要自己再包 `cmd /c`（Git Bash 會把 `/c` 轉成路徑而卡住）。
- workflow 在跑時不要在主工作目錄改檔或 commit，也不要跑會清共用快取的測試（`test_merge_queue.py` 的 `Queue`）。測試執行途中不要改它讀的檔。
- 改寫者在 worktree 改 `tools/` 會被權限擋下：工具的缺陷由編排者在主線修。
- `tools/func_io` 與 `tools/timing` 的測試共用一個試做建置目錄，不能同時跑。需要 Ghidra 的工作也一件一件跑。
- 較久的測試（分鐘）：`test_timing.py` 46、`test_func_io.py` 40、`test_merge_queue.py` 31、`test_emu.py` 26、`test_code_compare.py` 12。
- 不要讓計數模擬器執行沒有真實輸入的函式：模擬會跑到程式碼之外，耗盡 Ghidra 的記憶體。Ghidra 出現 `Failed to execute on Swing thread: null` 時先查 `%APPDATA%\ghidra\ghidra_12.1.2_PUBLIC\application.log` 有沒有 `OutOfMemoryError`；有就依 CLAUDE.md 重啟。
- Ghidra 重啟後 MCP 工具可能斷開；連不上才請使用者輸入 `/mcp`。
- 以多組快照驗證工具的修正：只用一組會漏掉偶然成立的情形。
- Bash 的 stdout 是 cp950，中文輸出要寫到檔案再用 Read 看。工具寫出的 TSV 經 checkout 可能變成 CRLF，讀檔要能處理兩種換行。
- 輸出很大的 Ghidra 呼叫先限縮範圍。
- C: 剩不到 10 GB 時 `merge_queue.py worktree add` 會拒絕，每批前後看一次 `df -m /c`。

## 結案前

1. 逐項核對票的驗收條件；`problems.py check` 中屬於這張票的項目都清掉。
2. 對這張票的函式，`rollcall.py --overlap --transcribed`、`ghidra_align.py --only`、`english_check.py --only` 零差異，Ghidra 沒有 error bookmark。
3. 改過的工具重跑整套測試；文件中隨這張票過時的現況描述都改寫。
4. 以 `mattpocock-skills:code-review` 審查並處理。
5. 沒做完或沒驗證的事都有去處，票標成 `resolved`，Comments 濃縮成結論。
