# 38: 7800 cycles 整局計時逐鍵歸因

Status: ready-for-agent
Blocked by: 36

## What to build

全部手寫組語函式對齊、全部改寫完成後，確認剩下的時序差異都有解釋（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。

前置票：[36：逐函式改寫全量（workflow）](36-phase3-rewrite-all-functions.md)

## Acceptance criteria

- [ ] 以 7800 cycles 跑邏輯按鍵流的整局計時
- [ ] 每一個處理時間不同的鍵都由判斷者歸因到具體函式，並確認該函式不在畫格迴圈裡
- [ ] 不設數字門檻

依據：[spec](../spec.md)。
