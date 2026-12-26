# 資源檔總覽

遊戲內容分散在下列檔案。各檔的細節在自己的文件，本檔只說明共用的外層格式與各檔的用途。

- 11 個 `.DAT` 檔，都是 LLLLLL archive。
- `FDICON.B24`，格式與 `.DAT` 不同。
- 執行檔 `FD2.EXE` 本身，內含角色、道具、法術等數值表，見 [assets/tables/_index.md](../assets/tables/_index.md)。
- Miles 音效程式庫的驅動程式、音色庫與設定檔。

遊戲執行時另外會產生存檔 `FD2.SAV` 與暫存檔 `FD2.TMP`。

## LLLLLL archive 統一格式

```
+0x00       6 bytes          "LLLLLL"（0x4C × 6）
+0x06       u32 LE × (n+1)   位移表，從檔案開頭算起；n 是筆數，最後一項等於檔案大小
+0x0A+n×4                    各筆的內容，依編號順序緊接
```

第 `i` 筆（從 0 起算）從 `offset[i]` 開始，到 `offset[i+1]` 之前結束。檔案裡沒有另外記錄筆數，要由位移表的長度推算：
第一筆緊接在位移表之後，所以 n = (`offset[0]` − 6) ÷ 4 − 1。

`fd2_load_dat_resource @ 0x111BA` 是共用的載入函式：依檔名與編號取出一筆，放進新配置的記憶體。
它不檢查開頭的 6 個字元，也不檢查編號是否超出筆數。流程見 [program_info/rsrc.md](../program_info/rsrc.md)。

## 11 個 LLLLLL 資源檔

| 檔案 | 大小（bytes） | 筆數 | 內容 | 編號的意義 |
|---|---|---|---|---|
| [FDTXT.DAT](fdtxt.md) | 120,502 | 34 | 遊戲中以中文字模顯示的文字 | 0 是全遊戲共用的文字，`chapter_id` + 1 是該章的對話 |
| [FDOTHER.DAT](fdother.md) | 3,382,481 | 103 | 介面圖、背景、演出用圖、音效庫、中文字模、調色盤；其中 29 筆本身又是 LLLLLL archive，合計 176 項 | 每一筆各有用途 |
| [FDFIELD.DAT](fdfield.md) | 243,169 | 99 | 戰場的地圖格子、戰場設定（事件、寶物、出場紀錄）、出場位置 | `chapter_id` × 3 + 0、1、2 |
| [FDSHAP.DAT](fdshap.md) | 3,557,794 | 66 | 戰場地圖的 24×24 圖磚圖與圖磚屬性表 | `tile_set_id` × 2 + 0、1 |
| [DATO.DAT](dato.md) | 1,979,029 | 136 | 80×80 頭像，每筆 4 個畫格（嘴形與閉眼） | `form_id`，也就是頭像編號 |
| [FDMUS.DAT](fdmus.md) | 80,367 | 20 | XMIDI 背景音樂 | 曲號 |
| [FIGANI.DAT](figani.md) | 15,279,582 | 408 | 單位的全身姿勢動畫，用於全螢幕的戰鬥、法術、轉職與結局演出 | `form_id` × 3 + 0、1、2（待機、攻擊、施法） |
| [BG.DAT](bg.md) | 624,564 | 56 | 全螢幕戰鬥演出與轉職演出的背景圖 | 0–2 是移動用的橫條紋，其餘是地形編號 |
| [TAI.DAT](tai.md) | 94,917 | 56 | 全螢幕戰鬥演出中，畫面右側單位腳下的地形底座 | 地形編號，與 BG.DAT 共用 |
| [TITLE.DAT](title.md) | 23,377 | 7 | 標題畫面圖集，與 FDOTHER.DAT 第 0x07 筆逐 byte 相同 | 遊戲不讀取這個檔 |
| [ANI.DAT](ani.md) | 2,437,547 | 9 | 320×200 全螢幕動畫 | 動畫編號 |

- `chapter_id` 比章號小 1；`form_id` 是單位的形態編號；`tile_set_id` 是戰場設定的第一個 byte。
- ANI.DAT 不經過 `fd2_load_dat_resource`，由 `fd2_play_ani_file_animation_sequence @ 0x20421` 自己開檔，
  一個畫格一個畫格邊讀邊播。TITLE.DAT 以外的其他 9 個檔都經由 `fd2_load_dat_resource` 載入。
- TITLE.DAT 是沒有用到的複本：執行檔裡沒有這個檔名，標題畫面用的是 FDOTHER.DAT 的那一份。

圖像的編碼見 [codecs.md](codecs.md)。

## 其他檔案

- **FDICON.B24**：1680 張 24×24 的地圖小圖，有自己的檔頭，由各個使用它的函式自己開檔。見 [fdicon.md](fdicon.md)。
- **FD2.SAV**：存檔，固定 22,987 bytes。前段是一份戰場存檔，後段是 4 個 slot，最後 4 bytes 是 checksum。
  見 [save_format.md](save_format.md)。
- **FD2.TMP**：地圖小圖快取的暫存檔。出場群組進場與讀取戰場存檔時寫入，三個全螢幕演出函式結束時讀回。
  見 [fd2_tmp.md](fd2_tmp.md)。

## 進入戰場地圖時載入的資源

`fd2_load_chapter_battle_data @ 0x1088D` 依 `chapter_id` 載入該章的文字（FDTXT.DAT）、三筆戰場資料（FDFIELD.DAT）、
圖磚圖與屬性表（FDSHAP.DAT）、部分章節才有的戰場背景（FDOTHER.DAT），以及出場單位的地圖小圖（FDICON.B24）。
讀取戰場存檔時改由 `fd2_load_save_and_init_engine @ 0x10010` 載入同樣的資源，但戰場設定取自存檔。
流程見 [program_info/rsrc.md](../program_info/rsrc.md)，各地圖對應的編號見 [fdfield.md](fdfield.md) 與 [fdshap.md](fdshap.md)。

## Miles 音效程式庫的檔案

音樂與音效的內容在 FDMUS.DAT 與 FDOTHER.DAT；遊戲目錄中還有下列屬於 Miles 音效程式庫（AIL）的檔案：

- `*.MDI`、`*.DIG`：音樂與數位音效的驅動程式。
- `SAMPLE.AD`、`SAMPLE.OPL`：FM 音效卡用的音色庫，兩個檔內容相同，用哪一個由驅動程式指定。
- `SAMPLE.BNK`：推論也是音色庫，但隨附的執行檔與驅動程式都沒有提到這個副檔名。
- `SETSOUND.EXE`：音效設定程式。它依 `AILDRVR.LST` 的驅動程式說明與預設條件讓玩家選擇，把結果寫進
  `MDI.INI` 與 `DIG.INI`；遊戲啟動時依這兩個檔載入驅動程式。

驅動程式清單見 [program_info/audio.md](../program_info/audio.md)。
