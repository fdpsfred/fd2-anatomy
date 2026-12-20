# rewrite_run — 第 3 階段的派工、worktree、合併佇列與 Ghidra 對齊佇列

第 3 階段（逐函式改寫）以 workflow 派工：每個處理單位（第 1 階段的單位：一個函式，或遞迴圈、帶框架被進入的片段與其進入者、ANI 解碼一組；另外，經暫存器共用狀態的一組手寫組語函式併成一個單位）由一個改寫者在自己的 git worktree 改寫、過關卡、送件；合併佇列一次合併一個回主線；合併後由 Ghidra 對齊佇列一次一個把 src/ 的決定寫進 Ghidra。一個單位兩條佇列都通過才算完成。這裡的工具排出單位與工作包、管理 worktree、執行兩條佇列的機械步驟、轉錄改名與記錄耗時；不改寫、不判斷任何寫法。關卡本身見 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」。

| 檔案 | 內容 |
| --- | --- |
| `plan.py` | 每次啟動 workflow 前執行：單位清單與所屬的票、每個單位的工作包（含要重看的問題與先前的回報）、沒有分派出去的項目，寫出 workflow 載入的資料檔 |
| `census.py` | 開跑前的普查：不派 agent，對每個單位試跑 Ghidra 對齊的腳本步驟（回滾）並查兩份涵蓋名單，列出每個單位會遇到什麼 |
| `rewrite.wf.js` | 第 3 階段的 workflow：改寫者同時 `concurrency` 個；合併佇列、Ghidra 對齊佇列（含詞彙補充請求的審核）各一次一個；里程碑；Ghidra 卡死時等 Ghidra 對齊佇列的單位做完再重啟；agent 回報流程問題或有單位被放棄時停止派工；重看已完成的單位；`dry` 測試模式 |
| `merge_queue.py` | worktree 的建立與收回、改寫者的送件（`submit`）、合併佇列（`merge`）、耗時彙總（`times`）、已合併的單位（`done`） |
| `ghidra_sync.py`、`GhidraSync.java` | Ghidra 對齊佇列：`apply` 依 src/ 在單一 transaction 內寫入簽章、呼叫慣例與 plate（失敗整個回滾）；`finish` 零差異才存檔、匯出快照、commit；`done` |
| `rename.py` | 詞彙補充請求通過後的改名轉錄：src/、tests/、紀錄、兩份以函式名為鍵的名單與 Ghidra，並記進改名紀錄 |
| `rename_log.py` | 改名紀錄：執行期間由請求改掉的名稱，單位名稱、worktree 的結果與點名依它對應；退出紀錄：不再是遊戲函式的單位（見「改名紀錄」） |
| `problems.py` | 流程問題：agent 的回報、問題帳本、列出每個已合併單位當時所接的主線 commit、要求重看已完成的單位、記錄重看後不需要改動 |
| `run_report.py` | 一次 workflow 執行之後：從它的 transcript 算出每個 agent 與每個單位的 token、工作時間與各種等待時間 |
| `detached.py` | 以獨立的 process（不是呼叫者的子行程）執行一個指令並等它結束：輸出寫進 log、結尾一行 `exit=<結束碼>`，改寫者用它執行建置與關卡 |
| `rewrite_common.py` | 共用：git、作業系統檔案鎖、trailer 與「已合併／已對齊」的判定、耗時紀錄 |
| `test_detached.py`、`test_plan.py`、`test_merge_queue.py`、`test_ghidra_sync.py`、`test_rename.py`、`test_rewrite_wf.py`、`test_run_report.py`、`test_problems.py`、`test_census.py` | 測試（見「測試」） |

## plan.py

```
python tools/rewrite_run/plan.py [--out DIR]
```

