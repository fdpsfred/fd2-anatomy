# tools/rsrc_unresolved/_index.md

判斷者：agent
commit：b7acea758

## L3-8 5:daadd41d45d1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾的用途與檔案 | repo tools/rsrc_unresolved/verify_dead.py；repo resource_info/_index.md；run `git ls-files tools/rsrc_unresolved` | 修改 | 原寫「關閉 open_issues.md 舊諸項時所用的 ground-truth 分析工具」，是流水帳 |
| verify_dead.py 列出 src/ 中每一處載入與編號，檢查 0x60、0x61、0x62 | run `python tools/rsrc_unresolved/verify_dead.py`，exit 0，三筆都沒有載入處；repo resource_info/fdother.md | 修改 | 原寫「12 個 confirmed-dead」，其中九筆由 fd2_play_spell_cast_sequence 的編號表載入 |

## L10-16 6:1c2f6cd760c2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與結束碼 | run `python tools/rsrc_unresolved/verify_dead.py`，exit 0；run `python tools/rsrc_unresolved/test_verify_dead.py`，2 項 OK；repo tools/rsrc_unresolved/verify_dead.py | 修改 | 原來沒有寫指令 |
| 數字、enum 常數與 TABLES 的編號表會比對，變數與算式只列出來 | repo tools/rsrc_unresolved/verify_dead.py；run `python tools/rsrc_unresolved/test_verify_dead.py`，0x00、0x04、0x2B、0x3D、0x52 等都找得到載入處 | 修改 | 原來的程式不比對 enum 常數，也把三張表寫死；已修正 |
| 變數的值是固定文字，來自呼叫者 | repo src/anim/anicine.c；repo src/anim/anispell.c；repo src/rsrc/rsrc.c；repo src/ui_menu/chintro.c | 修改 | 算式的值由呼叫者逐一核對，都到不了 0x60～0x62 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| analyze.py：統計 FDOTHER、ANI、FDSHAP、TAI 的內容 | run 把輸出改到暫存資料夾執行 analyze.py 的 main()，exit 0；run 以寬 20、高 10 加兩個 byte 的假資料呼叫 try_sprite()，仍判定為圖；run 自寫嚴格解碼，TAI.DAT 的 40 張圖都剛好用完 | 刪除 | 工具已刪：結論的正本在 `resource_info/`，圖的判定又抓不到壞資料，沒有其他地方引用它 |
