# data_design — 資料物件設計的單位清單、派工、套用、一致性檢查、轉錄與 `fix_off32_` 刪除

第 2 階段（詞彙設計）以資料物件為單位：一個單位是一個 struct 型別、一個全域或一張表、一組常數，或一批零散的 Ghidra 標籤。每個單位由一個設計者（判斷者）寫 `rebuild_info/records/data/<單位>.md`，另一個 agent 審核，通過後由同一時間只有一個的套用者照紀錄的「套用」一節改 src/、以腳本把設計套用到 Ghidra、過關卡、存檔、匯出快照並 commit。每批結束時做兩層式跨單位一致性檢查。這裡的工具只產生證據、轉換格式、點名、判定關卡等級、依紀錄機械套用與 commit，不設計、不認領、不決定任何寫法；紀錄格式見 `rebuild_info/records/_index.md` 的 `data/` 一節。

| 檔案 | 內容 |
| --- | --- |
| `draft_units.py` | 依封閉事實排出單位清單的草稿（每筆待認領的紀錄與每個 Ghidra 項目各有一個落點），並列出基礎詞彙判斷者要看的值 |
| `plan.py` | 每次啟動 workflow 前執行：依編排者的單位清單與 key 清單，為每個單位列出候選紀錄、Ghidra 面的項目、struct 位移彙整與分派的後續事項，列出還沒有單位涵蓋的紀錄、Ghidra 項目與 `uint32` 全域（已有型別列、或標籤的處置是 `對應` 的不算），寫出 workflow 載入的資料檔。已 commit 的單位都要在單位清單中，否則停下；紀錄檔已被之後的 commit 刪除的單位（它設計的程式碼已不在 src/）不算 |
| `design.wf.js` | 第 2 階段的 workflow：每個單位設計 → 審核（退回時交回設計者，最多 3 輪）→ 套用（單一佇列）；Ghidra 卡死時等套用者停下再重啟；可分批（`limit`）、重看已 commit 的單位（`redo`），有不派 agent 的 `dry` 測試模式 |
| `decisions.py` | 設計紀錄的決定表（`## 決定`、`## 個別決定`）與它展開成 `## 紀錄對應` 的格式轉換 |
| `unit.py` | `expand`（把決定表展開成 `## 紀錄對應`）、`check`（單位紀錄的資料點名，事實收集排隊並依 Ghidra 狀態共用）、`commit`（存 Ghidra、匯出快照、擋 error bookmark、commit）、`done` |
| `apply.py` | 套用者的關卡：`begin` 確認 src/ 與 Ghidra 都和 HEAD 一致後建置並保留 map，`reset` 放棄套用，`gate` 判定 FD2.EXE 的變化等級並列出換位的全域與取址使用處，`ghidra` 列出 Ghidra 相對 HEAD 的變化 |
| `GhidraState.java` | 回報 Ghidra 目前程式有沒有未存的修改、修改序號、存檔時間與開啟的程式物件（Ghidra 行程的啟動時間加物件識別），`digest` 參數另外印出全部 reference 與 equate 的 SHA-256（文字快照不含這兩者）；`unit.py` 的快取鍵、`apply.py` 的狀態檢查 |
| `ghidra_apply.py`、`GhidraApply.java` | 依單位的設計紀錄與 src/ header 算出 Ghidra 操作清單，在單一 transaction 內套用；表達不了的項目在動手前列出，任何一步失敗就整個回滾；不存檔 |
| `transcribe.py` | 轉錄：把已認領紀錄的 `classify/` `target` 換成 src/ 寫法；預設是只檢查、不寫入的乾跑，`--write` 才寫回紀錄 |
| `renames.py` | 找出逐筆歸類與函式層級判斷中仍在使用、第 2 階段已改掉的名稱：同位址改名的標籤由腳本改，其餘列給判斷者 |
| `assign_releases.py` | 依已 commit 紀錄中退回列寫的去處（`→ <單位>`）寫出 key 清單 |
| `consistency.py` | 一致性檢查第一層：已 commit 紀錄的詞彙索引、可疑群組、退回紀錄的點名、header 命名格式 |
| `consistency.wf.js` | 一致性檢查第二層：每個可疑群組派一位判斷者，回傳要重看的單位與意見（`design.wf.js` 的 `redo` 參數） |
| `fix_off32_purge.py`、`PurgeFixupLabels.java` | 逐一檢查並刪除 `fix_off32_` 封閉事實 |
| `test_data_design.py`、`test_ghidra_apply.py`、`test_transcribe.py` | 對執行中的 Ghidra 實跑的測試；取自已 commit 單位的測試資料固定用符合條件的最早一個單位；紀錄已被之後的 commit 刪除的單位不算 |
| `test_renames.py` | `renames.py` 的測試，不需要 Ghidra |

## 單位清單與 key 清單

編排者寫的 TSV，欄位 `unit seeds followups note`（目前的清單在 `.scratch/src-ghidra-refine-run/data_units.tsv`），新單位只加在最後（單位編號是列的順序，寫進 commit 訊息）。`unit` 是紀錄檔名（`data/<unit>.md`）；`followups` 是分派給這個單位的 `.scratch/src-ghidra-refine-run/phase1_followups.tsv` 編號（只能是第 32 張的）；`seeds` 以逗號分隔，說明到哪裡找證據，不是結論，可以空白（只靠 key 清單的單位）：

| 種子 | 找到的東西 |
| --- | --- |
| `struct:<型別>` | 第 1 階段的 `target` 以反引號寫出這個型別的紀錄；反編譯器把立即數的使用點解析成這個型別欄位（`m:f:<型別>.`）的紀錄 |
| `name:<識別字>` | 第 1 階段的 `target` 以反引號寫出它的紀錄；立即數用在這個名稱的全域上（`m:g:<名稱>`）的紀錄 |
| `range:<起>-<迄>` | 存取位址 起～迄−1 的 key 的紀錄（`tools/data_evidence/` 的 `access.tsv`），以及範圍內的 Ghidra 標籤、沒有名稱的位址、沒有 fixup 支持的引用與資料定義缺陷（存取造成的缺陷依它存取的位址歸位，該 key 是封閉事實、沒有紀錄也一樣）；迄必須大於起。overlay 空間寫成 `range:<空間>::<起>-<迄>`（例如 `range:.image::00000000-00054a1a`） |
| `param:<函式>#<k>` | 立即數的使用點是該函式第 k 個參數（從 0 起算）的紀錄 |
| `value:0x<十六進位值>` | 立即數等於這個值的紀錄。有這種種子的單位是基礎詞彙單位：workflow 把它們排在最前面、一次一個 |
| `rest:<路徑>` | 路徑是相對於 src/ 的 `.c` 檔：定義在該檔的函式中，沒有被任何單位的其他種子或 key 清單列為候選的必要紀錄。一個檔只能是一個單位的種子 |

**key 清單**：單位清單旁的 `data_unit_keys/<單位>.tsv`（欄位 `key from note`）是逐筆指派給該單位的紀錄：已 commit 紀錄退回（`-`）的 key 由 `assign_releases.py` 依該列寫的去處寫入，後續事項點名的 key 等由編排者寫入。`from` 寫出處（例如 `data/runtime_char.md`）。一個 key 只能在一份清單中；清單的檔名必須是單位清單中的單位。這些 key 是該單位的候選（`why` 寫成 `keys:<出處>`），一致性檢查也以它核對退回的 key 最後被誰認領。

「第 1 階段的 `target`」是第 1 階段判斷者寫的中性寫法：已轉錄的紀錄（見「transcribe.py」）讀 `note` 中「【中性寫法】」之後保留的那一段，因為轉錄後的 `target` 是單位決定的 src/ 寫法（例如 `` `inventory_slot.flags` ``），不一定再寫出判斷者當初看到的物件；沒轉錄的紀錄讀 `target` 本身（`plan.py` 的 `neutral_target`）。`groups.tsv` 的寫法、`fields.tsv` 的位移與 `draft_units.py` 的 `name:` 權重、`value_candidates.tsv` 的寫法數也都讀第 1 階段的 `target`。

