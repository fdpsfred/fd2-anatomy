# 34: 完整案例集起點

Status: ready-for-agent
Blocked by: 33

## What to build

在逐函式改寫開始前跑一次完整案例集，分清原有差異與改寫造成的差異（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 7 節、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4、6 節）。

前置票：[33：中性寫法轉錄與第 2 階段收尾](33-phase2-transcription-and-close.md)

## Acceptance criteria

- [ ] 完整案例集全部跑完：戰場每章三個、CH01 新遊戲路徑、CH02～CH30 城鎮到戰場、23 個劇情章的城鎮選單巨集
- [ ] 每個不一致都由判斷者追到函式並依原版 asm 判定；src/ 的錯各開一張修正票、排在實作票 35 之前，不算遊戲狀態的寫進例外紀錄；原版本身的 bug 不修正，照樣保留並在註解與已知 bug 文件標明
- [ ] 修正票的 playthrough golden 只在差分通過後重新凍結，並與修正放在同一個 commit
- [ ] 這次的涵蓋名單保存下來，供挑選最短案例集合使用

依據：[spec](../spec.md)。
