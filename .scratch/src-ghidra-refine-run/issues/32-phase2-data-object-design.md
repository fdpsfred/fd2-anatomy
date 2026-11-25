# 32: 第 2 階段工具補強與試批

Status: ready-for-agent
Blocked by: 31

## 接續執行（新 session 從這裡開始）

「What to build」第 1～7 節的工具已完成並 commit（`477b4693`、`3458552e`；做法見 `tools/data_design/_index.md`，結果見最後兩則 Comments）。剩下的工作都要執行設計 workflow（`tools/data_design/design.wf.js`）。使用者於 2026-11-25 被問到要不要開跑時回答「你自己決定」；編排者的決定是**兩件都做**，依下列順序。這個決定只涵蓋下面第 2、3 步的 6 個單位；全量（第 60 張）仍要等使用者看過量測與推算後同意。

1. **開始前**：確認 Ghidra（FD2.LE）、DOSBox-X、Watcom 可用；`git status` 乾淨；`python tools/data_design/plan.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，預期印出未涵蓋的必要紀錄 0、Ghidra 項目 0、`uint32` 全域 0，超過上限的 4 個單位都已在清單 note 寫了理由。
2. **重看 `runtime_char`**（第 4 節）：它退回的 104 筆目前都沒寫去處（`assign_releases.py` 回報 `no destination 104`）。以 Workflow 執行 `design.wf.js`，參數 `{"plan": "<repo 絕對路徑>/workspace/data_design/plan/units.wf.js", "concurrency": 1, "only": [], "redo": {"runtime_char": [<意見>]}}`（`only` 給空陣列表示不做任何未完成的單位，只重看 `redo` 指名的單位；已用乾跑確認）。意見寫三項：
   - 「## 紀錄對應」中退回（`-`）的 104 列，說明改成以 `→ <單位名稱>` 開頭（格式見 `rebuild_info/records/_index.md`）。去處從 `.scratch/src-ghidra-refine-run/data_units.tsv` 選：14 個 `consts_*` 單位就是為這些退回建立的（角色編號 → `consts_char_id`、職業 → `consts_job_id`、種族 → `consts_race_id`、FDTXT 文字頁 → `consts_fdtxt_page`、經驗與等級規則 → `consts_exp_level_rule`、狀態效果規則 → `consts_status_effect_rule`、轉職資料與規則 → `consts_promotion`、道具使用效果代碼 → `consts_item_use_effect`、必殺技傷害倍率 → `consts_special_attack_multiplier`、目標與給予對象候選緩衝區 → `consts_target_candidate_buffer`、HP 條幾何 → `consts_hp_bar_geometry`、FIGANI 資源 → `consts_figani_resource`、第 16 章規則 → `consts_ch16_rule`、法術資料 → `consts_spell_data`）；逐筆依該列的說明與 asm 決定，沒有合適的單位才寫 `→ new:<名稱>`。
   - 後續事項第 317 則（掉落哨兵 0xFF 與 3 byte 掉落紀錄長度是否具名）與第 527 則（+0x22～+0x27 的六個狀態計時槽，設計中已是 `status_turns[6]`，寫明結論即可）在「## 後續事項」補上結論。
   - 不改已套用的版面與名稱；這次的「## 套用」只寫這次要改的部分（預期沒有 src/ 與 Ghidra 的修改）。
   完成後：`python tools/data_design/assign_releases.py --units .scratch/src-ghidra-refine-run/data_units.tsv --write`（預期 104 筆都 `added`，有 `new:` 提議時由編排者把單位加進清單最後再跑一次）→ 重跑 `plan.py` → `python tools/data_design/consistency.py --units .scratch/src-ghidra-refine-run/data_units.tsv`，退回點名不能有 `FAIL`。把 `data_unit_keys/` commit。
3. **試批**（第 8 節），一次一個單位、依序執行，這樣 workflow 回傳的 token 量測才是該單位自己的（`measures` 的 `spent_before`／`spent_after`；`others_running` 要是 0）：`base_screen_dimensions`（基礎詞彙，874 筆）→ `param_fd2_play_sfx_with_handle`（參數）→ `object3_00060000`（資料區段）→ `rest_gfx_palette`（其餘）→ `spell_effect`（struct，帶後續事項 162、166、443）。每個單位：重跑 `plan.py`（不加 `--only`），再以 `{"plan": ..., "concurrency": 1, "only": ["<單位>"]}` 執行。每個單位結束後照 `tools/data_design/_index.md`「每一批的流程」第 3～5 步處理（`full_gate`、`failed`、重大翻案、交出的事項、`assign_releases.py --write`、`consistency.py`）。workflow 回報基礎詞彙單位還沒 commit 的警告是預期的（試批只跑 6 個基礎詞彙單位中的一個）。
4. **量測與推算**：每個單位記下設計、審核、套用各自的 token 與牆鐘時間（`measures` 的 `started`／`ended`）、決定數、紀錄數、退回數、手動 Ghidra 項目數（`manual`）、審核輪數（`results` 的 `rounds`）。依決定數與紀錄數外推全量 165 個單位的 token、牆鐘與套用佇列時間，寫進本票 Comments，白話摘要交使用者看；使用者同意後記在第 60 張的 Comments。
5. **收尾**：逐條核對「Acceptance criteria」並勾選；`python tools/data_design/consistency.py` exit 0、沒有 error bookmark；把 Status 改成 `resolved`。工具若在試批中發現缺陷，修正、補測試、重跑 `python tools/data_design/test_data_design.py`、`test_ghidra_apply.py`、`test_transcribe.py`（三份不要同時跑）。

## What to build

第 2 階段（詞彙設計）的工具已建好並試跑 3 個單位（見 Comments）。全量開跑前，這張票補上試排時實測出的工具缺口，讓單位清單由腳本依封閉事實排出、編排者不經手任何逐筆清單，再以一小批單位量出成本，作為放行[第 60 張](60-phase2-design-all-units.md)（全量）的依據。規劃依據：[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節、[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md)、[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)。

以下各節的數字都是以 HEAD `99bf1b35` 的紀錄實測的（做法與結果見 Comments「試排與驗證」）。用詞：「種子」是單位清單中說明到哪裡找候選紀錄的欄位，「final 檢查」是 `unit.py check` 套用後的檢查（都見 `tools/data_design/_index.md`）；「用途」是證據 `imm.tsv` 的 `subject` 欄，`m:g`、`m:f`、`m:b` 分別是用在全域、struct 欄位、未具名的基底加位移上；「試批」指本票第 8 節那一批，「試跑」指 Comments 記的前 3 個單位。

### 1. 單位清單由腳本依封閉事實排出

每筆待認領的紀錄與每個 Ghidra 項目都有一個不需要判斷的落點；種子只決定候選，歸屬仍由設計者決定。在 `tools/data_design/` 加一支產生單位清單草稿的腳本，規則：

- **struct**：src/ header 中每個還沒有單位的 struct 各一個單位（`struct:` 種子）。
- **資料區**：`.object2`、`.object3` 依位址切成連續的段，每段一個單位，種子是該段的 `range:` 加上段內每個 src/ 全域的 `name:`。段的大小以「段內存取紀錄數加未歸宿的 Ghidra 項目數」為權重累加，候選紀錄不超過 600 筆、Ghidra 項目不超過 150 個；第一個與最後一個 src/ 全域之外的頭尾各自成段。程式碼物件內、映像以下、所有區塊以外的標籤與引用各有一個 `_unowned_` 單位。
- **當參數傳入的常數**：歸到被呼叫的函式。候選 40 筆以上的 callee 自成單位（全部參數位置的 `param:` 種子），超過 600 筆的每個參數位置一個單位；40 筆以下的依 callee 所在的原始檔合併，函式庫的 callee 合成一個單位。
- **其餘**（區域變數、回傳值、運算式、沒有用途資訊的紀錄，以及沒有具名 struct 的區塊版面）：歸到紀錄所在函式的原始檔，每個原始檔一個單位（新種子 `rest:`，見第 2 節）。
- **基礎詞彙**：同一個值以同一個意義出現在許多位置時（例如 0x140 有 793 筆、散在 22 個單位），先由一個單位統一定義（新種子 `value:`）。腳本列出筆數 30 以上、出現在 3 個以上位置的值（值、筆數、位置數、第 1 階段說明的寫法數），由一個判斷者 agent 讀每個值的全部說明後決定哪些列入、分成哪幾個基礎詞彙單位，並寫下理由；小整數（0、1、2 等）不列入。`runtime_char` 退回的 14 類常數群組（Comments「工具與試跑」）各自成為只靠 key 清單的單位。

編排者讀草稿（約 100～170 列）、調整合併後寫進 `data_units.tsv`（新單位只能加在最後）。`rebuild_info/records/_index.md` 寫的單一 `data/_unowned.md` 要改成允許多份 `_unowned_*.md`。

### 2. `plan.py` 的缺口

- **新種子 `value:<十六進位值>`**：立即數等於這個值的候選類別紀錄。
- **新種子 `rest:<src/ 相對路徑>`**：定義在該檔的函式中，沒有被任何單位的其他種子或 key 清單列為候選的必要紀錄。
- **已被認領的紀錄不再是別的單位的候選**。現在 237 筆已由 `runtime_char` 等認領的紀錄仍列在新單位的必要候選中，設計者只能逐筆寫退回。
- **資料定義缺陷依存取位址歸到單位**。924 個 `undef` 缺陷所在的 key 是封閉事實、沒有紀錄，現在不屬於任何單位；改成依缺陷存取的位址落在哪個 `range:` 決定。
- **overlay 空間的項目可以歸到單位**（4 個 `.image::` 標籤 `data_le_*`）：`range:` 種子接受 `.image::` 位址。
- **`range:` 不逐位址迭代**（現在的寫法無法使用很大的範圍）。
- **後續事項的分派建議**：依每則文中的位址與 `data_fd2_` 名稱列出對應的單位。實測 82 則中 54 則對到唯一單位、23 則對到 2～3 個、5 則對不到；腳本只列建議，由編排者決定並寫進單位清單。

### 3. 以「決定」為單位設計常數

7,259 筆待認領的常數只有 375 個不同的值、2,023 種「用途位置加值」的組合。同一組的每一筆在第 1 階段已各自由判斷者讀 asm 寫下意義；第 2 階段要決定的是這一組叫什麼。設計紀錄加兩節，`## 紀錄對應` 由格式化工具展開：

