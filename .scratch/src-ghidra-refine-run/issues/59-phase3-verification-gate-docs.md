# 59: 改寫驗證關卡文件

Status: ready-for-agent
Blocked by: 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 61, 62, 65, 66

## What to build

實作票 49～58、61、62、65、66 的工具都做好之後，把 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」改寫成下面的關卡，並同步同一份文件中受影響的段落。內容是 [第 3 階段的有效率測試策略](../../phase3-test-efficiency/map.md) 的定案結論；每一項的依據見地圖「Decisions so far」所連的測試策略票。各工具自己的機制說明由各工具票寫在它的 `_index.md`，這裡只寫關卡：什麼情況跑什麼、以什麼為通過。

### 要寫成的關卡

前兩級不變：只改註解、排版跑 `hash_check.py`；只改符號名稱跑 `eqcheck.py`。第三級「改到 code 或 data」改成：

**1. 受影響的函式與走哪條路徑**

- 建置（含組語逐條比對）後，以機器碼比對（實作票 50）比較這次的建置與 worktree 所接主線 commit 的建置（取自共用快取，實作票 49）。
- 受影響的函式 = 機器碼不同的函式 ＋ 引用內容不同的資料區段的函式。後面每一項都以這份名單為對象。
- **快速通道**：機器碼、資料與 LE 標頭全部相同，而且這個 commit 不是行為修正。只跑建置（含組語逐條比對）、機器碼比對、靜態 review 點名（`rollcall.py`），合併後照常做 Ghidra 對齊比對與英文檢查（`--only` 該函式）。改寫前已通過的執行期證據沿用，不重跑。這只證明「這次改寫沒有改變編譯結果」，不證明與原版一致；與原版一致由當初的證據與第 3 階段的找差異步驟負責。
- **完整路徑**：機器碼有任何不同，或這個 commit 是行為修正。一律跑下面第 2 項全部；判斷者不能憑閱讀差異（例如只是暫存器配置或指令順序不同）認定無害而跳過。
- 改寫風格不因快速通道受限，可讀性優先。

**2. 完整路徑的關卡**（在自己的 worktree，依序全過）

1. 組語逐條比對：建置本身就跑。
2. 第 1 層：靜態 review 對照紀錄依改動後的 src/ 更新，`rollcall.py` 末行 `failures 0`。
3. 第 3 層（整局差分）：`cases.py select <受影響函式> --run`。挑案例只看「案例有沒有進入這個函式」；重建版那一邊跑改寫後建置的區塊涵蓋率版，原版取共用快取；每個判定的檢查點都一致才通過。工具回報每個受影響函式的改變區塊有沒有被執行到。
   - 改變的區塊有沒有被執行到，看這次執行的結果，不看名單。有改變的區塊沒有被任何選中的案例執行到，該函式列進「只做靜態 review」清單，理由寫「案例集沒有走到」；原版沒有呼叫者的函式只做第 1 層，理由寫「原版沒有呼叫者」，兩種理由分開標示。不另補排程或模擬。
   - 行為修正的 commit 重跑進入過被修正函式的全部案例，不只最短集合。
