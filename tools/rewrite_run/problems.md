# 問題、重看、完成的判定與改名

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

`report` 與 `reports` 可在任何 worktree 執行（回報存在共用快取，`--unit` 與 `--role` 各是一個詞），其餘在主工作目錄執行。`kb`、`add`、`fix`、`revisit`、`verified` 自己 commit，要先設定[署名](queues.md#署名)。處理一個問題的順序：

1. agent 以 `report` 記下線索，`reports` 印出全部。範圍 `unit` 只關係這個單位，`process` 可能也影響其他單位，`kb` 是知識庫中過時或與 asm 不符的說法，不算流程問題。agent 在 workflow 的回傳中也標明 `process` 時，workflow 依它的門檻[停止派工](workflow.md#停止派工)。
2. 確認成立後以 `add` 記進帳本（印出編號），從根本修正、commit，再以 `fix` 記下修正的 commit。
3. `affected --fix C` 列出每個已合併的單位最新一次合併：單位、送件時所接的主線 commit 有沒有包含這個修正（`yes`、`no`，或沒有紀錄的 `unknown`）、走的路徑、那個主線 commit、合併 commit。這只是事實，哪些單位要重看由判斷者依問題的內容逐一決定。
4. `revisit` 點名要重看的單位，還沒合併的單位也可以點名。只收 `plan.py` 上次排出的單位名稱，填了成員名會被拒並指出它屬於哪個單位。之後重跑 `plan.py`，問題就會寫進它們的工作包。
5. 重看後不需要改動的單位以 `verified` 記下依據；要改的重新走兩條佇列。

每次 workflow 結束後執行 `kb`：它把新的 `kb` 回報抄進待修正清單 `.scratch/src-ghidra-refine-run/phase3_kb_followups.tsv` 並 commit，印出抄了幾則；沒有新的就不 commit。

`check` 在還有未修正的問題、待重看的單位或「待補第 2 層」的函式時列出並以結束碼 1 結束，都沒有時是 0。整個流程的規則見 [`verification.md`「流程問題與重看」](../../rebuild_info/verification.md#6-流程問題與重看)。

帳本是 `.scratch/src-ghidra-refine-run/phase3_problems.tsv`，重看的依據在同目錄的 `phase3_revisit_verified.tsv`；都由工具寫，不要手改。

## 已完成的判定

單位是否完成只看主線歷史的 commit trailer，沒有另外的狀態檔：

- **已合併**：有 `Rewrite-Unit` 的合併 commit，而且沒有還沒處理的重看要求。
- **已對齊**：已合併，而且最新一次合併之後有 `Ghidra-Unit`。
- **重看要求**（`Revisit-Unit`）在之後有 `Revisit-Verified`，或之後的合併是從已包含這個要求的主線 commit 送件時，才算處理過。要求提出時已經在佇列中的送件，合併了也不算。

## rename.py

```
python tools/rewrite_run/rename.py 舊名 新名 [--repo DIR] [--ghidra apply|skip|probe] [--probe-out DIR]
python tools/rewrite_run/rename.py --list 檔 [同樣的選項]
```

`--list` 一次改一整批，有一個名稱被拒就全部不改：檔案每行一組 `舊名 新名 [text]`，`text` 標示 Ghidra 沒有的名稱（巨集、參數、區域變數；這些名稱在 Ghidra 註解中要另外改），`#` 開頭是註解。

詞彙補充請求通過、header 與資料物件紀錄的定義改完之後執行；workflow 執行中由審核者在 Ghidra 對齊佇列的時段執行。它以完整識別字取代 `src/`、`tests/`（包括區塊涵蓋名單與 golden 函式名單）、`rebuild_info/records/` 與 Ghidra（名稱與註解）中的舊名，並記進改名紀錄。請求紀錄（`requests/`）維持原文。

`rebuild_info/records/` 的 `classify/`、`functions/`、`review/`、`emulation/` 中以函式名為檔名的紀錄，以及 `tests/emu/` 中以函式名為檔名的規格與它的知識庫核對紀錄（`rebuild_info/records/kb/tests/emu/`）一併改名。

`--ghidra` 預設 `apply`；`skip` 不動 Ghidra；`probe` 是測試用，改完收集 Ghidra 的事實到 `--probe-out`（必填）再回滾 Ghidra，檔案仍然會改。`--repo` 改別的 checkout 的檔案，預設是工具所在的這一個。

- 結束碼 2：拒絕，什麼都沒有改（例如新名已經有人用、目標檔已存在，或 Ghidra 沒有東西叫舊名）。
- 結束碼 1：某個步驟失敗。連不上 Ghidra 時通常還沒有改任何檔，其餘多半是檔案改了之後才失敗；以 `git status` 確認，有改動就依訊息還原再重跑。
- `left 檔:行號`：仍寫著舊名而工具不改的追蹤檔，逐處決定是改成新名還是刻意保留。

它不替 Ghidra 存檔，也不 commit。之後重新建置，執行 [`transcribe.py`、`renames.py`](../data_design/_index.md#平常要用的)與[點名](../rollcall/_index.md)，再存檔 Ghidra、[匯出快照](../ghidra_snapshot/_index.md)，與改名紀錄放在同一個 commit。

## 改名紀錄

`.scratch/src-ghidra-refine-run/phase3_renames.tsv`（`old new`，依改名的順序）由 `rename.py` 加列。

- **單位名稱不變**：成員函式改名後，單位、worktree、分支、工作包與 trailer 仍用原來的名稱，只有成員名單是新名。
- **還沒接上改名的 worktree**：Ghidra 已是新名而 worktree 的紀錄是舊名，點名時 `tools/rollcall/` 與 `tools/data_rollcall/` 會把名稱換回這個 checkout 的寫法再比對；合併時，工具把 worktree 的結果換成新名再寫進主線的名單。
- 對應依紀錄的順序進行，所以只能在結尾加列。worktree 與主線的紀錄各有對方沒有的列時，工具拒絕，要先接上主線；worktree 只是多出幾列（在裡面試改名）時不受影響。

## 退出紀錄

asm 證據確認某個遊戲函式其實是程式庫的函式時，它的單位不再存在。做這個改動的人把以它命名、已 commit 的單位記進 `.scratch/src-ghidra-refine-run/phase3_retired.tsv`（`unit reason`），與改動放在同一個 commit；沒有記時 `plan.py` 會因為已 commit 的單位不見而停下，記了而單位仍在工作清單中時同樣停下。
