# tools/growth_table/

產生「角色成長數值表」網頁：每名能加入我方的角色，從加入等級到最高等級、每一級的 HP、MP、AP、DP、DX（全程最小與最大成長）。網頁是
`docs/character-stat-comparison/fd2_growth_tables.html`，由 GitHub Pages 發佈（見 [`docs/README.md`](../../docs/README.md)），不要手改。

數值一律依原版執行檔計算，不適用於「升級必最大成長」修改版（差別見
[`assets/tables/character_growth.md`](../../assets/tables/character_growth.md)）。

| 檔案 | 內容 |
|---|---|
| `gen_growth.py` | 讀 Ghidra、原版遊戲檔與 `assets/characters.md` 的加入時機，算出每名角色的資料與逐級數值；供其他程式匯入，不單獨執行 |
| `page_template.html` | 網頁模板，CSS 與 JavaScript 都在這裡改 |
| `build_page.py` | 命令列：把資料填進模板，產生或核對網頁 |
| `test_growth_table.py` | 資料的測試，期望值主要取自攻略本 |
| `test_page.py` | 網頁的測試，在無頭瀏覽器中操作 |
| `spot_check.py` | 列出五名角色的部分等級，供人工和遊戲對照 |
| [`page.md`](page.md) | 網頁的設計、資料的取得與公式依據、攻略本的錯誤 |

## 用法

都需要 Ghidra 開著 FD2.LE（127.0.0.1:8089）。`test_page.py` 另外需要 `pip install playwright`，它驅動本機安裝的 Chrome 或 Edge。

```
python tools/growth_table/build_page.py            # 重新產生網頁
python tools/growth_table/build_page.py --check    # 只核對網頁是不是最新的，不寫檔；不同或檔案不存在時結束碼是 1
python tools/growth_table/spot_check.py            # 寫到 workspace/growth_table/spot_check.md
python tools/growth_table/test_growth_table.py
python tools/growth_table/test_page.py
```

`build_page.py` 加 `--out <檔案>` 時改為產生或核對指定的檔案。兩支測試都可以加 `-k <名稱>` 只跑一部分。

要預覽時直接用瀏覽器開啟產生的網頁。改了排名分頁或頁首的外觀，或排名的數值變了，`docs/character-stat-comparison/growth_table_preview.png`
（README 用的截圖）也要重拍：視窗 1512×850、深色主題、剛開啟網頁的狀態。
