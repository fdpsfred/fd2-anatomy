# data_design — 資料物件設計的派工、套用關卡與 `fix_off32_` 刪除

第 2 階段（詞彙設計）以資料物件為單位：一個單位是一個 struct 型別、一個全域或一張表、一組常數，或一批零散的 Ghidra 標籤。每個單位由一個設計者（判斷者）寫 `rebuild_info/records/data/<單位>.md`，另一個 agent 審核，通過後由同一時間只有一個的套用者照紀錄的「套用」一節改 src/ 與 Ghidra、過關卡、存檔、匯出快照並 commit。這裡的工具只產生證據、點名、判定關卡等級與 commit，不設計、不認領、不寫紀錄；紀錄格式見 `rebuild_info/records/_index.md` 的 `data/` 一節。

| 檔案 | 內容 |
| --- | --- |
| `plan.py` | 每次啟動 workflow 前執行：依編排者的單位清單，為每個單位列出候選紀錄、Ghidra 面的項目、struct 位移彙整與分派的後續事項，寫出 workflow 載入的資料檔 |
| `design.wf.js` | 第 2 階段的 workflow：每個單位設計 → 審核（退回時交回設計者，最多 3 輪）→ 套用（單一佇列）；Ghidra 卡死時重啟 |
| `unit.py` | `check`（單位紀錄的資料點名）、`commit`（存 Ghidra、匯出快照、commit）、`done` |
| `apply.py` | 套用者的關卡：`begin` 建置乾淨的 HEAD 並保留 map，`gate` 建置改動後的版本、判定等級、列出換位的全域與取址使用處 |
| `fix_off32_purge.py`、`PurgeFixupLabels.java` | 逐一檢查並刪除 `fix_off32_` 封閉事實 |
| `test_data_design.py` | 對執行中的 Ghidra 實跑的測試 |

## 單位清單

編排者寫的 TSV，欄位 `unit seeds followups note`（目前的清單在 `.scratch/src-ghidra-refine-run/data_units.tsv`）。`unit` 是紀錄檔名（`data/<unit>.md`）；`followups` 是分派給這個單位的 `.scratch/src-ghidra-refine-run/phase1_followups.tsv` 編號（只能是第 32 張的）；`seeds` 以逗號分隔，說明到哪裡找證據，不是結論：

| 種子 | 找到的東西 |
| --- | --- |
| `struct:<型別>` | `target` 以反引號寫出這個型別的紀錄；反編譯器把立即數的使用點解析成這個型別欄位（`m:f:<型別>.`）的紀錄 |
| `name:<識別字>` | `target` 以反引號寫出它的紀錄；立即數用在這個名稱的全域上（`m:g:<名稱>`）的紀錄 |
| `range:<起>-<迄>` | 存取位址 起～迄−1 的 key 的紀錄（`tools/data_evidence/` 的 `access.tsv`），以及範圍內的 Ghidra 標籤、沒有名稱的位址、沒有 fixup 支持的引用與資料定義缺陷 |
| `param:<函式>#<k>` | 立即數的使用點是該函式第 k 個參數（從 0 起算）的紀錄 |

候選紀錄只取類別 `named_const`、`struct_field`、`field_selector`、`field_offset`、`global`（`required` 為 `yes`：最後都必須被某個資料物件認領）以及 `array_elem`、`block_range`、`local_array_elem`、`stride_part`（`required` 為 `no`：設計改了它引用的名稱時才認領）。

## 派工

```
python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv [--only U1,U2]
```

接著以 Workflow 執行 `tools/data_design/design.wf.js`，參數 `{"plan": "<repo>/workspace/data_design/plan/units.wf.js", "concurrency": 6}`（`plan` 給絕對路徑；`rounds` 是設計與審核的來回輪數上限，預設 3）。`--only` 只把列出的單位放進資料檔（其他單位仍會產生證據，候選的 `also` 欄照樣列出），試跑時用。中斷後續跑同樣先重跑 `plan.py` 再啟動：已 commit 的單位（`Data-Object` trailer）跳過；設計到一半的紀錄檔留在工作目錄，下一個設計者讀過後接續。