需要 Ghidra 開著 FD2.LE（約 8 分鐘）。清空 `workspace/rewrite_run/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄）後：

- **單位**：執行 `tools/classify_run/plan.py`（以詞彙設計之後的點名方式 `--overlap --transcribed`，再以第 1 階段的共用尾段併組跑 `tools/worklist/`）到 `stage1/`；單位、成員、callee 單位（`deps`）與層級就是第 1 階段的，只有下一項的併組例外。
- **暫存器共用狀態的併組**：讀判斷者紀錄 `rebuild_info/records/register_state/functions.tsv`（格式與判準見 `rebuild_info/records/_index.md`），把同一組的函式當成 `tools/worklist/` 的一個 `--group`：這一組所在的第 1 階段單位併成一個單位，成員、`deps` 與層級由工作清單重新算出，名稱是成員中位址最低的函式。點名這份紀錄，任一項不符就停下：欄名；每列的函式是遊戲函式而且只有一列；`group` 是標籤或 `-`；依據的每個位址是指令起點、範圍遞增；判斷者不是 `script`；`note` 不是空的；每一組至少兩個函式；第 63 張每個單位的每個成員正好一列、其他函式沒有列；每一組落在同一個單位。只讀紀錄，不判斷哪些函式是一組。已合併的第 63 張單位中，有手寫組語成員還不是組語版（`tests/asm_align/functions.tsv` 沒有它的 `asm` 列）時也停下：那是紀錄新增一組之後，名稱與先前較小的單位相同的單位，要先以 `problems.py revisit` 要求它重看，否則會被當成已完成而跳過。
- **手寫組語的族**：判斷者依 asm 的結構把第 63 張的單位分族，每族先完整做一個單位，再把注意事項交給同族的單位。兩份清單在 `.scratch/src-ghidra-refine-run/`：`phase3_asm_families.tsv`（`unit family`，第 63 張每個單位正好一列）與 `phase3_asm_family_notes.tsv`（`family text`，每列是一族的一則注意事項，一族可以有多列或沒有）；編排者在每族第一個單位做完、或改寫者回報新的困難時加列，重跑 `plan.py` 後進工作包。點名：欄名；每個第 63 張的單位正好一列、其他名稱沒有列；族是標籤；每則注意事項的族有單位、內容不是空的。任一項不符就停下。只讀清單，不判斷哪個單位屬於哪一族。
- **票**：讀每個成員的 `rebuild_info/records/functions/<函式>.md`，三節「手寫組語函式」「時序敏感」「計算類函式」唯一的一項以「是：」或「否：」開頭（不是就停下）。有手寫組語成員的單位屬於第 63 張；其餘有時序敏感成員的屬於第 64 張；剩下的屬於第 36 張；有計算類成員的另標記。只讀判斷者的紀錄，不重新判斷。
- **工作包** `packages/<單位>.md`，改寫者自己讀，編排者不經手：
  - 成員與三種判斷；
  - 第 63 張的單位：每個成員在暫存器共用狀態紀錄中的那一列（組、理由與依據）；
  - 第 63 張的單位：它的族、同族的其他單位（已合併的標出，是寫法的例子）與這一族的注意事項（見下一項）；
  - `.scratch/src-ghidra-refine-run/phase1_followups.tsv` 中 `tickets` 含 36 的後續事項：分給 `unit` 欄的單位，以及文中寫出成員函式名的每個單位；依點名的成員排列，同一個函式的列在一起；
  - `.scratch/src-ghidra-refine-run/phase3_reminders.tsv`（`n func addr section text`，第 36 張「殘留提醒」的每一處，`func` 是判斷者指定處理它的函式）中 `func` 是成員的列；
  - 成員的逐筆歸類 `note` 與函式層級判斷中提到 `src/` 的每一筆；
  - `tools/proper_noun_occurrences/` 在 src/ 與 Ghidra 的出現位置中，屬於成員的（範圍同 `english_check.py --only`）；
  - `rebuild_info/records/data/` 中認領成員逐筆歸類 key、或「## 交出的事項」寫出成員函式名的設計紀錄。
- `unassigned.tsv`（`source n why`）：沒有進任何工作包的後續事項與殘留提醒；有任何一列時印出並以 exit 1 結束。
- 工作包另有兩節，有內容時才出現：「要重看的問題」是問題帳本中要這個單位重看的每一則（見 `problems.py`）；「先前的回報」是先前處理這個單位的 agent 以 `problems.py report` 留下的問題，中斷或被放棄後接手的改寫者由此得知前情。
- `units.wf.js`：回傳 `{total, packages, merged, aligned, revisit, units}` 的 workflow 資料檔；`units` 每列 `n unit level members deps ticket compute`；`merged`、`aligned` 是已通過合併佇列、Ghidra 對齊佇列，而且之後沒有被要求重看的單位（「已完成的判定」），其中不是這次單位的名稱不列（以自己的名稱完成、而屬於某一組的函式：它所在的單位另算）；`revisit` 是單位 → 要它重看的帳本編號。

### 已完成的判定

一個單位是否已合併、已對齊，`plan.py`、`merge_queue.py`、`ghidra_sync.py` 都以 `rewrite_common.unit_states` 從主線歷史的 trailer 判定，沒有另外的狀態檔：

- 重看要求（`Revisit-Unit` 的 commit）在下列任一件之後才算處理過：之後有這個單位的 `Revisit-Verified`；或之後有這個單位的合併，而且那次合併的 `Rewrite-Base` 已包含這個要求。要求提出時已經送件、還在佇列中的那一份，或從還沒接上這個要求的 worktree 送出的那一份，合併了也不算處理過。
- 已合併：有合併的 commit，而且沒有還沒處理的重看要求。
- 已對齊：已合併，而且最新一次合併之後有 `Ghidra-Unit`。

所以要求重看之後，這個單位在兩條佇列都回到未完成，從接上要求的 worktree 再合併、再對齊一次（或記錄為不需要改動）才又算完成。

## rewrite.wf.js

以 Workflow 執行，參數 `{"plan": "<repo>/workspace/rewrite_run/plan/units.wf.js", "tickets": [36, 63, 64], "concurrency": 4, "milestone": 100}`（`plan` 給絕對路徑；`limit` 限制這次派出的單位數、`only` 只做指名的單位、`halt` 見「停止派工」；`model`、`effort` 指定每個 agent 的模型與思考強度，不寫就沿用啟動的 session）。啟動前先以 `merge_queue.py attribution set` 設定這次執行的署名（見「merge_queue.py」）。中斷後續跑同樣先重跑 `plan.py` 再啟動：已合併又已對齊的單位跳過，已合併而沒有對齊的直接排進 Ghidra 對齊佇列，worktree 中做到一半的單位由下一位改寫者接續。

- **改寫者**（第 63 張的單位另被告知先讀手寫組語兩份實作的規定與工作包「手寫組語的族」一節，規定的寫法做不到時回報 `process` 範圍的問題；同時最多 `concurrency` 個，預設 4；DOSBox-X 的同時數另由 `tools/dosbox_slots/` 管）：在 `merge_queue.py worktree add` 建立的 worktree 依工作包與關卡做完（關卡與工具的輸出、log 與暫存檔寫在這個 worktree 的 `workspace/`：平行的改寫者共用 session 的暫存目錄，同名的檔會互相覆寫），`merge_queue.py submit` 後回報 `submitted`。只用唯讀的 Ghidra 呼叫；需要新詞彙時把請求全文放在回傳的 `request` 並停下（`request`），這個單位暫停、讓出名額，審核完再派一位改寫者接續。工作量太大時改寫者可以中途停止（`partial`），由下一位接續；改寫者沒有送件就停下（`request`、`partial`、`failed`、`ghidra_down`）之前，把現況寫進 worktree 的 `workspace/rewrite_run/handoff.md`（已完成的事、試過而沒有用的寫法與結果、還沒做的事、可沿用的腳本），接手的改寫者先讀它；一個單位最多交接 6 次，成員多於 6 個的單位最多交接成員數那麼多次，再多就放棄。派工依層級由葉往根，但 caller 不等 callee 合併。
- **合併佇列**（一次一個，不等 Ghidra 對齊佇列）：一個 agent 執行 `merge_queue.py merge`。`merged` 的單位排進 Ghidra 對齊佇列；`conflict`、`build`、`full_path`、`rerun` 交回改寫者（附原因），改寫者在已接上主線的分支處理後再送件。
- **Ghidra 對齊佇列**（一次一個，依合併順序；詞彙補充請求的審核也排在這裡，因為通過時要改 Ghidra）：改寫者執行 `ghidra_sync.py apply`、處理腳本做不到的項目、`ghidra_sync.py finish`、`merge_queue.py worktree remove`。對齊只改 Ghidra、`rebuild_info/records/ghidra/` 與成員的函式層級判斷，不改 src/（合併佇列同時在主工作目錄建置，src/ 的改動一律經 worktree 與合併佇列）：src/ 要改才對得齊時回報 `process` 範圍的問題並失敗。審核者把請求寫成 `rebuild_info/records/requests/` 的紀錄、獨立讀 asm 審核，通過時在主線改 header 並以 `rename.py` 轉錄、存檔匯出快照並 commit。header 的改動不能單獨在主線建置過時（例如刪除一個在 src/ 仍有定義的函式原型：定義會被編成 C++ 名稱，建置失敗），header 與連帶的 src/ 改動要一起走關卡，所以審核者只寫請求紀錄並 commit、在紀錄中授權提出的單位在自己的 worktree 一併改 header；意義被推翻時，審核者搜尋 src/ 全部的標頭與註解、紀錄與知識庫中沿用舊說法的每一處（不只呼叫點與使用點），並依 asm 追這個值的去向、逐一讀過產生、傳遞、讀寫它的每個函式的紀錄（各份紀錄的叫法不同，用語搜不完），知識庫與不屬於任何函式的檔自己改正，屬於某個函式的歸它的單位；回傳這些單位（不論改寫、合併了沒有）並給使用者摘要，把翻案記進問題帳本、以 `problems.py revisit` 點名這些單位（這樣兩條佇列才讓已完成的再走一次，還沒改寫的工作包也帶得到，中斷後續跑也還在）：已完成的單位排回改寫（附翻案說明，重新走關卡與兩條佇列），已送件還在佇列中的單位走完佇列後排回改寫，還沒送件的單位在下一次派工時收到翻案說明。每個請求派一位新的審核者；請求紀錄由審核者寫進 `rebuild_info/records/requests/`，佇列本身在 workflow 中依提出順序排列。工作包列出成員中 src/ 沒有定義的函式。一個單位的對齊被放棄時，它的修改還留在 Ghidra、沒有存檔，下一次存檔與匯出快照（下一個單位的 `finish` 或審核）會把這些修改帶進自己的 commit；所以這次執行從此不再對齊、不再審核，也停止派工：排在後面的單位維持已合併（`stopped`），還沒審核的請求不審核、提出的單位同樣 `stopped`，下一次啟動先對齊被放棄的那個單位。
- **問題回報與停止派工**：每個 agent 遇到流程、工具、工作包、關卡文件或先前紀錄的問題（不是單位本身的工作）時，以 `problems.py report` 記下並放在回傳的 `problems`，範圍 `problem_scope` 是 `unit`（只關係這個單位）或 `process`（可能也影響其他單位）；問題擋住工作時回傳 `failed`，不繞過。知識庫中過時的說法另以 `problems.py report --scope kb` 記下，不放進回傳的 `problems`，不算問題（見「problems.py」）。下列任一件算一次「問題」：agent 回報 `process` 範圍的問題；單位在任何一步被放棄（改寫者重派後仍失敗、合併或對齊出錯）。`halt` 是 `strict`（預設）時第一次、`repeat` 時第二次就停止派工：不再派新的單位，進行中的改寫者做完手上這一次，已送件的照常合併與對齊，兩條佇列清空後結束，結果的 `stopped` 是原因、`problems` 是全部回報、`troubles` 是算進去的問題。停止時還沒送件的單位是 `stopped`（不是放棄）：worktree 保留，問題修正、重跑 `plan.py` 後由下一次啟動接續。
- **重看**：`plan.py` 的 `revisit` 中的單位照一般單位派工，改寫者的提示與工作包列出要它重看的問題；其中還沒合併過的單位照常改寫、一併處理這些問題、照常送件。已合併過的單位要改就改正、過關卡、送件，走兩條佇列；確認不需要改動就不送件、回傳 `verified`，由合併佇列的時段派一個 agent 執行 `problems.py verified` 留下紀錄並收回 worktree。不在 `revisit` 中的單位回傳 `verified` 視為沒有完成，重派。
- **里程碑**：合併數到達 `milestone` 的倍數（`0` 不跑）時不再派新的單位，等進行中的單位送件、兩條佇列清空後派一個 agent 依 `verification.md`「里程碑」執行，通過才繼續；下一個里程碑依當時的合併數算。
- **Ghidra 卡死**：任何 agent 回報 `ghidra_down` 時，先等 Ghidra 對齊佇列中的單位做完，再由一個 agent 檢查、確實不能服務才依 CLAUDE.md 重啟；同時的回報只重啟一次，重啟失敗就停下。
- **回傳**：每個單位一行（完成時含 commit 與各階段的牆鐘秒數）、放棄的單位與原因、是否停下與原因、agent 回報的問題；agent 只回傳摘要（狀態、commit、工作與等待秒數），細節寫在紀錄與報告。
- `dry`：不派 agent，假的改寫者、合併、對齊、審核、里程碑與重啟依參數回答（`request`、`conflict`、`rerun`、`full_path`、`ghidra_down`、`align_down` 第一次如此、`fail` 永遠失敗、`align_fail` 對齊永遠失敗、`slow_ghidra` 對齊特別慢、`overturn` 為 `{提出者: [要重看的單位]}`、`renames` 為 `{提出者: [「舊名 新名」]}`（審核者回傳的改名）、`verified` 重看後回答不需要改動、`process_problem` 送件時回報一個 `process` 範圍的問題、`partial` 為 `{單位: 前幾位改寫者中途停止}`）；結果另列同時改寫、合併、對齊的最大數、合併時有單位在對齊的次數、重啟次數與重啟時仍在對齊的數目、被翻案重看的單位、里程碑的次數、位置與當時仍在改寫的數目、被重派的呼叫。
- 耗時：Workflow 的 runtime 拒絕讀時鐘或取亂數的腳本（續跑時要重放），所以腳本本身不計時，結果的 `times` 只有 agent 自報的工作與等待秒數。牆鐘、token 與各種等待在執行之後以 `run_report.py` 從 transcript 算出；它依 agent 的 label 認出角色與單位，label 一律是 `<角色> [n/N ]<單位>`（腳本的 `LABEL`），改 label 時兩邊一起改。合併佇列與 Ghidra 對齊佇列每一步的秒數在 `merge_queue.py times`。Ghidra 腳本名額（`tools/ghidra_slot/`）的等待同樣依 checkout 計算，checkout 自己占著名額時不算，已算成 DOSBox-X 等待的時間不重複算；主工作目錄的等待依工具分給合併的 agent（建置關卡與機器碼比對的腳本）或 Ghidra 對齊佇列的 agent（其餘）。DOSBox-X 名額的等待依 checkout 計算：同一個 checkout 的平行工作同時等待只算一次，它自己占著名額時其餘工作的排隊算工作、不算等待（一個名額從取得算到同一個名額下一次被取得為止）。

## merge_queue.py

```
python tools/rewrite_run/merge_queue.py worktree add    --unit U [--mainline main] [--path DIR]
python tools/rewrite_run/merge_queue.py worktree remove --unit U [--force]
python tools/rewrite_run/merge_queue.py worktree procs  --unit U [--path DIR]
python tools/rewrite_run/merge_queue.py submit --unit U [--behavior-fix] [--static-only 函式=case|nocaller]...
                                               [--layer2-pending 函式=callee]... [--gates-rerun]
