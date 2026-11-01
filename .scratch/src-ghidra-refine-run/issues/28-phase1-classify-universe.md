# 28: 第 1 階段：全集逐筆歸類（workflow）

Status: ready-for-agent
Blocked by: 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27

## What to build

判斷者依呼叫圖由葉往根，逐筆以中性寫法歸類全集中封閉事實以外的每個 key，並寫下函式層級判斷；只讀 Ghidra，不改 src/ 與 Ghidra（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 5 節、ADR 0003）。

前置票：[01：Ghidra 文字快照工具與基準快照](01-ghidra-snapshot.md)、[02：舊資料整理與存檔改章號](02-legacy-cleanup-and-save-names.md)、[03：全集列舉](03-universe-enumeration.md)、[04：涵蓋率檢查](04-code-coverage-check.md)、[05：框架位移](05-frame-offsets.md)、[06：立即數與位址來源證據](06-immediate-and-address-evidence.md)、[07：證據工作清單](07-evidence-worklist.md)、[08：判斷者紀錄格式與點名腳本](08-judge-records-and-rollcall.md)、[09：資料證據清單與資料點名](09-data-evidence-and-rollcall.md)、[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)、[11：整局差分：戰場隨機巨集、涵蓋率版建置與案例挑選](11-wgd-battle-macros-and-case-selection.md)、[12：整局差分：城鎮到戰場（CH02～CH30）](12-wgd-town-to-battle.md)、[13：整局差分：CH01 新遊戲路徑](13-wgd-ch01-new-game.md)、[14：整局差分：城鎮選單巨集與陣亡衍生存檔](14-wgd-town-menu-macro.md)、[15：函式級模擬差分](15-function-emulation-differential.md)、[16：逐次呼叫計數與計時快照](16-per-call-instruction-count.md)、[17：組語逐條比對：正式化與建置整合](17-asm-align-gate.md)、[18：組語逐條比對：已知限制之一（本體版面與符號）](18-asm-align-limits-layout.md)、[19：組語逐條比對：已知限制之二（控制流）](19-asm-align-limits-flow.md)、[20：手寫組語 C 版的輸入輸出差分](20-portable-c-io-differential.md)、[21：Ghidra 對齊比對：函式](21-ghidra-align-functions.md)、[22：Ghidra 對齊比對：型別與全域](22-ghidra-align-types.md)、[23：英文檢查腳本](23-english-check.md)、[24：專有名詞錯誤寫法的出現位置腳本](24-proper-noun-occurrences.md)、[25：驗證關卡表與等價規則改寫](25-verification-docs.md)、[26：寫法慣例寫成正式規則](26-writing-conventions-doc.md)、[27：手寫組語建置巨集改成 FD2_PORTABLE_C](27-portable-c-build-macro.md)

## Acceptance criteria

- [ ] 以 workflow 派工，callee 全部 commit 後才派 caller，預設 6 個 agent、開跑時可調；每完成一個函式（或一組）就 commit 並印 n／N，續跑跳過已 commit 者；Ghidra 卡死依 CLAUDE.md 自動重啟
- [ ] 遞迴圈、帶框架被進入的片段與其進入者、ANI 解碼各自併組；共用結尾依點名結果決定是否併組
- [ ] 只以位址傳給 callee 的堆疊實體，擁有者與 callee 兩邊都依規定記錄
- [ ] 點名零缺漏：每筆非封閉事實都有紀錄、每個函式都有函式層級判斷、取堆疊位址的指令都被引用
- [ ] 重新匯出的 Ghidra 快照與基準快照逐 byte 相同

依據：[spec](../spec.md)。
