# 37: 完整案例集收尾與「只做靜態 review」清單

Status: ready-for-agent
Blocked by: 36

## What to build

第 3 階段結束時跑完整案例集，產生只做靜態 review 的函式清單交使用者過目（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 1 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節）。

前置票：[36：逐函式改寫全量（workflow）](36-phase3-rewrite-all-functions.md)

## Acceptance criteria

- [ ] 完整案例集全部通過（正式建置只跑重建版、原版取共用快取）；golden 與單元測試整套通過
- [ ] 「只做靜態 review」清單：實作票 36 累積的清單（改變的區塊沒有被任何案例執行到的函式，理由「案例集沒有走到」；原版沒有呼叫者的函式，理由「原版沒有呼叫者」），兩種理由分開標示；不屬於第 2 層、又沒有任何案例進入的函式都在清單上
- [ ] 清單整理成白話交使用者過目
- [ ] 第 0～3 階段產生的全部附理由例外紀錄整理成白話交使用者過目

依據：[spec](../spec.md)。