已被其他單位已 commit 的紀錄認領的紀錄不再是候選（退回的仍是）。已 commit 的紀錄退回的 key 仍列在該單位自己的候選中（它的紀錄列著這筆），但不算被該單位涵蓋：在別的單位列出它之前，它是 `rest:` 的候選，或列為未涵蓋。候選紀錄只取類別 `named_const`、`struct_field`、`field_selector`、`field_offset`、`global`（`required` 為 `yes`：最後都必須被某個資料物件認領）以及 `array_elem`、`block_range`、`local_array_elem`、`stride_part`（`required` 為 `no`：設計改了它引用的名稱時才認領）。

## 排出單位清單

```
python tools/data_design/draft_units.py --units UNITS.tsv [--out DIR]
```

依封閉事實為每筆待認領的必要紀錄與每個未歸宿的 Ghidra 項目排出落點，輸出要加到單位清單最後的列（`workspace/data_design/draft/draft_units.tsv`，note 寫明每個單位的必要候選數與 Ghidra 項目數）。種子只決定候選，歸屬仍由設計者決定；編排者讀草稿、調整合併後寫進單位清單。規則：

- **struct**：src/ header 中沒有單位以 `struct:` 涵蓋的每個 struct、union 各一個單位。
- **資料區**：沒有指令的每個記憶體區塊依位址切成連續的段，每段一個單位（`range:` 加段內每個 src/ 全域的 `name:`）。段以 src/ 全域為單位累加，必要候選不超過 600 筆、未歸宿的 Ghidra 項目不超過 150 個（`plan.py` 的 `MAX_REQUIRED`、`MAX_GHIDRA`）；單一全域就超過時在它後面的 Ghidra 標籤處再切；區塊中第一個 src/ 全域之前與最後一個之後的位址各自在 Ghidra 標籤處切段。已有單位以 `range:` 涵蓋的位址不重複。切到同一個位址仍超過上限的單位在 note 標「超過上限」，由編排者寫明理由。
- **零散標籤**：有指令的區塊、映像以下的位址、區塊之間與之後的位址、每個 overlay 區塊各一個 `_unowned_*` 單位；已有單位以 `range:` 涵蓋的位址（overlay 依它自己的空間）同樣不重複。
- **參數**：當參數傳入的常數歸被呼叫的函式。候選 40 筆以上的函式自成單位（每個參數位置的 `param:`），超過 600 筆的每個參數位置一個單位；不到 40 筆的依函式所在的 `.c` 檔合併，src/ 沒有定義的函式（函式庫）合成一個單位。
- **其餘**：src/ 的每個 `.c` 檔一個 `rest:` 單位。

提案的名稱已是清單中某個單位的名稱時（例如之前的草稿已有 `params_<檔>`，而同一個檔的函式又有待認領的參數常數），在後面加上第一個沒被用掉的 `_2`、`_3`…；兩個提案同名、名稱不合法時停下。struct 以外、沒有必要候選也沒有 Ghidra 項目的提案不列入（`empty.tsv`）；struct 沒有候選時仍有版面與欄位名要設計。腳本最後以「現有清單加草稿」執行一次 `plan.py`（`plan/`），印出還沒被任何單位涵蓋的筆數。

**基礎詞彙**：同一個值以同一個意義散在許多單位時，先由一個單位統一定義（`value:` 種子）。`value_candidates.tsv` 列出待認領的 `named_const` 立即數中筆數 30 以上、出現在 3 個以上用途位置的值（值、筆數、位置數、第 1 階段說明的寫法數），`values/<值>.tsv` 是該值的每一筆紀錄。哪些值列入、分成哪幾個單位由一個判斷者讀過每個值的全部說明後決定並寫下理由，腳本不提議。

## 每一批的流程

1. `python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`：讀它印出的沒分派的後續事項（`followup_suggestions.tsv` 有分派建議）、超過上限的單位與三份未涵蓋清單，必要時調整單位清單或 key 清單後重跑。
2. 以 Workflow 執行 `tools/data_design/design.wf.js`，參數 `{"plan": "<repo>/workspace/data_design/plan/units.wf.js", "concurrency": 6, "limit": <這批的單位數>}`（`plan` 給絕對路徑；`rounds` 是設計與審核的來回輪數上限，預設 3；`only` 是單位名稱的陣列，只做指名的單位）。
3. 結果的 `full_gate`（FD2.EXE 有無法避免的差異）由編排者照一般改動過完整關卡；`failed` 的每個單位由編排者讀原因後處理（審核輪數用完或套用受阻的，把最後的意見或受阻原因放進下一次執行的 `carry`；只因前置單位還沒 commit 而受阻的不放進 `carry`，以 `only` 把它排在前置單位 commit 之後的那一次執行；兄弟單位的名稱或分工互相矛盾的，由編排者定案後把定案連同意見放進 `carry`）；`stopped` 表示 workflow 停下（Ghidra 重啟失敗，或套用時 src/、Ghidra 與 HEAD 不一致而無法自動恢復），處理後再從步驟 1 續跑。
4. 讀這批 commit 的紀錄中「## 重大翻案」與「## 交出的事項」：重大翻案給使用者白話摘要，交出的事項逐項分派到議題或單位。執行 `python tools/data_design/assign_releases.py --units .scratch/src-ghidra-refine-run/data_units.tsv --write`：退回的 key 依各列寫的去處寫進 key 清單；它列出的 `new:` 提議由編排者決定（把單位加進清單後重跑，或讓退回它的單位重看），去處已 commit 的 key 要讓該單位重看。
5. 重跑 `plan.py`，再跑 `python tools/data_design/consistency.py --units .scratch/src-ghidra-refine-run/data_units.tsv`。退回紀錄的點名失敗與命名格式問題由編排者處理；有可疑群組時以 Workflow 執行 `tools/data_design/consistency.wf.js`（參數 `{"groups": "<repo>/workspace/data_design/consistency/groups.wf.js"}`），把每組的裁決寫進 `.scratch/src-ghidra-refine-run/consistency_judged.tsv`（`group kind verdict note`；`verdict` 是 `consistent`、`revise` 或 `resolved`，`note` 必填），回傳的 `redo` 交給下一次 `design.wf.js`（參數 `redo`；重看的單位必須在 `units.wf.js` 中，不用 `--only` 時全部單位都在）。重看 commit 後，或設計者在紀錄中寫明不同意的理由後，編排者把該組改寫成 `resolved`；`revise` 的群組在那之前一直是可疑群組。判斷者回傳 `unable`（例如 Ghidra 不能服務）的群組不寫裁決，下次重新派工。
6. 中斷後續跑同樣從步驟 1 開始：已 commit 的單位（`Data-Object` trailer）跳過；設計到一半的紀錄檔留在工作目錄，下一位設計者讀過後接續；紀錄已審核通過但還沒 commit 的單位（`plan.py` 判定 `stage` 為 `reviewed`）直接排入套用；套用中斷留下的 src/ 修改由下一位套用者 `reset`，Ghidra 若有任何 commit 都沒描述的修改，`begin` 拒絕並讓 workflow 停下。

收尾時 `python tools/data_rollcall/data_rollcall.py --complete` 零失敗（含檢查 10 全部認領、檢查 11 全部 `uint32` 全域已決定型別），`consistency.py` exit 0。

## assign_releases.py

```
python tools/data_design/assign_releases.py --units UNITS.tsv [--write] [--out DIR]
```

讀 HEAD 已 commit 的紀錄中每一列退回（`-`）的去處（說明開頭的 `→ <單位>` 或 `→ new:<名稱>`），算出每個 key 最後的去處：去處又把它退回時沿著走到最後一站；`new:<名稱>` 在編排者把該名稱加進單位清單後等同 `→ <名稱>`，之前列為提議（`proposals.tsv`）。沒寫去處的退回、去處不是清單中的單位又沒寫 `new:` 的退回、最後落在兩個不同單位或繞成一圈的 key、已在另一個沒有退回它的單位的 key 清單中的 key 只回報、不處理。不加 `--write` 不改任何檔；加了才把缺的列附加到 `data_unit_keys/<單位>.tsv`（`from` 是退回它的紀錄），並把已被持有者再退回的列搬走。`assign.tsv`（`key released_by destination status note`）寫在 `workspace/data_design/releases/`。還有退回不在去處的 key 清單中時 exit 1（不加 `--write` 時，等著附加的列也算）；`## 紀錄對應` 表格格式錯時停下。腳本只照抄判斷者寫的去處，自己不指派。

