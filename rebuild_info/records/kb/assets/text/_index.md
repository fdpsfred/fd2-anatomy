# assets/text/_index.md

判斷者：agent
commit：a562c62a6

## L3-3 1:d31d523166cb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾放 FDTXT.DAT 第 0 筆與第 31–33 筆的全文，以及字模編號與文字的對照表 | data FDTXT.DAT[0]；data FDTXT.DAT[31]；data FDTXT.DAT[32]；data FDTXT.DAT[33]；repo assets/text/global_text.md；repo assets/text/endgame_text.md；repo assets/text/glyph_table.md；run 讀各筆的第一個 u16 得 661、46、11、6 頁，與兩份全文的頁標題數相同 | 修改 | 原寫「從 FDTXT.DAT 解出的純文字內容」；沒有說是哪幾筆，字模對照表也不是出自 FDTXT.DAT |
| 第 1–30 筆是各章的對話，全文在各章文件的「對話」一節 | ghidra 0x108AB-0x108C4 fd2_load_chapter_battle_data；repo chapters/chapter_01.md:230；run 檢查 30 份 chapters/chapter_NN.md，每一份都有「對話」一節 | 修改 | 原來沒有寫各章對話在哪裡；補上指引 |

## L5-9 5:7fdb595e51a3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| global_text.md 是第 0 筆的全文，有名稱表、各章勝敗條件、選單與系統訊息，並列出頁碼算法與顯示的函式 | data FDTXT.DAT[0]；src src/include/dialog.h:15-98 game_text_page；repo assets/text/global_text.md:13-91 | 修改 | 原來列出全部類別並寫「src 消費端」「商店與升級系統提示」；改成一句話，用詞配合該檔現在的內容 |
| endgame_text.md 是第 31–33 筆，結局與序章的全文，以及各頁由哪個函式顯示 | data FDTXT.DAT[31]；data FDTXT.DAT[32]；data FDTXT.DAT[33]；src src/field/chinit.c:52-160 fd2_chapter_01_init；src src/field/chend2.c:1192-1254 fd2_chapter_30_end；repo assets/text/endgame_text.md:14-28,698-702,969-973 | 修改 | 原來寫了各筆頁數、播放順序與「三個 phase」；那些細節已在該檔與 fdtxt.md，索引只留用途 |
| glyph_table.md 列出 FDOTHER.DAT 第 4 筆的 1,824 個字模各是什麼字，依編號排列 | data FDOTHER.DAT[4]；repo assets/text/glyph_table.md；run 第 4 筆大小 58,368 bytes ÷ 每字 32 bytes = 1,824，對照表也是 1,824 列 | 修改 | 原寫「glyph_id ↔ 中文字 lookup table」；內容還有數字、字母與標點，改成「各是什麼字」 |

## L11-11 1:ffd72195d754

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT.DAT 的檔案格式與控制碼在 fdtxt.md | repo resource_info/fdtxt.md | 改成連結 | 原來是沒有連結的路徑；改成連結 |
| 字模與字模編號的說明在 chinese_glyph_encoding.md | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原來在這裡重複說明「不是 Big5／GB，每個 u16 是一個字模編號」，而且漏了控制碼；正本已有，只留連結 |
