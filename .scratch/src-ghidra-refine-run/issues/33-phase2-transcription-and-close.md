# 33: 中性寫法轉錄與第 2 階段收尾

Status: ready-for-agent
Blocked by: 32

## What to build

把第 1 階段紀錄的中性寫法轉錄成正式名稱，並確認第 2 階段完成條件全部滿足（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節）。

前置票：[32：資料物件設計、審核與 Ghidra 型別（workflow）](32-phase2-data-object-design.md)

## Acceptance criteria

- [ ] 轉錄腳本只轉錄判斷者已做的決定，不做判斷；轉錄後點名（含 `target` 識別字檢查）零錯誤
- [ ] `tools/rollcall/rollcall.py` 加一個選項，要求每筆 `named_const` 的 `target` 整筆都是反引號內的 src/ 寫法（反引號外沒有中性寫法），第 2 階段收尾以這個選項跑點名零錯誤；現在的識別字檢查只看反引號內的部分，中性寫法會被略過
- [ ] 第 2 階段六項完成條件全部滿足：每個資料物件都已設計並審核；header 已拆分、斷言能編譯；轉錄完成、點名零錯誤；Ghidra 型別已建立並套用、沒有 error bookmark、已存檔並匯出快照；英文檢查（header 與資料）零待處理；資料點名零缺漏
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 08（`target` 識別字檢查的寫法）：點名腳本把 `target` 中以反引號標出的部分當成 src/ 寫法，只檢查其中的識別字存在於 src/ 的 header（C 關鍵字與 `offsetof` 除外）；反引號外的文字是中性寫法，不檢查。轉錄腳本要把正式名稱寫在反引號內，檢查才會涵蓋；要求整筆都已轉成 src/ 寫法的點名選項列在本票的驗收條件。
- 第 23 張交接：英文檢查是 `python tools/english_check/english_check.py`（規則與輸出見 `tools/english_check/_index.md`），目前只輸出全 repo 的結果，沒有依範圍篩選。本票的完成條件「英文檢查（header 與資料）零待處理」要先定義範圍：src/ 依 `segments.tsv` 的 `where`（header 檔案與資料定義所在的檔案行）、Ghidra 依 `kind` 與 `where`（型別、欄位、enum、`data_fd2_` 資料位址上的註解與名稱）；需要時在 `tools/english_check/` 加上範圍選項並附測試。
