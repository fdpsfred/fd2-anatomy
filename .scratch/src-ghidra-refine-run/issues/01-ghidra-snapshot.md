# 01: Ghidra 文字快照工具與基準快照

Status: ready-for-agent
Blocked by: (none)

## What to build

把 fdps-anatomy 的 Ghidra 快照匯出工具移植過來，讓 Ghidra 的分析狀態成為 repo 裡可 diff 的純文字，並匯出精煉開始前的基準快照當備份。做法依 [規劃票 26](../../src-ghidra-refine/issues/26-ghidra-text-snapshot.md) 與 ADR 0004。

## Acceptance criteria

- [ ] 匯出工具只接受 FD2.LE，內容先在記憶體收齊再寫檔，輸出七個檔案，loader 產生的三類產物不列出只記筆數
- [ ] 同一狀態連續匯出兩次逐 byte 相同；換行固定為 LF，強制重新 checkout 後換行不變
- [ ] 基準快照已匯出並 commit
- [ ] 查清規劃票 24 的 `fix_off32_` 標籤 713 個與以名稱前綴量到的 7895 個為何不同，結論寫回規劃票 24
- [ ] CLAUDE.md 的 Ghidra 操作規範加上「改過 FD2.LE 後存檔並匯出快照」；README.md 專案結構、工具索引與快照資料夾的 `_index.md` 已更新
- [ ] 工具資料夾中殘留的、沒有原始檔的 `__pycache__` 已刪除
- [ ] 工具文件寫明：中斷續跑時快照與 HEAD 不同就重新匯出，不還原成 HEAD
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
