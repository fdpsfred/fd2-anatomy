# docs/agents/triage-labels.md

判斷者：agent
commit：0ebf56284

## L3-3 1:1be77c5a8ac3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個分類角色與對照 | ext mattpocock-skills 1.3.1 的 skills/engineering/setup-matt-pocock-skills/triage-labels.md；repo CLAUDE.md | 保留 |  |

## L5-11 7:b627845288e0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本 repo 使用同名的標籤 | run `git log -S"needs-triage" -- .scratch`，歷史中用過；repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 保留 |  |

## L13-15 2:f6666b6ff47f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| skill 提到角色時用表中的字串 | ext mattpocock-skills 1.3.1 的 skills/engineering/triage/SKILL.md | 保留 |  |
| 標籤就是 `Status:` 行的值，其他值不是分類角色 | run 統計 `.scratch/*/issues/*.md` 的 `Status:` 行；repo docs/agents/issue-tracker.md | 修改 | 原來是範本留下的「自行修改這一欄」 |
