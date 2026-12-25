# tools/growth_table/

產生「角色屬性數值比較」網頁：每名能加入我方的角色，從加入等級到最高等級、每一級的 HP、MP、AP、DP、DX。網頁是
`docs/character-stat-comparison/fd2_growth_tables.html`，由 GitHub Pages 發佈（見 [`docs/README.md`](../../docs/README.md)），不要手改。

數值一律是原版的，不是「升級必最大成長」修改版的。

| 檔案 | 內容 |
|---|---|
| `gen_growth.py` | 讀原版遊戲檔，算出每名角色的資料與逐級數值；直接執行時寫出 `verify_js_browser.js` 要比對的檔案 |
| `page_template.html` | 網頁模板，CSS 與 JavaScript 都在這裡改 |
| `build_page.py` | 命令列：把資料填進模板，產生或核對網頁 |
| `test_growth_table.py` | 測試，以攻略本的數值當獨立的期望值 |
| `test_page.py` | 測試，在無頭瀏覽器開啟網頁，核對畫面上的數值、每個控制項與版面 |
| `spot_check.py` | 列出幾名角色的部分等級，供人工和遊戲對照 |
| `verify_js_browser.js` | 貼進瀏覽器手動執行，比對升到等級上限才轉職的逐級數值；`test_page.py` 已包含這項比對 |
| [`page.md`](page.md) | 網頁的設計、資料的取得與公式依據、攻略本查出的錯誤 |

## 用法

需要 Ghidra 開著 FD2.LE（127.0.0.1:8089）。`test_page.py` 另外需要 `pip install playwright`，它驅動本機安裝的 Chrome 或 Edge。

```
python tools/growth_table/build_page.py            # 重新產生網頁
python tools/growth_table/build_page.py --check    # 只核對網頁是不是最新的，不寫檔；不同時結束碼是 1
python tools/growth_table/test_growth_table.py
python tools/growth_table/test_page.py
```

要預覽時直接用瀏覽器開啟產生的網頁。改了排名分頁的外觀或數值，`docs/character-stat-comparison/growth_table_preview.png`
（README 用的截圖）也要重拍。