## plan.py

```
python tools/data_design/plan.py --units UNITS.tsv [--only U1,U2] [--out DIR]
```

清空 `workspace/data_design/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄），以 `unit.py` 的事實快取取得資料點名的事實（`facts/`），對 HEAD 已 commit 的紀錄（與 `unit.py check` 相同，其他單位寫到一半的紀錄不算）跑資料點名，並在 `facts/data_evidence/` 寫出資料證據（設計者讀的 `items.tsv`、`access.tsv`）。每個單位寫出 `units/<單位>/` 的：

- `records.tsv`：`key func class required target note basis why also value subject`；`why` 是找到它的種子或 `keys:<出處>`，`also` 是同樣列出它的其他單位，`value` 與 `subject` 是立即數的值與用途（`tools/evidence/` 的 `imm.tsv`）。
- `groups.tsv`：`position value count targets keys`，有用途的必要立即數依「用途加值」分成的組（都是封閉事實）：筆數、第 1 階段 `target` 的每一種寫法與筆數、全部 key。設計紀錄 `## 決定` 的每一列決定其中一組。
- `ghidra.tsv`：`kind addr label place detail`，範圍內不是 `fix_off32_` 封閉事實的標籤、`DAT_`、引用，以及存取位址在範圍內或在候選 key 上的缺陷。
- `fields.tsv`：有 `struct:` 種子時，候選的第 1 階段 `target` 中寫成「型別 +0x..」的每個位移、筆數、類別與前 8 個 key，只是閱讀輔助。
- `followups.tsv`：`n text`。

另外寫出 `uncovered_records.tsv`（`key func class target subject`：詞彙類別中沒被已 commit 紀錄認領、也沒被任何單位列為候選的紀錄）、`uncovered_ghidra.tsv`（還沒有歸宿、也不在任何單位範圍或候選 key 上的 Ghidra 項目）、`uncovered_uint32.tsv`（檢查 11 封閉清單中還沒決定型別、也沒有單位以 `name:` 或範圍涵蓋的全域）、`open_items.tsv`（`kind addr label`：此刻全部還沒有歸宿的標籤、`DAT_`、引用與沒有例外的缺陷，`unit.py` 的 final 檢查以它找出套用新造出的項目），`units.tsv`（`n unit committed`：清單中的全部單位，`unit.py` 以它檢查退回的去處）、`followup_suggestions.tsv`（`n units why text`：沒分派的每則後續事項文中的資料位址落在哪些單位的範圍、點名的 `data_fd2_` 名稱是哪些單位的 `name:` 種子或落在誰的範圍；有指令的區塊內的位址是引用的 asm，不算；只是建議，由編排者決定），以及 `units.wf.js`（回傳 `{total, dir, done, done_commits, units}`，`done_commits` 是每個已 commit 單位最新的 commit，每個單位帶 `stage`：`new`、`started`（工作目錄有紀錄檔、沒有審核兩行）或 `reviewed`（有 `審核結果：通過`））。`--only` 只把列出的單位放進資料檔（其他單位仍會產生證據）。未完成的單位必要候選超過 600 筆或 Ghidra 項目超過 150 個時印出來（拆開，或在 note 寫明理由）。單位清單或 key 清單格式錯、種子格式錯、範圍是空的、`rest:` 的檔沒有定義任何遊戲函式或被兩個單位指名、後續事項編號不是數字、不存在或不屬於第 32 張、已 commit 的單位不在清單中時停下來；第 32 張的後續事項沒有分派給任何單位的編號會印出來。

## design.wf.js

每個單位依序經過設計、審核、套用。設計者與審核者同時最多 `concurrency` 個，套用者一次一個（套用改 src/ 與 Ghidra 並匯出整個程式的快照，必須序列化）。基礎詞彙單位（有 `value:` 種子）不論在清單中的位置都排在最前面（`limit` 也先取它們），一次一個做完設計、審核、套用，這一批的其餘單位在它們全部 commit 後才開始；有基礎詞彙單位沒有 commit 時其餘單位不開始，列在 `not_finished`。

- 設計者、審核者與一致性判斷者只用不開 transaction 的唯讀 MCP 呼叫：會開 transaction 再回滾的呼叫（`disassemble_bytes` 帶 `dry_run`、`emulate_*`、`run_script_inline` 等）在套用者寫入 Ghidra 的同時執行，會連帶丟掉套用者的修改。
- 設計者只讀 Ghidra、只寫自己的 `data/<單位>.md` 與 `exceptions/data_<單位>.md`，常數以 `groups.tsv` 的組為單位寫進 `## 決定`、其餘寫進 `## 個別決定`，由 `unit.py expand` 展開成 `## 紀錄對應`；寫完以 `unit.py check --stage design` 零失敗為準；紀錄檔已存在就讀過後接續（刪掉審核兩行）。重大翻案與交出的事項寫在紀錄中，不只回傳。各單位的套用順序不固定，所以與其他未 commit 單位共用的新定義在每份相關紀錄中逐字相同、套用時沒有才插入；多個單位要改的文字各自只換自己的值；確實要依賴另一個單位先套用的寫明前置單位，前置單位 commit 前套用者回報 `blocked`（紀錄已審核通過，下一次執行直接排入套用，不必 `carry`）。設計者在已 commit 的其他紀錄的「## 交出的事項」中搜尋自己的單位名稱與候選的 key、位址，別的單位交來的每一項讀 asm 核對後處理；交給單位的事項因此不需要編排者另外轉交，交給其他票的才由編排者寫進該票。
- 設計者在寫套用清單時查 Ghidra 中每個被註明的 enum 現在的大小（新增成員的值也要放得下），與註明的寬度不同時依 asm 決定 Ghidra 端的做法並寫進「### 手動」或改寫 src/ 的註明；審核者逐一核對，沒寫就退回（`ghidra_apply.py` 不改既有 enum 的大小、不把參數改成不同大小的型別）。
- 審核者獨立讀 asm 逐項檢查，通過時加上紀錄的審核兩行，退回時列出意見交回設計者（超過 `rounds` 輪就放棄這個單位）。
- 套用者只照「套用」一節做：`apply.py begin` → 改 src/ → `apply.py gate` → `ghidra_apply.py`（再以 MCP 做紀錄「### 手動」小節的項目）→ `apply.py ghidra` → `unit.py check` → `unit.py commit`。放棄套用前把已成功套用的 Ghidra 修改改回（腳本失敗時自己回滾）並以 `apply.py reset` 確認恢復；回傳 `blocked`（清單有錯）、`changed`（FD2.EXE 有無法避免的程式碼或資料差異，交編排者走完整關卡）或 `state`（src/ 或 Ghidra 無法恢復成 HEAD，workflow 停下）。回傳 `done` 時 commit 必須是十六進位 hash，否則算失敗重派（`unit.py commit` 對已 commit 的單位直接回報先前的 commit，重派不會重複 commit）。
- 任何 agent 回報 Ghidra 不能服務時，由一個 agent 檢查、確實不能服務才依 CLAUDE.md 的程序重啟；同一個世代的回報只觸發一次。重啟前先等正在執行的套用者結束，套用者的未存修改不會在套用途中被重啟丟掉。
- `limit`：這次只取未完成單位中編號最小的幾個（一批）。`redo`：`{單位: [意見]}`，已 commit 的單位依一致性判斷者的意見重看（設計者刪掉審核兩行後修改，審核後由套用者以 `unit.py commit --redo <計畫中該單位的 commit>` 再 commit 一次）。workflow 停下時還沒做完的單位列在 `not_finished`，不算放棄。`carry`：`{單位: [意見]}`，前一次執行放棄的未 commit 單位（結果的 `failed`：最後一輪審核的意見，或套用者回報的受阻原因）與交完整關卡的單位（`full_gate`：由判斷者調整寫法回到不變），設計者從這些意見接續（紀錄檔留在工作目錄；已審核通過的紀錄也回到設計與審核，不直接套用）；指名已 commit 的單位或不在計畫中的單位時拒絕。
- `only`：這次只做指名的未完成單位（試批）；給空陣列時不做任何未完成的單位，只重看 `redo` 指名的單位。
- 每個 agent 只回傳摘要，細節寫在紀錄檔。結果列出每個單位的 commit 與關卡等級、交完整關卡的單位、放棄的單位與原因、沒做完的單位、workflow 是否停下，以及量測（`measures`：每次 agent 呼叫的單位、角色、agent 自己量的起訖時刻、呼叫前後整個 session 已用的輸出 token 數與當時同時執行的呼叫數、套用者手動的 Ghidra 項數；token 數只有在沒有其他呼叫同時執行時才是該呼叫自己的）。
- `dry`：不派任何 agent，假設計者／審核者／套用者依參數回答（`ghidra_down`、`partial`、`revise`、`blocked`、`changed`、`state`、`apply_down`），後面的單位設計得比較久、套用者最久，好讓重啟與套用交錯；結果另外列出同時執行的設計與審核最大數、同時套用的最大數、重啟次數、重啟開始時有套用者在跑的次數與被重派的呼叫。

