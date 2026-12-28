# tools/growth_table/_index.md

判斷者：agent
commit：b7acea758

## L3-4 2:08f20e786ec0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 網頁的名稱 | repo tools/growth_table/page_template.html:6,369 | 修改 | 原寫「角色屬性數值比較」；網頁的標題是「角色成長數值表」 |
| 每名能加入我方的角色、每一級的五種屬性 | ghidra 0x112A5 fd2_init_runtime_char_from_base_growth；repo tools/cut_content/units.py；repo tools/growth_table/gen_growth.py；run 讀出 0x112A5 的 28 個呼叫處，gen_growth.load() 得到 32 名角色，各從加入等級列到 40 級或 99 級 | 修改 | 補上每一級列的是全程最小與最大成長，原來看不出是範圍 |
| 網頁的路徑、由 GitHub Pages 發佈、不要手改 | repo tools/growth_table/build_page.py:20；repo docs/.nojekyll；repo README.md:65-69；run `python tools/growth_table/build_page.py --check`，發佈的檔案和重新產生的相同，exit 0 | 保留 | |

## L6-7 2:ba8a735a8af1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數值依原版計算，不適用於修改版 | ghidra 0x1E53F-0x1E558 fd2_roll_stat_gain_and_show_message；repo tools/growth_table/gen_growth.py:74-76；repo assets/tables/character_growth.md:62-75 | 修改 | 原寫「不是修改版的」而沒有說差在哪裡；加上連結，修改版每次成長比原版的最大值多 1 |

## L9-17 9:bb7f84642e27

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `gen_growth.py` | repo tools/growth_table/gen_growth.py；repo tools/cut_content/program.py；repo tools/kb_rollcall/facts.py | 修改 | 原來只寫讀原版遊戲檔；位址、名稱與常數來自 Ghidra，加入時機的文字來自 `assets/characters.md`，而且它沒有命令列 |
| `page_template.html` 含 CSS 與 JavaScript | repo tools/growth_table/page_template.html | 保留 | |
| `build_page.py` 產生或核對網頁 | repo tools/growth_table/build_page.py:23-45 | 保留 | |
| `test_growth_table.py` 的期望值來源 | repo tools/growth_table/test_growth_table.py:1-9 | 修改 | 原寫以攻略本的數值當期望值；種族、轉職道具與部分基礎值取自 `assets/`，攻略本錯的地方依 FD2.LE 判定，所以改成「主要」 |
| `test_page.py` 用無頭瀏覽器 | repo tools/growth_table/test_page.py:28-48 | 保留 | |
| `spot_check.py` 列出五名角色的部分等級 | repo tools/growth_table/spot_check.py；run 把輸出資料夾改到暫存處執行，列出索爾、洛娜、悠妮、米亞斯多德、蓋亞，每個職業列第一級、每 10 級與最後一級 | 修改 | 原寫「幾名」，改成五名 |
| `page.md` 的內容 | repo tools/growth_table/page.md | 修改 | 原寫「攻略本查出的錯誤」，像是攻略本查出來的；改成「攻略本的錯誤」 |
| 檔案清單與資料夾相同 | run 列出資料夾，除 `_index.md` 與 `__pycache__` 外就是這七個檔 | 保留 | |

## L21-21 1:4276bb540116

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 都需要 Ghidra 開著 FD2.LE | repo tools/kb_rollcall/facts.py:28-29,51-55；repo tools/growth_table/gen_growth.py；repo tools/growth_table/test_page.py:37-44 | 保留 | |
| playwright 驅動本機的 Chrome 或 Edge | repo tools/growth_table/test_page.py:8,28-34 | 保留 | |

## L23-31 8:a7847104d1ba

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重新產生網頁、`--out` | repo tools/growth_table/build_page.py:33-45；run `build_page.py --out <暫存檔>` 寫出網頁，exit 0，除換行格式外和發佈的相同 | 修改 | 補上 `--out`，原來沒有寫 |
| `--check` 不寫檔，不同時結束碼是 1 | repo tools/growth_table/build_page.py:38-42；run `--check` 對發佈的網頁 exit 0，對加了一行的副本 exit 1，對不存在的檔案 exit 1 | 修改 | 補上檔案不存在時也是 1 |
| `spot_check.py` 的輸出位置 | repo tools/growth_table/spot_check.py:35-39；repo tools/growth_table/gen_growth.py:19 | 修改 | 新增；原來的用法沒有這個指令，也沒有寫輸出在哪裡 |
| 兩支測試的指令 | run `python tools/growth_table/test_growth_table.py`，20 項 OK、exit 0；run `python tools/growth_table/test_page.py`，58 項 OK、exit 0 | 保留 | |
| 兩支測試可以加 `-k` | repo tools/growth_table/test_growth_table.py:3；repo tools/growth_table/test_page.py:4 | 修改 | 新增；原來沒有寫 |

## L33-34 2:fc1372e9d8e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 可以直接用瀏覽器開啟 | run 以無頭 Chrome 用檔案路徑開啟發佈的網頁，正常顯示 | 保留 | |
| 哪些改動要重拍截圖、怎麼拍 | repo README.md:65；run 以視窗 1512×850、深色主題開啟發佈的網頁並截圖，和現有的 `growth_table_preview.png` 逐像素相同 | 修改 | 補上頁首（截圖也拍到）與拍攝的條件，原來沒有寫怎麼拍 |
