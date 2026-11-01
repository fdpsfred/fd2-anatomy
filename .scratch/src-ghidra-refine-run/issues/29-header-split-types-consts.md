# 29: header 拆分：拆出 types 與 consts

Status: ready-for-agent
Blocked by: 28

## What to build

依子系統拆分型別與常數 header，建立總 header（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 5 節）。屬於大範圍重構，以「先擴充、再遷移、最後收尾」進行：這一步只擴充，舊 header 改成只 include 新檔，所有 `.c` 不用改。

前置票：[28：第 1 階段：全集逐筆歸類（workflow）](28-phase1-classify-universe.md)

## Acceptance criteria

- [ ] 每個型別與常數屬於哪個子系統由判斷者決定；基本整數型別與跨子系統共用的型別放一份共用 header
- [ ] 總 header include 全部子系統 header
- [ ] FD2.EXE 完全不變，或只有名稱不同（依關卡跑 `hash_check.py`／`eqcheck.py`）

依據：[spec](../spec.md)。