```
## 決定

| 位置 | 值 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- |
| param:fd2_display_dialog_scene#5 | 0x4c | DIALOG_TEXT_SHADOW_COLOR | 00016f15 | |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001d7e4:1 | 8 | 除數，保留字面 |
```

- 「位置」是證據中該筆立即數的用途（`imm.tsv` 的 `subject` 欄原文），「值」是立即數；兩者都是封閉事實。每個單位的證據多一份分組表：每組的筆數、第 1 階段說明的每一種寫法與筆數、全部 key。
- 設計者對每一組讀過全部成員的第 1 階段說明；說明與多數不同的成員逐筆讀 asm，決定歸入本組或寫進「個別決定」（退回寫 `-`）。審核者獨立重做同樣的檢查。記憶體存取類的紀錄（`struct_field` 等）與沒有用途資訊的紀錄一律寫在「個別決定」。
- `unit.py` 加展開：依兩張表寫出 `## 紀錄對應`（每個 key 一列，格式不變，第 33 張的轉錄不受影響）；`check` 重新展開並比對，表格與兩節不一致就失敗。展開只做格式轉換，不決定任何寫法。
- 依據：以 `runtime_char` 已 commit 的逐筆決定回測，266 個「位置加值」組中 263 組的寫法完全相同，其餘 3 組（共 5 筆）是設計者標出的真正例外，正好是「個別決定」要承接的情況。

