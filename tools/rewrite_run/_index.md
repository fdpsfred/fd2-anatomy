# rewrite_run — 第 3 階段的派工、worktree、合併佇列與 Ghidra 對齊佇列

第 3 階段（逐函式改寫）以 workflow 派工：每個處理單位（第 1 階段的單位：一個函式，或遞迴圈、帶框架被進入的片段與其進入者、ANI 解碼一組）由一個改寫者在自己的 git worktree 改寫、過關卡、送件；合併佇列一次合併一個回主線；合併後由 Ghidra 對齊佇列一次一個把 src/ 的決定寫進 Ghidra。一個單位兩條佇列都通過才算完成。這裡的工具排出單位與工作包、管理 worktree、執行兩條佇列的機械步驟、轉錄改名與記錄耗時；不改寫、不判斷任何寫法。關卡本身見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

| 檔案 | 內容 |
| --- | --- |
| `plan.py` | 每次啟動 workflow 前執行：單位清單與所屬的票、每個單位的工作包、沒有分派出去的項目，寫出 workflow 載入的資料檔 |
| `rewrite.wf.js` | 第 3 階段的 workflow：改寫者同時 `concurrency` 個；合併佇列、Ghidra 對齊佇列（含詞彙補充請求的審核）各一次一個；里程碑；Ghidra 卡死時等 Ghidra 對齊佇列的單位做完再重啟；`dry` 測試模式 |
| `merge_queue.py` | worktree 的建立與收回、改寫者的送件（`submit`）、合併佇列（`merge`）、耗時彙總（`times`）、已合併的單位（`done`） |
| `ghidra_sync.py`、`GhidraSync.java` | Ghidra 對齊佇列：`apply` 依 src/ 在單一 transaction 內寫入簽章、呼叫慣例與 plate（失敗整個回滾）；`finish` 零差異才存檔、匯出快照、commit；`done` |
| `rename.py` | 詞彙補充請求通過後的改名轉錄：src/、tests/、紀錄、兩份以函式名為鍵的名單與 Ghidra |
| `run_report.py` | 一次 workflow 執行之後：從它的 transcript 算出每個 agent 與每個單位的 token、工作時間與各種等待時間 |
| `rewrite_common.py` | 共用：git、作業系統檔案鎖、trailer、耗時紀錄 |
| `test_plan.py`、`test_merge_queue.py`、`test_ghidra_sync.py`、`test_rename.py`、`test_rewrite_wf.py`、`test_run_report.py` | 測試（見「測試」） |

## plan.py

```
python tools/rewrite_run/plan.py [--out DIR]
```

