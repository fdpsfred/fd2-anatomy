# 35: 逐函式改寫試跑與測試策略試跑

Status: ready-for-agent
Blocked by: 34, 61, 62

## What to build

全量開跑前，拿幾個單位完整走過第 3 階段的每一步，確認流程與工具都可用，並量出每個單位實際要花多少 token 與時間，作為放行[第 36 張](36-phase3-rewrite-all-functions.md)、[第 63 張](63-phase3-handwritten-asm.md)、[第 64 張](64-phase3-timing-sensitive-c.md)的依據（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[第 3 階段的有效率測試策略](../../phase3-test-efficiency/map.md)、[測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)「總時間與太慢時的砍法」）。派工、worktree 與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具。

- **試跑的單位**：六種各一個，都照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」走完：
  1. 純改名或只換寫法、機器碼不變的函式（走快速通道）；
  2. 機器碼有變的一般函式；
  3. 計算類函式（第 2 層）；
  4. 時序敏感、現有快照呼叫得到的函式（逐次呼叫計數）；
  5. 時序敏感、現有快照呼叫不到的函式（以[第 62 張](62-state-snapshot-capture.md)的工具補拍）；
  6. 還沒有內嵌組語版的手寫組語函式（新寫組語版、C 版差分、計數）。
  能找到就挑葉函式；至少四個在各自的 worktree 同時進行，讓合併佇列、Ghidra 對齊佇列與 DOSBox-X 名額真的有人排隊。至少一個單位要提出一份詞彙補充請求（沒有自然出現時，以一個不進主線的實驗請求走完流程）。
- **量什麼**：每個單位的 token、工作時間與等待時間分開量。等待包括等合併佇列、等 Ghidra 對齊佇列、等 DOSBox-X 名額（實作票 58 的等待紀錄）、等補充請求；兩條佇列中的每一步都量，包括腳本寫入 Ghidra、改寫者命名區域變數、匯出快照。並確認每個單位的測試確實涵蓋到改動（區塊涵蓋的回報）。
- **太慢的判準與砍法**：等待多於工作就算太慢，依序砍，每砍一步就重量一次，直到不再太慢；都不放寬第 3 階段的完成條件：
  1. 合併佇列裡的 `rollcall.py` 與 `proper_noun_occurrences.py`（每次都查整個程式）改成只查改動的函式，整個程式的版本在里程碑跑；
  2. 各工具重複的建置合併成一次（整局差分、`emu`／`timing` 快照、`func_io` 的 C 版、replay 建置各自從 src/ 再建置）；
  3. 完整案例集改成每合併 200 個單位跑一次，開始與結束兩次照跑。
  需要改工具的砍法，在本票內改並附測試，同步 `verification.md` 與工具 `_index.md`。
- **推算與放行**：依實測推算三張全量票各自的總 token、牆鐘與最合適的平行數，寫進本票 Comments 並交使用者看過；使用者同意後才開始全量。

前置票：[34：完整案例集起點](34-phase3-baseline-full-cases.md)、[61：第 3 階段的派工、worktree 與兩條佇列](61-phase3-dispatch-and-queues.md)、[62：模擬類工具的狀態快照補拍](62-state-snapshot-capture.md)

## Acceptance criteria

- [ ] 六種單位各一個，在獨立的 git worktree 完成：找行為差異（有就獨立 commit 修正）、可讀性改寫與英文標頭、靜態 review 對照紀錄、依關卡驗證
- [ ] 排隊合併：合併前照關卡重跑建置與機器碼比對，主線同期改動有交集時重跑執行期測試；合併佇列寫入涵蓋名單、golden 函式名單與主線建置
- [ ] 合併後經 Ghidra 對齊佇列：腳本寫入簽章與 plate，改寫者處理區域變數、register 參數與 flow override，檢查 error bookmark 與呼叫慣例，存檔、匯出快照、commit
- [ ] 點名、Ghidra 對齊比對、英文檢查對這些函式零差異
- [ ] 一份詞彙補充請求走完提出、審核、改 header、轉錄、提出者續跑的流程
- [ ] 每個單位的 token、工作時間、各種等待時間與兩條佇列每一步的時間都有紀錄；等待多於工作時已依序砍到不再太慢
- [ ] 每個函式的區塊涵蓋回報都已檢查：改變的區塊有被執行到，或已列進「只做靜態 review」清單並附理由
- [ ] 三張全量票的推算（單位數、token、牆鐘、平行數）寫進 Comments，使用者已看過並同意開跑
- [ ] 流程中發現的問題已修正或寫成排定的議題

依據：[spec](../spec.md)。

## Comments

- 現有的實測值（測試策略票 01、06）：建置 27 秒、機器碼比對 5.5 秒、四支 Ghidra 檢查 77 秒、整局差分每個函式 50～207 秒；合併佇列量過的部分每個單位約 2 分鐘。改寫一個函式的 token、改寫者的工作時間、Ghidra 對齊佇列的時間都沒有實測值，是本票要量的。第 1 階段的吞吐供參考：517 個單位約 11 小時（6 個 agent、唯讀、不建置不合併）。

- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果。「英文檢查對這個函式零差異」需要依函式篩選：src/ 取該函式定義（含標頭註解）所在的檔案行，Ghidra 取函式本體位址上的註解、函式符號、參數與區域變數；這個選項由第 61 張建立，本票與第 36、63、64 張沿用。
- 第 24 張交接：處理每個函式時，跑 `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，從 `workspace/proper_noun_occurrences/occurrences.tsv` 篩出 `side` 為 src 而位置在該函式內、或 `side` 為 ghidra 而 where 是該函式入口、本體內位址或其變數的列，逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 列是對照表的正確識別字）。header 與資料的部分由第 2 階段處理。
- 第 61 張交接：派工以 `python tools/rewrite_run/plan.py`（約 8 分鐘）後執行 `tools/rewrite_run/rewrite.wf.js`（參數 `plan`、`tickets`、`only` 指定試跑的單位、`concurrency`、`milestone`）；單位清單 517 個（第 36 張 395 個，其中 22 個有計算類成員；第 63 張 58 個；第 64 張 64 個）。每個單位的工作包在 `workspace/rewrite_run/plan/packages/`。兩條佇列每一步與鎖的等待在 `python tools/rewrite_run/merge_queue.py times --by unit|step`，agent 的工作與等待、等佇列與等審核的時間在 workflow 結果的 `times`，DOSBox-X 名額的等待在 `tools/dosbox_slots/`。詞彙補充請求的實驗以 `rename.py` 轉錄（審核者在 Ghidra 對齊佇列的時段內執行）。
