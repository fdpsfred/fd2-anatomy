# tools/cut_content/clue_rules.md

判斷者：agent
commit：a2bc579dc

## L5-10 6:8da49bf649ee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每則線索只歸一桶；主題怎麼決定 | repo tools/cut_content/clue_list.py:177-203；run 以 ClueBook 列出全部 1097 則線索的主題，函式層級判斷與寫有位址的線索用來源登記的名稱，其他用原文第一個指名的，有 4 則沒有指名而用來源登記的名稱 | 修改 | 原寫主題一律是「第一個指名的函式、資料物件或位址」；程式對函式層級判斷與寫有位址的線索不看原文，直接用來源登記的名稱 |
| 順帶提到的函式不併桶，否則大半線索連成同一桶 | repo tools/cut_content/clue_list.py:180-191；run 把原文指名的函式與資料物件全部併桶重算，402 桶變成 68 桶，最大的一桶有 1097 則中的 817 則 | 保留 | |
| 一則的原文提到另一則的主題時互列為相關線索，最多列 12 則 | repo tools/cut_content/clue_list.py:31,205-220,282-285 | 修改 | 原來只寫順帶提到的函式列成相關線索；補上兩邊互列，以及每則最多列 12 則、其餘只寫則數 |
| 同一個道具、法術、單位的資料、名稱頁與頭像互列 | repo tools/cut_content/clue_list.py:212-235；repo tools/cut_content/test_clue_list.py:122-144 | 修改 | 原寫「編號相同的道具、法術、單位」，會讀成編號相同的道具與法術也互列；程式只連同一種、同一個編號的東西 |
| 線索編號由哪些內容算出 | repo tools/cut_content/clue_list.py:51-54,127-140 | 修改 | 原寫「來源、位置與原文」；「位置」其實是登記的函式或資料與位址兩欄，並補上要重新判斷 |

## L14-20 6:5f266881f783

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 分類的定義在 GLOSSARY.md | repo GLOSSARY.md:111-129；repo tools/cut_content/clue_list.py:33 | 修改 | 意思不變，加上連結 |
| 拿不準就是候選；排除的線索不會進入逐條驗證 | commit 9facd9ee2；repo tools/cut_content/entries.py:146-155；repo tools/cut_content/clue_list.py:141-153 | 修改 | 原寫「之後不會再有人看」；排除的列仍留在初判結果中，只是逐條驗證用的資料只含候選條目的線索 |
| 共用呼叫格式的參數排除，要有具體證據才算候選 | commit 9facd9ee2 | 保留 | |
| 例子：依法術查出顏色，填色函式卻不讀 | ghidra 0x1C2F6-0x1C357 fd2_animate_status_effect_overlay_flicker；ghidra 0x4DDD7-0x4DE55 fd2_tile_blit_24x24_solid_color；src src/anim/anicombt.c:110-111 fd2_animate_status_effect_overlay_flicker | 修改 | 原寫「例如呼叫端特地算好顏色」，沒有說是哪個函式；補上實例，填色函式只讀前三個參數 |
| 沒有呼叫者會走到的模式或分支是候選；錯誤檢查與邊界保護排除 | commit 9facd9ee2；repo GLOSSARY.md:113-117 | 保留 | |
| 同資源、同原因、同驗證方法的線索合成一條 | commit 9facd9ee2；run 統計候選條目，104 條中 55 條含兩則以上的線索 | 保留 | |
| 一則線索可以分成幾列，屬於不同條目 | commit 9facd9ee2；repo tools/cut_content/clue_list.py:127-154；run 統計初判結果，32 則線索有兩列以上，17 則屬於不只一條條目 | 保留 | |