python tools/rewrite_run/merge_queue.py merge  --unit U [--mainline main] [--main-dir DIR] [--worktree DIR]
python tools/rewrite_run/merge_queue.py times  [--by unit|step]
python tools/rewrite_run/merge_queue.py done
python tools/rewrite_run/merge_queue.py attribution set --line "Key: value" [--line ...]
python tools/rewrite_run/merge_queue.py attribution show
```

- **worktree**：`add` 在主線最新的 commit 建立分支 `rewrite/<U>` 與 worktree（預設 repo 旁的 `<repo>-wt/<U>`）。遊戲檔與改寫前的建置由 `tools/shared_cache/` 取得，worktree 中不需要。repo 所在磁碟的剩餘空間不到 10 GB 時 `add` 拒絕（磁碟在執行中寫滿會讓所有單位的建置、git 與兩條佇列的紀錄同時失敗）。`remove` 收回 worktree 與分支；分支還沒合併進主線時要 `--force`。`procs` 列出命令列指到這個 worktree（或它底下的路徑）、還在執行的行程（發問的行程與它的上層行程除外），有任何一個時結束碼 1：改寫者以獨立 process 啟動的建置或測試會在他停止後繼續執行並鎖住檔案，接手的改寫者在 rebase 之前、每位改寫者在回傳之前都以它確認沒有行程。
- **submit**（在 worktree 中、改寫者的關卡都通過、全部 commit 之後）：工作目錄在 `workspace/` 以外有改動、HEAD 就是所接的主線 commit（沒有任何 commit），或單位的 commit 改了 baseline（`tools/src_refine/data/baseline_hash.txt`、`baseline_eq.json`，由合併佇列寫）時拒絕。單位改寫的函式（`rebuild_info/records/review/<函式>.md` 有改動的）中，函式層級判斷為手寫組語或時序敏感、而 `tests/timing/` 沒有任何計數規格以 `track` 追蹤它、也沒有以 `--static-only` 列出的，同樣在建置之前拒絕；單位改寫的函式在 src/ 有英文檢查（`tools/english_check/` 的 `--only`）的待處理段落時也拒絕（不是英文的文字、專有名詞不是對照表的寫法；Ghidra 那一邊的段落由 Ghidra 對齊佇列的 `finish` 檢查，主線改過名而這個 checkout 還沒接上的函式也留給它）；單位改寫的函式的原型與定義型別不同（含 `/* enum X */`）、或把 enum 標在與 src/ 別處不同寬度的整數上時也拒絕，沒有自己的標頭（以函式名稱開頭的註解；幾個函式共用一段註解時每個都沒有）或標頭不只一份時同樣拒絕（`tools/ghidra_align/ghidra_align.py --src-only --only`，不需要 Ghidra：Ghidra 的 enum 只有一種大小，plate 就是那一份標頭，這種函式合併之後對齊不了）（只是受影響而屬於別的單位的函式不查：資料區段位移或 callee 原型改變而連帶受影響的函式，計數要等它自己的單位改寫後才可能等於原版）：快速通道不跑執行期關卡，這種函式的計數會從來沒有和原版比過（`verification.md`「時序關卡不分路徑」）。建置這個 checkout（含組語逐條比對），以 `tools/code_compare/` 比較所接的主線 commit 與這次的建置，寫出 `workspace/rewrite_run/submission.json`：HEAD、所接的主線 commit、比對結果與受影響的函式、改到的 header 與資料物件紀錄、是否行為修正、「只做靜態 review」的函式與理由（`case`：案例集沒有走到；`nocaller`：原版沒有呼叫者）、登記「待補第 2 層」的函式。第 2 層的檢查在比對之後：`--layer2-pending 函式=callee` 登記連帶受影響、屬於別的單位、模擬要把 callee 換成替身的過場類計算類函式（`verification.md` 第 2 項第 4 點）；函式不是計算類（函式層級判斷）、已有 `rebuild_info/records/emulation/<函式>.md`、就是單位的名稱、或這次建置沒有影響到它時拒絕。受影響的計算類函式既沒有規格、沒有登記、也沒有以 `--static-only 函式=nocaller` 列出時同樣拒絕。單位改寫的計算類函式（靜態 review 對照紀錄有改動的）以同樣的條件在建置之前檢查，走快速通道也不例外（`verification.md`「第 2 層不分路徑」）。
- **merge**（一次一個，主工作目錄的 `workspace/rewrite_run/merge.lock`）：送件必須是 worktree 現在的 HEAD。主線沒有前進就直接快轉。Ghidra 對齊佇列會在合併重新建置的期間 commit 到主線，所以快轉在 `commit.lock` 內進行，並在鎖內再看一次主線：期間只多了 Ghidra 對齊佇列寫的路徑（`rewrite_common.align_commit_paths`：快照、`records/ghidra/`、函式層級判斷，都不是建置的輸入）就把分支直接接上去再快轉，不重新建置；還有其他改動就放開鎖、從下述的 rebase 重來。主線前進了：把分支 rebase 到主線最新的 commit，重新建置與比對，並比較送件時所接的 commit 與主線最新的 commit（主線同期的改動）。結果印成最後一行 `outcome <word>`，只有 `merged` 結束碼 0：
  - `conflict`：rebase 停在兩邊都改過的檔，已放棄 rebase，分支維持送件時的樣子；rebase 以其他方式失敗（git 寫不進去：磁碟滿、檔案被鎖）不是衝突，清掉它留下的狀態後合併以錯誤結束，不交回改寫者（每個單位各加一列的清單 `tests/asm_align/functions.tsv`、`tests/timing/_index.md`、`tests/timing/snap/_index.md`、`tests/func_io/_index.md` 在 `.gitattributes` 設成兩邊新增的列都保留，不因此衝突）；
  - `build`：rebase 後建置或比對失敗；
  - `full_path`：rebase 後的受影響函式比送件時多：多出的函式走完整路徑（分支留在 rebase 之後），再送件；同時有下一項的交集時一併列出；
  - `rerun`：主線同期改到的函式、資料區段、header 或資料物件紀錄與這個單位的有交集：在已接上的分支重跑關卡第 2 項的 3～6，再送件；
  - 這兩種都在 worktree 寫下 `workspace/rewrite_run/returned.json`（要走完整路徑的函式、交集的函式、資料區段與 header）；它在的時候 `submit` 要加 `--gates-rerun`（改寫者表明要求的事已做完）才收件，送件紀錄保留它的內容，收件後刪除；
  - `merged`：快轉主線；先把送件之後主線才記下的改名套到 worktree 的結果（見「改名紀錄」），再把 worktree 的區塊涵蓋結果（`tools/wgd/cases.py merge-lists`）與 golden 結果（`tools/fd2_play/golden_cov.py merge`）寫進主線的名單，「只做靜態 review」的函式寫進 `rebuild_info/records/review/static_only.tsv`（`func reason unit`，同一個函式的列以最新一次為準），送件登記的「待補第 2 層」函式寫進 `rebuild_info/records/emulation/layer2_pending.tsv`（`func stub unit`，已在清單上的函式維持原來那一列），同時把主線已有 `records/emulation/<函式>.md` 的函式從清單移除（規格由函式自己的單位寫出並跑過第 2 層），合併後的建置與 baseline 不同時把 baseline 改成它（`tools/src_refine/data/baseline_hash.txt` 第一行與 `eqcheck.py --gen` 的 `baseline_eq.json`；檔內其他註記保留，合併佇列只改寫自己那一行「`# 合併佇列寫入：`」，記最後一次合併的單位；建置用快轉時送件的那一份，先以送件記下的 sha256 確認，rebase 時用重新建置的那一份），以 `Rewrite-Unit: <U>` trailer commit，同一個 commit 另有 `Rewrite-Base`（送件時所接的主線 commit，也就是改寫者跑關卡時用的工具與關卡文件的版本）與 `Rewrite-Path`（`fast`：送件的機器碼比對全部相同而且不是行為修正；否則 `full`）；主線建置存進共用快取並清掉舊的（`shared_cache.py mainline-build HEAD`、`prune`），快取中的建置必須等於剛寫的 baseline，失敗時合併已完成但以錯誤結束，佇列停下。baseline 只由合併佇列更新，worktree 不改：所以 worktree 中的 `hash_check.py` 與 `eqcheck.py` 比的就是它所接的主線 commit 的建置，平行的單位也不會在 baseline 上衝突。快轉後中斷時再執行一次只補寫名單、baseline（重新建置）與 commit；已合併的單位再執行一次只確認主線建置已在快取。