需要 Ghidra 開著 FD2.LE（約 8 分鐘）。清空 `workspace/rewrite_run/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄）後：

- **單位**：執行 `tools/classify_run/plan.py`（以詞彙設計之後的點名方式 `--overlap --transcribed`，再以第 1 階段的共用尾段併組跑 `tools/worklist/`）到 `stage1/`；單位、成員、callee 單位（`deps`）與層級就是第 1 階段的。
- **票**：讀每個成員的 `rebuild_info/records/functions/<函式>.md`，三節「手寫組語函式」「時序敏感」「計算類函式」唯一的一項以「是：」或「否：」開頭（不是就停下）。有手寫組語成員的單位屬於第 63 張；其餘有時序敏感成員的屬於第 64 張；剩下的屬於第 36 張；有計算類成員的另標記。只讀判斷者的紀錄，不重新判斷。
- **工作包** `packages/<單位>.md`，改寫者自己讀，編排者不經手：
  - 成員與三種判斷；
  - `.scratch/src-ghidra-refine-run/phase1_followups.tsv` 中 `tickets` 含 36 的後續事項：分給 `unit` 欄的單位，以及文中寫出成員函式名的每個單位；依點名的成員排列，同一個函式的列在一起；
  - `.scratch/src-ghidra-refine-run/phase3_reminders.tsv`（`n func addr section text`，第 36 張「殘留提醒」的每一處，`func` 是判斷者指定處理它的函式）中 `func` 是成員的列；
  - 成員的逐筆歸類 `note` 與函式層級判斷中提到 `src/` 的每一筆；
  - `tools/proper_noun_occurrences/` 在 src/ 與 Ghidra 的出現位置中，屬於成員的（範圍同 `english_check.py --only`）；
  - `rebuild_info/records/data/` 中認領成員逐筆歸類 key、或「## 交出的事項」寫出成員函式名的設計紀錄。
- `unassigned.tsv`（`source n why`）：沒有進任何工作包的後續事項與殘留提醒；有任何一列時印出並以 exit 1 結束。
- `units.wf.js`：回傳 `{total, packages, merged, aligned, units}` 的 workflow 資料檔；`units` 每列 `n unit level members deps ticket compute`；`merged`、`aligned` 是 HEAD 歷史中帶 `Rewrite-Unit`、`Ghidra-Unit` trailer 的單位。

## rewrite.wf.js

以 Workflow 執行，參數 `{"plan": "<repo>/workspace/rewrite_run/plan/units.wf.js", "tickets": [36, 63, 64], "concurrency": 4, "milestone": 100}`（`plan` 給絕對路徑；`limit` 限制這次派出的單位數、`only` 只做指名的單位）。中斷後續跑同樣先重跑 `plan.py` 再啟動：已合併又已對齊的單位跳過，已合併而沒有對齊的直接排進 Ghidra 對齊佇列，worktree 中做到一半的單位由下一位改寫者接續。

- **改寫者**（同時最多 `concurrency` 個，預設 4；DOSBox-X 的同時數另由 `tools/dosbox_slots/` 管）：在 `merge_queue.py worktree add` 建立的 worktree 依工作包與關卡做完，`merge_queue.py submit` 後回報 `submitted`。只用唯讀的 Ghidra 呼叫；需要新詞彙時把請求全文放在回傳的 `request` 並停下（`request`），這個單位暫停、讓出名額，審核完再派一位改寫者接續。派工依層級由葉往根，但 caller 不等 callee 合併。
- **合併佇列**（一次一個，不等 Ghidra 對齊佇列）：一個 agent 執行 `merge_queue.py merge`。`merged` 的單位排進 Ghidra 對齊佇列；`conflict`、`build`、`full_path`、`rerun` 交回改寫者（附原因），改寫者在已接上主線的分支處理後再送件。
- **Ghidra 對齊佇列**（一次一個，依合併順序；詞彙補充請求的審核也排在這裡，因為通過時要改 Ghidra）：改寫者執行 `ghidra_sync.py apply`、處理腳本做不到的項目、`ghidra_sync.py finish`、`merge_queue.py worktree remove`。審核者把請求寫成 `rebuild_info/records/requests/` 的紀錄、獨立讀 asm 審核，通過時在主線改 header 並以 `rename.py` 轉錄、存檔匯出快照並 commit；意義被推翻時回傳要重看的單位並給使用者摘要：已完成的單位排回改寫（附翻案說明，重新走關卡與兩條佇列），還沒送件的單位在下一次派工時收到翻案說明。每個請求派一位新的審核者；請求紀錄由審核者寫進 `rebuild_info/records/requests/`，佇列本身在 workflow 中依提出順序排列。工作包列出成員中 src/ 沒有定義的函式。
- **里程碑**：合併數到達 `milestone` 的倍數（`0` 不跑）時不再派新的單位，等進行中的單位送件、兩條佇列清空後派一個 agent 依 `verification.md`「里程碑」執行，通過才繼續；下一個里程碑依當時的合併數算。
- **Ghidra 卡死**：任何 agent 回報 `ghidra_down` 時，先等 Ghidra 對齊佇列中的單位做完，再由一個 agent 檢查、確實不能服務才依 CLAUDE.md 重啟；同時的回報只重啟一次，重啟失敗就停下。
- **回傳**：每個單位一行（完成時含 commit 與各階段的牆鐘秒數）、放棄的單位與原因、是否停下；agent 只回傳摘要（狀態、commit、工作與等待秒數），細節寫在紀錄與報告。
- `dry`：不派 agent，假的改寫者、合併、對齊、審核、里程碑與重啟依參數回答（`request`、`conflict`、`rerun`、`full_path`、`ghidra_down`、`align_down` 第一次如此、`fail` 永遠失敗、`slow_ghidra` 對齊特別慢、`overturn` 為 `{提出者: [要重看的單位]}`）；結果另列同時改寫、合併、對齊的最大數、合併時有單位在對齊的次數、重啟次數與重啟時仍在對齊的數目、被翻案重看的單位、里程碑的次數、位置與當時仍在改寫的數目、被重派的呼叫。
- 耗時：Workflow 的 runtime 拒絕讀時鐘或取亂數的腳本（續跑時要重放），所以腳本本身不計時，結果的 `times` 只有 agent 自報的工作與等待秒數。牆鐘、token 與各種等待在執行之後以 `run_report.py` 從 transcript 算出；它依 agent 的 label 認出角色與單位，label 一律是 `<角色> [n/N ]<單位>`（腳本的 `LABEL`），改 label 時兩邊一起改。合併佇列與 Ghidra 對齊佇列每一步的秒數在 `merge_queue.py times`。

## merge_queue.py

```
python tools/rewrite_run/merge_queue.py worktree add    --unit U [--mainline main] [--path DIR]
python tools/rewrite_run/merge_queue.py worktree remove --unit U [--force]
python tools/rewrite_run/merge_queue.py submit --unit U [--behavior-fix] [--static-only 函式=case|nocaller]...
python tools/rewrite_run/merge_queue.py merge  --unit U [--mainline main] [--main-dir DIR] [--worktree DIR]
python tools/rewrite_run/merge_queue.py times  [--by unit|step]
python tools/rewrite_run/merge_queue.py done
```

- **worktree**：`add` 在主線最新的 commit 建立分支 `rewrite/<U>` 與 worktree（預設 repo 旁的 `<repo>-wt/<U>`）。遊戲檔與改寫前的建置由 `tools/shared_cache/` 取得，worktree 中不需要。`remove` 收回 worktree 與分支；分支還沒合併進主線時要 `--force`。
- **submit**（在 worktree 中、改寫者的關卡都通過、全部 commit 之後）：工作目錄在 `workspace/` 以外有改動、HEAD 就是所接的主線 commit（沒有任何 commit），或單位的 commit 改了 baseline（`tools/src_refine/data/baseline_hash.txt`、`baseline_eq.json`，由合併佇列寫）時拒絕。建置這個 checkout（含組語逐條比對），以 `tools/code_compare/` 比較所接的主線 commit 與這次的建置，寫出 `workspace/rewrite_run/submission.json`：HEAD、所接的主線 commit、比對結果與受影響的函式、改到的 header 與資料物件紀錄、是否行為修正、「只做靜態 review」的函式與理由（`case`：案例集沒有走到；`nocaller`：原版沒有呼叫者）。
- **merge**（一次一個，主工作目錄的 `workspace/rewrite_run/merge.lock`）：送件必須是 worktree 現在的 HEAD。主線沒有前進就直接快轉。Ghidra 對齊佇列會在合併重新建置的期間 commit 到主線，所以快轉在 `commit.lock` 內進行，並在鎖內再看一次主線：期間只多了 Ghidra 對齊佇列寫的路徑（`rewrite_common.align_commit_paths`：快照、`records/ghidra/`、函式層級判斷，都不是建置的輸入）就把分支直接接上去再快轉，不重新建置；還有其他改動就放開鎖、從下述的 rebase 重來。主線前進了：把分支 rebase 到主線最新的 commit，重新建置與比對，並比較送件時所接的 commit 與主線最新的 commit（主線同期的改動）。結果印成最後一行 `outcome <word>`，只有 `merged` 結束碼 0：
  - `conflict`：rebase 停下，已放棄 rebase，分支維持送件時的樣子；
  - `build`：rebase 後建置或比對失敗；
  - `full_path`：rebase 後的受影響函式比送件時多：多出的函式走完整路徑（分支留在 rebase 之後），再送件；同時有下一項的交集時一併列出；
  - `rerun`：主線同期改到的函式、資料區段、header 或資料物件紀錄與這個單位的有交集：在已接上的分支重跑關卡第 2 項的 3～6，再送件；
  - 這兩種都在 worktree 寫下 `workspace/rewrite_run/returned.json`（要走完整路徑的函式、交集的函式、資料區段與 header）；它在的時候 `submit` 要加 `--gates-rerun`（改寫者表明要求的事已做完）才收件，送件紀錄保留它的內容，收件後刪除；
  - `merged`：快轉主線；把 worktree 的區塊涵蓋結果（`tools/wgd/cases.py merge-lists`）與 golden 結果（`tools/fd2_play/golden_cov.py merge`）寫進主線的名單，「只做靜態 review」的函式寫進 `rebuild_info/records/review/static_only.tsv`（`func reason unit`，同一個函式的列以最新一次為準），合併後的建置與 baseline 不同時把 baseline 改成它（`tools/src_refine/data/baseline_hash.txt` 第一行與 `eqcheck.py --gen` 的 `baseline_eq.json`；檔內其他註記保留，合併佇列只改寫自己那一行「`# 合併佇列寫入：`」，記最後一次合併的單位；建置用快轉時送件的那一份，先以送件記下的 sha256 確認，rebase 時用重新建置的那一份），以 `Rewrite-Unit: <U>` trailer commit；主線建置存進共用快取並清掉舊的（`shared_cache.py mainline-build HEAD`、`prune`），快取中的建置必須等於剛寫的 baseline，失敗時合併已完成但以錯誤結束，佇列停下。baseline 只由合併佇列更新，worktree 不改：所以 worktree 中的 `hash_check.py` 與 `eqcheck.py` 比的就是它所接的主線 commit 的建置，平行的單位也不會在 baseline 上衝突。快轉後中斷時再執行一次只補寫名單、baseline（重新建置）與 commit；已合併的單位再執行一次只確認主線建置已在快取。
