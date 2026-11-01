# 31: header 拆分：收尾

Status: ready-for-agent
Blocked by: 30

## What to build

各 `.c` 改成只 include 總 header，刪除舊的四個 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。

前置票：[30：header 拆分：拆出 globals 與 protos](30-header-split-globals-protos.md)

## Acceptance criteria

- [ ] 沒有任何檔案再 include 舊 header，舊 header 已刪除
- [ ] 每個 struct 已加位移與大小的編譯期斷言，能編譯
- [ ] FD2.EXE 完全不變，或只有名稱不同

依據：[spec](../spec.md)。