- **署名**：工具自己寫的 commit（合併、Ghidra 對齊、問題帳本）結尾的署名行由啟動 workflow 的 session 在啟動前以 `attribution set` 設定（每個 `--line` 一行 git trailer，例如 `Co-Authored-By: ...` 與 session 連結），存在共用快取的 `rewrite_run/attribution.txt`，所有 worktree 讀同一份（環境變數 `FD2_REWRITE_ATTRIBUTION` 可改位置，測試用）。沒有設定時 `merge`、`ghidra_sync.py finish` 與 `problems.py` 會 commit 的指令在改動任何東西之前拒絕；不是 `Key: value` 的行、兩條佇列自己的 trailer 不能當署名。agent 自己下的 commit（改寫、審核）不經這裡。
- **耗時**：兩條佇列的每一步、送件的建置與比對、每個鎖的等待都記在共用快取的 `rewrite_run/times.tsv`（`time unit step kind seconds detail`，`kind` 是 `work` 或 `wait`；環境變數 `FD2_REWRITE_TIMES` 可改位置，測試用）。`times` 依單位或步驟彙總筆數與秒數。DOSBox-X 名額的等待另由 `tools/dosbox_slots/` 記錄，Ghidra 腳本名額的等待由 `tools/ghidra_slot/` 記錄。

## ghidra_sync.py

```
python tools/rewrite_run/ghidra_sync.py apply  --unit U --members F1,F2 [--dry]
python tools/rewrite_run/ghidra_sync.py finish --unit U --members F1,F2 --n n --total N --summary 一行摘要
python tools/rewrite_run/ghidra_sync.py done
```

在主工作目錄、單位合併之後執行，需要 Ghidra 開著 FD2.LE；同一時間只有一個單位（`workspace/rewrite_run/ghidra.lock`）。

