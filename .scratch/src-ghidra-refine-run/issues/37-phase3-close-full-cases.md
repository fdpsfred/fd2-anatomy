# 37: 完整案例集收尾與「只做靜態 review」清單

Status: ready-for-agent
Blocked by: 36, 63, 64, 76

## What to build

第 3 階段結束時跑完整案例集，產生只做靜態 review 的函式清單交使用者過目（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 1 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節）。

前置票：[36：逐函式改寫：一般函式](36-phase3-rewrite-all-functions.md)、[63：手寫組語函式](63-phase3-handwritten-asm.md)、[64：時序敏感的一般 C 函式](64-phase3-timing-sensitive-c.md)

## Acceptance criteria

- [ ] 完整案例集全部通過（正式建置只跑重建版、原版取共用快取）；golden 與單元測試整套通過
- [ ] 「只做靜態 review」清單：合併佇列累積的清單（`rebuild_info/records/review/` 下，實作票 61）（改變的區塊沒有被任何案例執行到的函式，理由「案例集沒有走到」；原版沒有呼叫者的函式，理由「原版沒有呼叫者」），兩種理由分開標示；不屬於第 2 層、又沒有任何案例進入的函式都在清單上
- [ ] 清單整理成白話交使用者過目：依子系統與理由分組摘要，每組寫函式數與代表性的例子，完整清單附在後面（現有名單下 284 個函式沒被任何案例進入，87 個戰場案例補上名單後會減少，清單的長度預期是數十到兩百多個）
- [ ] 第 0～3 階段產生的全部附理由例外紀錄整理成白話交使用者過目

依據：[spec](../spec.md)。

## Comments

- 第 35 張交接：結案時 `python tools/rewrite_run/problems.py check` 要是結束碼 0（問題帳本沒有未修正的問題，沒有單位還待重看，「待補第 2 層」清單 `rebuild_info/records/emulation/layer2_pending.tsv` 是空的；`rebuild_info/verification.md`「流程問題與重看」）。普查時有 104 個單位（150 個成員）完全沒有被整局差分案例進入（`python tools/rewrite_run/census.py` 重產），是「只做靜態 review」清單中理由為「案例集沒有走到」的主要來源。
- 第 36 張結案交接：一般函式的「只做靜態 review」清單是 `rebuild_info/records/review/static_only.tsv`（第 36 張結案時 177 個函式，第 63、64 張會再加）。上一次完整案例集在合併數 305 時。
- 第 64 張結案交接：上一次完整案例集在合併數 403 時（`7892c0c83`），之後合併到 496 的單位只有各自的整局差分。其中的 8 個行為修正（第 63 張的 `5d8bc2f43`，第 64 張的 `c5f8935a4`、`83d5d2762`、`cb4e8439e`、`a87ee812d`、`750962ed8`、`ee3de5076`、`be014185c`）要在本票的完整案例集全部一致才算修好；有不一致時，從合併數 403 之後的單位找起。`static_only.tsv` 結案時 212 個函式。
