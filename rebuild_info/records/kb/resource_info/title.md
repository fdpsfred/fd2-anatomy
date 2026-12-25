# resource_info/title.md

判斷者：agent
commit：647bd3fbc

## L1-6 4:b4a671ee7b70

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存放標題畫面的底圖與主選單的選項圖 | data TITLE.DAT[0]；data TITLE.DAT[1]；data TITLE.DAT[6]；run 以 FDOTHER.DAT 第 0x08 筆調色盤解出全部 7 張逐張看過 | 修改 | 原來只說是沒有用到的 archive，沒有寫裡面是什麼；補上 |
| 遊戲從不開啟這個檔 | run 不分大小寫搜尋 FD2.EXE 與 FD2.LE 的「title」，都是 0 處；ghidra 0x111BA fd2_load_dat_resource | 保留 | |
| 內容與 FDOTHER.DAT 第 0x07 筆逐 byte 相同，標題畫面用的是那一份 | data FDOTHER.DAT[7]；data TITLE.DAT+0x0-0x5B50；run 逐 byte 比較整個檔與 FDOTHER.DAT 第 7 筆，相同；ghidra 0x1FCB6-0x1FCCB fd2_title_attract_and_main_menu | 修改 | 原來沒有寫；這是本檔最重要的事實，補上 |
| 檔案大小 23,377 bytes，7 筆，編號 0–6 | data TITLE.DAT+0x6-0x25；run 讀位移表：8 個位移，最後一個等於檔案大小 23377 | 保留 | |

## L10-26 14:5057b76b0e9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL archive | data TITLE.DAT+0x0-0x25 | 保留 | |
| 每筆是 RLE 4-op 圖，都沒有透明像素 | run 逐筆依 RLE 4-op 解碼，7 筆都剛好用完全部 bytes，每列都在寬度處結束，沒有跳過的像素；ghidra 0x4E63D fd2_rle_blit_sprite | 修改 | 原來沒有寫每筆的格式；補上 |
| 7 筆的大小與寬高 | data TITLE.DAT[0]+0x0-0x3；data TITLE.DAT[1]+0x0-0x3；data TITLE.DAT[2]+0x0-0x3；data TITLE.DAT[3]+0x0-0x3；data TITLE.DAT[4]+0x0-0x3；data TITLE.DAT[5]+0x0-0x3；data TITLE.DAT[6]+0x0-0x3；run 由位移表相減得每筆大小 | 修改 | 原來沒有寫；補上 |
| 每張圖的文字與畫面；選取中的較亮、兩端有火球 | run 解出 7 張圖逐張看過 | 修改 | 原來沒有寫；補上 |
| 1、3、5 是未選取，2、4、6 是選取中 | ghidra 0x1FF83-0x20001 fd2_render_title_menu_options；src src/gfx/rndstat.c:949-969 fd2_render_title_menu_options；src src/include/gfx.h:445-450 | 修改 | 原來沒有寫；補上 |
| 檔案裡沒有調色盤 | run 7 筆都是圖，解碼剛好用完全部 bytes | 修改 | 原來沒有寫；補上 |
| 遊戲畫 FDOTHER.DAT 第 0x07 筆時用第 0x08 筆調色盤，用在 TITLE.DAT 顏色也正確 | ghidra 0x1FCCF-0x1FCE4 fd2_title_attract_and_main_menu；data FDOTHER.DAT[8]；run 以第 0x08 筆調色盤解出的圖顏色正常 | 修改 | 原來沒有寫；兩份圖的內容相同，所以顏色必然相同 |

## L30-36 6:e570b096aee4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FD2.EXE 與 FD2.LE 都沒有「TITLE」字串 | run 不分大小寫搜尋兩個檔的全部 bytes，都是 0 處 | 修改 | 原來列的是「TITLE.DAT」完整字串的搜尋結果；改成範圍更大的「TITLE」，並刪去終端機輸出的樣式 |
| fd2_load_dat_resource 的每一處呼叫都傳固定的檔名字串，共 9 個檔，沒有 TITLE.DAT | ghidra 0x111BA fd2_load_dat_resource；ghidra 0x51A43 data_fd2_string_resource_filename_fdtxt_dat；ghidra 0x51A4D data_fd2_string_resource_filename_fdother_dat；ghidra 0x51A59 data_fd2_string_resource_filename_fdfield_dat；ghidra 0x51A65 data_fd2_string_resource_filename_fdshap_dat；ghidra 0x51A70 data_fd2_string_resource_filename_dato_dat；ghidra 0x51A79 data_fd2_string_resource_filename_fdmus_dat；ghidra 0x52381 data_fd2_string_resource_filename_bg_dat；ghidra 0x52388 data_fd2_string_resource_filename_figani_dat；ghidra 0x52393 data_fd2_string_resource_filename_tai_dat；run 列出 src/ 每一處呼叫的第一個引數，全部是這 9 個字串之一 | 修改 | 原來只說沒有呼叫者引用；補上呼叫者實際傳入哪些檔名 |
| 自己開檔的 archive 只有 ANI.DAT | ghidra 0x501C7；src src/anim/anispell.c:70 fd2_play_ani_file_animation_sequence；run 列出 src/ 遊戲程式每一處 fopen 的檔名，另外只有 FD2.SAV、FD2.TMP、FDICON.B24 | 修改 | 原來寫「無任何 fopen 引用」；改成寫出實際情形 |
| 標題畫面載入 FDOTHER.DAT 第 0x07 筆，直接畫第 0 張 | ghidra 0x1FCB6-0x1FCCB, 0x1FD3D-0x1FD4A fd2_title_attract_and_main_menu；src src/anim/aniend.c:232-245 fd2_title_attract_and_main_menu | 修改 | 原來沒有寫；補上標題畫面真正的圖來源 |
| 第 1–6 張由 fd2_render_title_menu_options 畫，只畫該顯示的選項 | ghidra 0x1FF79-0x20009 fd2_render_title_menu_options；src src/gfx/rndstat.c:944-970 fd2_render_title_menu_options | 修改 | 同上 |
| 遊戲檔裡沒有線索說明為何多附這一份 | run 搜尋遊戲資料夾每一個檔（不含攻略子資料夾）的「title」，只有 ANI.DAT 內有 9 處「Empty Title」，與這個檔無關 | 修改 | 原來寫「pending，無法由程式碼定案」；改成一句結論 |

## L40-40 1:41b128a2d70c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| convert.py 能把一張圖轉成 PNG | repo tools/media_convert/convert.py；run 對編號 0–6 各執行一次，都輸出 PNG，尺寸與表相同 | 修改 | 原來沒有寫工具；補上 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與其他 10 個資源檔由同一套建置流程產生，是漢堂自家的格式 | data TITLE.DAT+0x0-0x25 | 刪除 | 原在「檔案性質」；檔案格式相同，但沒有建置流程的證據，讀者也不需要 |
| 7 筆全部分類為 confirmed_dead_with_binary_no_ref_proof，比例 100% | run 不分大小寫搜尋 FD2.EXE 與 FD2.LE 的「title」，都是 0 處 | 刪除 | 原在「完整分類」；只是把「整個檔都沒有用到」再說一次 |
