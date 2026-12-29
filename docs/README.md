# docs/ — GitHub Pages 發佈目錄

GitHub Pages 以這個資料夾為來源，發佈角色成長數值表。這裡另外放 AI agent 的工作設定與架構決策紀錄。
知識庫在 repo 根目錄的其他資料夾，用途見 [`README.md`](../README.md#專案結構與知識庫)「專案結構與知識庫」。

## 內容

- `character-stat-comparison/fd2_growth_tables.html`：角色成長數值表。它由 `tools/growth_table/` 的 `build_page.py`
  產生，不要手改；要改外觀或互動時，改 `tools/growth_table/page_template.html` 之後重新產生。
- `character-stat-comparison/growth_table_preview.png`：根目錄 `README.md` 使用的網頁截圖。什麼時候要重拍見
  [`tools/growth_table/_index.md`](../tools/growth_table/_index.md)。
- `adr/`：架構決策紀錄。內文是當時的決定，不隨現況改寫；需要限定或已被取代時，在該檔加註。
- `agents/`：mattpocock-skills 這組 skill 在本 repo 的設定，由 `CLAUDE.md` 的「Agent skills」一節引用：
  `issue-tracker.md`（議題放在 `.scratch/` 的格式）、`triage-labels.md`（分類標籤的對照）、`domain.md`（怎麼讀
  `GLOSSARY.md` 與 `docs/adr/`）。
- `.nojekyll`：停用 Jekyll，讓網頁原樣送出。

## 發佈方式

Repo 的 `Settings → Pages` 設成「Deploy from a branch」，來源是 `main` 分支的 `/docs`，push 之後自動發佈到
<https://fdpsfred.github.io/fd2-anatomy/character-stat-comparison/fd2_growth_tables.html>。
