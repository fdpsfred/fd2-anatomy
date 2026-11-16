# data_design — 資料物件設計的派工、套用關卡、一致性檢查與 `fix_off32_` 刪除

第 2 階段（詞彙設計）以資料物件為單位：一個單位是一個 struct 型別、一個全域或一張表、一組常數，或一批零散的 Ghidra 標籤。每個單位由一個設計者（判斷者）寫 `rebuild_info/records/data/<單位>.md`，另一個 agent 審核，通過後由同一時間只有一個的套用者照紀錄的「套用」一節改 src/ 與 Ghidra、過關卡、存檔、匯出快照並 commit。每批結束時做兩層式跨單位一致性檢查。這裡的工具只產生證據、點名、判定關卡等級與 commit，不設計、不認領、不寫紀錄；紀錄格式見 `rebuild_info/records/_index.md` 的 `data/` 一節。

| 檔案 | 內容 |
| --- | --- |
| `plan.py` | 每次啟動 workflow 前執行：依編排者的單位清單與 key 清單，為每個單位列出候選紀錄、Ghidra 面的項目、struct 位移彙整與分派的後續事項，列出還沒有單位涵蓋的紀錄、Ghidra 項目與 `uint32` 全域，寫出 workflow 載入的資料檔 |
| `design.wf.js` | 第 2 階段的 workflow：每個單位設計 → 審核（退回時交回設計者，最多 3 輪）→ 套用（單一佇列）；Ghidra 卡死時等套用者停下再重啟；可分批（`limit`）、重看已 commit 的單位（`redo`），有不派 agent 的 `dry` 測試模式 |
| `unit.py` | `check`（單位紀錄的資料點名，事實收集排隊並依 Ghidra 狀態共用）、`commit`（存 Ghidra、匯出快照、擋 error bookmark、commit）、`done` |
| `apply.py` | 套用者的關卡：`begin` 確認 src/ 與 Ghidra 都和 HEAD 一致後建置並保留 map，`reset` 放棄套用，`gate` 判定 FD2.EXE 的變化等級並列出換位的全域與取址使用處，`ghidra` 列出 Ghidra 相對 HEAD 的變化 |
| `GhidraState.java` | 回報 Ghidra 目前程式有沒有未存的修改、修改序號、存檔時間與開啟的程式物件（Ghidra 行程的啟動時間加物件識別），`digest` 參數另外印出全部 reference 與 equate 的 SHA-256（文字快照不含這兩者）；`unit.py` 的快取鍵、`apply.py` 的狀態檢查 |
| `consistency.py` | 一致性檢查第一層：已 commit 紀錄的詞彙索引、可疑群組、退回紀錄的點名、header 命名格式 |
| `consistency.wf.js` | 一致性檢查第二層：每個可疑群組派一位判斷者，回傳要重看的單位與意見（`design.wf.js` 的 `redo` 參數） |
| `fix_off32_purge.py`、`PurgeFixupLabels.java` | 逐一檢查並刪除 `fix_off32_` 封閉事實 |
| `test_data_design.py` | 對執行中的 Ghidra 實跑的測試 |

## 單位清單與 key 清單

編排者寫的 TSV，欄位 `unit seeds followups note`（目前的清單在 `.scratch/src-ghidra-refine-run/data_units.tsv`），新單位只加在最後（單位編號是列的順序，寫進 commit 訊息）。`unit` 是紀錄檔名（`data/<unit>.md`）；`followups` 是分派給這個單位的 `.scratch/src-ghidra-refine-run/phase1_followups.tsv` 編號（只能是第 32 張的）；`seeds` 以逗號分隔，說明到哪裡找證據，不是結論，可以空白（只靠 key 清單的單位）：

| 種子 | 找到的東西 |
| --- | --- |
| `struct:<型別>` | `target` 以反引號寫出這個型別的紀錄；反編譯器把立即數的使用點解析成這個型別欄位（`m:f:<型別>.`）的紀錄 |
| `name:<識別字>` | `target` 以反引號寫出它的紀錄；立即數用在這個名稱的全域上（`m:g:<名稱>`）的紀錄 |
| `range:<起>-<迄>` | 存取位址 起～迄−1 的 key 的紀錄（`tools/data_evidence/` 的 `access.tsv`），以及範圍內的 Ghidra 標籤、沒有名稱的位址、沒有 fixup 支持的引用與資料定義缺陷；迄必須大於起 |
| `param:<函式>#<k>` | 立即數的使用點是該函式第 k 個參數（從 0 起算）的紀錄 |