這是對「語意判斷不整組套用」的界定：分組用的是封閉事實，每一組仍由判斷者決定並檢查每個成員，腳本只展開判斷者寫下的決定。這個界定是使用者於 2026-11-25 把規劃全權交給規劃者後由規劃者決定的，spec 故事 2 已同步；使用者若不同意，本節改回逐筆撰寫，其餘各節不受影響。

### 4. 退回的去處寫成單位名稱

`## 紀錄對應`（與「個別決定」）中退回的列，說明欄以 `→ <單位名稱>` 開頭（單位清單中已有的單位），或 `→ new:<提議的單位名稱>`。腳本依此產生 `data_unit_keys/`；只有 `new:` 的提議需要編排者決定。`runtime_char` 已 commit 的 104 筆退回（其中 96 筆目前沒有任何單位接收）由一個判斷者 agent 依各筆的說明補成這個寫法，走該單位的重看流程（`redo`）commit。

### 5. Ghidra 由腳本套用

套用者只改 src/；Ghidra 的修改由一支腳本依設計紀錄的表格與 src/ header 套用，在單一 transaction 內完成，任何一步失敗就整個回滾：

- 型別：`/fd2/<header 主幹>` 下的 struct、union、enum 依 src/ header 建立或改版面（版面計算沿用 `tools/ghidra_align/` 的解析）。
- 全域：依 `## 全域型別` 表在位址上套型別、改標籤名。
- 標籤與引用：依 `## Ghidra 標籤` 表的處置執行刪除、取名、拆開、刪除引用。
- 函式簽章中的 enum 型別：依 src/ 原型的 `/* enum X */`。
- 腳本表達不了的修改列在設計紀錄「套用」一節的「手動」小節，由套用者以 MCP 執行；每個單位的手動項目數要回報。

可行性已實測：在 inline script 內自己開的 transaction 以不提交結束時，script 結束後修改全部消失、程式維持未修改狀態；`ghidra_align.py` 對試跑三個單位（agent 手改的型別）在型別層級零差異，表示依 header 機械算出的版面與 agent 的結果相同。`apply.py` 現行的「Ghidra 無法自動還原」說明要隨之更新。

### 6. workflow 的調整