設計者與審核者的暫存檔只能放在 `workspace/data_design/tmp/<單位>/`。

## unit.py

```
python tools/data_design/unit.py expand --unit U
python tools/data_design/unit.py check  --unit U [--stage design|final] [--also U2[,U3]]
python tools/data_design/unit.py commit --unit U --n n --total N --summary 一行摘要 [--redo COMMIT] [--also U2[,U3]]
python tools/data_design/unit.py done
```

- 事實：每次檢查都在 `workspace/data_design/collect.lock` 的作業系統檔案鎖下取得事實，同一時間只有一個收集（約 1 分鐘，6 個設計者同時收集會壓垮 1 GB heap 的 Ghidra）。`GhidraState.java` 回報的狀態鍵（沒有未存修改時是存檔時間，否則是開啟的程式物件與修改序號）與 `workspace/data_design/facts_cache/` 的鍵相同就沿用；收集期間狀態變了就丟掉重收。每個檢查把快取複製到自己的目錄再載入（載入會在事實旁寫證據檔）。
- `expand`：把單位紀錄的 `## 決定` 與 `## 個別決定`（格式見 `rebuild_info/records/_index.md`）展開成 `## 紀錄對應` 並寫回紀錄檔：`## 決定` 的每一列套到單位候選（`records.tsv`）中用途與值都相同、而且沒有列在 `## 個別決定` 的必要紀錄，每個 key 一列，依指令位址排序。只做格式轉換；同一組有兩列、決定沒有任何成員、決定寫的筆數與該組現在的成員數不同（成員有增減，判斷者要重看）、同一個 key 列兩次、還有必要候選沒被任何決定涵蓋時列出並 exit 1。
- `check`：把 `rebuild_info/records/` 複製到 `workspace/data_design/<單位>/records/`，其中 `data/` 與 `exceptions/` 只放 HEAD 已 commit 的紀錄加上這個單位自己的檔，跑資料點名，只報告點到單位檔案的失敗。紀錄有決定表時重新展開，`## 紀錄對應` 與展開結果不同、或展開有上述錯誤就失敗（兩個階段都檢查）；退回（`-`）的每一列，說明必須以 `→ <清單中的其他單位>` 或 `→ new:<名稱>` 開頭。`--stage design` 不要求審核兩行，也不要求 src/ 寫法的識別字已在 header、全域型別的名稱已在 src/ 與 Ghidra（套用才會加進去），也不要求「## Ghidra 標籤」的處置已在 Ghidra 做完（刪除、拆開、取名、刪除引用由套用執行）；`--stage final`（預設）另外要求 `records.tsv` 中 `required` 為 `yes` 的每一筆都在紀錄對應表中（認領或 `-`），而且 `ghidra.tsv` 的每個項目都已有歸宿（依資料點名的歸宿與缺陷清單判定：標籤、`DAT_`、引用的歸宿不是 none，缺陷有例外或已不存在），也沒有 `open_items.tsv` 以外新的無歸宿項目（例如套用者把標籤改成紀錄與 src/ 都沒有的名稱、新增引用、造出新的缺陷），並做轉錄乾跑（`transcribe.py`）。
- 已 commit 單位的決定表只在它 commit 時保證能展開。決定表的位置欄是當時證據的用途（`tools/evidence/` 的 `imm.tsv`，即時由 Ghidra 取得），之後 Ghidra 的全域、欄位或反編譯的區域變數改名，或其他單位認領了同值的候選，舊的決定列就找不到成員或筆數不符，`check` 對該單位失敗；這不表示紀錄錯了：紀錄的正本是 `## 紀錄對應`，由資料點名（檢查 10，`--complete`）與轉錄乾跑持續檢查。只有重看（`redo`）該單位時，設計者才依目前的組重寫決定表並重新展開。
- `--also`（`check`、`commit`）：單位的「## 套用」要改的其他已 commit 紀錄（例如另一個單位「## 全域型別」表的一格）。指名的必須是 HEAD 中已有紀錄的其他單位（未追蹤的紀錄是別的單位設計到一半的檔，不能指名），否則停下；它們的紀錄與例外檔（套用可能新增、修改或刪除例外檔）的工作目錄狀態與單位自己的一起放進副本，點到它們的失敗也算，`commit` 把它們（含刪除）放進同一個 commit。`apply.py reset` 不恢復 `rebuild_info/`，放棄套用時由套用者改回。
- `commit`：單位已 commit（重派的套用者）時印出先前的 commit、不做任何事、exit 0。否則先做 final 的 `check`，失敗就不 commit；通過後在 `workspace/data_design/commit.lock` 的鎖下透過 Ghidra MCP 存檔 FD2.LE，以 `ghidra_apply.py` 對 HEAD 乾跑（`--hand-done`），還有任何變更或做不到的項目就拒絕（套用者看到已套用的修改可能已經不在：Ghidra 把同時進行的 transaction 合併，另一方回滾時連帶丟掉套用者的修改），再以 `tools/ghidra_snapshot/` 匯出快照，快照有 error bookmark（`bookmarks.txt` 中型別 `Error` 的列）就拒絕，再把單位的紀錄檔與 `src/`、`tests/`、`ghidra_snapshot/`、`tools/src_refine/data/` 加入並以 pathspec commit，印出 `committed <hash>`，最後把新的 HEAD 與 Ghidra 的 reference／equate 指紋寫進 `workspace/data_design/ghidra_state.txt`（`apply.py begin` 以它檢查）。訊息是「`rebuild_info/records: 第 2 階段資料物件設計 n/N——<單位>（認領 x 筆紀錄、Ghidra 項目 y 個）：<摘要>`」，結尾有 `Data-Object: <單位>` trailer 與共同作者行。`--redo COMMIT`（只用於已 commit 的單位，COMMIT 是重看開始時該單位的 commit）把 `n/N` 換成「重看」；該單位最新的 commit 已不是 COMMIT（這次重看已 commit，重派的套用者）時印出它、不做任何事、exit 0。
- `done`：列出 HEAD 歷史中帶 `Data-Object` trailer 的單位與最新的 commit。

## apply.py

```
python tools/data_design/apply.py begin --unit U
python tools/data_design/apply.py reset
python tools/data_design/apply.py gate
python tools/data_design/apply.py ghidra
```