- `plan.py`：清空 `workspace/data_design/plan/`（`--out` 可改到 `workspace/` 底下的其他目錄），重新收集資料點名的事實（`facts/`），每個單位寫出 `units/<單位>/` 的 `records.tsv`（`key func class required target note basis why also`：`why` 是找到它的種子，`also` 是同樣列出它的其他單位）、`ghidra.tsv`（`kind addr label place detail`：範圍內不是 `fix_off32_` 封閉事實的標籤、`DAT_`、引用，以及範圍內或候選 key 上的缺陷）、`fields.tsv`（有 `struct:` 種子時：候選 `target` 中寫成「型別 +0x..」的位移、筆數、類別與前 8 個 key，只是閱讀輔助）、`followups.tsv`（`n text`），以及 `units.wf.js`（回傳 `{total, dir, done, units}` 的 workflow 資料檔）。單位清單格式錯、種子格式錯、後續事項編號不存在或不屬於第 32 張、已 commit 的單位不在清單中時停下來；第 32 張的後續事項沒有分派給任何單位的編號會印出來。
- `design.wf.js`：每個單位依序經過設計、審核、套用。設計者與審核者同時最多 `concurrency` 個，套用者一次一個（套用改 src/ 與 Ghidra 並匯出整個程式的快照，必須序列化）。設計者只讀 Ghidra、只寫自己的 `data/<單位>.md` 與 `exceptions/data_<單位>.md`，寫完以 `unit.py check --stage design` 零失敗為準；審核者獨立讀 asm 逐項檢查，通過時加上紀錄的審核兩行，退回時列出意見交回設計者（超過 `rounds` 輪就放棄這個單位）；套用者只照「套用」一節做，發現清單有錯就恢復 src/ 與 Ghidra 並回報受阻，不自己改設計。任何 agent 回報 Ghidra 不能服務時暫停，由一個 agent 檢查、確實不能服務才依 CLAUDE.md 的程序重啟，同時回報只觸發一次。結果列出每個單位的 commit 與關卡等級、設計者回報的重大翻案（給使用者的白話摘要）與後續事項、放棄的單位與原因。
- 設計者與審核者的暫存檔只能放在 `workspace/data_design/tmp/<單位>/`。

## unit.py

```
python tools/data_design/unit.py check  --unit U [--stage design|final]
python tools/data_design/unit.py commit --unit U --n n --total N --summary 一行摘要
python tools/data_design/unit.py done
```

- `check`：把 `rebuild_info/records/` 複製到 `workspace/data_design/<單位>/records/`，其中 `data/` 與 `exceptions/` 只放 HEAD 已 commit 的紀錄加上這個單位自己的檔，對這份複本重新收集事實並跑資料點名，只報告點到單位檔案的失敗。`--stage design` 不要求審核兩行，也不要求 src/ 寫法的識別字已在 header（套用才會加進去）；`--stage final`（預設）另外要求 `records.tsv` 中 `required` 為 `yes` 的每一筆都在紀錄對應表中（認領或 `-`），而且 `ghidra.tsv` 的每個項目都不再有失敗。單位要先有 `plan.py` 的證據目錄（`--plan` 可改）。約 1 分鐘。
- `commit`：先做 final 的 `check`，失敗就不 commit。通過後取得 `workspace/data_design/commit.lock` 上的作業系統檔案鎖（沿用 `tools/classify_run/unit.py` 的鎖），確認單位還沒 commit 過，透過 Ghidra MCP 存檔 FD2.LE、以 `tools/ghidra_snapshot/` 匯出快照，再把單位的紀錄檔與 `src/`、`tests/`、`ghidra_snapshot/`、`tools/src_refine/data/` 加入並以 pathspec commit。訊息是「`rebuild_info/records: 第 2 階段資料物件設計 n/N——<單位>（認領 x 筆紀錄、Ghidra 項目 y 個）：<摘要>`」，結尾有 `Data-Object: <單位>` trailer 與共同作者行。
- `done`：列出 HEAD 歷史中帶 `Data-Object` trailer 的單位。

## apply.py

```
python tools/data_design/apply.py begin
python tools/data_design/apply.py gate
```

