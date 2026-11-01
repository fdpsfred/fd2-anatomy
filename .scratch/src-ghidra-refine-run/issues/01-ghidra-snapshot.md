# 01: Ghidra 文字快照工具與基準快照

Status: resolved
Blocked by: (none)

## What to build

把 fdps-anatomy 的 Ghidra 快照匯出工具移植過來，讓 Ghidra 的分析狀態成為 repo 裡可 diff 的純文字，並匯出精煉開始前的基準快照當備份。做法依 [規劃票 26](../../src-ghidra-refine/issues/26-ghidra-text-snapshot.md) 與 ADR 0004。

## Acceptance criteria

- [x] 匯出工具只接受 FD2.LE，內容先在記憶體收齊再寫檔，輸出七個檔案，loader 產生的三類產物不列出只記筆數
- [x] 同一狀態連續匯出兩次逐 byte 相同；換行固定為 LF，強制重新 checkout 後換行不變
- [x] 基準快照已匯出並 commit
- [x] 查清規劃票 24 的 `fix_off32_` 標籤 713 個與以名稱前綴量到的 7895 個為何不同，結論寫回規劃票 24
- [x] CLAUDE.md 的 Ghidra 操作規範加上「改過 FD2.LE 後存檔並匯出快照」；README.md 專案結構、工具索引與快照資料夾的 `_index.md` 已更新
- [x] 工具資料夾中殘留的、沒有原始檔的 `__pycache__` 已刪除
- [x] 工具文件寫明：中斷續跑時快照與 HEAD 不同就重新匯出，不還原成 HEAD
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。工具在 `tools/ghidra_snapshot/`（`ExportGhidraSnapshot.java` 與 `test_snapshot.py`，9 項測試對執行中的 Ghidra 實跑全數通過），基準快照在 `ghidra_snapshot/`，`.gitattributes` 固定 `eol=lf`。
- 與規劃票的差異：輸出目錄改為必填參數，不設預設路徑。Ghidra MCP 執行前會把腳本複製到 `~/ghidra_scripts/`（回應中的 `Copied to:` 行），依腳本位置推算 repo 會得到錯誤路徑；實際匯出位置仍是 repo 根目錄的 `ghidra_snapshot/`。
- `fix_off32_` 的 713 與 7895：713 是「不在指令內、也不在 function 本體內」的標籤範圍；差額是指令內 7098 個與 `__int7` 內嵌資料上 84 個，結論寫在規劃票 24。規劃票 26 的「fixup to 註解 4404 筆」只算 code unit 起點，依註解位址逐一列舉是 7893 筆，已改正。