- 套用者的步驟改成：`apply.py begin` → 改 src/ → `apply.py gate` → 執行 Ghidra 套用腳本（加手動項目）→ `apply.py ghidra` → `unit.py check` → `unit.py commit`。
- 基礎詞彙單位排在最前面、一次一個；其後的單位才平行設計。
- 每個 agent 只回傳摘要（結果、commit、token、時間），細節寫在紀錄檔的「重大翻案」「交出的事項」。

### 7. 轉錄乾跑

[第 33 張](33-phase2-transcription-and-close.md)的轉錄腳本在這裡先做出「只檢查、不寫入」的部分：對每筆已被認領的紀錄，確認 `## 紀錄對應` 的 src/ 寫法能取代 `classify/` 中 `target` 的整筆內容（含決定保留字面值的情況），並在 `tools/rollcall/rollcall.py` 加上「每筆 `named_const` 的 `target` 整筆都是反引號內的 src/ 寫法」的選項。這樣漏認領或寫法不被接受的情況在每個單位 commit 時就會發現，不必等到第 2 階段收尾。

### 8. 試批與量測

依序跑一批：基礎詞彙單位「畫面幾何」（`value:` 0x140、0xA0000、0xFA00、0x1C8、0x280、0xC8 等，由編排者依第 1 節的表定案）、一個參數單位、一個資料區段單位、一個「其餘」單位、一個 struct 單位。每個單位記下設計、審核、套用各自的 token 與牆鐘時間、決定數、紀錄數、退回數、手動 Ghidra 項目數、審核輪數。

## Acceptance criteria

- [ ] 單位清單草稿腳本與第 2 節的每項修改都有對執行中 Ghidra 實跑的測試；`python tools/data_design/test_data_design.py` 全過
- [ ] 以完整單位清單跑 `plan.py`：未涵蓋的必要紀錄 0、`uint32` 全域 0、Ghidra 項目 0；沒有單位的必要候選超過 600 筆、Ghidra 項目超過 150 個（超過的要有編排者寫在清單 note 的理由）
- [ ] `runtime_char` 退回的 104 筆全部指派到單位，`consistency.py` 的退回點名沒有 `FAIL`
- [ ] 第 32 張的 93 則後續事項中還沒分派的 82 則（另外 11 則已在試跑的單位中處理）全部分派
- [ ] 決定表的展開：以 `runtime_char`、`consts_bgm_track` 已 commit 的紀錄回測，由它們的逐筆表反推出的決定表再展開，與原表逐列相同；`check` 擋下「表與兩節不一致」「同一 key 同時符合兩個決定」「成員沒有被任何決定或個別決定涵蓋」
- [ ] Ghidra 套用腳本：對已 commit 的三個單位執行是空操作（快照與指紋不變）；在測試中故意讓最後一步失敗，Ghidra 回到執行前的狀態（快照、reference 與 equate 指紋、未修改旗標都相同）
- [ ] 轉錄乾跑對已 commit 的單位零缺漏，並接進 `unit.py check` 的 final 檢查；`rollcall.py` 的新選項有測試（現況 7,735 列 `named_const` 沒有任何一列符合，選項在轉錄後才會通過）
- [ ] 試批的每個單位都已 commit，關卡是 identical 或 eqcheck `PASS`，`consistency.py` exit 0，沒有 error bookmark
- [ ] 試批的量測表與全量的推算（單位數、token、牆鐘、套用佇列時間，依決定數與紀錄數外推）寫進本票 Comments，交使用者看過；使用者的同意記在第 60 張的 Comments
- [ ] 編排者經手的只有：單位清單草稿的調整（以單位為對象）、`new:` 的退回提議、對到多個單位或對不到單位的後續事項（實測 28 則）；各自的筆數寫進 Comments。紀錄層級的清單都由判斷者 agent 或腳本處理
- [ ] `tools/data_design/_index.md`、`tools/data_rollcall/_index.md`、`rebuild_info/records/_index.md` 已依修改更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 09（資料點名的基準與決定）：資料點名是 `tools/data_rollcall/data_rollcall.py`，紀錄格式在 `rebuild_info/records/_index.md` 的 `data/` 與 `exceptions/` 兩節。以第 0 階段的 Ghidra 狀態跑出的基準（11020 筆失敗）：
  - 資料標籤 9123 個（不在指令起點的標籤）：src/ 有同名識別字 391、`fix_off32_` 封閉事實 7892、沒有歸宿 840（含 AIL、CRT、對齊空白、LE 檔頭、orphan、src/ 寫法不同的 `data_fd2_`、指令中段的 `LE_PAGE_n` 等）。另有 3 個 `fix_off32_` 封閉事實在指令起點，檢查 6 一共報 7895 筆，等於規劃票 24 的總數。
  - 使用者決定：標籤是否屬於外部函式庫、對齊空白或 LE 檔頭不是封閉事實，由判斷者在 `data/` 紀錄寫處置 `外部` 並附依據（資料證據清單 `tools/data_evidence/` 列出每個項目被哪些函式引用）。所以這 840 個每個都要有一列紀錄。
  - 沒有名稱的 `DAT_` 位址 5 個（全部只被 CRT、AIL 引用），處置 `取名` 或 `刪除引用`，要 Ghidra 照做後才通過。
  - 沒有 LE fixup 支持的引用 1151 筆（`0x46C` 等 BIOS 資料區、`0x999999xx` 這類誤當位址的立即數、Ghidra 依常數推出的位址），每筆一列 `保留引用` 或 `刪除引用`。指向 `.image` 的 6262 筆引用全部從 fixup site 出發，是載入格式的產物，不在範圍內。
  - 資料定義缺陷 1051 個：`undef` 932（超出 1 byte 預設單元，即規劃票 24 的 932 筆）、`mid` 107、`cross` 10、`long` 2；每個要修正或寫附 asm 理由的例外。
  - 檢查 9：78 個不是封閉事實的直接位址 key，第 1 階段的逐筆歸類完成後就會有紀錄；資料定義修正後，重疊的紀錄要以反引號寫出封閉事實的對象（`rollcall.py --overlap`）。
  - `fix_off32_` 的刪除腳本尚未建立，屬於本票「符合條件的 `fix_off32_` 標籤由腳本刪除」。刪除條件與資料點名的封閉事實判定相同（`data_rollcall.fixup_closed`：名稱、來源 ANALYSIS、位址恰好是一筆 LE fixup），刪除腳本要逐一檢查、不符合的交判斷者。