4. 第 2 層（計算類函式）：`emu.py run`。重建版快照每個函式在自己的 worktree、用改寫後的建置重拍，只拍規格用到的章，不在函式之間共用；原版快照與原版輸出取共用快取。
5. 時序（手寫組語函式與時序敏感函式）：`timing.py count`、`func_io.py run`，快照規則同第 4 項。手寫組語函式兩份實作任一份改動，兩份都要重跑。
6. 自我回歸：
   - golden 只跑進入受影響函式的場景（依 golden 函式名單挑選，實作票 56）；一個場景都沒進入就不跑，也不必做 replay 建置。
   - 單元測試只在受影響函式與「受測函式及它們讀的表」有交集時跑，整個跑或整個不跑。
   - 期望值與原版 asm 衝突時，以原版為準修改測試。
   - **golden 的定位**：只證明「與上一次凍結的重建版相同」，跑的是 replay 建置不是正式 EXE，不能當作行為一致的證據；保留下來負責整局差分沒有比對的兩項：畫面比對與 `combat_attack` 的傷害公式 oracle。狀態比對保留，作為畫面比對有效的前提。
   - **重新凍結**：改寫的 commit 中 golden 不符就是失敗，修正程式，不重新凍結。行為修正的 commit，判斷者以 `fb2png.py` 把新畫面轉成圖片，與原版同一情境的畫面逐張對照，確認正確才以 `compare.py --bless` 重新凍結，與修正放在同一個 commit，對照結果寫進該 commit 的驗證紀錄交使用者過目；找不到原版同一情境的畫面可對照時不凍結，交使用者決定。
7. 更新 baseline（同現行第 6 項）。

**3. 合併前**（合併佇列一次通過一個）

- 接上主線最新進度後，只重跑建置（含組語逐條比對）與機器碼比對。
- 以機器碼比對求出主線在這段期間改了哪些函式（比較 worktree 原本接的主線建置與最新主線建置）。與本 worktree 的受影響函式沒有交集，而且兩邊沒有動到同一個資料物件或 header，就不重跑執行期測試；有交集或動到同一個資料物件或 header 時，重跑第 2 項的 3～6。
- 接上後的受影響函式若多出先前沒有的函式，多出的函式走完整路徑。

**4. 合併後**（合併佇列內，完成後才放下一個）

- 合併佇列把這個 worktree 跑出的區塊涵蓋結果寫進主線的涵蓋名單，跑過 golden 的把結果寫進 golden 函式名單；worktree 自己不 commit 名單。
- 主線新 commit 的建置存進共用快取，舊的依規則清掉。合併佇列到這裡就放下一個，不等 Ghidra。

**4b. Ghidra 對齊佇列**（與合併佇列分開，一次一個單位，依合併順序）

- 已合併的單位排進 Ghidra 對齊佇列（實作票 61）。簽章、參數名與型別、呼叫慣例、plate 由腳本依 src/ 寫入；區域變數名稱、漏建的 register 參數、flow override 的去留由改寫者處理。
- 檢查 error bookmark 與呼叫慣例、`ghidra_align.py --only` 與英文檢查（`--only`）零差異、存檔、匯出快照並 commit；一個單位做完才換下一個。
- 一個單位要兩條佇列都通過才算完成。

**5. 里程碑**（第 3 階段開始前、每合併滿 100 個單位、第 3 階段結束時；單位見實作票 61）

- 完整案例集用正式建置（不是涵蓋率版）只跑重建版，原版取共用快取：區塊涵蓋率版的 `_BSS` 位移或 0～1 tick 時間差才會顯現的錯誤，只有這裡抓得到。
- golden 與單元測試整套跑；golden 函式名單整份重新產生。

**6. 共用的限制**

- 所有 worktree 合起來同時最多 4 個 DOSBox-X（實作票 58），建置也算在內。
- 原版結果在共用快取中缺少或過期時，由工具自動重新產生；產生時同時不超過 4 個、沒有其他重負載。

### 同一份文件中要同步的段落

- 「原版 runtime 差分」的「畫面」一段，寫進整局差分不比對畫面的理由（[測試策略票 08](../../phase3-test-efficiency/issues/08-wgd-screen-compare.md)）：遊戲狀態穩定時原版畫面仍在動（人物踏步、游標閃爍、調色盤循環）；踏步格依迴圈圈數推進，連原版加速與不加速都不同；重建版讀到每個按鍵的 BIOS tick 與原版不同；試過的判準連原版自己跟自己比都會誤報。畫面的回歸由 golden 負責。
- 「playthrough golden」的「判定」一段與「各手段的分工」，改成上面 golden 的定位。
- 「靜置窗口的長度」、兩邊快照的讀法、涵蓋率的說明，與實作票 51、53、54 寫進工具 `_index.md` 的內容一致（工具票已改的不重複寫）。

