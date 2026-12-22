# 63: 逐函式改寫：手寫組語函式（workflow）

Status: resolved
Blocked by: 35, 78

## What to build

手寫組語函式改成「預設內嵌組語、加建置巨集才選 C 版」兩份實作（ADR 0001、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md)、[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。第 1 階段判為手寫組語的函式有 68 個（規劃時估約 66 個），已改成內嵌組語的只有 3 個（`tests/asm_align/functions.tsv` 的 `asm` 列）；現有的 `tests/timing/`、`tests/func_io/` 規格各 5 份。單位清單、派工與兩條佇列用[第 61 張](61-phase3-dispatch-and-queues.md)的工具，本票處理種類是「手寫組語」的單位：45 個單位、68 個函式，經暫存器共用狀態的函式已併成一個單位（`rebuild_info/records/register_state/functions.tsv`，[第 78 張](78-asm-register-shared-groups.md)）。

前置票：[35：逐函式改寫試跑與測試策略試跑](35-phase3-pilot-one-function.md)（它試跑過一個要新寫組語版的函式，並放行全量）

分三步，前一步完成才做下一步：

1. **共同寫法定案**。還沒改寫的 65 個函式各自決定寫法會不一致，所以先由一個判斷者讀過全部手寫組語函式的函式層級判斷與第 35 張試跑的結果，把下列決定寫進 `rebuild_info/src_conventions.md` 與 `rebuild_info/equivalence/rules.md`「手寫組語函式」一節：改寫集合的宣告、長本體的分段與標籤命名、C 版在原版未定義或極端輸入下要不要照原版（例如 ANI 筆數為 0 時跑 2^32 次）、兩份實作共用標頭的寫法、`timing` 與 `func_io` 規格的樣板。
2. **分族**。以併組後的單位進行（同一個單位的函式在同一族，每族先做的是一個單位）。把 68 個函式依 asm 的結構分成幾族：先依原始檔分批，每批一個判斷者讀該批函式的 asm 並寫下結構特徵（迴圈形式、用到的字串指令、暫存器的用法），再由一個判斷者只讀這些特徵分族（例如 ANI 解碼、blit、圖塊、表格讀取、尋路；族由判斷者依證據決定，不由名稱決定），每族挑一個先做完整流程，確認樣板可用，再把該族的注意事項寫進工作包。
3. **全量**。其餘單位以 workflow 進行。已經改成內嵌組語的 3 個函式與第 35 張試跑的那一個，寫法與第 1 步的決定不同時，在這一步依決定重改並重過關卡。

## Acceptance criteria

- [x] 第 1 步的共同寫法已寫進兩份文件；第 2 步的分族與每族第一個函式的結果記在 Comments
- [x] 每個手寫組語函式有兩份實作：組語版逐條相同（建置的組語逐條比對關卡，`tests/asm_align/functions.tsv` 有它的 `asm` 列），C 版以真實輸入差分（`tools/func_io/`）；ANI 解碼 11 個函式算一組；兩份共用一份英文標頭，任一份改動兩份都重跑
- [x] 同時是時序敏感的函式（34 個）做逐次呼叫計數；現有快照呼叫不到的以[第 62 張](62-state-snapshot-capture.md)的工具補拍
- [x] C 版的邊界行為依第 1 步的決定；個別函式偏離時記下理由
- [x] 每個函式走完第 35 張確認過的步驟，行為修正與可讀性改寫分開 commit；關卡依 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」
- [x] 第 36 張列的共同條件同樣適用於本票的單位：屬於本票單位的殘留提醒與後續事項都已處理；發現第 1 階段紀錄錯誤時只影響該函式的在可讀性改寫 commit 修正、影響詞彙的走補充請求；原版本身的 bug 照樣保留並標明；playthrough golden 只在行為修正的差分通過後重新凍結；改變的區塊沒有被執行到的函式寫進「只做靜態 review」清單
- [x] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異
- [x] 全部完成時，刪掉 `rebuild_info/equivalence/rules.md`「手寫組語函式」一節中「src/ 目前還沒有依這個規則改寫」那段現況描述，並把其後量測可攜 C 的段落改寫成「為什麼不能只用可攜 C」的依據
- [x] 每批與每個里程碑的 token 與時間記在 Comments；明顯偏高的單位由編排者查 transcript 並寫明原因（不設停下的門檻）

依據：[spec](../spec.md)。

## Comments

結案結論（2026-12-21）。逐批經過在這個檔案的 git 歷史與問題帳本第 63～81 則。

### 結果

- 45 個單位、68 個函式全部合併並對齊，都有組語版與可攜 C 版，`tests/asm_align/functions.tsv` 各有 `asm` 列。帳本第 74、75 則點名重看的 5 個第 36 張單位也已完成。
- 分成 9 族，每族先完整做一個單位再放量（清單 `phase3_asm_families.tsv`，注意事項 `phase3_asm_family_notes.tsv`）。
- 共同寫法在 `rebuild_info/src_conventions.md`「手寫組語函式的兩份實作」「組語字串」、`rebuild_info/equivalence/rules.md`「手寫組語函式」、ADR 0001；規格的寫法在 `tests/timing/_index.md`、`tests/func_io/_index.md`。
- 34 個時序敏感函式中 29 個有計數規格。其餘 5 個以靜態 review 取代：4 個 ANI 區塊處理函式在真實畫格中沒有用到，`fd2_blit_palette_remap_with_sprite_mask` 原版沒有呼叫者。`static_only.tsv` 中本票的函式有 20 列，沒有任何規格點名的是 8 個。
- 耗用：九批合計約 4 億 5,455 萬 token，每單位平均約 1,010 萬。合併數 403 的里程碑全部通過。

### 仍影響後續的決定

- 計數容許組語版的尾段合併（規格的 `tailmerge`）：使用者 2026-12-20 同意保留。
- `fd2_read_bios_midnight_tick` 的組語版直接讀 `0x46C`，所以 replay 建置的色盤循環照真實時鐘推進；golden 不比 `PALnn`，不受影響（`rules.md`、`verification.md` 已寫）。由編排者依現有規則決定並告知使用者，沒有收到回覆；使用者不同意時要另訂規則並重看這個單位。
- 帳本第 77 則放寬了整局差分的物件位址檢查，等使用者回覆；不同意時的做法記在[第 64 張](64-phase3-timing-sensitive-c.md)。
- `tests/timing/cinematic_playback.md` 的 ANI 解碼器必須維持 stub：那份規格不執行 `fread`，解碼器沒有真實輸入，照常執行會耗盡 Ghidra 的記憶體。
- 結案審查提出而沒有改的（不影響行為）：`BASES_*` 的命名、`reference_bases()` 只是轉呼叫、`PAGE` 與 MZ/LE 標頭定位在兩處各寫一次、步驟以 tuple 位置區分。

### 沒有完整驗證的地方

- `test_func_io.py` 整套 28 項通過後，`RunTest` 修正的兩項只以那次執行的輸出驗算；`test_timing.py` 整套 42 項中失敗的 1 項修正後，只重跑那一項與 `SpecTest`。
- `blockcov.placement` 遇到「表的複本正好結束在分頁邊界」時拒絕，這種情形沒有實測過（約每四千個建置一次）。遇到時以該建置的快照實測程式碼物件的位置，再改檢查。
- `tools/func_io` 的 `OUT` 序列以案例為單位比對：總序列相同而分布在不同呼叫時比不出來。
- `tools/func_io` 的 `code_span` 在程式碼物件大小正好整頁時不延伸，那時最後一條 `RET` 的解碼讀取仍會被記成無名 RAM；沒有遇過。
- `tools/func_io` 的 `same` 只改指標的記號，函式直接讀寫那段資料的情形沒有測試。
- 各族注意事項中的線索多數來自改寫者回報與分族時的閱讀，編排者沒有逐則對 asm。
- 帳本第 75 則的待看清單以關鍵字搜尋加逐列閱讀得出，換了說法的句子可能有漏。

### 沒做完的事與去處

- `fd2_play_class_promotion_cinematic` 的重看（帳本第 74 則）與 `fd2_play_spell_cast_sequence` 的第 2 層：第 64 張。
