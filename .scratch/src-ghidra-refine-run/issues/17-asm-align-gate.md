# 17: 組語逐條比對：正式化與建置整合

Status: ready-for-agent
Blocked by: (none)

## What to build

把手寫組語逐條比對做成每次建置都跑的關卡（[規劃票 21](../../src-ghidra-refine/issues/21-long-asm-body-encoding.md) 第 5 節、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 5 節）。

## Acceptance criteria

- [ ] 以 capstone、依 bytes 判定，沿控制流比對實際執行的指令序列
- [ ] 版面差異（合併的 `JMP`、走不到的 bytes）必須與判斷者附 asm 理由的例外紀錄完全吻合，過期紀錄也算失敗
- [ ] 正式例外紀錄建立在規劃票 09 指定的位置，以試做的兩份紀錄為起點
- [ ] 接進正式建置與 replay 建置，每次建置都跑
- [ ] 試做工具既有的測試案例（例外紀錄案例與注入錯誤）在正式版照樣全部如預期；需要的組語版建置以試做的建置腳本從目前的 src/ 重新產生
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