## Acceptance criteria

- [ ] `verification.md`「改動 src/ 後的驗證關卡」照上面改寫；文件中每一條指令都實際跑過一次，跑不起來的修指令或修文件。合併佇列與 Ghidra 對齊佇列的指令以實作票 61 測試用的暫存 worktree 跑；里程碑的完整案例集指令在[第 34 張](34-phase3-baseline-full-cases.md)第一次實跑，跑不起來時由第 34 張修正文件
- [ ] 同一份文件中列出的段落已同步，沒有與工具 `_index.md` 重複或矛盾的說明
- [ ] 寫作規範：只寫最後的結論，不寫流水帳；改完重讀一遍
- [ ] `rebuild_info/_index.md` 與相關 `_index.md` 更新

依據：[spec](../spec.md)。

## Comments

- 來自第 66 張：「要寫成的關卡」第 2 項第 3 點的指令要帶比對結果，寫成 `cases.py select --changes <code_compare 的 compare.json> --run`（可再加函式名稱）：`--changes` 把比對結果的受影響遊戲函式加進挑選對象，也是回報改變區塊有沒有被執行到的依據；不給時只挑案例、跑區塊涵蓋率版，沒有改變區塊的回報。比對結果的新建置必須就是這次 src/ 的建置（`blockcov.py` 以 EXE 的 sha256 檢查）。第 4 項「合併後」寫入名單的指令是在主線 checkout 執行 `cases.py merge-lists <worktree>/workspace/wgd/block_results`；沒有資格寫名單的執行（含失敗）不留結果，主線原有的名單保留。
- 來自第 61 張（工具在 `tools/rewrite_run/`，細節見其 `_index.md`；`verification.md` 只寫關卡）：
  - 第 3 項「合併前」由合併佇列 `python tools/rewrite_run/merge_queue.py merge --unit <U>` 執行：接上主線（rebase）、重新建置與機器碼比對、比較所接的 commit 與主線最新的 commit。主線同期改動有交集（函式、資料區段、header 或資料物件紀錄）時回報 `rerun`、多出受影響函式時回報 `full_path`（同時有交集會一併列出），兩者都把已接上主線的分支交回改寫者：改寫者在自己的 worktree 重跑第 2 項的 3～6（多出的函式走完整路徑），再以 `merge_queue.py submit --gates-rerun` 送件；佇列不在原地等執行期測試。改寫者送件一律是 `merge_queue.py submit`（加 `--behavior-fix`、`--static-only <函式>=case|nocaller`）。
  - 第 4 項「合併後」的名單寫入、「只做靜態 review」清單（`rebuild_info/records/review/static_only.tsv`）、主線建置存快取都在 `merge_queue.py merge` 的 `merged` 之內；文件不必另寫 `cases.py merge-lists`／`golden_cov.py merge` 的手動指令。
  - 第 4b 項：`python tools/rewrite_run/ghidra_sync.py apply --unit <U> --members <成員>`（腳本寫入簽章、呼叫慣例與 plate）、改寫者處理其餘項目、`ghidra_sync.py finish ...`（`ghidra_align.py --only` 與 `english_check.py --only` 零差異、存檔前擋 error bookmark、匯出快照並 commit）。
  - 第 5 項里程碑由 `tools/rewrite_run/rewrite.wf.js` 在合併數到達倍數時停下派工並派一個 agent 依 `verification.md`「里程碑」執行；文件中的里程碑一節就是那個 agent 照做的內容。
  - 本票驗收「合併佇列與 Ghidra 對齊佇列的指令以第 61 張測試用的暫存 worktree 跑」：`tools/rewrite_run/test_merge_queue.py` 的 `Queue` 在實驗主線分支 `rr-test-main` 上建 worktree 的做法可以照用。