- 來自實作票 22（型別與全域的對齊基準，數字見第 22 張）：Ghidra 型別要放 `/fd2/<header 檔名主幹>`、欄位小寫底線與 src/ 同名；字串全域在 Ghidra 套 `char[N]`（`string` 型別不算相同）；`consts.h` 的 46 個整數 `#define` 要改成 enum 常數；172 個只有 Ghidra 有的 `data_fd2_` 標籤（多為陣列中段與 src/ 合併成一個陣列的部分）由判斷者處置。`ghidra_align` 不計算 bitfield 與 pack(1) 以外的版面（報 `src-unparsed`）：判斷者若依 ADR 0002 的例外決定用 bitfield，要先擴充 `tools/ghidra_align/` 的版面計算與 Ghidra 的 bitfield 對應，再改 src/。
- 來自 [自我回歸測試的涵蓋對應](../../phase3-test-efficiency/issues/05-self-regression-coverage.md)：`data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21`（0x61955）與 `data_fd2_chapter_cutscene_event_script_ptr_table_106`（0x627D8）在原版只有各自存取函式的一筆讀取（`fd2_get_attack_anim_pattern_for_weapon`、`fd2_get_cutscene_event_script`），沒有寫入；src/ 目前只把指向的內容宣告成 const，表本身不是 const。`tests/table/table.c` 的 `test_weapon_anim_deref`、`test_cutscene_script_deref` 會寫入這兩張表。設計這兩個資料物件時表本身要宣告成 const，這兩個測試要一起改寫成不寫入表（測試不得讓唯讀資料降為可寫）。
- 第 26 張交接：寫法規則在 `rebuild_info/src_conventions.md`。規劃票 08 第 1 節要求 src/ `glyph_blit_state` 的匈牙利式欄位也改成小寫底線，本張設計這個 struct 時一併處理。bitfield 例外的 asm 理由寫在提出它的資料物件紀錄或詞彙補充請求中。
- 第 28 張交接：第 1 階段判斷者回報的後續事項列在 [`phase1_followups.tsv`](../phase1_followups.tsv)（`n unit tickets text`），`tickets` 含 32 的 93 則由本票處理。每則都是判斷者讀 asm 時的線索，處理前要依 asm 核對。其中第 223～225、280、283、284 則是同一個 AI 行為類別（runtime_char +0x34 低 4 bit）的 enum，第 267 則的 +0x26 欄位是睡眠還是麻痺也在這裡決定，再交給第 36 張改註解。
- 第 29 張交接（`phase1_followups.tsv` 第 325 則，已依 asm 核對）：`I:0001d7e4:1` 的 8 寫進框架 −0x10，供 0x1D7F3 的 `IDIV` 以記憶體運算元相除，餘數 EDX 當 0x52024 位元遮罩表（8 項）框架副本的索引；src/ 寫成字面值 `% 8`。這張表與除數 8 的具名方式在本張設計；表是否宣告在 header 由第 30 張決定。
- 第 29 張交接：`consts.h` 原有的常數中，下列在 src/ 沒有任何使用者，數值也有和現行表長不符的，搬到新 header 時照原樣保留，由本張依資料物件決定保留、改值或刪除：`ITEM_TYPE_*`、`ITEM_COUNT`、`ITEM_ID_MAX`、`SPELL_COUNT`、`SPELL_ID_MAX`、`JOB_COUNT`、`JOB_ID_MAX`、`CHARACTER_BASE_COUNT`、`CHARACTER_GROWTH_COUNT`、`ENEMY_DATA_COUNT`、`SPELL_LEARNING_COUNT`、`CHAPTER_COUNT`、`CHAPTER_INTRO_COUNT`、`INVENTORY_SLOT_COUNT`、`CHARFLAG_CANNOT_ACT`、`TEAM_NPC`、`SLOT_EQUIPPED`、`SLOT_EMPTY`、`PORTRAIT_ID_MAX`、`ADDR_*`（7 個）、`*_HANDLER_SLOTS`／`*_ACTION_SLOTS`／`SPELL_DISPATCH_SLOTS`（5 個）。其中 `CHAPTER_INIT_HANDLER_SLOTS` 是 28，而 `data_fd2_chapter_init_handler_table` 宣告 30 項；`SPELL_DISPATCH_SLOTS` 是 36，而 `data_fd2_battle_spell_handler_table` 宣告 28 項。
- 第 30 張交接（第 325 則的 header 歸屬）：`data_fd2_battle_spell_bit_mask_lookup_table`（0x52024）維持 `src/spell/spellsel.c` 的 `static const`，不宣告在 `spell.h`。依據：Ghidra 引用只有 `fd2_grant_spell_to_char` 的 0x1D7B2（取址）與 0x1D7B7（讀），都在同一檔；宣告到 header 就要拿掉 `static`、改變連結屬性，卻沒有跨檔使用者。因此 `I:0001d7e4:1` 等紀錄的 `named_const` target 不能以反引號引用這張表（點名只承認 header 中的識別字），本張設計具名方式時要考慮這點。
- 第 31 張交接：每個 struct 定義後面都有 `ASSERT_OFFSET`／`ASSERT_SIZE`（巨集在 `common.h`，寫法見 `rebuild_info/src_conventions.md`「struct 版面」）。拆 byte 區塊、改欄位名或新增 struct 時，斷言要跟著改，每個新欄位一行，數值取原版版面（Ghidra 的 struct、表格文件、asm 的存取位移），不從 src/ 的宣告抄；改完正式建置即會檢查。`tools/header_split/assert_probe.py` 可重測斷言機制本身。
- 第 31 張交接：header 只要新增識別字（型別、斷言、enum 常數），同一模組內的未初始化全域就可能換位（實測多一個無關 typedef 就換位 11 個），FD2.EXE 不可能逐 byte 不變，所以驗收條件把這類差異歸到 eqcheck 關卡（`rebuild_info/verification.md` 關卡表）。確認方式同第 30、31 張：比對改動前後的 wlink map 列出換位的全域，跑 `tools/oob_index_audit`，逐一檢查換位全域中被取址或轉型存取的地方都在該全域自己的範圍內（`rebuild_info/equivalence/rules.md`「相鄰性不變式」）。
- 工具與試跑（進行中）：
  - 派工工具在 `tools/data_design/`（做法見它的 `_index.md`）；資料點名加了檢查 10，設計紀錄要有審核兩行與 `## 紀錄對應` 表（每筆紀錄的 src/ 寫法，第 33 張轉錄的依據；格式見 `rebuild_info/records/_index.md`）。單位清單在 [`data_units.tsv`](../data_units.tsv)，由編排者依證據排出，種子只決定候選、不決定歸屬。
  - `fix_off32_` 封閉事實 7895 個已由 `tools/data_design/fix_off32_purge.py` 逐一檢查後刪除（b7443008）。
  - 試跑 3 個單位全部 commit：`runtime_char`（bc79f2c7，eqcheck PASS[RELOC]）、`data_fd2_battle_spell_bit_mask_lookup_table`（cabf1299，PASS[RELOC]，第 325 則：表改為外部連結並宣告在 `spell.h`，除數 8 保留字面）、`consts_bgm_track`（9934f909，identical）。三個都在第一輪審核通過。第 223～225、267、280、283、284、314、339、370 則已在 `runtime_char` 紀錄中下結論；+0x3C 是經驗值、+0x4E 是迴避。
  - 試跑量測：9 個 agent、約 43 分鐘；workflow 回報子 agent 合計約 160 萬 token。輸出 token：`runtime_char` 設計 27 萬、審核 4.2 萬、套用 11.3 萬；位元遮罩表合計約 4 萬；樂曲編號合計約 8.1 萬。套用排單一佇列，每個單位至少建置兩次加點名與快照，是全面開跑時的瓶頸。
  - 全面開跑前要做：排出完整的單位清單；把第 32 張其餘 82 則後續事項分派到單位；試跑回報要建單位的事項：(1) `runtime_char` 退回的 104 筆需要的常數群組：角色編號（含 0x20～0x43 轉職形態）、種族、職業、FDTXT 文字頁基底、經驗與等級規則、狀態效果規則、轉職資料、道具使用效果代碼、必殺技傷害倍率、目標候選緩衝區大小 100、HP 條幾何、FIGANI 資源編號、第 16 章 hp_max 門檻、傳送術 MP 消耗（位址見各列的說明）；(2) `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7）與 `data_fd2_dialog_current_speaker_char_ptr`（0x53C1B）的解參考都是 `runtime_char` 版面，所在單位要依 asm 決定是否改成 `runtime_char *`；(3) 0x53A55 指向的格事件表每筆 3 byte、格式與 `runtime_char.drop` 相同（0x13CC5～0x13CD6、0x13A7F～0x13A83），設計時考慮共用 `drop_record`。
- 工具 review 已完成並修正（Standards 與 Spec 兩軸，修正後再由獨立 reviewer 檢查一次）。決定與結論：
  - Ghidra 經 MCP 的修改沒有 undo 可用，`close_program` 會跳出擋住 GUI 的對話框，所以 Ghidra 無法自動還原。套用者放棄時逐項改回，`apply.py begin`／`reset` 以快照加上 reference／equate 指紋（`GhidraState.java`，快照不含這兩者）驗證 Ghidra 等於 HEAD；不等時 workflow 停下，交編排者處理。
  - 驗收條件「125 個 `uint32` 全域」以資料點名檢查 11 點名。封閉清單是第 2 階段工具之前（`1c1b8713`）`src/*.c` 中檔案範圍的 `uint32` 物件，共 118 個（另 2 個是 AIL 的 vendor 全域）。125 是規劃當時的數字；設計紀錄以「## 全域型別」表記錄每個全域的型別。
  - 退回（`-`）的紀錄由編排者逐筆指派給應屬的單位，寫成 `.scratch/src-ghidra-refine-run/data_unit_keys/<單位>.tsv`；`consistency.py` 點名每筆最後由被指派的單位認領。
  - 重大翻案與交出的事項寫在設計紀錄的「## 重大翻案」「## 交出的事項」兩節，不只放在 workflow 的回傳值；workflow 中斷時不會遺失。
  - 套用遇到無法避免的程式碼或資料差異時，workflow 不放棄該單位，而是列在 `full_gate`，由編排者照一般改動過完整關卡。
- review 與一致性檢查（使用者決定）：
  - 全面開跑前先以 code-review 檢查工具（`tools/data_design/` 與資料點名檢查 10，1c1b8713..2f7a7d1c），修正後才開跑；工具一旦有錯會擴散到全部單位。票完成時不再對整張票的 diff 做通用 code-review：逐單位已有讀 asm 的獨立審核與機械關卡，通用 review 無法重新判斷欄位意義。
  - 每批結束做一次跨單位一致性檢查，分兩層，避免單一 agent 讀全部紀錄：第一層由腳本抽出詞彙索引（名稱、值、enum、header、單位）並列出可疑項目（同名重複定義、同值不同名、退回 `-` 的紀錄沒被它指名的物件認領、命名格式不合規範），只產證據，其中「退回的紀錄被指名物件認領」是封閉的事實比對，做成點名檢查；第二層每個可疑群組派一個判斷者，只讀該組紀錄與 asm 裁決，需要改的回到該單位重看。每批只比對新增的詞彙與已 commit 的索引；收尾時最後一次檢查零待處理。
- 試排與驗證（唯讀；HEAD `99bf1b35`，結果用來改寫本票）：
  - 待認領的必要紀錄 7,839 筆：`named_const` 7,259、`struct_field` 455、`global` 68、`field_offset` 57。常數的用途：參數 5,225 筆（169 個 callee、264 個參數位置；`fd2_display_dialog_scene` 2,193、`fd2_blit_rectangle` 568、`memmove` 191）、全域 754、區域變數 437、`m:b` 255、回傳值 241、運算式 133、沒有用途資訊 104。
  - 以「What to build」第 1 節的規則排出 171 個單位（含已 commit 的 3 個；「其餘」以 key 清單代替尚不存在的 `rest:` 種子），用現行 `plan.py` 實跑：未涵蓋的必要紀錄 7,839 → 0、`uint32` 全域 118 → 0、Ghidra 項目 3,043 → 928。剩下的 928 個是 924 個 `undef` 缺陷（key 是封閉事實、沒有紀錄）與 4 個 overlay 標籤，屬於第 2 節的工具缺口。最大的單位是 `fd2_blit_rectangle` 的參數 568 筆；兩個資料段各有 485、399 個 Ghidra 項目（權重沒有算進字串區的標籤，正式腳本要算）。101 個單位的必要紀錄不到 50 筆，可再合併。
  - 值的重複：0x140（793 筆）、0xA0000（399）、0xFA00（173）、0x1C8（139）、0xC8（80）的第 1 階段說明全部是同一種意義；0x280 的 106 筆中 1 筆不同。0x4C、0x4A、0x13 各混有 8、7、26 筆其他意義（過場事件編號、掃描碼、職業編號等），所以這類值不能只依值歸類。
- 工具補強（第 1～7 節）完成，做法與測試見 `tools/data_design/_index.md`；三份測試（`test_data_design.py` 50 個、`test_ghidra_apply.py` 17 個、`test_transcribe.py` 17 個）全過：
  - 單位清單：`draft_units.py` 排出 141 個草稿單位，加上原有 3 個、基礎詞彙 6 個、`runtime_char` 退回的常數群組 14 個（只靠 key 清單），[`data_units.tsv`](../data_units.tsv) 共 164 個單位。以它跑 `plan.py`：未涵蓋的必要紀錄 0、`uint32` 全域 0、Ghidra 項目 0。超過上限的 4 個單位都在 note 寫了理由：`base_screen_dimensions`（0x140 單獨 794 筆、同一個意義）、`object2_00053924`（275 個項目在同一個位址段）、`object2_00053a49` 與 `object2_00053a79`（各是一個 4 byte 指標全域的 208、210 筆存取缺陷，定義資料型別後一次消失）。上限的 150 個以「未歸宿的 Ghidra 項目」計算。
  - 基礎詞彙：腳本列出 40 個值（筆數 30 以上、3 個以上用途位置），判斷者讀過每個值的全部說明後列入 13 個、分成 5 個單位，逐值理由在 [`base_vocabulary.tsv`](../base_vocabulary.tsv)。編排者的調整：0x280 與判斷者指出同組的 0x1F400 另立 `base_composite_area`（原本的工作區單位 602 筆、超過上限）。判斷者另外指出、留給各單位設計時處理的事：繪製模式 −1 橫跨三個參數單位、色盤最後索引 0xFF 與 DAC 級數、按鍵掃描碼散在多個單位、0xA0504 等由基礎值導出的位址要以基礎單位的名稱表示、`SLOT_EQUIPPED`／`SLOT_EMPTY` 多數寫成未具名基底加位移。這些由每批結束的跨單位一致性檢查把關。
  - 後續事項：82 則全部分派（53 則採用 `plan.py` 的唯一建議，29 則由編排者決定：2 則對到多個單位、27 則對不到）。
  - Ghidra 套用腳本對三個已 commit 單位是空操作，表示當初手改的結果與依 header 機械算出的相同。開發中的一次測試錯誤曾讓腳本真的刪掉兩筆引用（0x1D7B7、0x1D7B8 → 0x52024），已以 `Program.undo()` 復原並確認快照、指紋與未修改旗標都回到原狀；之後除了回滾測試，所有測試都只試跑。
  - 轉錄乾跑對三個已 commit 單位零缺漏（轉錄 1243 筆、退回 104 筆），已接進 `unit.py check` 的 final 檢查。留給第 33 張的事項寫在該票 Comments。
- 還沒做（都要執行設計 workflow）：`runtime_char` 退回的 104 筆改寫成 `→ <單位>` 並以重看流程 commit、第 8 節的試批與量測、全量的推算。
- 工具 review（Standards 與 Spec 兩軸，對 `477b4693`）後的修正：`ghidra_apply.py` 加 `--hand-done`（手動項目列在「### 手動」後略過、其餘照常套用）、找不到函式算失敗、真正套用與試跑不同時 exit 3；決定表加「筆數」欄（一組的成員數之後有變動時，決定要由判斷者重看）；已 commit 單位退回的 key 不再算被該單位涵蓋（落到 `rest:` 單位或列為未涵蓋，直到 key 清單把它指派出去）；沒有候選的 struct 仍成為單位，單位清單補上 `glyph_blit_state`，共 165 個（`drop_record` 已在 `runtime_char` 的紀錄中設計，不另立單位）；基礎詞彙單位沒有 commit 時同一批的其餘單位不開始；`assign_releases.py` 不再略過格式錯的表格，去處不是清單中的單位又沒寫 `new:` 時回報。保留的已知限制：`unit.py expand` 寫回紀錄檔、`assign_releases.py --write` 寫 key 清單，是第 3、4 節明定的做法，屬於「腳本輸出寫 workspace/」的例外；決定表不是強制的（手寫逐筆的 `## 紀錄對應` 仍然有效）；workflow 的 token 量測是整個 session 的累計值，平行時分不到單位，試批要精確數字時一次跑一個。