- **耗時**：兩條佇列的每一步、送件的建置與比對、每個鎖的等待都記在共用快取的 `rewrite_run/times.tsv`（`time unit step kind seconds detail`，`kind` 是 `work` 或 `wait`；環境變數 `FD2_REWRITE_TIMES` 可改位置，測試用）。`times` 依單位或步驟彙總筆數與秒數。DOSBox-X 名額的等待另由 `tools/dosbox_slots/` 記錄。

## ghidra_sync.py

```
python tools/rewrite_run/ghidra_sync.py apply  --unit U --members F1,F2 [--dry]
python tools/rewrite_run/ghidra_sync.py finish --unit U --members F1,F2 --n n --total N --summary 一行摘要
python tools/rewrite_run/ghidra_sync.py done
```

在主工作目錄、單位合併之後執行，需要 Ghidra 開著 FD2.LE；同一時間只有一個單位（`workspace/rewrite_run/ghidra.lock`）。

- **apply**：以 `tools/ghidra_align/` 的 src/ 解析，為每個成員算出操作：呼叫慣例（定義或原型上的關鍵字，沒有就依建置旗標）、回傳型別、參數的數量名稱與型別（`/* enum X */` 的整數套大小相同的 enum X）、可變參數、plate（等於 src/ 標頭，`tools/ghidra_align/_index.md` 接受的兩種寫法中不帶呼叫者清單的那一種）。表達不了的成員列成 `LEFT`，交改寫者：沒有 src/ 定義、多份定義的原型不同或標頭不是正好一份、`#pragma aux` 不只宣告 `modify`、呼叫慣例關鍵字互相矛盾、型別是陣列、寫在參數上的函式指標或解不出的型別、參數沒有名稱。`GhidraSync.java` 先試跑（一律回滾）並列出每個變更與問題，有問題就什麼都不改（exit 2）；否則在單一 transaction 內真正寫入，任何一步失敗整個回滾（exit 1）。Ghidra 中使用 custom variable storage 的函式不改，列為問題。不存檔。最後以 `ghidra_align.py --only` 列出剩下的差異與各屬於腳本或改寫者，腳本寫過的函式還留著腳本的差異種類時 exit 1（腳本的種類：`cc`、`varargs`、`return-type`、`return-undefined`、`param-count`、`param-name`、`param-type`、`param-auto-name`、`param-undefined`、`plate`）。
- **finish**：`ghidra_align.py --only` 有任何差異或紀錄錯誤、`english_check.py --only` 有待處理就拒絕；否則以 `tools/ghidra_snapshot/` 匯出快照，有 error bookmark 就在存檔前拒絕，再存檔 FD2.LE、把快照放進 `ghidra_snapshot/`，然後把 `ghidra_snapshot/`、`rebuild_info/records/ghidra/` 與成員的 `functions/<函式>.md`（改寫者寫回的痕跡候選）以 `Ghidra-Unit: <U>` trailer commit（主工作目錄的 `workspace/rewrite_run/commit.lock`，與合併佇列的 commit 互斥）。已對齊的單位再執行一次不做任何事。