**key 清單**：單位清單旁的 `data_unit_keys/<單位>.tsv`（欄位 `key from note`）是編排者逐筆指派給該單位的紀錄：已 commit 紀錄退回（`-`）的 key 依它的說明指派給應屬的單位、後續事項點名的 key 等。`from` 寫出處（例如 `data/runtime_char.md`）。一個 key 只能在一份清單中；清單的檔名必須是單位清單中的單位。這些 key 是該單位的候選（`why` 寫成 `keys:<出處>`），一致性檢查也以它核對退回的 key 最後被誰認領。

候選紀錄只取類別 `named_const`、`struct_field`、`field_selector`、`field_offset`、`global`（`required` 為 `yes`：最後都必須被某個資料物件認領）以及 `array_elem`、`block_range`、`local_array_elem`、`stride_part`（`required` 為 `no`：設計改了它引用的名稱時才認領）。

## 每一批的流程

1. `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`：讀它印出的沒分派的後續事項與三份未涵蓋清單，必要時調整單位清單或 key 清單後重跑。
2. 以 Workflow 執行 `tools/data_design/design.wf.js`，參數 `{"plan": "<repo>/workspace/data_design/plan/units.wf.js", "concurrency": 6, "limit": <這批的單位數>}`（`plan` 給絕對路徑；`rounds` 是設計與審核的來回輪數上限，預設 3）。
3. 結果的 `full_gate`（FD2.EXE 有無法避免的差異）由編排者照一般改動過完整關卡；`failed` 的每個單位由編排者讀原因後處理；`stopped` 表示 workflow 停下（Ghidra 重啟失敗，或套用時 src/、Ghidra 與 HEAD 不一致而無法自動恢復），處理後再從步驟 1 續跑。
4. 讀這批 commit 的紀錄中「## 重大翻案」與「## 交出的事項」：重大翻案給使用者白話摘要，交出的事項逐項分派到議題或單位（退回的 key 寫進 key 清單）。
5. 重跑 `plan.py`，再跑 `python tools/data_design/consistency.py --units .scratch/src-ghidra-refine-run/data_units.tsv`。退回紀錄的點名失敗與命名格式問題由編排者處理；有可疑群組時以 Workflow 執行 `tools/data_design/consistency.wf.js`（參數 `{"groups": "<repo>/workspace/data_design/consistency/groups.wf.js"}`），把每組的裁決寫進 `.scratch/src-ghidra-refine-run/consistency_judged.tsv`（`group kind verdict note`；`verdict` 是 `consistent`、`revise` 或 `resolved`，`note` 必填），回傳的 `redo` 交給下一次 `design.wf.js`（參數 `redo`；重看的單位必須在 `units.wf.js` 中，不用 `--only` 時全部單位都在）。重看 commit 後，或設計者在紀錄中寫明不同意的理由後，編排者把該組改寫成 `resolved`；`revise` 的群組在那之前一直是可疑群組。判斷者回傳 `unable`（例如 Ghidra 不能服務）的群組不寫裁決，下次重新派工。
6. 中斷後續跑同樣從步驟 1 開始：已 commit 的單位（`Data-Object` trailer）跳過；設計到一半的紀錄檔留在工作目錄，下一位設計者讀過後接續；紀錄已審核通過但還沒 commit 的單位（`plan.py` 判定 `stage` 為 `reviewed`）直接排入套用；套用中斷留下的 src/ 修改由下一位套用者 `reset`，Ghidra 若有任何 commit 都沒描述的修改，`begin` 拒絕並讓 workflow 停下。

收尾時 `python tools/data_rollcall/data_rollcall.py --complete` 零失敗（含檢查 10 全部認領、檢查 11 全部 `uint32` 全域已決定型別），`consistency.py` exit 0。

## plan.py

```
python tools/data_design/plan.py --units UNITS.tsv [--only U1,U2] [--out DIR]
```

