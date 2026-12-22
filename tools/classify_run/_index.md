# classify_run — 全集逐筆歸類的派工與單位工具

第 1 階段（全集逐筆歸類）以 workflow 派工：一個處理單位（`tools/worklist/` 的一個函式或一組函式）交給一個判斷者，callee 的單位全部 commit 後才派。這裡的工具排出單位與順序、告訴判斷者「這個單位要寫哪些紀錄」與「這個單位寫完了沒有」，並在多個判斷者共用一個工作目錄時序列化 commit。它們不寫、也不修改任何紀錄；歸類與函式層級判斷全部由判斷者寫進 `rebuild_info/records/classify/` 與 `functions/`（格式見 `rebuild_info/records/_index.md`）。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `plan.py` | 每次啟動 workflow 前執行：點名、依共用尾段併組產生工作清單、讀出已 commit 的單位，寫成 workflow 載入的資料檔 |
| `classify.wf.js` | 第 1 階段的 workflow：依相依關係排程、每個單位派一個判斷者、Ghidra 卡死時重啟 |
| `unit.py` | 判斷者用的四個子命令：`todo`、`check`、`commit`、`done`（見下） |
| `test_plan.py`、`test_unit.py` | 對執行中的 Ghidra 實跑的測試 |

## 派工

```
python tools/classify_run/plan.py
```

接著以 Workflow 執行 `tools/classify_run/classify.wf.js`，參數 `{"plan": "<repo>/workspace/classify_run/plan/units.wf.js", "concurrency": 6}`（`plan` 給絕對路徑）；`limit` 限制這次最多派幾個單位（試跑用），`redo` 列出要重看的已 commit 單位（見下）。中斷後續跑時同樣先重跑 `plan.py`、再重新啟動（不需要 resume）：已 commit 的單位由 `done` 列出而跳過，中斷的單位留在工作目錄的紀錄檔由下一個判斷者讀過、檢查後接續。

