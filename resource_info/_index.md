# resource_info/

遊戲資源檔、存檔與暫存檔的格式。遊戲如何載入與使用它們見
[`program_info/`](../program_info/_index.md)，解出來的數值、名稱與文字見 [`assets/`](../assets/_index.md)。

## 共用格式

- [`overview.md`](overview.md)：全部資源檔的一覽，以及 11 個 `.DAT` 共用的 LLLLLL archive 格式。不知道該看哪一份時從這裡開始。
- [`codecs.md`](codecs.md)：圖像的像素編碼，包括 RLE 4-op、它用在 24×24 圖塊的寫法、dialog-pixel 與 raw。

## 文字

- [`fdtxt.md`](fdtxt.md)：FDTXT.DAT，遊戲中的文字。各筆的用途、控制碼，以及不會顯示的頁。
- [`chinese_glyph_encoding.md`](chinese_glyph_encoding.md)：FDOTHER.DAT 第 4 筆的中文字模。字模編號、點陣格式與對照表的由來。

## 戰場地圖

- [`fdfield.md`](fdfield.md)：FDFIELD.DAT，每張戰場的地圖格子、戰場設定（回合事件、踩格事件、寶物、出場紀錄）與出場位置。
- [`fdshap.md`](fdshap.md)：FDSHAP.DAT，33 組地圖圖磚的圖與屬性。
- [`fdicon.md`](fdicon.md)：FDICON.B24，角色與單位的 24×24 地圖小圖。
- [`fd2_tmp.md`](fd2_tmp.md)：FD2.TMP，遊戲執行時存放地圖小圖快取的暫存檔。

## 頭像與戰鬥演出

- [`dato.md`](dato.md)：DATO.DAT，80×80 頭像，每個有 4 個畫格（嘴形與閉眼）。
- [`figani.md`](figani.md)：FIGANI.DAT，單位在戰鬥、法術、轉職與結局等演出中的全身姿勢動畫。
- [`bg.md`](bg.md)：BG.DAT，戰鬥與轉職演出的背景圖。
- [`tai.md`](tai.md)：TAI.DAT，戰鬥演出中右側單位腳下的地形底座圖。

## 其他畫面與聲音

- [`fdother.md`](fdother.md)：FDOTHER.DAT，介面圖、戰場背景、法術演出的圖、音效庫、調色盤等。逐筆的用途，以及沒有使用的內容。
- [`ani.md`](ani.md)：ANI.DAT，片頭、標題、第 21 章隱藏關解鎖與結局的全螢幕動畫。
- [`title.md`](title.md)：TITLE.DAT，沒有用到的標題畫面圖集，與 FDOTHER.DAT 第 0x07 筆相同。
- [`fdmus.md`](fdmus.md)：FDMUS.DAT，背景音樂。曲目的用途與各章的回合音樂。

## 存檔

- [`save_format.md`](save_format.md)：FD2.SAV 的戰場存檔與 4 個 slot 的欄位、加擾方式與 checksum。

## 版本差異

- [`version_diff.md`](version_diff.md)：95 初版與 98 合輯版不同的三個資源檔：FDTXT.DAT 的法術改名、FDOTHER.DAT 的新舊字模編號對照、
  FIGANI.DAT 中索爾與哈諾的姿勢圖。

## 圖片

`img/` 是上面文件引用的圖片：

- `img/fdother_dead_*.png`：3 張，FDOTHER.DAT 中沒有使用的圖，由 `fdother.md` 引用。
- `img/verdiff_figani_*.png`：4 張，索爾與哈諾姿勢圖的兩版對照，由 `version_diff.md` 引用。