清空 `workspace/data_design/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄），以 `unit.py` 的事實快取取得資料點名的事實（`facts/`），對 HEAD 已 commit 的紀錄（與 `unit.py check` 相同，其他單位寫到一半的紀錄不算）跑資料點名，並在 `facts/data_evidence/` 寫出資料證據（設計者讀的 `items.tsv`、`access.tsv`）。每個單位寫出 `units/<單位>/` 的：

- `records.tsv`：`key func class required target note basis why also`；`why` 是找到它的種子或 `keys:<出處>`，`also` 是同樣列出它的其他單位。
- `ghidra.tsv`：`kind addr label place detail`，範圍內不是 `fix_off32_` 封閉事實的標籤、`DAT_`、引用，以及範圍內或候選 key 上的缺陷（overlay 空間的項目不在任何範圍內）。
- `fields.tsv`：有 `struct:` 種子時，候選 `target` 中寫成「型別 +0x..」的每個位移、筆數、類別與前 8 個 key，只是閱讀輔助。
- `followups.tsv`：`n text`。

另外寫出 `uncovered_records.tsv`（`key func class target subject`：詞彙類別中沒被已 commit 紀錄認領、也沒被任何單位列為候選的紀錄）、`uncovered_ghidra.tsv`（還沒有歸宿、也不在任何單位範圍或候選 key 上的 Ghidra 項目）、`uncovered_uint32.tsv`（檢查 11 封閉清單中還沒決定型別、也沒有單位以 `name:` 或範圍涵蓋的全域）、`open_items.tsv`（`kind addr label`：此刻全部還沒有歸宿的標籤、`DAT_`、引用與沒有例外的缺陷，`unit.py` 的 final 檢查以它找出套用新造出的項目），以及 `units.wf.js`（回傳 `{total, dir, done, done_commits, units}`，`done_commits` 是每個已 commit 單位最新的 commit，每個單位帶 `stage`：`new`、`started`（工作目錄有紀錄檔、沒有審核兩行）或 `reviewed`（有 `審核結果：通過`））。`--only` 只把列出的單位放進資料檔（其他單位仍會產生證據）。單位清單或 key 清單格式錯、種子格式錯、範圍是空的、後續事項編號不是數字、不存在或不屬於第 32 張、已 commit 的單位不在清單中時停下來；第 32 張的後續事項沒有分派給任何單位的編號會印出來。

## design.wf.js

每個單位依序經過設計、審核、套用。設計者與審核者同時最多 `concurrency` 個，套用者一次一個（套用改 src/ 與 Ghidra 並匯出整個程式的快照，必須序列化）。

- 設計者只讀 Ghidra、只寫自己的 `data/<單位>.md` 與 `exceptions/data_<單位>.md`，寫完以 `unit.py check --stage design` 零失敗為準；紀錄檔已存在就讀過後接續（刪掉審核兩行）。重大翻案與交出的事項寫在紀錄中，不只回傳。
- 審核者獨立讀 asm 逐項檢查，通過時加上紀錄的審核兩行，退回時列出意見交回設計者（超過 `rounds` 輪就放棄這個單位）。
- 套用者只照「套用」一節做：`apply.py begin` → 改 src/ → `apply.py gate` → 改 Ghidra → `apply.py ghidra` → `unit.py check` → `unit.py commit`。放棄套用前改回 Ghidra 並以 `apply.py reset` 確認恢復；回傳 `blocked`（清單有錯）、`changed`（FD2.EXE 有無法避免的程式碼或資料差異，交編排者走完整關卡）或 `state`（src/ 或 Ghidra 無法恢復成 HEAD，workflow 停下）。回傳 `done` 時 commit 必須是十六進位 hash，否則算失敗重派（`unit.py commit` 對已 commit 的單位直接回報先前的 commit，重派不會重複 commit）。
- 任何 agent 回報 Ghidra 不能服務時，由一個 agent 檢查、確實不能服務才依 CLAUDE.md 的程序重啟；同一個世代的回報只觸發一次。重啟前先等正在執行的套用者結束，套用者的未存修改不會在套用途中被重啟丟掉。
- `limit`：這次只取未完成單位中編號最小的幾個（一批）。`redo`：`{單位: [意見]}`，已 commit 的單位依一致性判斷者的意見重看（設計者刪掉審核兩行後修改，審核後由套用者以 `unit.py commit --redo <計畫中該單位的 commit>` 再 commit 一次）。workflow 停下時還沒做完的單位列在 `not_finished`，不算放棄。
- 結果列出每個單位的 commit 與關卡等級、交完整關卡的單位、放棄的單位與原因、沒做完的單位，以及 workflow 是否停下。
- `dry`：不派任何 agent，假設計者／審核者／套用者依參數回答（`ghidra_down`、`partial`、`revise`、`blocked`、`changed`、`state`、`apply_down`），後面的單位設計得比較久、套用者最久，好讓重啟與套用交錯；結果另外列出同時執行的設計與審核最大數、同時套用的最大數、重啟次數、重啟開始時有套用者在跑的次數與被重派的呼叫。

設計者與審核者的暫存檔只能放在 `workspace/data_design/tmp/<單位>/`。

## unit.py

```
python tools/data_design/unit.py check  --unit U [--stage design|final]
python tools/data_design/unit.py commit --unit U --n n --total N --summary 一行摘要 [--redo COMMIT]
python tools/data_design/unit.py done
```

- 事實：每次檢查都在 `workspace/data_design/collect.lock` 的作業系統檔案鎖下取得事實，同一時間只有一個收集（約 1 分鐘，6 個設計者同時收集會壓垮 1 GB heap 的 Ghidra）。`GhidraState.java` 回報的狀態鍵（沒有未存修改時是存檔時間，否則是開啟的程式物件與修改序號）與 `workspace/data_design/facts_cache/` 的鍵相同就沿用；收集期間狀態變了就丟掉重收。每個檢查把快取複製到自己的目錄再載入（載入會在事實旁寫證據檔）。
- `check`：把 `rebuild_info/records/` 複製到 `workspace/data_design/<單位>/records/`，其中 `data/` 與 `exceptions/` 只放 HEAD 已 commit 的紀錄加上這個單位自己的檔，跑資料點名，只報告點到單位檔案的失敗。`--stage design` 不要求審核兩行，也不要求 src/ 寫法的識別字已在 header、全域型別的名稱已在 src/ 與 Ghidra（套用才會加進去）；`--stage final`（預設）另外要求 `records.tsv` 中 `required` 為 `yes` 的每一筆都在紀錄對應表中（認領或 `-`），而且 `ghidra.tsv` 的每個項目都已有歸宿（依資料點名的歸宿與缺陷清單判定：標籤、`DAT_`、引用的歸宿不是 none，缺陷有例外或已不存在），也沒有 `open_items.tsv` 以外新的無歸宿項目（例如套用者把標籤改成紀錄與 src/ 都沒有的名稱、新增引用、造出新的缺陷）。
- `commit`：單位已 commit（重派的套用者）時印出先前的 commit、不做任何事、exit 0。否則先做 final 的 `check`，失敗就不 commit；通過後在 `workspace/data_design/commit.lock` 的鎖下透過 Ghidra MCP 存檔 FD2.LE、以 `tools/ghidra_snapshot/` 匯出快照，快照有 error bookmark（`bookmarks.txt` 中型別 `Error` 的列）就拒絕，再把單位的紀錄檔與 `src/`、`tests/`、`ghidra_snapshot/`、`tools/src_refine/data/` 加入並以 pathspec commit，印出 `committed <hash>`，最後把新的 HEAD 與 Ghidra 的 reference／equate 指紋寫進 `workspace/data_design/ghidra_state.txt`（`apply.py begin` 以它檢查）。訊息是「`rebuild_info/records: 第 2 階段資料物件設計 n/N——<單位>（認領 x 筆紀錄、Ghidra 項目 y 個）：<摘要>`」，結尾有 `Data-Object: <單位>` trailer 與共同作者行。`--redo COMMIT`（只用於已 commit 的單位，COMMIT 是重看開始時該單位的 commit）把 `n/N` 換成「重看」；該單位最新的 commit 已不是 COMMIT（這次重看已 commit，重派的套用者）時印出它、不做任何事、exit 0。
- `done`：列出 HEAD 歷史中帶 `Data-Object` trailer 的單位與最新的 commit。

## apply.py

```
python tools/data_design/apply.py begin --unit U
python tools/data_design/apply.py reset
python tools/data_design/apply.py gate
python tools/data_design/apply.py ghidra
```

- `begin`：`src/`、`tests/`、`tools/src_refine/data/` 有任何修改或未追蹤檔就拒絕（exit 2，前一次套用留下的，先 `reset`）。接著確認 Ghidra 是 HEAD 描述的狀態，不是就拒絕（exit 3，Ghidra 有任何 commit 都沒描述的修改，只有編排者能判斷是誰的）：把快照匯出到 `ghidra_snapshot/`（續跑以重新匯出為準，不還原快照）並與 HEAD 比較，再把 reference 與 equate 的指紋（快照不含這兩者，而套用清單可能刪除引用）與 `ghidra_state.txt` 為 HEAD 記錄的比較。沒有為 HEAD 記錄指紋時（新的 workspace/），已存檔且快照與 HEAD 相同的 Ghidra 視為 HEAD 的狀態並記錄它的指紋，有未存修改則拒絕（沒有依據可以擔保）。全部相同但 Ghidra 回報有未存修改（套用者手動改回的）就存檔，讓下一次存檔只含該單位的修改。然後建置並把 map 與 EXE 存成 `workspace/data_design/apply/before.map`、`before.exe`，單位寫進 `unit.txt`。Ghidra 經 MCP 的修改沒有 undo 可用，關閉程式會跳出擋住 GUI 的對話框，所以 Ghidra 的還原由套用者逐項改回，工具只負責驗證。
- `reset`：只在 `begin` 之後可用。把三個路徑恢復成 HEAD（已追蹤的檔還原、未追蹤的檔刪除；`begin` 已確認開始時沒有未追蹤檔），再做 `begin` 的 Ghidra 比較（不同就 exit 3）。
- `gate`：再建置一次並判定 `identical`（與 `before.exe` 逐 byte 相同）、`eqcheck PASS[STRICT|RELOC]`、`changed`（程式碼或資料變了，exit 1）或 `broken`（`hash_check.py` 沒有輸出、`oob_index_audit` 異常結束，沒有判定，exit 1）。印出 eqcheck、`hash_check.py`、`oob_index_audit` 的結束碼與輸出末行、新 EXE 的 sha256；比對前後兩份 map 中每個模組資料符號的相鄰關係，列出換位的全域與只在一邊的符號；列出 src/ 中每個換位全域的取址使用處：`&` 取址、轉型、陣列名稱不以索引使用（退化成指標，宣告本身除外）、內嵌組語（`#pragma aux` 以反斜線續行的各行、`[名稱`、`offset 名稱`）。全部寫進 `workspace/data_design/apply/gate.txt`。這些只是證據：換位是否安全由套用者依 `rebuild_info/equivalence/rules.md`「相鄰性不變式」逐一判斷，baseline 由套用者更新（`tools/src_refine/data/baseline_hash.txt` 與 `eqcheck.py --gen`）。
- `ghidra`：把快照匯出到 `workspace/data_design/apply/snapshot/` 並與 HEAD 比較，印出不同的檔與變更行數、每個入口有變的函式（新舊兩行，供對照 `rebuild_info/equivalence/watcom_abi.md` 檢查呼叫慣例）、reference 與 equate 是否與 HEAD 的指紋不同（只有套用清單新增或刪除引用、equate 時才該不同）與 error bookmark（有就 exit 1）。

