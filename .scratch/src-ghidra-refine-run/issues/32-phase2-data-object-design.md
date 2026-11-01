# 32: 資料物件設計、審核與 Ghidra 型別（workflow）

Status: ready-for-agent
Blocked by: 31

## What to build

以資料物件為單位，在完整的歸類紀錄上設計 struct、enum、常數，另一個 agent 審核；同時處理 Ghidra 的資料標籤與資料定義（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 6 節、[規劃票 24](../../src-ghidra-refine/issues/24-ghidra-data-without-src.md)、[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md)）。

前置票：[31：header 拆分：收尾](31-header-split-contract.md)

## Acceptance criteria

- [ ] 每個資料物件一份設計紀錄，含型別、長度、邊界與 asm 依據、每個 Ghidra 標籤的處置與審核結果；零散標籤另有一份紀錄
- [ ] `runtime_char` +0x3C／+0x4E 等欄位爭議以完整的歸類紀錄裁決；重大翻案給使用者白話摘要
- [ ] header 與 Ghidra 端的 struct、常數、全域註解改成英文；Ghidra 建子系統 category、欄位改小寫底線、套用指定大小的 enum 型別
- [ ] 符合條件的 `fix_off32_` 標籤由腳本刪除；陣列中段標籤、資料定義、沒有名稱的 `DAT_` 由判斷者處置
- [ ] Ghidra 修改排成佇列，同一時間只有一個 agent 改 Ghidra，每次存檔、匯出快照、commit 後才換下一個；沒有 error bookmark
- [ ] 拆 struct 連帶的程式修改讓 FD2.EXE 出現名稱以外的差異時，由判斷者看 asm 找原因，調整寫法回到不變；確實無法避免才照一般改動過完整關卡並跑完整案例集
- [ ] src/ 現有 125 個 `uint32` 全域逐一由判斷者依 asm 決定寬度與號性；指標全域依解參考的版面決定型別
- [ ] 中斷續跑時快照與 HEAD 不同就重新匯出，不還原
- [ ] 資料點名零缺漏

依據：[spec](../spec.md)。