- `plan.py`：清空 `workspace/classify_run/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄），對 `rebuild_info/records/` 跑點名（`rollcall/`，有任何失敗就停；`plan()` 的 `after_vocabulary` 參數改以詞彙設計之後的方式 `--overlap --transcribed` 點名，`tools/rewrite_run/plan.py` 以它取得同一組單位）；點名列出的共用尾段中 `only_closed_facts` 為 `no` 的每一處，把擁有者與全部進入者當成一個 `--group`（實作票 08 的決定），以這些組跑 `tools/worklist/`（`worklist/`，輸出記在 `worklist.log`，檢查必須通過）；最後寫出 `units.wf.js`，它是一個回傳 `{total, worklist, done, units}` 的 workflow 腳本（`units` 是 `units.tsv` 依處理順序的 `n unit level members deps`，`done` 是 `unit.py done` 的單位）。單位以成員函式命名；那個函式後來被詞彙補充請求改名時（`tools/rewrite_run/rename_log.py` 的改名紀錄），單位與 `deps` 仍用改名之前的名稱（`worklist/units/` 中它的清單檔也改成這個名稱），成員是今天的名稱。已 commit 的單位不是這次工作清單的單位時停下來：單位的組成在已完成的工作底下變了。例外是退出紀錄（`tools/rewrite_run/problems.md`「退出紀錄」）列出的單位：它的函式經 asm 證據確認是程式庫的函式、不再是遊戲函式；退出紀錄列出的單位仍在工作清單中時同樣停下來。`plan()` 的 `more_groups` 參數（以點名的事實呼叫、回傳更多要併的組）供 `tools/rewrite_run/plan.py` 加入暫存器共用狀態的組；因此併進較大單位的已 commit 單位不算變動，結果的 `more_groups` 列出這些組。第 1 階段本身不給這個參數。
- `classify.wf.js`：以 `workflow({scriptPath})` 載入資料檔。一個單位的 callee 單位都 commit 了才派，就緒的單位中上方 caller 鏈最長的先派（同樣長依處理順序），同時最多 `concurrency` 個。判斷者的提示寫明只讀 Ghidra、只寫成員的紀錄檔、不直接執行 git、每筆語意判斷都逐筆讀 asm 決定、要讀的證據與格式、`unit.py` 的用法；判斷者回傳 `done`（已 commit）、`partial`（工作量太大中途停止）、`ghidra_down` 或 `failed`。`partial` 重新派工接續（最多 6 次），`failed` 或沒有回應重派一次；`ghidra_down` 時暫停派工，由一個 agent 先檢查 Ghidra、確實不能服務才依 CLAUDE.md 的程序重啟，同時回報的判斷者只觸發一次重啟（開始後已重啟過的直接重派），重啟失敗就不再派新的單位。放棄的單位與等它的全部 caller 單位列在結果中。每 commit 一個單位印一行「n／N」。判斷者另外回傳 `followups`（要交給後續階段的發現，例如 src/ 的註解或命名與 asm 不符），結果的 `followups` 依單位彙整全部項目，收尾時整理到對應的票。
- `redo` 參數（單位名稱的陣列）：這些單位必須已 commit（不在工作清單或還沒 commit 就停下來）。它們在就緒的單位中最先派，提示改成「紀錄已存在，依 `rebuild_info/records/_index.md` 的類別定義逐筆對照 asm 重看、修正」並以 `unit.py commit --redo` 收尾，其餘規則相同；重看完的單位不重複計入「n／N」。一個單位的 callee 單位中有要重看的，要等重看完才派（原本已 commit 的 caller 不受影響）。重看放棄的單位擋住它還沒 commit 的全部 caller；結果的 `redo_not_done` 列出沒有重看完、也沒有放棄的單位。只重看時把 `limit` 設成 `redo` 的個數。
- `focus` 參數（絕對路徑）：一個回傳 `{單位: 說明}` 的 workflow 資料檔，格式同 `plan` 的資料檔（第一行 meta、第二行 `return`），放在 `workspace/classify_run/` 底下。列在其中的重看單位只重看說明中的事項（每一項都是待查的線索，判斷者讀 asm 後決定改或保留），不逐筆重看全部紀錄；每個單位都必須在 `redo` 中、說明不能是空的，否則停下來。
- 判斷者的暫存檔只能放在 `workspace/classify_run/tmp/<單位>/`（`unit.py` 每次清空 `workspace/classify_run/<單位>/`，所以不放在那裡）。
- `dry` 參數是不派任何 agent 的測試模式：每個單位立刻回答 `done`，`{ghidra_down: [...], partial: [...], fail: [...]}` 指定的單位第一次回答 `ghidra_down`、`partial`，或永遠回答 `failed`；結果列出同時執行的最大數、違反相依順序的派工（假判斷者也會在 callee 單位未完成或還沒重看完時丟出錯誤）、Ghidra 重啟次數、被重派的單位，以及重看單位的派工順序（`dispatch_head`）與重看完的單位。

## 執行

`todo`、`check`、`commit` 需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務；每次約 30 秒（`tools/rollcall/` 重新收集一次）。

```
python tools/classify_run/unit.py todo   --unit U --members F1,F2,...
python tools/classify_run/unit.py check  --unit U --members F1,F2,...
python tools/classify_run/unit.py commit --unit U --members F1,F2,... --n n --total N --summary 一行摘要 [--redo]
python tools/classify_run/unit.py done
```

- `--unit` 是單位名稱（成員中入口位址最低的函式，`tools/worklist/` 的 `units.tsv`），`--members` 是單位的全部成員。
- `todo`：以 `tools/rollcall/` 即時算出封閉事實，寫出成員中不是封閉事實的每個 key（每個都要有一筆逐筆歸類）到 `todo.tsv`（`func key kind instr text`，依成員、再依全集順序），以及成員的每條堆疊位址複製（每條都要被引用）到 `copies.tsv`（`func instr regs text`），並印出每個成員的筆數。
- `check`：把成員的紀錄檔（只有成員的）複製到 `records/`，對這份複本跑點名（不加 `--complete`），所以工作目錄中其他單位寫到一半的紀錄不會參與。另加單位的完整性：每個成員都有 `functions/<函式>.md`；有待判斷 key 的成員有 `classify/<函式>.tsv`，沒有的成員沒有這個檔；成員都是遊戲函式。印出每個成員的紀錄數與待決（`needs_callee`、`needs_review`）數；點名或完整性有任何失敗就以 exit 1 結束。
- `commit`：先做 `check`，失敗就不 commit。通過後取得 `workspace/classify_run/commit.lock` 上的作業系統檔案鎖（持有者結束時一定釋放，判斷者中途死掉也不會留下過期的鎖），確認這個單位還沒 commit 過，再只把成員的紀錄檔 add 並以 pathspec commit；別人已 stage 的檔案留在 index、不進這個 commit。訊息是「`rebuild_info/records: 第 1 階段全集逐筆歸類 n/N——<單位>（k 個函式、x 筆紀錄、待決 y 筆）：<摘要>`」，結尾有 `Classify-Unit: <單位>` trailer 與共同作者行。`n` 是單位在 `units.tsv` 的處理順序編號。成功時印出 commit hash 與這個 commit 實際含的檔案。`--redo` 用在重看過的單位：反過來要求單位已經 commit 過（沒有就拒絕），訊息的「n/N」後加「（依類別定義重看）」，trailer 相同（`done` 只列一次）；成員的紀錄檔與 HEAD 完全相同（重看後全部維持）時印出 `unchanged`、不 commit，以 exit 0 結束。
- `done`：列出 HEAD 歷史中帶 `Classify-Unit` trailer 的單位，給編排者在續跑時跳過。
- 輸出寫到 `workspace/classify_run/<單位>/`，每次先清空：`rollcall/`（這次的點名輸出與重新收集的證據）、`records/`（成員紀錄的複本）、`todo.tsv`、`copies.tsv`。`--work` 可改到 `workspace/` 底下的其他目錄，`--repo` 可改用其他 repository（測試用）。

## 測試

```
python tools/classify_run/test_plan.py
python tools/classify_run/test_unit.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/classify_run/test/`，每次先清空，只讀自己剛寫入的資料；commit 只進測試目錄下自建的 git repository。

`test_plan.py`（真實紀錄已是詞彙設計之後的狀態，以 `after_vocabulary=True` 執行 `plan()`）：

- 併組正好是同一次點名的 `shared_tails.tsv` 中 `only_closed_facts` 為 `no` 的每一處（擁有者加進入者），每組的成員在同一個單位，工作清單的 `reasons` 有每個 `group:`；`units.wf.js` 只有 meta 與一行 `return`，其中的單位與 `units.tsv` 逐列相同、編號是 1..N，工作清單檢查通過，每個單位都有清單檔；`done` 等於 `unit.py done`；已 commit 的單位不在工作清單中時停下來；退出紀錄列出的已 commit 單位不算（真實的退出紀錄只列已 commit 而不在工作清單中的單位），列出仍在工作清單中的單位時停下來；`--out` 不在 `workspace/` 底下時被拒。`more_groups` 由 `tools/rewrite_run/test_plan.py` 以真實的暫存器共用狀態紀錄實跑。

`classify.wf.js` 以 `dry` 模式實跑（預期的上層 caller 集合另由 `units.wf.js` 的相依關係獨立算出）：

- 全部單位都派出、同時最多 6 個、沒有違反相依順序；注入一個被大量呼叫的單位永遠失敗、兩個單位第一次回報 Ghidra 不能服務、一個單位第一次中斷時，失敗的單位重派一次後放棄、未派出的單位正好是它的全部上層 caller、兩個 Ghidra 回報只觸發一次重啟、其餘單位都完成。
- 加上 `redo`（全部已 commit 的單位）：最先派出的正好是這些單位、每個都重看完、其餘單位全部完成且沒有違反相依順序；`limit` 等於重看個數時只派出重看的單位；注入一個重看單位永遠失敗（加上兩個重看單位回報 Ghidra 不能服務、一個中斷）時，未派出的單位正好是它還沒 commit 的全部上層 caller、只重啟一次、其餘重看單位都重看完；`redo` 列出不在工作清單或還沒 commit 的單位時停下來。

`test_unit.py`：

- `todo` 列出的 key 正好是同一次執行寫出的全集中成員的 key 去掉封閉事實，依全集順序；堆疊位址複製與點名的 `stack_copies.tsv` 中成員的列相同。
- 真實的葉函式紀錄（`fd2_debug_print_ans_and_length`）通過，紀錄 3 筆、待決 0 筆；沒有任何 key 要判斷的成員只要有函式層級判斷就通過。
- 每種失敗都被擋下：缺函式層級判斷、有待判斷 key 卻缺逐筆歸類、沒有待判斷 key 卻有逐筆歸類、紀錄少一列（點名檢查 6）、成員不是遊戲函式；同一棵紀錄樹中其他函式的壞紀錄不影響這個單位，複本只含成員的檔案。
- `commit`：commit 只含成員的兩個檔案，訊息與 trailer 正確，別人已 stage 與未追蹤的檔案原樣留著；同一單位第二次 commit 被拒且 HEAD 不變；`check` 失敗時不 commit；`n` 超出範圍、空摘要、多行摘要、單位不在成員中都被拒。
- `commit --redo`：改過一筆紀錄後再 commit 一次，新 commit 只含改過的檔案（印出的檔案數也是 1）、訊息標明重看、trailer 相同、`done` 只列一次；紀錄全部維持時（從命令列執行）印出 `unchanged`、exit 0、HEAD 不變；還沒 commit 過的單位與 `check` 失敗時都不 commit。
- 兩個行程同時對同一個工作目錄 commit 不同單位：兩筆都成功，各自只含自己的檔案，`done` 列出兩者。
- 不合法的成員清單、單位名稱與不在 `workspace/` 底下的 `--work` 都被拒。