- `begin`：`src/`、`tests/`、`tools/src_refine/data/` 有任何修改或未追蹤檔就拒絕（exit 2，前一次套用留下的，先 `reset`）。接著確認 Ghidra 是 HEAD 描述的狀態，不是就拒絕（exit 3，Ghidra 有任何 commit 都沒描述的修改，只有編排者能判斷是誰的）：把快照匯出到 `ghidra_snapshot/`（續跑以重新匯出為準，不還原快照）並與 HEAD 比較，再把 reference 與 equate 的指紋（快照不含這兩者，而套用清單可能刪除引用）與 `ghidra_state.txt` 為 HEAD 記錄的比較。沒有為 HEAD 記錄指紋時（新的 workspace/），已存檔且快照與 HEAD 相同的 Ghidra 視為 HEAD 的狀態並記錄它的指紋，有未存修改則拒絕（沒有依據可以擔保）。全部相同但 Ghidra 回報有未存修改（套用者手動改回的）就存檔，讓下一次存檔只含該單位的修改。然後建置並把 map 與 EXE 存成 `workspace/data_design/apply/before.map`、`before.exe`，單位寫進 `unit.txt`。`ghidra_apply.py` 的修改在失敗時自己整個回滾；已成功套用的修改與套用者以 MCP 手動做的修改，放棄時由套用者逐項改回，`begin`／`reset` 只負責驗證 Ghidra 等於 HEAD。
- `reset`：只在 `begin` 之後可用。把三個路徑恢復成 HEAD（已追蹤的檔還原、未追蹤的檔刪除；`begin` 已確認開始時沒有未追蹤檔），再做 `begin` 的 Ghidra 比較（不同就 exit 3）。
- `gate`：再建置一次並判定 `identical`（與 `before.exe` 逐 byte 相同）、`eqcheck PASS[STRICT|RELOC]`、`changed`（程式碼或資料變了，exit 1）或 `broken`（`hash_check.py` 沒有輸出、`oob_index_audit` 異常結束，沒有判定，exit 1）。印出 eqcheck、`hash_check.py`、`oob_index_audit` 的結束碼與輸出末行、新 EXE 的 sha256；比對前後兩份 map 中每個模組資料符號的相鄰關係，列出換位的全域與只在一邊的符號；列出 src/ 中每個換位全域的取址使用處：`&` 取址、轉型、陣列名稱不以索引使用（退化成指標，宣告本身除外）、內嵌組語（`#pragma aux` 以反斜線續行的各行、`[名稱`、`offset 名稱`）。全部寫進 `workspace/data_design/apply/gate.txt`。這些只是證據：換位是否安全由套用者依 `rebuild_info/equivalence/rules.md`「相鄰性不變式」逐一判斷，baseline 由套用者更新（`tools/src_refine/data/baseline_hash.txt` 與 `eqcheck.py --gen`）。
- `ghidra`：把快照匯出到 `workspace/data_design/apply/snapshot/` 並與 HEAD 比較，印出不同的檔與變更行數、每個入口有變的函式（新舊兩行，供對照 `rebuild_info/equivalence/watcom_abi.md` 檢查呼叫慣例）、reference 與 equate 是否與 HEAD 的指紋不同（只有套用清單新增或刪除引用、equate 時才該不同）與 error bookmark（有就 exit 1）。

## ghidra_apply.py

```
python tools/data_design/ghidra_apply.py --unit U [--base REV] [--dry] [--hand-done]
```

套用者改完 src/ 後執行。它由封閉事實算出操作清單，不做任何判斷，依序是：

- 型別：`src/include/*.h` 中解析後的定義在 REV（預設 HEAD）與工作目錄間不同的 struct、union、enum，在 `/fd2/<header 主幹>` 建立或就地改成 header 的版面（版面由 `tools/ghidra_align/` 計算；enum 的大小取以 `/* enum X */` 註明的整數寬度，沒被註明的沿用 Ghidra 現有大小，新建時取放得下的最小大小）。
- 標籤與引用：紀錄 `## Ghidra 標籤` 的 `刪除`、`取名`、`刪除引用`；其他處置不需要動作。
- 全域：紀錄 `## 全域型別` 每一列套型別並把標籤改成表中的名稱（src/ 有宣告時必須與表中的型別一致）；`拆開` 的列讓該位址的型別切開原本的資料項目，被切開的每個 byte 在清單結束時都要重新有型別。
- 函式簽章：原型在 REV 與工作目錄間不同、或註明了有變動的 enum 的函式，其 `/* enum X */` 參數與回傳套用該大小的 enum 型別；改完後呼叫慣例或任何 storage 有變就算失敗；Ghidra 沒有同名函式時也算失敗。

`GhidraApply.java` 執行兩次：先試跑（全部執行，列出會改變什麼與每個做不到的操作，一律回滾），沒有問題才真正套用；`--dry` 只試跑。每個操作先比對現況，重跑是空操作。真正套用在單一 transaction 內，任何一步失敗就整個回滾並回報是哪一步。不存檔（存檔是 `unit.py commit` 的事）。

腳本不做的：改既有型別的大小而它被以值使用、值用到函式型巨集（例如 `PIXEL_ADDR`）的 enum 成員（`tools/ghidra_align/` 的常數求值只展開 object-like 巨集）、bitfield 與 pack(1) 以外的版面、建立函式指標型別（型別含函式的全域、欄位與參數在規劃階段就列為做不到的項目，`--hand-done` 才算得到）、同一位址多個標籤時決定哪個改名、參數改成不同大小的型別、刪除或改名 header 已移除的型別、參數名與欄位註解。這些由設計者列在紀錄「## 套用」的「### 手動」小節，套用者以 MCP 執行；腳本印出該小節的項目數（`manual items in the record`，程式碼區塊內的列不算，區塊可以獨立成行或接在列表標記之後開始；只寫「無」的列表項目（`- 無`、`- 無。…`）不算）。手動做完並列進「### 手動」後以 `--hand-done` 重跑：表達不了的項目照樣全部印出、但略過，其餘操作繼續套用；只有在「### 手動」的項目數大於等於被略過的項目數時才允許，否則 exit 2。執行結果的 note 是套用者要處理的事：欄位改名或 enum 成員移除時隨舊名丟掉的註解（列出型別、位移與註解全文，由套用者補回），以及改成較短型別後空出來的 byte。

exit 0 已套用或無事可做；1 真正套用失敗、已回滾；2 有做不到的項目、什麼都沒改；3 已套用，但真正套用的變更與試跑不同（兩次執行之間 Ghidra 被改過），要對照 `result_trial.tsv` 與 `result_apply.tsv` 檢查後才能繼續。輸出在 `workspace/data_design/ghidra_apply/<單位>/`（操作清單 `ops.json`、REV 的 src/、兩次執行的結果）。

## transcribe.py

```
python tools/data_design/transcribe.py [--unit U] [--complete] [--out DIR]
python tools/data_design/transcribe.py --write [--out DIR]
python tools/data_design/transcribe.py --complete --settled
```

轉錄把每筆被資料物件認領的逐筆歸類紀錄的 `target` 整筆換成 `## 紀錄對應` 的 src/ 寫法（放在反引號內，決定保留字面值的寫成 `` `8` ``），被換掉的中性寫法接在同一列 `note` 的最後，前面加上標記「【中性寫法】」（`note` 原本有內容時先空一格）。保留中性寫法的原因：它記著正式寫法沒有的事（存取的是陣列的第幾筆、怎麼擴展、值的意義），而類別不必被認領的紀錄（`array_elem`、`local_array_elem` 等）的 src/ 寫法只是它引用的那個名稱。`target` 已經是該寫法的紀錄整列不動；`note` 已有標記時只換 `target`、不再加一段（轉錄之後認領的寫法又改了的情形），所以對已轉錄的紀錄再轉錄一次不改任何 byte。

不加 `--write` 時只做檢查：讀 HEAD 已 commit 的資料物件紀錄與工作目錄的逐筆歸類紀錄（`--unit` 時加上該單位的工作檔，與 `unit.py check` 相同），在 `workspace/data_design/transcribe/<單位或 _head>/records/` 的副本中轉錄，再對副本跑點名（`tools/rollcall/` 的 `--overlap`，並以 `--transcribed` 的規則檢查被轉錄的 `named_const`）。`--write`（不能與 `--unit` 併用，等同加上 `--complete`）在乾跑零失敗時把副本中有變動的 classify 檔原樣寫回 `rebuild_info/records/classify/`：寫入的就是乾跑檢查過的 byte；寫回前確認每個要換掉的檔仍是乾跑讀到的內容，否則一個檔都不寫。有下列任何一項就 exit 1（`--write` 時不寫入）：

- 無法轉錄的列：key 不是逐筆歸類紀錄的 key；同一個 key 被兩列認領；寫法是空的，或含反引號、tab、可列印 ASCII 以外的字元；紀錄那一行沒有 `target` 欄或沒有 `note` 欄。
- 副本的點名比轉錄前多出的失敗：`named_const` 的寫法有識別字不在 header；與直接位址封閉事實重疊的紀錄，轉錄後的寫法不再含封閉事實的對象名稱。
- `## 紀錄對應` 不是三欄的表格。