`GhidraSync.java` 的操作清單、三種模式（`trial`、`apply`、`probe`：寫入後在同一個 transaction 中執行 `tools/ghidra_align/AlignFacts.java` 收集事實再整個回滾，給測試用）與結果檔的格式寫在 script 開頭。Ghidra 只能從已登記的腳本資料夾載入被呼叫的腳本，所以 `probe` 之前先把這個 checkout 的 `AlignFacts.java` 放到使用者腳本資料夾（Ghidra MCP 執行任何腳本前也是這樣複製）。

## rename.py

```
python tools/rewrite_run/rename.py 舊名 新名 [--repo DIR] [--ghidra apply|skip|probe] [--probe-out DIR]
```

審核者在詞彙補充請求通過、改完 header 與資料物件紀錄的定義之後執行，只把一個識別字整個換成另一個，不判斷任何意義：

- 文字：`src/`、`tests/`（兩份名單除外）、`rebuild_info/records/` 中的每個文字檔，以完整識別字取代；以函式名為檔名的紀錄（`classify/`、`functions/`、`review/`、`emulation/`）一併改名（`git mv`）。
- 名單：`tests/play/functions/` 與 `tests/wgd/blocks/` 有這個名稱時，以 `golden_cov.py rename` 與 `cases.py rename` 改寫。
- Ghidra（`GhidraSync.java` 的 `rename`，單一 transaction）：名為舊名的每個符號（函式、標籤），`/fd2` 下名為舊名的型別、struct 與 union 欄位、enum 成員。先試跑，Ghidra 沒有任何東西叫舊名就在改任何檔案之前拒絕。`skip` 不動 Ghidra；`probe` 寫入後收集 `AlignFacts.java` 的事實再整個回滾（測試用）。不存檔：存檔與匯出快照由審核者在 Ghidra 對齊佇列的時段內做。
- 碰 Ghidra 時在 Ghidra 對齊佇列的鎖（`workspace/rewrite_run/ghidra.lock`）內進行。
- 新名已出現在上述任何檔案（含兩份名單）、或改名的目標檔已存在就拒絕（exit 2），什麼都不改；檔案改完之後的步驟失敗時 exit 1，訊息說明要還原什麼。改完之後的 `transcribe.py`、`renames.py` 與點名照 `tools/data_design/_index.md` 執行。