## consistency.py 與 consistency.wf.js

```
python tools/data_design/consistency.py --units UNITS.tsv [--plan DIR] [--out DIR]
```

第一層。讀 HEAD 已 commit 的設計紀錄、src/ 的 header、單位清單與 key 清單、`plan.py` 的候選清單（`--plan`，預設 `workspace/data_design/plan/`）與已裁決的群組（單位清單旁的 `consistency_judged.tsv`，欄位 `group kind verdict note`，由編排者依第二層的裁決寫入；只有 `consistent` 與 `resolved` 的群組不再列出），寫進清空的 `workspace/data_design/consistency/`：

- `index.tsv`：`unit key func class value subject src note`，每筆認領與退回；`value` 是立即數，`subject` 是它用在哪個參數、欄位或全域。
- `suspects.tsv`：`group kind detail units keys`，要交判斷者看的群組：`value_names`（同一個值用在同一個位置卻有不同寫法）、`name_values`（同一個識別字寫給不同的值）、`enum_twice`（同一個常數名定義在多個 enum）。群組編號由種類、位置與成員算出（`enum_twice` 以 header 與 enum 名稱、不含行號），成員增加就是新群組。
- `groups.wf.js`：第二層 workflow 的資料。
- `releases.tsv`：`key func class released_by note destination status`，退回紀錄的點名：`claimed`（被 key 清單指派的單位認領，沒有清單指派時被任何單位認領）、`pending`（在 key 清單或未 commit 單位的候選中等待），或 `FAIL`（被清單指派以外的單位認領、指派的單位已 commit 卻沒認領、沒有任何去處）。
- `naming.tsv`：`file line kind name rule`，header 中違反 `rebuild_info/src_conventions.md` 封閉格式規則的識別字（enum 常數要大寫底線；struct 欄位、struct／union／enum／typedef 名稱要小寫底線，型別名不加 `_t`）。

