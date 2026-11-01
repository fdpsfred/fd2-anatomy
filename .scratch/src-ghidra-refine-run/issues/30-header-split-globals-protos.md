# 30: header 拆分：拆出 globals 與 protos

Status: ready-for-agent
Blocked by: 29

## What to build

依子系統拆分全域與原型 header，做法同實作票 29（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[29：header 拆分：拆出 types 與 consts](29-header-split-types-consts.md)

## Acceptance criteria

- [ ] 每個全域與函式屬於哪個子系統由判斷者決定
- [ ] 舊 header 改成只 include 新檔
- [ ] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。