- **apply**：以 `tools/ghidra_align/` 的 src/ 解析，為每個成員算出操作：呼叫慣例（定義或原型上的關鍵字，沒有就依建置旗標）、回傳型別、參數的數量名稱與型別（`/* enum X */` 的整數套大小相同的 enum X）、可變參數、plate（等於 src/ 標頭，`tools/ghidra_align/_index.md` 接受的兩種寫法中不帶呼叫者清單的那一種）。表達不了的成員列成 `LEFT`，交改寫者：沒有 src/ 定義、多份定義的原型不同或標頭不是正好一份、`#pragma aux` 不只宣告 `modify`、呼叫慣例關鍵字互相矛盾、型別是陣列、寫在參數上的函式指標或解不出的型別、參數沒有名稱。`GhidraSync.java` 先試跑（一律回滾）並列出每個變更與問題。試跑中 Ghidra 拒絕寫入的成員（例如 src/ 的參數名稱已是該函式在 Ghidra 中某個區域變數的名稱：那個區域變數是不是以暫存器傳入的參數，要讀 asm 決定）同樣列成 `LEFT` 交改寫者，其餘成員再試跑一次；還有問題就什麼都不改（exit 2）；否則在單一 transaction 內真正寫入，任何一步失敗整個回滾（exit 1）。src/ 註明的 enum 在 Ghidra 的大小與註明的整數寬度不同時也拒絕寫入：src/ 只把它標在這一種寬度上（`enum-width` 沒有報）而且 Ghidra 中沒有別處以原大小使用它時，改寫者把 Ghidra 的 enum 改成這個大小再執行一次（`src_conventions.md`「一個 enum 只註明在一種寬度上」）。Ghidra 中使用 custom variable storage 的函式不改，列為問題。不存檔。最後以 `ghidra_align.py --only` 列出剩下的差異與各屬於腳本或改寫者，腳本寫過的函式還留著腳本的差異種類時 exit 1（腳本的種類：`cc`、`varargs`、`return-type`、`return-undefined`、`param-count`、`param-name`、`param-type`、`param-auto-name`、`param-undefined`、`plate`）。
- **呼叫者**：成員的簽章一改（例如回傳型別變寬、多一個參數），呼叫它的函式反編譯出來的結果也跟著變，已對齊的呼叫者可能重新出現自動名稱。所以 `apply`（不是 `--dry`）在第一次寫入之前，先向 Ghidra 取得呼叫成員而不是成員的遊戲函式，記下其中目前沒有任何對齊差異的（單位工作目錄的 `callers_clean.json`，連同這個單位最新一次合併的 commit；同一次合併之內再執行 `apply` 時沿用第一次記下的，屬於先前某次合併的紀錄不用、重新記）；`finish` 對這些函式再比一次，有差異就拒絕，由對齊的改寫者一併在 Ghidra 處理，commit 之後刪掉這份紀錄。
- **已對齊單位中落後的函式**：合併一個單位時可能連帶改到別的函式的標頭（註解引用的名稱改了、呼叫點的數目變了），而那個函式的單位已經對齊。`apply` 與 `finish` 都以一次試跑（一律回滾，約一秒）比對全部已對齊單位的成員（成員清單取自最近一次 `plan.py` 的 `units.wf.js`，沒有這個檔就拒絕；之後的改名依改名紀錄換成現在的名稱），找出 src/ 與 Ghidra 的簽章、呼叫慣例或 plate 不同的函式。`apply` 列成 `CARRIED` 並與成員一起寫入，`--dry` 只列出；`finish` 還找得到就拒絕，再執行一次 `apply` 即可。腳本寫不了的函式不在比對之內，它們在自己的單位對齊時已由改寫者處理。
- **型別與全域**：合併一個單位可能改到型別或全域的宣告（struct 的欄位、表的元素型別），函式層級的比對看不到。`apply` 與 `finish` 匯出兩份 src/（這個單位的合併 commit、主線上它之前最近一次任何單位的合併 commit），各自與 Ghidra 目前的型別、全域事實比對（`ghidra_align` 的 `compare_types`、`compare_globals`），前者有而後者沒有的差異就是這次合併帶來的：兩次合併之間主線上的改動（單位自己的 commit、審核者在主線改的 header）都算。`apply` 列成 `GLOBAL`，由對齊的改寫者在 Ghidra 手動改；`finish` 還有就拒絕。原本就有的差異不算。
- **殘留提醒**：`apply` 把 `phase3_reminders.tsv` 中屬於成員的每一則列成 `REMINDER`。它們多半只在 Ghidra（誤建的參考、未知的清除量、過時的堆疊參考、資料位址的註解），沒有工具檢查，而送件前的改寫者不改 Ghidra，所以由對齊的改寫者逐則查現況並處理。
- **finish**：`ghidra_align.py --only` 有任何差異或紀錄錯誤、`english_check.py --only` 有待處理就拒絕；否則以 `tools/ghidra_snapshot/` 匯出快照，有 error bookmark 就在存檔前拒絕，再存檔 FD2.LE、把快照放進 `ghidra_snapshot/`，然後把 `ghidra_snapshot/`、`rebuild_info/records/ghidra/` 與成員的 `functions/<函式>.md`（改寫者寫回的痕跡候選）以 `Ghidra-Unit: <U>` trailer commit（主工作目錄的 `workspace/rewrite_run/commit.lock`，與合併佇列的 commit 互斥）。已對齊的單位再執行一次不做任何事；被要求重看的單位不算已對齊，照常執行。

送出腳本之前與試跑結束之後，工具都等到 Ghidra 的自動分析連續幾次回報閒置：任何改動（包括試跑中隨後回滾的）都會觸發自動分析，它的 transaction 與腳本的疊在一起時，回滾要到分析結束才生效，這期間讀到的是試跑寫入的內容。

`GhidraSync.java` 的操作清單、三種模式（`trial`、`apply`、`probe`：寫入後在同一個 transaction 中執行 `tools/ghidra_align/AlignFacts.java` 收集事實再整個回滾，給測試用）與結果檔的格式寫在 script 開頭。Ghidra 只能從已登記的腳本資料夾載入被呼叫的腳本，所以 `probe` 之前先把這個 checkout 的 `AlignFacts.java` 放到使用者腳本資料夾（Ghidra MCP 執行任何腳本前也是這樣複製）。

## census.py

```
python tools/rewrite_run/census.py [--plan FILE] [--only U1,U2] [--skip-ghidra] [--out DIR]
```

全量開跑前執行（先跑 `plan.py`；需要 Ghidra 開著 FD2.LE，全部單位約一小時），不派 agent、不改 Ghidra、不改 repo。對計畫中還沒對齊的每個單位：

- 以 `ghidra_sync.py apply --dry` 試跑 Ghidra 對齊佇列的腳本步驟（與正式執行同一個呼叫，一律回滾），記下 `LEFT`（腳本表達不了、要交給改寫者的成員與原因）、`PROBLEM`（試跑被拒）、剩下的差異種類與歸屬、結束碼；
- 從 `tests/wgd/blocks/` 與 `tests/play/functions/` 數出每個成員被幾個整局差分案例、幾個 golden 場景進入（0 的成員在完整路徑會成為「只做靜態 review」的候選）。

輸出在 `workspace/rewrite_run/census/`（每次先清空）：`units.tsv`（每個單位一列：`n unit ticket level members rc left problems script_kinds rewriter_kinds no_case no_golden`）、`members.tsv`（每個成員一列：`unit member left cases golden`）、`detail/<單位>.txt`（試跑的完整輸出）、`summary.txt`（結束碼、`LEFT` 原因、差異種類的筆數，試跑不乾淨的單位，沒有案例、沒有場景進入的成員數；名單在 `members.tsv`）。試跑的耗時寫在輸出目錄自己的 `times.tsv`，不進正式的耗時紀錄。它只列事實：哪個單位有問題、怎麼處理，由讀的人決定。

## problems.py

```
python tools/rewrite_run/problems.py report   --unit U --role R --scope unit|process|kb --text T
python tools/rewrite_run/problems.py reports
python tools/rewrite_run/problems.py kb
python tools/rewrite_run/problems.py add      --text T [--found U]
python tools/rewrite_run/problems.py fix      --n N --commit C
python tools/rewrite_run/problems.py affected --fix C
python tools/rewrite_run/problems.py revisit  --n N --units U1,U2
python tools/rewrite_run/problems.py verified --unit U --note T
python tools/rewrite_run/problems.py check
```

