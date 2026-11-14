# 35: 逐函式改寫試跑與測試策略試跑

Status: ready-for-agent
Blocked by: 34

## What to build

全量開跑前，拿幾個函式完整走過第 3 階段的每一步，確認流程與工具都可用（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節），同時實測新測試策略的總時間（[第 3 階段的有效率測試策略](../../phase3-test-efficiency/map.md)、[測試策略票 06](../../phase3-test-efficiency/issues/06-per-function-vs-batch.md)「總時間與太慢時的砍法」）。

- **試跑的函式**：四種各一個，都照 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」走完：
  - 純改名或只換寫法、機器碼不變的函式（走快速通道）；
  - 機器碼有變的一般函式；
  - 計算類函式（第 2 層）；
  - 時序敏感函式（逐次呼叫計數）。
  能找到就挑葉函式；四個最好在各自的 worktree 同時進行，讓合併佇列與 DOSBox-X 名額真的有人排隊。
- **量什麼**：每個函式的工作時間與等待時間分開量。等待包括等合併佇列與等 DOSBox-X 名額（實作票 58 的等待紀錄）；合併佇列中每一步都量，包括 agent 改 Ghidra 與匯出快照。並確認每個函式的測試確實涵蓋到改動（區塊涵蓋的回報）。
- **太慢的判準與砍法**：等待多於工作就算太慢，依序砍，每砍一步就重量一次，直到不再太慢；都不放寬第 3 階段的完成條件：
  1. 合併佇列裡的 `rollcall.py` 與 `proper_noun_occurrences.py`（每次都查整個程式）改成只查改動的函式，整個程式的版本在里程碑跑；
  2. 各工具重複的建置合併成一次（整局差分、`emu`／`timing` 快照、`func_io` 的 C 版、replay 建置各自從 src/ 再建置）；
  3. 完整案例集改成每合併 200 個函式跑一次，開始與結束兩次照跑。
  需要改工具的砍法，在本票內改並附測試，同步 `verification.md` 與工具 `_index.md`。
- 依實測推算第 3 階段的總時間，寫進本票的 Comments，供實作票 36 排程。

前置票：[34：完整案例集起點](34-phase3-baseline-full-cases.md)

## Acceptance criteria

- [ ] 四種函式各一個，在獨立的 git worktree 完成：找行為差異（有就獨立 commit 修正）、可讀性改寫與英文標頭、靜態 review 對照紀錄、依關卡驗證
- [ ] 排隊合併：合併前照關卡重跑建置與機器碼比對，主線同期改動有交集時重跑執行期測試
- [ ] 合併後改 Ghidra、檢查 error bookmark 與呼叫慣例、決定 flow override 的去留、存檔、匯出快照、commit；合併佇列寫入涵蓋名單、golden 函式名單與主線建置
- [ ] 點名、Ghidra 對齊比對、英文檢查對這些函式零差異
- [ ] 每個函式的工作時間、等待時間與合併佇列每一步的時間都有紀錄；等待多於工作時已依序砍到不再太慢
- [ ] 每個函式的區塊涵蓋回報都已檢查：改變的區塊有被執行到，或已列進「只做靜態 review」清單並附理由
- [ ] 第 3 階段總時間的推算寫進 Comments
- [ ] 流程中發現的問題已修正或寫成排定的議題

依據：[spec](../spec.md)。

## Comments

- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果。「英文檢查對這個函式零差異」需要依函式篩選：src/ 取該函式定義（含標頭註解）所在的檔案行，Ghidra 取函式本體位址上的註解、函式符號、參數與區域變數；試做時在 `tools/english_check/` 加上與 `tools/ghidra_align/` 的 `--only` 相同語意的選項並附測試，第 36 張沿用。
- 第 24 張交接：處理每個函式時，跑 `python tools/proper_noun_occurrences/proper_noun_occurrences.py`，從 `workspace/proper_noun_occurrences/occurrences.tsv` 篩出 `side` 為 src 而位置在該函式內、或 `side` 為 ghidra 而 where 是該函式入口、本體內位址或其變數的列，逐處決定改或不改（同一個字串可能是別的名詞的正確寫法，或根本不是名詞；`ident` 列是對照表的正確識別字）。header 與資料的部分由第 2 階段處理。
