# 36: 逐函式改寫全量（workflow）

Status: ready-for-agent
Blocked by: 35

## What to build

依由葉往根的順序把每個遊戲函式改寫完成（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[規劃票 19](../../src-ghidra-refine/issues/19-handwritten-asm-timing-alignment.md)、[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md)）。

前置票：[35：逐函式改寫試跑](35-phase3-pilot-one-function.md)

## Acceptance criteria

- [ ] 每個函式走完試跑確認過的六個步驟，行為修正與可讀性改寫分開 commit
- [ ] 手寫組語函式改成兩份實作，組語版逐條相同、C 版以真實輸入差分；ANI 解碼 11 個函式算一組；兩份共用一份英文標頭，任一份改動兩份都重跑
- [ ] 計算類函式做第 2 層，時序敏感函式做逐次呼叫計數；兩種計時快照都沒呼叫到時，判斷者補拍狀態快照並過狀態檢查
- [ ] review 發現的行為差異一律改成原版行為；原版本身的 bug 照樣保留，只在註解與已知 bug 文件標明；playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [ ] C 版在 ANI 筆數為 0 時是否照原版跑 2^32 次，由判斷者決定並記下理由
- [ ] 發現第 1 階段紀錄錯誤：只影響該函式內部者在可讀性改寫 commit 修正並註明原因，影響詞彙者走補充請求，修正後重跑點名
- [ ] 詞彙補充請求排成佇列由單一審核 agent 處理，提出請求的函式先暫停；審核通過後由審核者在主線改 header，改名由腳本轉錄到 src/、Ghidra 與紀錄；意義被推翻時列出受影響且已改寫的函式重看，給使用者摘要
- [ ] Ghidra 修改併入合併佇列，每個函式改完都存檔、匯出快照、commit；中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] 每合併滿 100 個函式跑一次完整案例集
- [ ] 本票「殘留提醒」一節列的每一處都已處理
- [ ] 每個函式都有靜態 review 對照紀錄，點名、Ghidra 對齊比對、英文檢查零差異

## 殘留提醒

由實作票 02 填入，每處附檔案、函式名與位址；處理該函式時一併處理。

（尚未填入）

依據：[spec](../spec.md)。