- **回報**（任何 agent、任何 worktree）：`report` 把一則問題寫進共用快取的 `rewrite_run/reports.tsv`（`time unit role scope text`；環境變數 `FD2_REWRITE_REPORTS` 可改位置，測試用），`reports` 印出全部。回報只是線索，工具不判斷它成不成立。
- **交給知識庫翻新的發現**：範圍 `kb` 的回報是知識庫（`chapters/`、`resource_info/`、`program_info/`、`assets/` 與產生它們的工具）中過時或與 asm 不符的說法，不是流程問題，workflow 不因它停止派工。每次 workflow 結束後在主工作目錄執行 `kb`：它把還沒抄過的 `kb` 回報接到 `.scratch/src-ghidra-refine-run/phase3_kb_followups.tsv`（`n time unit role text`）並 commit，印出新增的則數。這份清單由知識庫翻新的各張票依每則所指的文件處理，處理前依 asm 核對；它不影響 `check`。
- **帳本** `.scratch/src-ghidra-refine-run/phase3_problems.tsv`（`n status found fix revisit text`）：處理回報的人確認問題成立後以 `add` 記一則（印出編號，`status` 是 `open`），修正後以 `fix` 記下修正的 commit（`status` 改成 `fixed`）。以下的指令都在主工作目錄執行，並在兩條佇列共用的 commit 鎖內 commit 帳本。
- **受影響的單位**：`affected --fix C` 列出每個已合併的單位（每列 `單位 had_fix 路徑 所接的主線 commit 合併的 commit`）：它最新一次合併的 `Rewrite-Base` 已包含修正 C 時 `had_fix` 是 `yes`，不包含是 `no`，合併 commit 沒有 `Rewrite-Base`（這個 trailer 出現之前合併的）是 `unknown`。這只是事實；哪些單位真的受影響、要不要重看，由判斷者依問題的內容逐一決定。
- **要求重看**：`revisit --n N --units ...` 把單位記進該則的 `revisit` 欄，commit 帶每個單位一個 `Revisit-Unit` trailer 與 `Revisit-Problem: N`。此後這些單位依「已完成的判定」回到未完成，下一次 `plan.py` 把它們放回派工並把問題寫進工作包。還沒合併的單位（改寫到一半、或已送件還在佇列中）也可以點名：它的工作包同樣列出問題，要從接上這個要求的 worktree 送件、合併才解除。
- **不需要改動**：改寫者重看後確認不用改時，`verified --unit U --note 依據` 把依據記進 `.scratch/src-ghidra-refine-run/phase3_revisit_verified.tsv`（`n unit note`，每則待重看的問題一列），commit 帶 `Revisit-Verified: U`。
- **結案檢查**：`check` 在帳本還有 `open` 的問題、還有單位待重看、或「待補第 2 層」清單（`rebuild_info/records/emulation/layer2_pending.tsv`）還有函式時列出並以 exit 1 結束；第 3 階段結案時要是 exit 0。

## detached.py

```
python tools/rewrite_run/detached.py run  --log LOG [--timeout 秒] -- <指令> [參數...] [++ <指令> [參數...]]...
python tools/rewrite_run/detached.py wait --log LOG [--timeout 秒]
```

需要 DOSBox-X、Watcom 或 Ghidra 的建置、關卡與測試要在獨立的 process 執行（不在 Claude Code 的行程底下）。`run` 清空 LOG，在目前的目錄以 `Win32_Process` 啟動指令（兩個輸出都進 LOG，結束時 LOG 的最後一行是 `exit=<結束碼>`），等到那一行出現，印出 LOG 的最後幾行並以指令的結束碼結束。以 `++` 隔開的幾個指令依序執行，前一個結束碼 0 才執行下一個。超過 `--timeout`（預設 540 秒，低於前景 shell 呼叫的 600 秒上限）還沒結束時以 124 結束，指令繼續執行，再以 `wait` 等；啟動的行程沒有寫下那一行就消失（cmd.exe 讀不懂指令）時以 125 結束。啟動的命令列含目前的目錄，所以從 worktree 啟動的指令在執行期間會被 `merge_queue.py worktree procs` 列出。

## rename.py

```
python tools/rewrite_run/rename.py 舊名 新名 [--repo DIR] [--ghidra apply|skip|probe] [--probe-out DIR]
```

審核者在詞彙補充請求通過、改完 header 與資料物件紀錄的定義之後執行，只把一個識別字整個換成另一個，不判斷任何意義：

- 文字：`src/`、`tests/`（兩份名單除外）、`rebuild_info/records/`（`requests/` 除外：請求紀錄同時寫出舊名與新名，維持原文，其中的新名也不算「已出現」）中的每個文字檔，以完整識別字取代；以函式名為檔名的紀錄（`classify/`、`functions/`、`review/`、`emulation/`）一併改名（`git mv`）。
- 名單：`tests/play/functions/` 與 `tests/wgd/blocks/` 有這個名稱時，以 `golden_cov.py rename` 與 `cases.py rename` 改寫。
- 改名紀錄：加一列（見「改名紀錄」）。
- Ghidra（`GhidraSync.java` 的 `rename`，單一 transaction）：名為舊名的每個符號（函式、標籤），`/fd2` 下名為舊名的型別、struct 與 union 欄位、enum 成員。先試跑，Ghidra 沒有任何東西叫舊名就在改任何檔案之前拒絕。`skip` 不動 Ghidra；`probe` 寫入後收集 `AlignFacts.java` 的事實再整個回滾（測試用）。不存檔：存檔與匯出快照由審核者在 Ghidra 對齊佇列的時段內做。
- 碰 Ghidra 時在 Ghidra 對齊佇列的鎖（`workspace/rewrite_run/ghidra.lock`）內進行。
- 沒有改到的地方：上述範圍之外仍以完整識別字寫著舊名的追蹤檔（`tools/` 下以名稱寫死的測試與資料、紀錄以外的知識庫），每個檔印一列 `left 檔:行號`，不改它們：那是現行的名稱還是刻意保留的舊名（測試的假資料、引述）由審核者逐處決定。`requests/`、兩份名單、`.scratch/` 與 `ghidra_snapshot/`（由 Ghidra 重新匯出）不列。
- 新名已出現在上述任何檔案（含兩份名單）、或改名的目標檔已存在就拒絕（exit 2），什麼都不改；檔案改完之後的步驟失敗時 exit 1，訊息說明要還原什麼。改完之後的 `transcribe.py`、`renames.py` 與點名照 `tools/data_design/_index.md` 執行。

## 改名紀錄

詞彙補充請求可能在單位改寫到一半、或已經完成之後改掉一個名稱。`rename.py` 每轉錄一次就在 `.scratch/src-ghidra-refine-run/phase3_renames.tsv`（`old new`，依改名的順序）加一列，審核者把它和改名放在同一個 commit。依這份紀錄：

- **單位名稱不變**：單位以成員函式命名，worktree、分支、工作包與 commit 的 trailer 都帶著這個名稱。成員函式改名之後，`plan.py`（經 `tools/classify_run/plan.py`）仍用改名之前的名稱稱呼這個單位（`deps` 也是），只有成員名單是今天的名稱；進行中的 workflow 由審核者回傳的 `renames`（每項「舊名 新名」）更新每個單位的成員名單，之後派出的改寫者與 Ghidra 對齊都用新名，提示中說明哪個成員改了名。
- **worktree 的結果**：合併時，送件所接的主線 commit 之後才記下的改名，先套到 worktree 的區塊涵蓋結果、golden 結果與「只做靜態 review」的函式名，再寫進主線的名單。
- **點名**：Ghidra 只有一份，改名在主線 checkout 與 Ghidra 同時生效，還沒接上主線的 worktree 的紀錄是舊名。`tools/rollcall/` 收集事實後，把主工作目錄已記下而這個 checkout 還沒有的改名換回舊名（完整識別字）再比對；主工作目錄不換。

遊戲函式也可能不再是遊戲函式：asm 證據確認它是程式庫的函式時，Ghidra 改成程式庫的名稱、src/ 直接呼叫程式庫、它的紀錄移除。以它命名、已 commit 的單位記在退出紀錄 `.scratch/src-ghidra-refine-run/phase3_retired.tsv`（`unit reason`，每個單位一列），由做這個改動的人加列、與改動放在同一個 commit。`plan.py`（經 `tools/classify_run/plan.py`）依它分辨「單位退出」與「單位的組成在已完成的工作底下變了」：退出紀錄列出的已 commit 單位不算變動，列出的單位仍在工作清單中時停下。

一個名稱被改掉之後可以再給別的東西用，所以對應一律依紀錄的順序進行；worktree 的紀錄不是主線紀錄的開頭時（兩邊各自加了列）拒絕。

## 測試