有可疑群組未裁決、退回點名失敗或命名格式問題時 exit 1；一批在這裡 exit 0 才算結束。腳本不判斷兩種寫法是否同義。

第二層 `consistency.wf.js`（參數 `{"groups": "<groups.wf.js 的絕對路徑>", "concurrency": 6}`）：每個群組一位判斷者，只讀該組的紀錄與 asm，回傳 `consistent`、`revise`（每個要改的單位與意見）或 `unable`（無法讀 asm，列在 `unanswered`，下次重新派工）。結果的 `redo` 物件直接當 `design.wf.js` 的 `redo` 參數。`dry` 參數（`{revise: [群組], unable: [群組]}`）不派 agent。

## fix_off32_purge.py

```
python tools/data_design/fix_off32_purge.py            # 只檢查，不改 Ghidra
python tools/data_design/fix_off32_purge.py --apply    # 刪除、存檔、驗證
```

`PurgeFixupLabels.java` 逐一檢查每個名稱以 `fix_off32_` 開頭的已存符號是否符合三個條件（名稱是 `fix_off32_` 加 8 位小寫十六進位的 LABEL、來源 ANALYSIS、它的位址正好是一筆 LE fixup 的 site；一個位址最多是一筆 fixup 的 site），每個符號一列寫進 `checked.tsv`（`addr name type source name_ok source_ok fixup_ok closed deleted`）；`apply` 參數才刪除，而且只刪三個條件都成立的。`fix_off32_purge.py` 另以 `tools/data_evidence/DataFacts.java`（資料點名用的事實）獨立算出封閉事實，兩邊不同就停下來；`--apply` 刪除後透過 Ghidra MCP 存檔，再收集一次事實，確認封閉事實全部消失、刪掉的正好是封閉事實、其他 `fix_off32_` 標籤原樣保留。不符合條件的符號逐一印出，交判斷者處置。輸出在 `workspace/data_design/fix_off32/`（`check/`、`facts_before/`，`--apply` 另有 `apply/`、`facts_after/`）。刪除後要把重新匯出的快照放進同一個 commit。

