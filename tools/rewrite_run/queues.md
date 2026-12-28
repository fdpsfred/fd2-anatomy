# worktree、合併佇列與 Ghidra 對齊佇列

## merge_queue.py

```
python tools/rewrite_run/merge_queue.py worktree add    --unit U [--mainline main] [--path DIR]
python tools/rewrite_run/merge_queue.py worktree remove --unit U [--mainline main] [--force]
python tools/rewrite_run/merge_queue.py worktree procs  --unit U [--path DIR]
python tools/rewrite_run/merge_queue.py submit --unit U [--mainline main] [--behavior-fix] [--static-only 函式=case|nocaller]...
                                               [--layer2-pending 函式=callee]... [--gates-rerun]
python tools/rewrite_run/merge_queue.py merge  --unit U [--mainline main] [--main-dir DIR] [--worktree DIR]
python tools/rewrite_run/merge_queue.py times  [--by unit|step]
python tools/rewrite_run/merge_queue.py done   [--main-dir DIR] [--mainline main]
python tools/rewrite_run/merge_queue.py attribution set --line "Key: value" [--line ...]
python tools/rewrite_run/merge_queue.py attribution show
```

`done` 列出已合併、而且沒有待重看要求的單位。

### worktree

- `add` 在主線最新的 commit 建立分支 `rewrite/<U>` 與 worktree（預設在 repo 旁的 `<repo>-wt/<U>`）。磁碟剩餘空間不到 10 GB 時拒絕。
- `remove` 收回 worktree 與分支；分支還沒合併時要加 `--force`，未合併的工作會消失。
- `procs` 列出命令列指到這個 worktree、還在執行的行程，有任何一個時結束碼 1。改寫者停止後，他啟動的建置可能還在跑並鎖住檔案，所以 rebase 之前與回傳之前都要確認結束碼 0；不是 0 就等它們自己結束，不要強制結束。

### submit

在 worktree 中執行，關卡都要已通過、改動都要已 commit。它建置、與所接的主線 commit 比對機器碼，寫出 `workspace/rewrite_run/submission.json`。拒絕時訊息會寫出原因與要補的東西，修正後 commit 再送。選項：

