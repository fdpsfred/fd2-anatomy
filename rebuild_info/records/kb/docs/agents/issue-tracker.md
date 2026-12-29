# docs/agents/issue-tracker.md

判斷者：agent
commit：0ebf56284

## L3-3 1:20f667828287

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 議題與規格是 `.scratch/` 中的 Markdown | run `git ls-files .scratch` | 保留 |  |

## L7-14 7:c58913a2c986

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個 feature 一個資料夾；`spec.md` 或 `map.md` | run `ls .scratch/*/`，src-ghidra-refine-run 有 spec.md，src-ghidra-refine 與 phase3-test-efficiency 有 map.md | 修改 | 原來沒有提以 wayfinder 規劃的資料夾沒有 spec.md |
| 一張票一個檔，`<NN>-<slug>.md`，從 01 起 | run `ls .scratch/*/issues`，三個資料夾都是這樣；repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 保留 |  |
| `Status:` 行；完成的票是 `resolved` | run 統計 `.scratch/*/issues/*.md` 的 `Status:` 行，每一份都有，完成的都是 resolved | 修改 | 原來沒有寫實作票完成時的值 |
| `Blocked by:` 行 | run 統計 `.scratch/*/issues/*.md`，只有四份沒有這一行；repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 修改 | 原來只寫在 wayfinder 一節 |
| 留言寫在 `## Comments` | repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 保留 |  |
| 檔案進版控 | run `git ls-files .scratch` | 修改 | 新增 |

## L18-18 1:d88f0ca64f3c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 發佈議題就是在 `.scratch/<feature-slug>/` 建檔 | repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 保留 |  |

## L22-22 1:62057621995d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依路徑或編號讀票 | repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 保留 |  |

## L26-33 7:7f6efc592967

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| map 的各節 | repo .scratch/src-ghidra-refine/map.md；repo .scratch/phase3-test-efficiency/map.md；ext mattpocock-skills 1.3.1 的 skills/engineering/wayfinder/SKILL.md | 修改 | 原寫 Notes／Decisions-so-far／Fog；實際的標題是現在這五個 |
| 子票的 `Type:`、`Status:` | repo .scratch/src-ghidra-refine/issues/01-destination-and-principles.md:3-5；repo .scratch/src-ghidra-refine/issues/17-runtime-char-field-verdict.md | 修改 | 補上排除在範圍外的票寫 `out-of-scope` |
| 阻擋、可開工、認領、解決的作法 | repo .scratch/src-ghidra-refine/issues/01-destination-and-principles.md；run `git log -S"Status: claimed" -- .scratch`，認領時確實寫過這個值；ext mattpocock-skills 1.3.1 的 skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md | 保留 | 補上沒有前置票時寫 `(none)` |
