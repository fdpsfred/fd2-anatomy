# CLAUDE.md

判斷者：agent
commit：491263cb0

## L1-1 1:db93c6a73772

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾用途與閱讀起點在 README，檔案清單在各資料夾的 _index.md | repo README.md | 保留 |  |

## L3-9 6:aebfb6855b74

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 行為一致的定義、驗證關卡一節的標題 | repo GLOSSARY.md；repo rebuild_info/verification.md | 保留 | 規則不在核對範圍，只核對引用的檔案與標題存在 |

## L11-22 11:0be428c85164

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用的檔案與資料夾存在 | repo open_issues.md；repo tools/_index.md | 保留 | 其餘是規則 |

## L24-29 5:f35e895bb5e7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 命名規則的正本 | repo GLOSSARY.md；repo assets/proper_nouns.md；repo rebuild_info/src_conventions.md | 保留 |  |

## L31-36 5:1d0b6263b5cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Ghidra 的位置、連接埠、`GHIDRA_MAXMEM` | run 確認 ghidraRun.bat 存在、使用者環境變數是 1G、127.0.0.1:8089 回應 FD2.LE | 保留 |  |
| DOSBox-X 的 `-silent` 與 Watcom 的路徑 | run 在本機逐項確認路徑與環境變數存在；repo tools/fd2_build/build_fd2.py | 保留 |  |

## L38-46 8:f8d117738ceb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 查 error bookmark 的指令 | run `list_bookmarks(category="Bad Instruction")`，回應 0 筆 | 保留 |  |
| 呼叫慣例與匯出快照的做法 | repo rebuild_info/equivalence/watcom_abi.md；repo tools/ghidra_snapshot/_index.md；repo .claude/skills/ghidra-usage/SKILL.md | 保留 |  |

## L50-60 6:1cf51b818b28

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 議題、標籤與領域文件的位置 | repo docs/agents/issue-tracker.md；repo docs/agents/triage-labels.md；repo docs/agents/domain.md；repo GLOSSARY.md | 保留 | 五個標籤與 triage-labels.md 相同 |