只改 `target` 與 `note` 兩欄，其餘逐 byte 不變；`struct_field` 等其他類別寫法中的識別字由資料點名檢查 10 負責（轉錄後的 `target` 就是認領的寫法，所以 `--transcribed` 不必另外檢查它們）。退回（`-`）的列不轉錄。`--complete` 把 `--transcribed` 的規則套到每一筆 `named_const`，沒被認領的也會失敗。輸出 `transcribed.tsv`（`key record line func class old new`，已經是該寫法的紀錄 `old` 等於 `new`）與 `report.txt`（列出其中已經寫成該寫法的筆數）。`unit.py check` 的 final 檢查呼叫它，只報告屬於該單位的項目。

`rebuild_info/records/` 的紀錄要維持 `python tools/data_design/transcribe.py --complete` 零失敗、報告的「already written so」等於轉錄筆數；認領的寫法有變動（例如詞彙補充請求改名）時，改完資料物件紀錄後執行 `--write`。`--settled` 把這個狀態做成檢查：有任何一筆被認領的紀錄 `target` 還不是認領的寫法、或有詞彙類別（`data_rollcall.VOCAB_CLASSES`）的逐筆歸類紀錄沒有任何 `## 紀錄對應` 列認領（例如改寫時把一筆紀錄的類別改成 `named_const` 而沒有在資料物件紀錄加列；與資料點名 `--complete` 的檢查 10 相同）時逐筆列出並以結束碼 1 結束（不能與 `--write` 併用）；第 3 階段的改寫者改了 src/ 的寫法之後以它確認逐筆歸類紀錄與 `## 紀錄對應` 兩邊一致（`rebuild_info/verification.md` 第 2 項）。

## renames.py

```
python tools/data_design/renames.py [--base REV] [--write] [--out DIR]
```

逐筆歸類（`classify/`）與函式層級判斷（`functions/`）是以詞彙設計前 src/ 與 Ghidra 的名稱寫的。這支工具找出其中仍在使用、已被詞彙設計改掉的名稱，不需要 Ghidra（只讀 git 與 src/），也不決定任何名稱：

- **由腳本改名的（封閉事實）**：同一個位址在 REV 的快照（`ghidra_snapshot/labels.txt`，預設是第 2 階段的起點 `data_rollcall.UINT32_BASE`）與 HEAD 的快照中標籤名稱不同，而且該位址正好多出一個名稱、舊名今天不是任何標籤、函式或 src/ 識別字的名稱。舊名今天另有用途的（`reused`）、位址多出不只一個名稱的，或同一個舊名在兩個位址改成不同新名的（`ambiguous`）不改，列在 `renames.tsv`。兩份快照都從 git 讀，不讀工作目錄。
- **讀的文字**：classify 每一列的 `target` 與 `note` 兩欄、functions 每個檔的全文；名稱以完整識別字比對，有沒有反引號都算，全部名稱一次取代（改成的新名不會再被當成另一列的舊名）。同一行（classify 是同一列的兩欄合起來）已經有新名的不改，列在 `both.tsv`（刻意同時提到新舊名的句子由判斷者決定）。
- **殘留舊名（只列出）**：反引號中的識別字，在 REV 是識別字（src/ 程式碼、標籤、函式，以及快照中的型別、欄位、enum 成員名稱）而今天都不是的，列在 `stale.tsv`（`file line column identifier context`）。這些沒有封閉事實可依（struct 版面重排後的欄位、被刪掉的常數與標籤），由判斷者逐處讀過後改寫；同一個欄位名在版面前移的 struct 中位移也變了，不能依位移機械對應。反引號的內容整段是相對檔案路徑的（沒有空白、至少一個 `/`、每段都是檔名或目錄名字元，結尾是帶副檔名的檔名或 `/`，例如 `` `data/params_battle_btl_aisc.md` ``）不拆成識別字，否則 `md`、`c`、`h` 這類副檔名會在同名識別字從 src/ 消失時被誤報。紀錄中的除法一律在 `/` 兩側留空白，所以不會被當成路徑；沒有 `/` 的純檔名（`foo.c`）與欄位存取（`runtime_char.hp_current`、`h.ah`）寫法無從區分，紀錄中也沒有純檔名的寫法，所以仍照識別字檢查。

不加 `--write` 時只報告；`--write` 把標籤改名寫進紀錄。還有要改的取代（沒加 `--write`）、同時有新舊名的行或殘留舊名時 exit 1。輸出在 `workspace/data_design/renames/`（`renames.tsv`、`applied.tsv`、`both.tsv`、`stale.tsv`、`report.txt`，每次先清空）。`rebuild_info/records/` 要維持 exit 0。名稱仍是識別字、只是在某個 struct 中改了名或移了位（例如 `runtime_char` 的 `portrait_id` 改成 `form_id`）的敘述不在 `stale.tsv` 的範圍，只能由判斷者讀出。

## consistency.py 與 consistency.wf.js

```
python tools/data_design/consistency.py --units UNITS.tsv [--plan DIR] [--out DIR]
```

第一層。讀 HEAD 已 commit 的設計紀錄、src/ 的 header、單位清單與 key 清單、`plan.py` 的候選清單（`--plan`，預設 `workspace/data_design/plan/`）與已裁決的群組（單位清單旁的 `consistency_judged.tsv`，欄位 `group kind verdict note`，由編排者依第二層的裁決寫入；只有 `consistent` 與 `resolved` 的群組不再列出），寫進清空的 `workspace/data_design/consistency/`：

- `index.tsv`：`unit key func class value subject src note`，每筆認領與退回；`value` 是立即數，`subject` 是它用在哪個參數、欄位或全域。
- `suspects.tsv`：`group kind detail units keys`，要交判斷者看的群組：`value_names`（同一個值用在同一個位置卻有不同寫法）、`name_values`（同一個識別字寫給不同的值）、`enum_twice`（同一個常數名定義在多個 enum；enum 本體只在括號外的逗號切開，成員值中函式型巨集的參數不算成員）。群組編號由種類、位置與成員算出（`enum_twice` 以 header 與 enum 名稱、不含行號），成員增加就是新群組。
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
python tools/data_design/test_ghidra_apply.py
python tools/data_design/test_transcribe.py
python tools/data_design/test_renames.py
```

前三份都需要 Ghidra 開著 FD2.LE，而且 Ghidra 與 HEAD 的快照一致、沒有未存的修改；不要同時執行（`test_transcribe.py` 會比對 `rebuild_info/records/` 在乾跑前後逐 byte 不變）。`test_renames.py` 不需要 Ghidra。以下先列 `test_data_design.py`。
紀錄只讀 HEAD 已 commit 的（與 `plan.py`、`unit.py check` 相同），workflow 留在工作目錄、設計到一半的紀錄不影響測試；從真實資料取的樣本（取址的一行、測試單位的候選 key）由測試即時找出，不寫死名稱。HEAD 不一定還有待認領的詞彙類別紀錄（第 2 階段結束時全部已被認領），所以處理「待認領紀錄」的測試（`rest:` 種子、`plan.py`、`draft_units.py`、`unit.py`）用 HEAD 紀錄的複本，在複本上拿掉一部分 key 的認領：`## 紀錄對應` 中認領它們的列刪掉（退回的 `-` 列保留），逐筆歸類紀錄的 `target` 還原成 `note` 保留的中性寫法、拿掉標記（還沒被認領的紀錄的樣子）。拿掉的 key 由測試從 HEAD 的認領即時取：出現在 3 個以上用途位置的值中、被認領的 `named_const` 最多的那個值的全部 `named_const`（`draft_units.py` 的基礎詞彙候選要 30 筆以上），已 commit 紀錄退回的 key（各自被去處的單位認領），以及沒有已 commit 單位以 `param:` 涵蓋、被認領的 key 最多的那個參數位置的全部 key（參數規則）。`plan.py`、`draft_units.py` 執行時讀這份複本取代 HEAD 的紀錄。workflow 腳本以 pip 套件 `mini-racer`（V8）執行。輸出寫到 `workspace/data_design/test/`，每次先清空，只讀自己剛寫入的資料；commit 只進測試目錄下自建的 git repository；不改 Ghidra（快照匯出到測試目錄，`begin` 的 Ghidra 比較寫回 `ghidra_snapshot/` 的是相同的內容）；真實 map 的測試會執行正式建置。

