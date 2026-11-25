# 38: 7800 cycles 整局計時逐鍵歸因

Status: ready-for-agent
Blocked by: 36, 63, 64, 72

## What to build

全部手寫組語函式對齊、全部改寫完成後，確認剩下的時序差異都有解釋（[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。

前置票：[36](36-phase3-rewrite-all-functions.md)、[63](63-phase3-handwritten-asm.md)、[64](64-phase3-timing-sensitive-c.md)（三張改寫票）、[72：整局計時的逐鍵比對工具](72-per-key-timing-compare-tool.md)

案例範圍：以第 72 張 Comments 建議的案例為準（它先以三個案例量過現況的鍵數與差異數）。歸因以「函式加原因」為單位：同一個函式以同一個原因造成的鍵合成一項，列出鍵數與代表的鍵，不逐鍵各寫一段。合併後的項目超過 40 項時停下，把統計寫進 Comments 交使用者。

## Acceptance criteria

- [ ] 以第 72 張的工具、7800 cycles 跑選定案例的邏輯按鍵流整局計時
- [ ] 每一個處理時間不同的鍵都屬於某一項歸因；每一項由判斷者歸因到具體函式，並確認該函式不在畫格迴圈裡
- [ ] 不設數字門檻

依據：[spec](../spec.md)。
