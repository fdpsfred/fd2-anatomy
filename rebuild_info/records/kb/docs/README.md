# docs/README.md

判斷者：agent
commit：0ebf56284

## L3-4 2:0d068db064cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| GitHub Pages 以這個資料夾為來源；另外放 agent 設定與 ADR | run `gh api repos/{owner}/{repo}/pages`，來源是 main 分支的 /docs；run `git ls-files docs` | 修改 | 原寫「僅為發佈用途，不是專案文件」；這裡還有 `adr/` 與 `agents/` |
| 知識庫在根目錄的其他資料夾 | repo README.md | 改成連結 | 原來自己列出五個資料夾，漏了 `cut_content/` 等 |

## L8-16 9:5993ccf088e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 成長數值表由 `build_page.py` 產生，外觀與互動改模板 | repo tools/growth_table/_index.md；repo tools/growth_table/build_page.py:19-20；run `python tools/growth_table/build_page.py --check`，網頁是最新的，exit 0 | 保留 |  |
| 預覽圖是根目錄 README 的截圖，重拍的時機 | repo README.md:67；repo tools/growth_table/_index.md | 修改 | 原來沒有列出這個檔 |
| `adr/` 是決策紀錄，內文不改、以加註限定 | repo docs/adr/0004-ghidra-state-as-versioned-text.md；repo .scratch/src-ghidra-refine-run/issues/48-kb-root-docs-and-close.md | 修改 | 原來沒有列出這個資料夾 |
| `agents/` 三份設定的用途，由 CLAUDE.md 引用 | repo CLAUDE.md；repo docs/agents/issue-tracker.md；repo docs/agents/triage-labels.md；repo docs/agents/domain.md | 保留 |  |
| `.nojekyll` 停用 Jekyll | repo docs/.nojekyll | 保留 |  |

## L20-21 2:1b768a324594

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Pages 的來源設定與網址 | run `gh api repos/{owner}/{repo}/pages`，build_type legacy、source main /docs、status built；run 以 HTTP 讀取這個網址，200 | 修改 | 原來的網址是以 `<帳號>`、`<repo>` 代替的樣式，改成實際網址 |