- 單位清單：正確的清單讀出單位、種子（含 `value:`、`rest:`、overlay 的 `range:`）與後續事項；欄名錯、種子空白、範圍不是 8 位十六進位、範圍是空的、未知的種子種類、`value:` 沒有 `0x`、`rest:` 指到 src/ 外或不是 `.c`、單位重複、單位名稱不合法、後續事項不是數字都被拒。
- 事實快取：Ghidra 狀態鍵連續兩次相同；狀態沒變時第二次取事實不重收（快取鍵檔不變）、內容與第一次逐 byte 相同；鍵的兩種形式。
- 候選：`param:` 種子的結果與 `tools/evidence/` 的 `imm.tsv` 獨立篩出的相同；`range:` 種子與資料證據的存取列獨立篩出的相同；`struct:` 種子的每一筆都在第 1 階段的 `target`（測試自己從 `note` 讀出）以反引號寫出型別或被解析成該型別的欄位，反過來每筆如此寫出型別的候選類別紀錄都被找到，其中有轉錄後的 `target` 已不寫出型別的紀錄；`name:` 種子以「只在第 1 階段 `target` 寫出」的一個 `data_fd2_` 全域（測試即時找）找到每筆如此寫出它的候選類別紀錄；位移彙整讀轉錄後紀錄的中性寫法，遞增並含 +0x3C 與 +0x4E，以型別名開頭的較長識別字不算；`value:` 種子與 `imm.tsv` 獨立篩出的相同；涵蓋整個位址空間的 `range:` 與存取列獨立篩出的相同（不逐位址走）；其他單位已認領的紀錄不是候選、認領它的單位自己仍有、退回的仍是別人的候選；`rest:` 種子（拿掉部分認領的複本上）的每一筆都是該檔函式的必要紀錄、沒被認領、不在其他單位的候選中，該檔每筆待認領的必要紀錄都在兩者之一，key 清單列走的不再算，檔不存在或被兩個單位指名被拒；每個缺陷都轉成 Ghidra 項目，存取造成的缺陷的位置等於資料證據中該 key 的直接存取位址，而且只以涵蓋該位址的 `range:` 就歸到單位，overlay 的 `mid` 缺陷落在它的 overlay 空間；overlay 區塊的 `range:` 找到全部 overlay 標籤；後續事項的分派建議依文中的資料位址與 `data_fd2_` 名稱（名稱種子與範圍兩種）列出單位，有指令的區塊內的位址不算。
- `plan.py`：以已 commit 單位的清單加一個只有 key 清單的單位、讀拿掉部分認領的紀錄複本執行：`units.wf.js` 只有 meta 與一行 `return`，`--only` 只放列出的單位，`stage` 依紀錄檔判定，`done` 與 HEAD 相同；範圍內的標籤與分派的後續事項寫進證據；`required` 與類別一致；每筆候選的 `value`、`subject` 等於 `imm.tsv`，`groups.tsv` 的筆數合計等於有用途的必要立即數、每組的成員用途與值相同、寫法是成員第 1 階段 `target` 的每一種寫法與筆數；`units.tsv` 列出全部單位與是否已 commit；`followup_suggestions.tsv` 正好是沒分派的後續事項；key 清單的 key 以 `keys:<出處>` 列入；資料證據的 `access.tsv`、`items.tsv` 存在；`uncovered_records.tsv` 正好是沒被認領也沒被列為候選的詞彙類別紀錄，三份未涵蓋清單的筆數與回傳相同；`--only` 列出不存在的單位、輸出目錄不在 `workspace/` 底下、key 清單的單位不存在、key 不存在、key 在兩份清單、缺出處、欄名錯時被拒。
- `decisions.py`：以 `runtime_char`、`consts_bgm_track` 已 commit 的逐筆表反推出決定表（每組取最多數的寫法，其餘列入個別決定）再展開，與原表逐列相同（展開依指令位址排序，`runtime_char` 的原表就是這個順序），列數少於原表；改寫紀錄時其他各節不動、`|` 經表格往返不變；去處的三種寫法。
- `unit.py` 的決定表：還沒展開時檢查失敗，`expand` 後 final 通過、再展開一次逐 byte 不變，手改 `## 紀錄對應` 後失敗；必要候選沒被任何決定涵蓋時 `expand` 與兩個階段的檢查都失敗；同一組兩列、決定沒有成員、成員全在個別決定、筆數與成員數不同、同一個 key 列兩次、依據格式錯各自被擋下。退回的去處：沒有箭頭、去處不是清單中的單位、退回給自己都在兩個階段失敗，`→ <單位>`、`→ new:<名稱>` 通過。
- `assign_releases.py`：去處的七種結果（指派、`new:` 提議、不是單位又沒寫 `new:`、沒寫去處、再退回時走到最後一站、兩個去處、繞圈），提議的名稱加進清單後變成指派；在自建的 git repository 中，不加 `--write` 不改檔，加了只附加缺的列，已列的不重複，另一個沒有退回它的單位清單中的 key 回報衝突而不搬動，再跑一次不改檔。
- `draft_units.py`：切段的三個純函式；提案名稱已被清單用掉時加上清單與其他提案都沒用的後綴，提案同名或名稱不合法時停下；以只含已 commit 單位的清單、拿掉部分認領的紀錄複本實跑（待認領的必要紀錄正好是拿掉認領的詞彙類別 key）：加上草稿後未涵蓋的必要紀錄、Ghidra 項目、`uint32` 全域都是 0，預設空間的範圍互不重疊而且每個記憶體區塊的每個位址正好在一個範圍內，每個 overlay 區塊的每個位址也正好在它自己空間的一個範圍內（已 commit 的 overlay 單位不再被提議），header 的每個 struct 都有單位（沒有候選的也有），已 commit 紀錄退回的 key 都被另一個單位列為候選（已 commit 的 `rest:` 單位退回的 key 除外：測試用的清單沒有 key 清單，它們是唯一允許未涵蓋的紀錄），參數規則由 `imm.tsv` 獨立算出的每個 callee 候選數決定（40 以下合併、40 以上自成單位、超過 600 逐位置），`value_candidates.tsv` 每個值的筆數與門檻由 `imm.tsv` 獨立算出。參數規則的三種形狀另以自建的事實測試（真實資料隨單位 commit 可能不再有超過 600 筆的函式）：降低門檻後依序得到逐位置、自成單位、依檔合併與函式庫單位，已有單位的 `param:` 種子不再提議。
- `unit.py`（在自建的 git repository，內容是拿掉部分認領的紀錄複本，測試單位的兩筆候選取自其中沒被認領的 `named_const`）：完整紀錄的 final 檢查通過；缺審核兩行時 final 失敗、design 通過；`required` 候選沒有列出時 final 失敗、design 通過；識別字不在 header 時 final 失敗、design 通過；處置是刪除而標籤還在 Ghidra 時 final 失敗、design 通過，design 略過的每種訊息都是資料點名寫出的訊息；單位的 Ghidra 項目沒有歸宿時 final 失敗；工作目錄中其他單位的壞紀錄不影響檢查；從 `open_items.tsv` 拿掉一個無歸宿的標籤（如同套用新造出的）時 final 失敗、design 通過；commit 只含單位的紀錄、帶 trailer、印出 hash，`done` 列出它與 hash；同一單位再 commit 回報先前的 commit 而不新增；`--n` 超出範圍被拒；`--redo <commit>` 以「重看」再 commit 一次，同一次重看重派時回報重看的 commit 而不新增，對沒 commit 的單位被拒；`--also`：另一份已 commit 紀錄（測試即時找一列以大寫識別字認領的）在工作目錄改成 header 沒有的名稱時，不加 `--also` 的檢查通過、加了就失敗並點到該紀錄，指名自己、不存在、名稱不合法或未追蹤的紀錄被拒，例外檔不存在時也列入，正確的修改隨單位進同一個 commit。
- `apply.py`：自建的 map 算出換位與增減的符號（map 的符號行由 `tools/fd2_build/wlink_map.py` 讀，以 C++ 寫法出現的 static 依識別字列出）；真實建置的 map 中，src/*.c 定義的每個 `data_fd2_` 全域都是定義它的檔案所屬模組的資料符號；取址掃描以 src/ 中已知對陣列元素取址的一行，以及一個自建的原始檔驗證每種形式（宣告、索引、純量讀取與運算不算，陣列退化、轉型、`&`、`#pragma aux` 內的名稱算）；入口有變的函式只列出改了呼叫慣例的那一個；狀態檢查（以測試目錄中的指紋紀錄檔）：沒有為 HEAD 記錄指紋時記下已存檔 Ghidra 的指紋，指紋連續兩次相同，記錄後再檢查通過，`ghidra` 列出零個不同的檔、reference 與 equate 與 HEAD 相同、零個 error bookmark，記錄的指紋不同時拒絕（exit 3）；沒有 `begin` 時 `reset` 被拒；error bookmark 從快照格式讀出。
- `consistency.py`：自建的認領中，同值同位置不同寫法、同名不同值、同名常數在兩個 enum 各成一組，成員增加時群組編號改變，enum 換行時 `enum_twice` 的編號不變；裁決檔只排除 `consistent` 與 `resolved`，未知的裁決或沒有說明被拒；退回點名的五種狀態（被任何單位認領、被清單以外的單位認領、清單指派等待中、候選等待中、沒有去處）；自建 header 的命名格式問題正好是匈牙利式欄位、小寫常數與 `_t` 型別，成員值呼叫函式型巨集時巨集的參數不算成員；以真實單位清單執行，索引的單位都是已 commit 的單位。
- `design.wf.js`（dry）：8 個單位、同時 3 個時全部 commit，設計與審核同時不超過 3 個、套用同時 1 個；後面的單位在前面的單位套用中回報 Ghidra 不能服務、套用者也回報一次時全部 commit、重啟開始時沒有套用者在跑（拿掉等待套用者的那一行，這個數字會變成 1）；兩個世代的回報各重啟一次；退回一次的單位第 2 輪通過、一直退回的單位 3 輪後放棄、`blocked` 放棄、`changed` 交完整關卡、`partial` 重派接續；`state` 讓 workflow 停下，該單位放棄、其餘單位列為沒做完；基礎詞彙單位（`value:` 種子）依序先 commit，在最後一個套用完之前沒有其他單位的任何呼叫，`limit` 先取基礎詞彙單位，基礎詞彙單位沒有 commit 時其餘單位列為沒做完，`only` 只做指名的單位、指名已 commit 的單位被拒；`limit` 只取最前面的單位、`reviewed` 的單位直接套用、`redo` 重看已 commit 的單位且不增加 commit 數，`redo` 指定沒 commit 的單位時拒絕；`carry` 指名的未完成單位第一輪的設計者就拿到意見、已審核通過的也重新設計，指名已 commit 或不存在的單位時拒絕。
- `consistency.wf.js`（dry）：裁決 `revise` 的群組把每個單位的意見併進 `redo`；`unable` 的群組不算裁決，列在 `unanswered`。
- `fix_off32_purge.py` 的 check 模式：檢查的符號正好是事實中全部 `fix_off32_` 標籤、沒有刪除任何東西、判定的封閉事實與資料點名相同，檢查後的事實與檢查前相同。`--apply` 的正確性由工具本身刪除後的三項驗證保證。

`test_ghidra_apply.py`（輸出在 `workspace/data_design/test_ghidra_apply/`；除了回滾測試，所有對 Ghidra 的執行都是試跑）：

- 不需 Ghidra：某個單位的 commit 與其父 commit 之間變動的型別（對照 header 文字的獨立掃描）；在 header 複本上改欄位名、改 enum 值、加註解、移除型別；型別操作的版面等於 header 的 `ASSERT_OFFSET`／`ASSERT_SIZE`、被以值包含的型別排在前面、enum 大小；bitfield、未知型別、同一 enum 兩種寬度被擋下；型別描述與 C 型別字串的對應；每個已 commit 單位在 HEAD 仍有的紀錄（對照 HEAD 的 src/：之後的 commit 可能同時改 src/ 與該紀錄）產生的刪除與刪除引用操作數等於該處置的列數、做不到的只有手動做的函式指標型別而且不超過手動項目數，沒有這類處置也沒有全域型別表的紀錄不產生任何操作；改寫真實紀錄的列得到刪除、取名、刪除引用、拆開、全域的操作，寫不出的列各被擋下；簽章操作與 header 原型的 enum 註解一致；手動小節的計數（已 commit 的紀錄有「### 手動」項目時才不是 0，接在列表標記後開始的程式碼區塊內的列與只寫「無」的列表項目不算）；`unit.py` 存檔後的乾跑檢查（沒有變更時通過、乾跑回報的變更與做不到的項目都被列出）；Java 的型別描述函式與 `tools/ghidra_align/AlignFacts.java` 文字相同；點名新增而工具不認得的處置列為問題、不被當成拆開；真正套用的變更與試跑不同時 exit 3；Ghidra 有未存修改時測試失敗而不是略過。
- 對 Ghidra：已 commit 而紀錄仍在 HEAD 的每個單位以其 commit 的父 commit 為基準是空操作（紀錄「### 手動」的項目視為已做，做不到的項目數不超過手動項目數）；`--dry` 回報改變而 Ghidra 不變；真正套用在最後一步失敗時整個回滾；做不到的操作一次全部列出；紀錄有寫不出的列時不呼叫 Ghidra；零改變的清單走真正套用的分支；`--hand-done` 的三種情況；改欄位名時被丟掉的註解列在 note、文字與快照相同；不存在的函式的簽章操作列為問題。每項都比對執行前後的快照、reference 與 equate 指紋、未修改旗標。

`test_transcribe.py`（輸出在 `workspace/data_design/test_transcribe/`）。乾跑的測試資料是轉錄寫入前最後一個 commit（測試中的 `PRE`）的紀錄，只留最初三個單位的資料物件紀錄，其餘單位的認領拿掉，讓它們的紀錄可以被注入的認領使用：三個單位乾跑零缺漏；副本與原紀錄只差被認領列的 `target` 與 `note` 兩欄，`note` 是原內容加上標記與原本的 `target`（空的與非空的 `note` 兩種形狀都出現、標記正好一次）；對轉錄過的副本再乾跑一次逐 byte 不變，報告寫出已寫成該寫法的筆數；轉錄後認領的寫法改了時只換 `target`、不加第二個標記；`write_back` 寫回的就是乾跑副本、沒變的檔不碰、目的檔已不是乾跑讀到的內容（被改過或不見了）時一個檔都不寫、副本不在 workspace/ 時拋例外；`--transcribed` 對轉錄前每一筆 `named_const` 都失敗、轉錄後只剩沒被認領的失敗；注入的錯誤各自被擋下：識別字不在 header、反引號、tab、中文、空寫法、不存在的 key、重複認領、紀錄行沒有 `target` 欄、沒有 `note` 欄、重疊紀錄的寫法不含對象名稱、表格欄位錯；輸出目錄不在 workspace/ 時拋例外；`--write` 與 `--unit` 併用被拒。對 HEAD 的真實紀錄：`--complete` 零失敗、每一筆都已寫成認領的寫法、副本與讀到的紀錄逐 byte 相同，全部測試前後 `rebuild_info/records/` 逐 byte 不變。

`test_renames.py`（輸出在 `workspace/data_design/test_renames/`）：快照三個檔的解析（標籤含 namespace 與同位址多個名稱、函式名、型別與欄位與 enum 成員名；格式錯時拋例外）；標籤改名的三種狀態與「被刪掉的不算改名」「兩個舊名改成同一個新名」「同一個舊名在兩個位址改成不同新名時不改」；取代只認完整識別字、一次取代全部（互換的名稱不連鎖）、同一行已有新名的不改並列出（新舊名分在同一列的兩欄也算）；在自建的紀錄上：不加寫入時不改檔，寫入只改 classify 的 `target` 與 `note` 兩欄與 functions 的內文（欄名列、`basis` 欄、欄數不足的列、`_index.md`、`data/` 都不動，CRLF 行尾保留），殘留舊名只算反引號中的，再跑一次沒有東西可改；反引號中的檔案路徑不拆成識別字（與基準識別字同名的副檔名、目錄名不報），欄位存取、純檔名、帶空白的除法、沒有副檔名結尾的 `a/b` 不算路徑，其中的過期識別字照報；對 HEAD 的真實紀錄：結束碼 0、沒有要改的取代、沒有殘留舊名、紀錄逐 byte 不變，`renames.tsv` 每一列與兩份快照獨立讀出的標籤相符；輸出目錄不在 workspace/ 時拋例外。
