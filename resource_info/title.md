# TITLE.DAT — 沒有用到的標題畫面圖集

TITLE.DAT 存放標題畫面的底圖與主選單的選項圖，但遊戲從不開啟這個檔。它的內容與 FDOTHER.DAT
第 0x07 筆逐 byte 相同，標題畫面實際用的是 FDOTHER.DAT 那一份（見 [fdother.md](fdother.md)）。

檔案大小 23,377 bytes，共 7 筆（編號 0–6）。

## 內容

外層是 LLLLLL archive，格式見 [overview.md](overview.md)。每筆是一張 RLE 4-op 圖，編碼見
[codecs.md](codecs.md)。7 張圖都沒有透明像素。

| 編號 | 大小 (bytes) | 寬×高 | 內容 |
|---|---|---|---|
| 0 | 21406 | 320×200 | 標題畫面的底圖：FLAME DRAGON 2，副標 LEGEND OF GOLDEN CASTLE |
| 1 | 230 | 61×7 | START，未選取 |
| 2 | 317 | 61×7 | START，選取中 |
| 3 | 211 | 62×7 | LOAD，未選取 |
| 4 | 303 | 62×7 | LOAD，選取中 |
| 5 | 396 | 62×8 | CONTINUE，未選取 |
| 6 | 476 | 62×8 | CONTINUE，選取中 |

選取中的圖文字較亮，左右兩端各有一顆火球。

檔案裡沒有調色盤。遊戲畫 FDOTHER.DAT 第 0x07 筆時用的是第 0x08 筆調色盤，拿它來看 TITLE.DAT
的圖，顏色也正確。

## 遊戲沒有用到它的依據

- FD2.EXE 與 FD2.LE 裡都找不到「TITLE」這個字串，不分大小寫。
- 遊戲以 `fd2_load_dat_resource` @ 0x111BA 載入 LLLLLL archive，每一處呼叫傳入的檔名都是固定的字串，
  共 9 個檔，沒有 TITLE.DAT。不經過它、自己開檔的 archive 只有 ANI.DAT。
- 標題畫面由 `fd2_title_attract_and_main_menu` @ 0x1F894 載入 FDOTHER.DAT 第 0x07 筆，直接畫出第 0 張，
  再由 `fd2_render_title_menu_options` @ 0x1FF79 畫出第 1–6 張中該顯示的選項。

遊戲檔裡沒有線索說明為何多附了這一份。

## 工具

`python tools/media_convert/convert.py TITLE.DAT <編號>` 把其中一張圖轉成 PNG。