## 測試

```
python tools/rewrite_run/test_rewrite_wf.py
python tools/rewrite_run/test_merge_queue.py [-k Unit|Queue]
python tools/rewrite_run/test_ghidra_sync.py [-k Ops|Live]
python tools/rewrite_run/test_rename.py [-k Text|Live]
python tools/rewrite_run/test_plan.py
```

輸出都寫到 `workspace/rewrite_run/test/`，每次先清空。需要 DOSBox-X、Watcom 或 Ghidra 的測試以 WMI 開獨立的 process 執行。

- `test_rewrite_wf.py`（V8，不需要其他東西）：全部單位完成、同時改寫不超過 `concurrency`、合併與對齊各最多一個；Ghidra 對齊很慢時合併照常進行；提出請求的單位暫停期間其他單位照常合併、審核後同一單位再派一次、暫停不占名額也不超過上限；`conflict`、`rerun`、`full_path` 各交回改寫者一次後合併；里程碑在合併數到達倍數時停下、當時沒有單位在改寫、之後繼續；續跑時已完成的單位不再派、已合併沒有對齊的只做對齊；改寫者與對齊者回報 Ghidra 卡死時，重啟都在沒有單位對齊時進行、卡住的對齊重派一次；審核翻案讓已完成的單位再改寫、合併、對齊一次，不是這次單位的名稱被略過；每個單位都記到各階段與兩條佇列的等待時間，提出請求的單位另有等審核的時間；永遠失敗的單位重派一次後放棄；`tickets`、`only`、`limit` 的篩選。
- `test_merge_queue.py`：`Unit` 為 baseline 註記的改寫（真實的 `baseline_hash.txt` 換掉雜湊後其餘註記逐行不變，合併佇列的註記行只有一行、記最後一次合併）、「只做靜態 review」清單的寫入（兩個單位互不覆蓋、同一函式以最新為準）、header 與資料物件紀錄的判定、資料區段名稱、耗時紀錄的寫入、拒絕與彙總。`Queue` 在不進 main 的實驗主線分支（暫存的 worktree）上以四個暫存的單位 worktree 實際建置：第一個直接快轉、再合併一次不做任何事；第二個 rebase 到第一個之後、沒有交集而合併，兩個單位的區塊涵蓋名單與靜態 review 清單都留著、行為修正寫進訊息；這兩次合併的 commit 各帶自己建置的 baseline（`baseline_hash.txt` 第一個字等於共用快取另行建置該 commit 的 sha256、與合併前不同，`baseline_eq.json` 等於 `eqcheck` 對它算出的內容，主線 checkout 沒有留下未 commit 的改動）；第三個與第一個改同一個函式而回報 `rerun`、主線不動、舊送件失效、`returned.json` 列出交集的函式，不加 `--gates-rerun` 的重新送件被拒、加了才收件並記錄，之後合併；第四個改了第一個新讀取的資料、又改了第二個改過的函式，回報 `full_path` 並一併列出交集；每一步的耗時都記錄、可依單位彙總；送件在沒有 commit、有未 commit 的改動、理由或函式名不合法、單位自己改了 baseline 時拒絕；空的 commit 路徑清單被拒。
- `test_ghidra_sync.py`：`Ops` 在自建的小 src/ 上驗證操作與表達不了的每種情形、型別描述的轉換與可否建立，以及真實 src/ 的 plate 等於標頭。`Live` 對執行中的 Ghidra：`probe` 寫入一個函式後，同一個 transaction 中收集的事實以 `ghidra_align` 比對，腳本的差異種類全部消失、剩下的差異原本就有、參數名與 src/ 相同，之後即時重收的事實與寫入前相同；最後一步故意失敗時整個回滾（再試跑仍是同樣的變更）；不存在的函式、型別、名稱與未知的操作都列為問題。測試前後匯出的快照逐 byte 相同。
- `test_rename.py`：`Text` 在自建的小 tree 上驗證完整識別字取代、紀錄檔改名、名單不在文字取代範圍、各種拒絕都不改任何檔。`Live` 在 HEAD 的暫存 worktree 中改名一個紀錄有寫到、不是重疊對象（點名時 Ghidra 仍是舊名）的 `data_fd2_` 全域（Ghidra 以 `probe` 回滾）：舊名在 src/ 與紀錄中零殘留、建置的機器碼與 HEAD 相同、worktree 的點名（`--overlap --transcribed`）通過、`ghidra_align` 在 probe 的事實與 worktree 的 src/ 上得到的差異（換成新名後）與即時事實加 HEAD 的 src/ 完全相同；另一個 worktree 中改名一個函式（不動 Ghidra）：紀錄檔改名、golden 與區塊涵蓋名單改用新名、`golden_cov.py select` 以新名找得到原本的場景。測試前後的快照逐 byte 相同。
- `test_plan.py`（約 8 分鐘）：單位與成員等於第 1 階段 git 歷史中每個 `Classify-Unit` 第一次 commit 放進的紀錄檔（沒有檔案的 commit 依訊息的函式數為 1 時就是單位本身，每個單位都核對函式數）；票與計算類標記等於另一套逐行讀法的結果，三張票互不重疊、合起來是全部單位，成員正好是每個有函式層級判斷的函式各一次；第 36 張的每一則後續事項與每一列殘留提醒正好出現在依封閉事實該有的工作包、`unassigned.tsv` 是空的；src/ 沒有定義的成員（以另一套正規式掃描）正好列在工作包中；注入不屬於任何成員的提醒與不點名任何成員的後續事項時被列為未分派；資料檔的格式。