- `begin`：`src/`、`tests/`、`tools/src_refine/data/` 與 HEAD 不同時拒絕；否則建置並把 map 與 EXE 存成 `workspace/data_design/apply/before.map`、`before.exe`。
- `gate`：再建置一次並判定：`identical`（與 `before.exe` 逐 byte 相同）、`eqcheck PASS[STRICT|RELOC]`、或 `changed`（程式碼或資料變了，exit 1）。另外印出 `hash_check.py` 對已 commit 的 baseline 的結果、新 EXE 的 sha256；比對前後兩份 map 中每個模組資料符號的相鄰關係，列出換位的全域與只在一邊的符號；執行 `tools/oob_index_audit/`；列出 src/ 中對換位全域取址或轉型的每一行。全部寫進 `workspace/data_design/apply/gate.txt`。這些只是證據：換位是否安全由套用者依 `rebuild_info/equivalence/rules.md`「相鄰性不變式」逐一判斷，baseline 由套用者更新（`tools/src_refine/data/baseline_hash.txt` 與 `eqcheck.py --gen`）。

## fix_off32_purge.py

```
python tools/data_design/fix_off32_purge.py            # 只檢查，不改 Ghidra
python tools/data_design/fix_off32_purge.py --apply    # 刪除、存檔、驗證
```

`PurgeFixupLabels.java` 逐一檢查每個名稱以 `fix_off32_` 開頭的已存符號是否符合三個條件（名稱是 `fix_off32_` 加 8 位小寫十六進位的 LABEL、來源 ANALYSIS、恰好有一筆 LE fixup 的 site 在它的位址），每個符號一列寫進 `checked.tsv`（`addr name type source name_ok source_ok fixup_ok closed deleted`）；`apply` 參數才刪除，而且只刪三個條件都成立的。`fix_off32_purge.py` 另以 `tools/data_evidence/DataFacts.java`（資料點名用的事實）獨立算出封閉事實，兩邊不同就停下來；`--apply` 刪除後透過 Ghidra MCP 存檔，再收集一次事實，確認封閉事實全部消失、刪掉的正好是封閉事實、其他 `fix_off32_` 標籤原樣保留。不符合條件的符號逐一印出，交判斷者處置。輸出在 `workspace/data_design/fix_off32/`（`check/`、`facts_before/`，`--apply` 另有 `apply/`、`facts_after/`）。刪除後要把重新匯出的快照放進同一個 commit。

## 測試

```
python tools/data_design/test_data_design.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/data_design/test/`，每次先清空，只讀自己剛寫入的資料；commit 只進測試目錄下自建的 git repository；不改 Ghidra。

- 單位清單：正確的清單讀出單位、種子與後續事項；欄名錯、種子空白、範圍不是 8 位十六進位、未知的種子種類、單位重複、單位名稱不合法都被拒。
- 候選：`param:` 種子的結果與 `tools/evidence/` 的 `imm.tsv` 獨立篩出的相同；`range:` 種子與資料證據的存取列獨立篩出的相同；`struct:` 種子的每一筆都以反引號寫出型別或被解析成該型別的欄位，反過來每筆以反引號寫出型別的候選類別紀錄都被找到；位移彙整遞增並含 +0x3C 與 +0x4E。
- `plan.py`：`units.wf.js` 只有 meta 與一行 `return`，`--only` 只放列出的單位；範圍內的標籤與分派的後續事項寫進證據；`required` 與類別一致；`--only` 列出不存在的單位、輸出目錄不在 `workspace/` 底下時被拒。
- `unit.py`（在自建的 git repository）：完整紀錄的 final 檢查通過；缺審核兩行時 final 失敗、design 通過；`required` 候選沒有列出時 final 失敗、design 通過；識別字不在 header 時 final 失敗、design 通過；單位的 Ghidra 項目沒有處置時 final 失敗；工作目錄中其他單位的壞紀錄不影響檢查；commit 只含單位的紀錄、帶 trailer，`done` 列出它，同一單位再 commit 被拒，`--n` 超出範圍被拒。
- `apply.py`：自建的 map 讀出每個模組的資料符號；換位只列出相鄰關係改變的符號，增減的符號另列；以 src/ 中已知對陣列元素取址的一行驗證取址掃描。
- `fix_off32_purge.py` 的 check 模式：檢查的符號正好是事實中全部 `fix_off32_` 標籤、沒有刪除任何東西、判定的封閉事實與資料點名相同，檢查後的事實與檢查前相同。`--apply` 的正確性由工具本身刪除後的三項驗證保證。