```
python tools/rewrite_run/test_rewrite_wf.py
python tools/rewrite_run/test_merge_queue.py [-k Unit|Queue]
python tools/rewrite_run/test_ghidra_sync.py [-k Ops|Live]
python tools/rewrite_run/test_rename.py [-k Text|Live]
python tools/rewrite_run/test_plan.py
python tools/rewrite_run/test_problems.py
python tools/rewrite_run/test_census.py
python tools/rewrite_run/test_run_report.py
```

輸出都寫到 `workspace/rewrite_run/test/`，每次先清空。需要 DOSBox-X、Watcom 或 Ghidra 的測試以 WMI 開獨立的 process 執行。

- `test_detached.py`（實際以 `Win32_Process` 啟動行程，約 12 秒）：結束碼只認 log 最後一個非空白行的 `exit=`；`run` 回傳指令的結束碼、log 有兩個輸出與結束標記、在呼叫者的目錄執行、路徑含空白也可以；再次 `run` 會清掉上一次的 log；逾時回傳 124 而指令繼續執行，`wait` 接著等到它結束；以 `++` 串接的指令依序執行、在第一個失敗的地方停下並回傳它的結束碼；含 cmd.exe 特殊字元的參數原樣傳到指令；cmd.exe 讀不懂的指令回傳 125、不等到逾時；沒有給指令或 `++` 旁邊是空的時拒絕。
- `test_rewrite_wf.py`（V8，不需要其他東西）：第 63 張的單位的提示點名手寫組語兩份實作的每一份文件與節名（節名確實存在）、工作包的族一節，其他單位沒有這一段；審核者的提示寫明不能單獨在主線成立的 header 改動只寫請求紀錄、授權單位在 worktree 一併改，改寫者的提示允許照已通過的請求紀錄改 header；審核者的提示規定請求指定的寫法只用 header 中有的識別字、不指定 `sizeof(<區域陣列>)`；改寫者的提示規定 src/ 的寫法改了之後資料物件紀錄的內文也要改；審核者的提示要求翻案時搜尋 src/ 全部的標頭與註解、依 asm 追值的去向逐一讀每個相關函式的紀錄，並點名每個所屬單位；被帳本點名的單位的提示分開寫已合併過與還沒合併過的做法；對齊的提示規定不改 src/、要改才對得齊時失敗；改寫者的提示寫出 worktree 行程檢查的指令、逐函式對照原版指令的工具（`tools/compiler_id/fndiff.py`）、只讀函式範圍與單一等待方式的規定、review 紀錄表格之外不能有文字、沒有送件就停下時要寫的交接筆記（續做的提示才要求先讀它）、`verification.md` 的點名指令全文（含選項）與其後兩個紀錄檢查的指令（`tools/data_design/` 的 `transcribe.py --complete --settled`、`renames.py`），並規定輸出寫在自己 worktree 的 `workspace/`；全部單位完成、同時改寫不超過 `concurrency`、合併與對齊各最多一個；Ghidra 對齊很慢時合併照常進行；提出請求的單位暫停期間其他單位照常合併、審核後同一單位再派一次、暫停不占名額也不超過上限；`conflict`、`rerun`、`full_path` 各交回改寫者一次後合併；里程碑在合併數到達倍數時停下、當時沒有單位在改寫、之後繼續；續跑時已完成的單位不再派、已合併沒有對齊的只做對齊；改寫者與對齊者回報 Ghidra 卡死時，重啟都在沒有單位對齊時進行、卡住的對齊重派一次；審核翻案讓已完成的單位再改寫、合併、對齊一次，不是這次單位的名稱被略過；每個單位都記到各階段與兩條佇列的等待時間，提出請求的單位另有等審核的時間；永遠失敗的單位重派一次後放棄；對齊被放棄之後，這次執行不再有任何對齊與審核，排在後面的單位與提出請求的單位是 `stopped`，`repeat` 時同樣停下；中途停止的交接次數上限隨成員數放寬，超過才放棄；審核者回傳改名之後，提出者續做與之後的 Ghidra 對齊都用新的成員名、單位名稱不變；`tickets`、`only`、`limit` 的篩選；`strict` 時一則 `process` 範圍的回報就停止派工、進行中的單位照常完成、沒派的維持未開始，`repeat` 時第二則才停，不認得的 `halt` 被拒；單位被放棄也停止派工，停止後被合併佇列交回的單位是 `stopped` 不是放棄；待重看的單位回答不需要改動時只派改寫者與「重看確認」、不合併，有改動時照常走兩條佇列，不在待重看名單的單位回答 `verified` 會重派；在佇列中被翻案的單位走完佇列後再改寫、合併、對齊一次。
- `test_merge_queue.py`：`Unit` 為磁碟快滿時不建 worktree、rebase 的結果（暫存的 git repository：git 起不來時不是衝突、以錯誤結束並清掉殘留狀態，兩邊改同一個檔時是衝突並回到原樣，沒有交集時接上）、worktree 中的行程（命令列以任一種斜線、任何大小寫指到 worktree 或它底下的才算，名稱較長的相鄰目錄、主工作目錄、沒有路徑的命令列不算，發問的行程除外；真實的行程清單含這個測試自己，不存在的 worktree 沒有行程）、計數規格的缺口（自建的小 tree：判斷為手寫組語或時序敏感而沒有規格追蹤的函式被列出，有規格追蹤、列為只做靜態 review、沒有判斷紀錄的不列，寫在規格正文、補拍規格或索引的 `track` 不算，判斷紀錄的段落不是「是／否」時報錯；真實的規格追蹤的函式都是要計數的函式）、baseline 註記的改寫（真實的 `baseline_hash.txt` 換掉雜湊後其餘註記逐行不變，合併佇列的註記行只有一行、記最後一次合併）、「只做靜態 review」清單的寫入（兩個單位互不覆蓋、同一函式以最新為準）、「待補第 2 層」（自建的小 tree：登記的格式，不是計算類、已有規格、單位自己的名稱、重複登記都被拒；受影響的計算類函式沒有規格、沒有登記、不是 `nocaller` 的被列出，登記了而沒有受影響的另外列出；清單由不同單位各自加列、已在清單的函式維持原來那一列、主線有了規格的函式在下一次合併移除、清空後檔案只剩欄名；真實的規格都屬於計算類函式、真實清單上的函式都是沒有規格的計算類函式）、header 與資料物件紀錄的判定、資料區段名稱、改名依序套到真實的區塊涵蓋結果、golden 結果與靜態 review 的函式名（連續兩次改名、被改掉的名稱再給別的函式）、耗時紀錄的寫入、拒絕與彙總、署名的設定與讀取（沒有設定時 `merge` 在讀送件之前就拒絕，不合格的行被拒而且不改已設定的內容）。`Queue` 在不進 main 的實驗主線分支（暫存的 worktree）上以四個暫存的單位 worktree 實際建置：第一個直接快轉、再合併一次不做任何事；第二個 rebase 到第一個之後、沒有交集而合併，兩個單位的區塊涵蓋名單與靜態 review 清單都留著、行為修正寫進訊息；這兩次合併的 commit 各帶自己建置的 baseline（`baseline_hash.txt` 第一個字等於共用快取另行建置該 commit 的 sha256、與合併前不同，`baseline_eq.json` 等於 `eqcheck` 對它算出的內容，主線 checkout 沒有留下未 commit 的改動）；第三個與第一個改同一個函式而回報 `rerun`、主線不動、舊送件失效、`returned.json` 列出交集的函式，不加 `--gates-rerun` 的重新送件被拒、加了才收件並記錄，之後合併；第四個改了第一個新讀取的資料、又改了第二個改過的函式，回報 `full_path` 並一併列出交集；每一步的耗時都記錄、可依單位彙總；送件在沒有 commit、有未 commit 的改動、理由或函式名不合法、登記「待補第 2 層」的函式不是計算類或已有規格、改寫了一個沒有模擬規格的計算類函式（建置之前就拒絕；改以「待補第 2 層」登記時，以替身的建置與比對走完送件：登記寫進送件紀錄，另一個受影響而沒登記的計算類函式、登記了而沒受影響的函式仍被拒）、改寫了一個沒有計數規格的時序敏感函式（建置之前就拒絕，列為只做靜態 review 才放行）、改寫的函式標頭有不是英文的文字、改寫的函式的原型與定義型別不同、改寫的函式沒有自己的標頭、單位自己改了 baseline 時拒絕；空的 commit 路徑清單被拒；每個合併 commit 的 `Rewrite-Base` 是送件時所接的主線 commit、`Rewrite-Path` 是走的路徑；已合併的單位被 `problems.py revisit` 要求重看後不再算已合併，它在新的主線上再送件可以再合併一次、合併後待重看清單清空。
- `test_ghidra_sync.py`：`TypesAndGlobals` 在自建的 repo（真實 src/、三次合併，其中一次改了一張表的元素型別）對真實的 Ghidra 事實驗證：只有改了宣告的那次合併有這個全域的差異，之前與之後的合併、沒合併過的單位都沒有。`Ops` 另驗證「原本沒有差異的呼叫者」在同一次合併之內只記一次、單位再合併後重新記；`Live` 另驗證從 Ghidra 取得的呼叫者都是遊戲函式、不含成員自己。`Ops` 在自建的小 src/ 上驗證操作與表達不了的每種情形、試跑被拒的函式改列 `LEFT` 而其餘照寫（問題不是指向清單中的函式操作時維持拒絕）、型別描述的轉換與可否建立，以及真實 src/ 的 plate 等於標頭。`Live` 對執行中的 Ghidra：`probe` 寫入一個函式後，同一個 transaction 中收集的事實以 `ghidra_align` 比對，腳本的差異種類全部消失、剩下的差異原本就有、參數名與 src/ 相同，之後即時重收的事實與寫入前相同；最後一步故意失敗時整個回滾（再試跑仍是同樣的變更）；不存在的函式、型別、名稱與未知的操作都列為問題。測試前後匯出的快照逐 byte 相同。
- `test_rename.py`：`Text` 在自建的小 tree 上驗證完整識別字取代、紀錄檔改名、名單不在文字取代範圍、每次改名依序記進改名紀錄、請求紀錄不被改寫也不造成拒絕、各種拒絕都不改任何檔、範圍外仍寫著舊名的追蹤檔連同行號列出（請求紀錄、議題目錄、Ghidra 快照、兩份名單與未追蹤的檔不列）。`Live` 在 HEAD 的暫存 worktree 中改名一個紀錄有寫到、不是重疊對象（點名時 Ghidra 仍是舊名）的 `data_fd2_` 全域（Ghidra 以 `probe` 回滾）：舊名在 src/ 與紀錄中零殘留、建置的機器碼與 HEAD 相同、worktree 的點名（`--overlap --transcribed`）通過、`ghidra_align` 在 probe 的事實與 worktree 的 src/ 上得到的差異（換成新名後）與即時事實加 HEAD 的 src/ 完全相同；另一個 worktree 中改名一個函式（不動 Ghidra）：紀錄檔改名、golden 與區塊涵蓋名單改用新名、`golden_cov.py select` 以新名找得到原本的場景。測試前後的快照逐 byte 相同。
- `test_problems.py`（暫存的 git repository，不需要其他東西）：要求重看後單位在兩條佇列都回到未完成，要求之前送出的那一份或沒有 `Rewrite-Base` 的合併不算處理過，從接上要求的 commit 再合併後只算已合併、再對齊後才全部完成；已合併而還沒對齊的單位記為不需要改動之後仍然要對齊；兩則問題點名同一個單位時工作包要列的編號、`verified` 寫下每一則的依據並讓單位回到完成、沒有待重看時拒絕、從未合併的單位不因 `verified` 變成已合併、`verified` 之後再被要求時重新打開；`affected` 以最新一次合併的 `Rewrite-Base` 判斷、沒有 trailer 的是 `unknown`；回報的寫入與拒絕；改名紀錄的讀寫、依 commit 讀取、某個 commit 之後的改名、最初的名稱與格式錯誤；退出紀錄的讀取（沒有檔案、CRLF）與格式錯誤；落後改名的 worktree 得到要換回的改名、事實檔中的完整識別字被換回、主工作目錄不換、紀錄分岔時拒絕；真實的 `.gitattributes` 讓兩個分支各在四份清單結尾加的列在 rebase 後都留著，沒有這個設定的檔案照樣衝突；帳本的 commit 以設定的署名結尾，沒有設定時在寫帳本之前拒絕；「待補第 2 層」清單沒有檔案或只有欄名時結案檢查通過、有函式時逐一列出、欄名不對時報錯；`Rewrite-Path` 的規則；這個 repository 的歷史在沒有待重看單位時，新舊兩種判定結果相同。
- `test_census.py`：試跑輸出的解析（`LEFT`、`PROBLEM`、差異種類與歸屬）、`ghidra_sync.py` 寫出的每一種 `LEFT` 原因在彙總中各自成一類、兩份涵蓋名單的計數、彙總的內容、真實名單與資料檔的讀取。
- `test_run_report.py`（自建的 transcript，不需要其他東西）：label 的解析、token 的計數、agent 之間各種等待的歸類、工作時間扣掉名額與鎖的等待、沒有 journal 紀錄的 transcript 另列（0 byte 的 transcript 不計時間與 token，同樣另列）、命令列的輸出；DOSBox-X 名額的等待在同一個 checkout 的平行工作互等時不計、重疊時只算一次；Ghidra 腳本名額的等待分給 worktree 的改寫者、合併的 agent 或 Ghidra 對齊的 agent，排在自己的腳本後面不算、與 DOSBox-X 等待重疊的部分不重複算。
- `test_plan.py`（約 8 分鐘；`python tools/rewrite_run/test_plan.py RegisterState Families` 只跑不需要 Ghidra 的部分：暫存器共用狀態紀錄的每一種格式錯誤、缺列、多列、一組被拆到兩個單位、已合併的單位還有成員不是組語版時都停下；族的清單缺列、多列、重複、族不是標籤、注意事項的族沒有單位或內容是空的時都停下，工作包的族一節列出同族的單位、標出已合併的、只列自己這一族的注意事項）：第 63 張每個單位的工作包寫出它的族與正好這一族的注意事項，其他工作包沒有這一節；單位與成員等於第 1 階段 git 歷史中每個 `Classify-Unit` 第一次 commit 放進的紀錄檔（退出紀錄列出的單位除外，而且它們都在這段歷史中）（沒有檔案的 commit 依訊息的函式數為 1 時就是單位本身，每個單位都核對函式數），再把含有同一組函式的單位併起來（紀錄以另一套讀法讀出），沒有被併的單位名稱不變，歷史中的成員名稱依改名紀錄換成今天的名稱、成員改過名的單位仍是原來的名稱；紀錄正好涵蓋第 63 張每個單位的每個成員，每一組在同一個第 63 張的單位，對話像素解碼函式與它的三個呼叫者是一個單位；每個單位不相依自己、相依的都是單位、層級是最深的相依加一；第 63 張的工作包正好列出自己成員的紀錄列，其他工作包沒有這一節；票與計算類標記等於另一套逐行讀法的結果，三張票互不重疊、合起來是全部單位，成員正好是每個有函式層級判斷的函式各一次；第 36 張的每一則後續事項與每一列殘留提醒正好出現在依封閉事實該有的工作包、`unassigned.tsv` 是空的；src/ 沒有定義的成員（以另一套正規式掃描）正好列在工作包中；注入不屬於任何成員的提醒與不點名任何成員的後續事項時被列為未分派；注入待重看的問題與先前的回報時，正好出現在被點名單位的工作包，其他工作包沒有這兩節；資料檔的格式，其中 `merged`、`aligned` 等於「已完成的判定」中屬於這次單位的名稱（以自己的名稱完成、而屬於某一組的函式不在其中），`revisit` 等於帳本算出的結果。
