# 61: 第 3 階段的派工、worktree 與兩條佇列

Status: ready-for-agent
Blocked by: 49, 50, 56, 58, 66

## What to build

第 3 階段的派工工具、合併佇列與 Ghidra 對齊佇列，放在 `tools/rewrite_run/`（做法比照 `tools/classify_run/`：`plan.py`、workflow script、單位用的子命令、測試）。流程依據 [規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節與 [測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)、[測試策略票 10](../../phase3-test-efficiency/issues/10-storage-and-pre-rewrite-build.md)。

### 1. 單位清單

- 單位沿用第 1 階段的處理單位（`tools/worklist/` 的函式或一組函式：遞迴圈、帶框架被進入的片段與其進入者、ANI 解碼一組），第 1 階段是 517 個單位、641 個遊戲函式。
- 每個單位依成員的函式層級判斷（`rebuild_info/records/functions/`）標上種類，決定它屬於哪一張票：有成員是手寫組語函式的屬於[第 63 張](63-phase3-handwritten-asm.md)；其餘有成員是時序敏感函式的屬於[第 64 張](64-phase3-timing-sensitive-c.md)；剩下的屬於[第 36 張](36-phase3-rewrite-all-functions.md)（其中有計算類成員的另標記）。種類由腳本讀判斷者紀錄得出，不重新判斷。現況：手寫組語 68 個函式（已改成內嵌組語的 3 個）、時序敏感 113 個（34 個同時是手寫組語）、計算類 28 個。
- 沒有 src/ 定義的 8 個遊戲函式（`ghidra_align` 的 `no-src`）各自由所屬單位的改寫者決定補上定義或記進 `rebuild_info/records/ghidra/no_src.tsv`。
- 里程碑與進度的「n／N」都以單位計。

### 2. 排序與平行

- 依呼叫圖由葉往根排優先順序，但 caller 不等 callee 合併：每個函式各自對照原版驗證，改寫不改變 callee 的介面；跨函式的改名與新增詞彙一律走補充請求（第 4 節），由它序列化。
- 同時進行的單位數預設 4（DOSBox-X 名額是 4，每個單位的整局差分與建置都要名額），可由參數調整；實際值由[第 35 張](35-phase3-pilot-one-function.md)的量測決定。

### 3. 每個單位的工作包

`plan.py` 為每個單位產生一份工作包（寫在 `workspace/`，每次重新產生），改寫者自己讀，編排者不經手：

- 分派給它的第 1 階段後續事項：`phase1_followups.tsv` 中 `tickets` 含 36 的 489 則，依 `unit` 欄與文中點名的函式分到單位；同一處重複回報的列在一起。
- 第 36 張「殘留提醒」各節中屬於它的項目。本票把那幾節轉成一份 TSV（`.scratch/src-ghidra-refine-run/phase3_reminders.tsv`：函式、位址、內容），第 36 張改成連到它。
- 改寫者新發現的痕跡候選寫回該函式的 `rebuild_info/records/functions/<函式>.md`「痕跡候選」一節（第 68 張從那裡讀）。
- 第 1 階段紀錄 `note` 中記下的 src/ 問題、專有名詞錯誤寫法的出現位置（`tools/proper_noun_occurrences/`）、它讀寫的資料物件的設計紀錄路徑。

### 4. worktree、合併佇列與 Ghidra 對齊佇列

- **worktree**：每個單位一個，由工具建立與收回；遊戲檔與改寫前的建置依實作票 49 取得。
- **合併佇列**（一次一個）：接上主線最新進度 → 建置（含組語逐條比對）與機器碼比對 → 主線同期改動有交集或動到同一個資料物件、header 時重跑執行期測試 → 合併 → 寫入涵蓋名單（實作票 66）與 golden 函式名單（實作票 56）→ 主線建置存進共用快取並清掉舊的 → 「只做靜態 review」的函式寫進 `rebuild_info/records/review/` 下的一份清單（理由分「案例集沒有走到」與「原版沒有呼叫者」）。每一步記下耗時。佇列到這裡就放下一個，不等 Ghidra。
- **Ghidra 對齊佇列**（與合併佇列分開，一次一個，依合併順序）：
  - 腳本依 src/ 寫入可以機械決定的部分：回傳型別、參數的數量、名稱與型別、呼叫慣例、plate（等於 src/ 標頭，寫法依 `tools/ghidra_align/_index.md`）。在單一 transaction 內完成，失敗就整個回滾（作法同[第 32 張](32-phase2-data-object-design.md)第 5 節，已實測可行）。
  - 改寫者處理不能機械決定的部分：反編譯結果中的區域變數名稱、漏建的 register 參數、flow override 的去留與理由、腳本回報無法套用的項目。
  - 然後檢查 error bookmark 與呼叫慣例、`ghidra_align.py --only` 與英文檢查零差異、存檔、匯出快照、commit。
  - 現況的工作量（`ghidra_align.py` 對全部 641 個函式）：`plate` 606、`param-name` 474、`param-type` 303、`param-auto-name` 276、`return-type` 76、`return-undefined` 46、`cc` 12、`param-count` 10 屬於腳本；`local-auto` 1,147（337 個函式）、`db-local-auto` 222、`register-live-in` 32、`stack-live-in` 13、`flow-override` 26、`header-missing` 27 屬於改寫者。
- 一個單位要兩條佇列都通過才算完成；中斷續跑時，已合併而還沒對齊 Ghidra 的單位直接排進 Ghidra 對齊佇列。

### 5. 詞彙補充請求

- 請求寫成 `rebuild_info/records/requests/` 的檔案，依編號排隊；提出的單位暫停，工具先派別的單位。
- 每個請求派一個新的審核 agent 處理，不用同一個 agent 從頭審到尾。審核通過後由審核者在主線改 header；改名由腳本轉錄到 src/、Ghidra 與紀錄；意義被推翻時列出受影響且已改寫的單位，排回佇列重看，並給使用者摘要。

### 6. workflow

- 每個 agent 只回傳摘要（結果、commit、token、工作時間、各種等待時間），細節寫在紀錄檔與工作包旁的報告；workflow 的回傳值只列每個單位一行。
- 每合併滿 100 個單位（第 35 張決定砍到第 3 步時為 200 個）停下來跑里程碑，跑完才繼續。
- Ghidra 卡死依 CLAUDE.md 自動重啟；重啟前等 Ghidra 對齊佇列中的單位結束。
- 有不派 agent 的 `dry` 模式供測試。

## Acceptance criteria

- [ ] 單位清單與種類：單位數、成員與第 1 階段的工作清單相同；每個單位的種類與逐一讀 `records/functions/` 的結果相同；三張票的單位互不重疊、合起來是全部單位
- [ ] 工作包：489 則後續事項與殘留提醒的每一項都出現在至少一個單位的工作包，沒有出現在任何工作包的項目會被列出來
- [ ] 合併佇列以兩個暫存 worktree 實測（不進主線的實驗分支）：先後合併、同期改動有交集與沒有交集、接上主線後受影響函式變多三種情況都照[第 59 張](59-phase3-verification-gate-docs.md)「要寫成的關卡」第 3～4b 項處理（`verification.md` 要等第 59 張才改寫）；兩個 worktree 的名單寫入互不覆蓋
- [ ] Ghidra 寫入腳本：對一個函式執行後，`ghidra_align.py --only` 中屬於腳本的差異種類全部消失；故意讓最後一步失敗時 Ghidra 回到執行前的狀態；測試不留下任何 Ghidra 修改
- [ ] 補充請求：改名轉錄腳本在暫存複本上把一個名稱在 src/、紀錄與 Ghidra（回滾的 transaction 內）改完後，建置、點名與 `ghidra_align` 都通過
- [ ] `dry` 模式的測試：平行數不超過設定、兩條佇列各自一次一個、合併佇列不等 Ghidra 對齊佇列、補充請求讓提出者暫停而其他單位照常進行、里程碑會停下、續跑跳過已完成者、Ghidra 重啟不打斷對齊中的單位
- [ ] `tools/english_check/english_check.py` 加上 `--only <函式>`（語意與 `ghidra_align.py --only` 相同：src/ 取該函式定義與標頭所在的行，Ghidra 取函式本體位址上的註解、函式符號、參數與區域變數）並附測試
- [ ] 每一步的耗時與等待時間有紀錄，可依單位與步驟彙總
- [ ] `tools/rewrite_run/_index.md` 與 `tools/_index.md` 已寫

依據：[spec](../spec.md)。

## Comments

- 來自第 56 張：
  - 第 5 節的改名轉錄腳本也要改寫兩份以函式名稱為鍵的名單：`python tools/fd2_play/golden_cov.py rename 舊名 新名`（golden 函式名單）與 `python tools/wgd/cases.py rename 舊名 新名`（區塊涵蓋名單）。只改名的改動機器碼相同，不會跑 golden 或案例去改寫名單，不轉錄的話新名字在名單中查不到，挑選會誤判為「沒有場景／案例進入」。
  - 合併佇列的 golden 只依正式建置的機器碼比對挑場景（`run_all.py --changes`），看不到只改 `FD2_REPLAY` 區段或 `tests/play/`（harness、場景）的改動；這類改動要跑全部 golden 場景（不給場景名稱的 `run_all.py`）。
  - 寫入 golden 名單：worktree 以 `run_all.py --changes <compare.json> --cov` 跑挑出的場景（`--cov` 一律先建目前 src/ 的涵蓋率版），結果在它自己的 `workspace/fd2_play/golden_results/`；合併佇列在主線執行 `python tools/fd2_play/golden_cov.py merge <worktree>/workspace/fd2_play/golden_results`。
  - 單元測試要不要跑：`python tools/code_emit/unit_scope.py check <compare.json> --run`。