## 測試

```
python tools/data_design/test_data_design.py
```

需要 Ghidra 開著 FD2.LE，而且 Ghidra 與 HEAD 的快照一致；workflow 腳本以 pip 套件 `mini-racer`（V8）執行。輸出寫到 `workspace/data_design/test/`，每次先清空，只讀自己剛寫入的資料；commit 只進測試目錄下自建的 git repository；不改 Ghidra（快照匯出到測試目錄，`begin` 的 Ghidra 比較寫回 `ghidra_snapshot/` 的是相同的內容）；真實 map 的測試會執行正式建置。

- 單位清單：正確的清單讀出單位、種子與後續事項；欄名錯、種子空白、範圍不是 8 位十六進位、範圍是空的、未知的種子種類、單位重複、單位名稱不合法、後續事項不是數字都被拒。
- 事實快取：Ghidra 狀態鍵連續兩次相同；狀態沒變時第二次取事實不重收（快取鍵檔不變）、內容與第一次逐 byte 相同；鍵的兩種形式。
- 候選：`param:` 種子的結果與 `tools/evidence/` 的 `imm.tsv` 獨立篩出的相同；`range:` 種子與資料證據的存取列獨立篩出的相同；`struct:` 種子的每一筆都以反引號寫出型別或被解析成該型別的欄位，反過來每筆以反引號寫出型別的候選類別紀錄都被找到；位移彙整遞增並含 +0x3C 與 +0x4E，以型別名開頭的較長識別字不算；每個缺陷都轉成 Ghidra 項目，overlay 空間的 `mid` 缺陷不再讓計畫中斷。
- `plan.py`：以真實單位清單加一個只有 key 清單的單位執行：`units.wf.js` 只有 meta 與一行 `return`，`--only` 只放列出的單位，`stage` 依紀錄檔判定，`done` 與 HEAD 相同；範圍內的標籤與分派的後續事項寫進證據；`required` 與類別一致；key 清單的 key 以 `keys:<出處>` 列入；資料證據的 `access.tsv`、`items.tsv` 存在；`uncovered_records.tsv` 正好是沒被認領也沒被列為候選的詞彙類別紀錄，三份未涵蓋清單的筆數與回傳相同；`--only` 列出不存在的單位、輸出目錄不在 `workspace/` 底下、key 清單的單位不存在、key 不存在、key 在兩份清單、缺出處、欄名錯時被拒。
- `unit.py`（在自建的 git repository）：完整紀錄的 final 檢查通過；缺審核兩行時 final 失敗、design 通過；`required` 候選沒有列出時 final 失敗、design 通過；識別字不在 header 時 final 失敗、design 通過；單位的 Ghidra 項目沒有歸宿時 final 失敗；工作目錄中其他單位的壞紀錄不影響檢查；從 `open_items.tsv` 拿掉一個無歸宿的標籤（如同套用新造出的）時 final 失敗、design 通過；commit 只含單位的紀錄、帶 trailer、印出 hash，`done` 列出它與 hash；同一單位再 commit 回報先前的 commit 而不新增；`--n` 超出範圍被拒；`--redo <commit>` 以「重看」再 commit 一次，同一次重看重派時回報重看的 commit 而不新增，對沒 commit 的單位被拒。
- `apply.py`：自建的 map 算出換位與增減的符號；真實建置的 map 中，src/*.c 定義的每個 `data_fd2_` 全域都是定義它的檔案所屬模組的資料符號；取址掃描以 src/ 中已知對陣列元素取址的一行，以及一個自建的原始檔驗證每種形式（宣告、索引、純量讀取與運算不算，陣列退化、轉型、`&`、`#pragma aux` 內的名稱算）；入口有變的函式只列出改了呼叫慣例的那一個；狀態檢查（以測試目錄中的指紋紀錄檔）：沒有為 HEAD 記錄指紋時記下已存檔 Ghidra 的指紋，指紋連續兩次相同，記錄後再檢查通過，`ghidra` 列出零個不同的檔、reference 與 equate 與 HEAD 相同、零個 error bookmark，記錄的指紋不同時拒絕（exit 3）；沒有 `begin` 時 `reset` 被拒；error bookmark 從快照格式讀出。
- `consistency.py`：自建的認領中，同值同位置不同寫法、同名不同值、同名常數在兩個 enum 各成一組，成員增加時群組編號改變，enum 換行時 `enum_twice` 的編號不變；裁決檔只排除 `consistent` 與 `resolved`，未知的裁決或沒有說明被拒；退回點名的五種狀態（被任何單位認領、被清單以外的單位認領、清單指派等待中、候選等待中、沒有去處）；自建 header 的命名格式問題正好是匈牙利式欄位、小寫常數與 `_t` 型別；以真實單位清單執行，索引的單位都是已 commit 的單位。
- `design.wf.js`（dry）：8 個單位、同時 3 個時全部 commit，設計與審核同時不超過 3 個、套用同時 1 個；後面的單位在前面的單位套用中回報 Ghidra 不能服務、套用者也回報一次時全部 commit、重啟開始時沒有套用者在跑（拿掉等待套用者的那一行，這個數字會變成 1）；兩個世代的回報各重啟一次；退回一次的單位第 2 輪通過、一直退回的單位 3 輪後放棄、`blocked` 放棄、`changed` 交完整關卡、`partial` 重派接續；`state` 讓 workflow 停下，該單位放棄、其餘單位列為沒做完；`limit` 只取最前面的單位、`reviewed` 的單位直接套用、`redo` 重看已 commit 的單位且不增加 commit 數，`redo` 指定沒 commit 的單位時拒絕。
- `consistency.wf.js`（dry）：裁決 `revise` 的群組把每個單位的意見併進 `redo`；`unable` 的群組不算裁決，列在 `unanswered`。
- `fix_off32_purge.py` 的 check 模式：檢查的符號正好是事實中全部 `fix_off32_` 標籤、沒有刪除任何東西、判定的封閉事實與資料點名相同，檢查後的事實與檢查前相同。`--apply` 的正確性由工具本身刪除後的三項驗證保證。