- `--behavior-fix`：這次有行為修正。
- `--static-only 函式=case|nocaller`：這個函式只做靜態 review，原因是案例集沒有走到改變的區塊（`case`）或原版沒有呼叫者（`nocaller`）。
- `--layer2-pending 函式=callee`：連帶受影響、屬於別的單位、模擬時要把 callee 換成替身的計算類函式，第 2 層留給它自己的單位（[`verification.md`](../../rebuild_info/verification.md#2-完整路徑的關卡)「完整路徑的關卡」第 4 點「待補第 2 層」）。
- `--gates-rerun`：合併佇列退回時要求的事已經做完；worktree 中有 `workspace/rewrite_run/returned.json` 時必須加。

單位改寫的手寫組語與時序敏感函式要有計數規格、計算類函式要有模擬規格，走快速通道也一樣，缺少時拒絕收件；可以改列「只做靜態 review」清單或待補的情形見 [`verification.md`](../../rebuild_info/verification.md#改到-code-或-data)「改到 code 或 data」。worktree 不能改 baseline（`tools/src_refine/data/` 的 `baseline_hash.txt`、`baseline_eq.json`），它只由合併佇列寫；所以 worktree 中的 `hash_check.py` 與 `eqcheck.py` 比的是所接的主線 commit。

### merge

在主工作目錄一次合併一個。送件必須是 worktree 現在的 HEAD，送件後又 commit 就要重新 `submit`。主線前進過時，先 rebase、重新建置與比對。最後一行是 `outcome <word>`，只有 `merged` 的結束碼是 0：

| outcome | 意思 | 處理 |
| --- | --- | --- |
| `merged` | 已快轉主線，涵蓋名單、「只做靜態 review」清單、「待補第 2 層」清單與 baseline 都已更新並 commit | 接著做 Ghidra 對齊 |
| `conflict` | rebase 有衝突，已取消這次 rebase，分支維持 rebase 之前的樣子 | 改寫者自己 rebase、解決衝突、重新建置後再送件 |
| `build` | rebase 之後建置或比對失敗 | 在已接上主線的分支修正後再送件 |
| `full_path` | rebase 之後受影響的函式變多 | 多出的函式走完整路徑，再以 `--gates-rerun` 送件；同時列出交集時，交集也要照下一列處理 |
| `rerun` | 主線同期改到與這個單位有交集的函式、資料、header 或資料物件紀錄（`rebuild_info/records/data/`） | 重跑「完整路徑的關卡」的第 3～6 點，再以 `--gates-rerun` 送件 |

後兩種的明細在 worktree 的 `workspace/rewrite_run/returned.json`。

沒有 `outcome` 而以錯誤結束時，不交回改寫者，由編排者處理。訊息是「fast-forwarded, but ...」「merged, but ...」，或 `cases.py merge-lists`、`golden_cov.py merge` 失敗時，主線已經快轉，排除原因後再執行一次同樣的 `merge`，它只補完剩下的步驟。

`tests/asm_align/functions.tsv`、`tests/timing/_index.md`、`tests/timing/snap/_index.md`、`tests/func_io/_index.md` 在 `.gitattributes` 設成兩邊新增的列都保留，不會因為各加一列而衝突。

合併 commit 的 trailer：`Rewrite-Unit` 是單位，`Rewrite-Base` 是送件時所接的主線 commit（改寫者跑關卡時的工具與文件版本），`Rewrite-Path` 是 `fast` 或 `full`。

### 「只做靜態 review」清單的核對

```
python tools/rewrite_run/static_only.py check [--out FILE]
python tools/rewrite_run/static_only.py add 函式=case|nocaller ...
python tools/rewrite_run/static_only.py drop 函式 ...
```

送件只列得出機器碼有改變的函式，走快速通道而沒有案例進入的函式不會自己上清單。里程碑重產區塊涵蓋名單之後執行 `check`，結束碼 0 才算對齊：

- `MISSING`：沒有案例進入、沒有第 2 層規格又不在清單上的函式，由讀過 asm 的人決定理由後 `add`。
- `COVERED`：理由是 `case`，但全部案例合起來已走完它的每個區塊，以 `drop` 移除。涵蓋名單的指紋與目前的區塊涵蓋率版不同的函式不判斷，在 `--out` 的檔中區塊數寫成 `?`。
- `UNKNOWN`：清單上有，但 src/ 沒有定義或沒有靜態 review 紀錄的名稱。

`--out` 寫出清單上每個函式的案例數、執行過的區塊數與其他證據（golden、第 2 層、計數、輸入輸出規格）。

### 署名

工具自己寫的 commit（合併、對齊、問題帳本）結尾的署名行，由啟動 workflow 的 session 在啟動前以 `attribution set` 設定，每個 `--line` 一行 git trailer。它存在共用快取，所有 worktree 共用，換 session 要重設。沒有設定時，會 commit 的指令在改動任何東西之前就拒絕。agent 自己下的 commit 不經這裡。

### times

依單位或步驟彙總兩條佇列、送件與等鎖的秒數。一次執行的整體耗時用 `run_report.py`（`workflow.md`）。

## ghidra_sync.py

```
python tools/rewrite_run/ghidra_sync.py apply  --unit U --members F1,F2 [--dry]
python tools/rewrite_run/ghidra_sync.py finish --unit U --members F1,F2 --n n --total N --summary 一行摘要
python tools/rewrite_run/ghidra_sync.py done
```

`done` 列出合併之後也已對齊、而且沒有待重看要求的單位。

單位合併之後在主工作目錄執行，需要 Ghidra 與 `plan.py` 的輸出（用來找出已對齊的單位有哪些成員），同一時間只有一個單位。先 `apply`，處理它列出的項目，再 `finish`。

### apply

依 src/ 寫入成員的簽章、呼叫慣例與 plate。先試跑，再於單一 transaction 寫入，任何一步失敗就整個回滾；不存檔。`--dry` 只試跑。每次都會先等 Ghidra 的自動分析閒置。輸出的意思：

| 輸出 | 意思與處理 |
| --- | --- |
| `LEFT` | 腳本寫不了的成員與原因，由對齊者以 MCP 處理。參數名稱與 Ghidra 的區域變數相同而被拒時，要讀 asm 判斷那個變數是不是以暫存器傳入的參數 |
| `PROBLEM` | 試跑被拒，什麼都沒有改（結束碼 2），或寫入失敗而已回滾（結束碼 1）；排除後再執行 |
| `CARRIED` | 屬於已對齊單位、src/ 後來又改到的函式，腳本一併寫入；剩下的差異也要處理 |
| `REQUEST` | 這個單位提出的請求紀錄（`rebuild_info/records/requests/`）中，有步驟寫著「由這個單位合併後的 Ghidra 對齊做」：打開那份紀錄逐項做完 |
| `REMINDER` | 成員的殘留提醒，沒有工具檢查，要逐則查 Ghidra 現況並處理 |
| `GLOBAL` | 這次合併改了宣告而 Ghidra 還沒跟上的型別或全域，由對齊者手動改。src/ 的全域改成區域陣列初值或字面值、而資料物件紀錄的「Ghidra 標籤」表把那個標籤處置為「對應」時，標籤照規定保留，不列出 |
| `left <種類> (rewriter)` | 剩下由對齊者處理的差異 |

結束碼 1 表示寫入失敗而已回滾，或寫入後仍留著該由腳本處理的差異。

Ghidra 的 enum 大小與 src/ 註明的整數寬度不同時，那個成員也會列在 `LEFT`：src/ 只把它標在這一種寬度上，而且 Ghidra 沒有別處以原大小使用它時，把 Ghidra 的 enum 改成這個大小再執行（[`src_conventions.md`](../../rebuild_info/src_conventions.md#列舉旗標與常數)「列舉、旗標與常數」）。

### finish

全部零差異才匯出快照、存檔並以 `Ghidra-Unit` trailer commit。`--n`、`--total` 是這個單位的序號與單位總數，和 `--summary` 一起寫進 commit 標題。它會拒絕並列出原因的情形：

- 成員、或這次合併帶來的型別與全域還有差異，或英文檢查有待處理的段落：在 Ghidra 處理完再執行。
- 已對齊單位的函式又落後：再執行一次 `apply`。
- 原本沒有差異的呼叫者因成員的新簽章出現差異：一併在 Ghidra 處理。
- 沒有這次合併的 `apply` 紀錄：先執行 `apply`。
- 有 error bookmark：修好並移除，這時還沒有存檔。
- 沒有設定署名（見上面「署名」）。

commit 只含 `ghidra_snapshot/`、`rebuild_info/records/ghidra/`、成員的 `rebuild_info/records/functions/<函式>.md` 與 `rebuild_info/records/exceptions/` 中有改動的檔；其他檔案的改動不會被帶進去。
