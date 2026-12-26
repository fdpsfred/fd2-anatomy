# ANI.DAT — 全螢幕動畫

片頭、標題、第 21 章隱藏關解鎖與結局播放的 320×200 全螢幕動畫。
檔案大小 2,437,547 bytes，共 9 段動畫，編號 0–8。

## 檔案格式

外層是 LLLLLL archive（見 [`overview.md`](overview.md)），每一筆是一段動畫：
0xAD bytes 的檔頭，後面緊接 `frame_count` 個畫格。

```
+0x00   u8[0xAD]   檔頭
+0xAD   畫格，重複 frame_count 次：
          +0x00  u16      data_size    這一格的資料長度
          +0x02  u16      chunk_count  這一格有幾個 chunk
          +0x04  u8[4]    程式不讀，檔案中全部是 0
          +0x08  u8[data_size]         連續的 chunk
```

### 檔頭

struct 是 `src/include/anim.h` 的 `ani_stream_header`。程式把整個檔頭讀進來，但只使用 `frame_count`；
9 段動畫的檔頭也只有這一欄不同。

| 位移 | 型別 | 值 | 意義 |
|---|---|---|---|
| `+0x00` | 文字 | `AFM - Animation File Manager Version 1.00 Copyright (C) 1993 Lo Yuan Tsung 09/29`，以 0x1A 結尾 | 製作工具的名稱與版本 |
| `+0x51` | 文字 | `.Empty Title.`，前後補空白，以 0 結尾 | 標題，沒有填寫 |
| `+0xA2` | u8[3] | `41 01 00` | 意義不明 |
| `+0xA5` | i16 | 每段不同 | `frame_count`，畫格數 |
| `+0xA7` | u16 | 320 | 推論是畫面寬度：數值與畫面相同 |
| `+0xA9` | u16 | 200 | 推論是畫面高度：數值與畫面相同 |
| `+0xAB` | u16 | 64000 | 推論是畫面的 byte 數：等於 320 × 200 |

### chunk

每個 chunk 以一個 byte 的類型開頭，後面是該類型的內容。`fd2_ani_decoder_decode_frame_bytes @ 0x36C9E`
依類型查 `data_fd2_animation_ani_decoder_frame_dispatch_table @ 0x5276A` 呼叫處理函式，
沒有檢查類型是否超過 9。函式都在 `src/anim/anidec.c`。9 段動畫沒有用到的四種類型見 [cut_content/code.md 的 C008](../cut_content/code.md#c008-全螢幕動畫沒有用到的四種資料處理方式)。

| 類型 | 處理函式 | 內容 | 作用 |
|---|---|---|---|
| 0 | `fd2_ani_decoder_chunk_palette_fill_byte @ 0x36AE7` | 1 個 byte | 整個調色盤（0x300 bytes）填成這個值 |
| 1 | `fd2_ani_decoder_chunk_palette_load_literal @ 0x36B01` | 0x300 bytes | 換掉整個調色盤 |
| 2 | `fd2_ani_decoder_chunk_palette_load_rle @ 0x36B0F` | RLE，解出 0x300 bytes | 換掉整個調色盤 |
| 3 | `fd2_ani_decoder_chunk_palette_load_run_pairs @ 0x36B51` | u8 段數；每段是 u8 起始顏色、u8 顏色數、顏色數 × 3 bytes | 換掉部分顏色 |
| 4 | `fd2_ani_decoder_chunk_pixels_fill_byte @ 0x36B8A` | 1 個 byte | 整個畫面填成這個顏色 |
| 5 | `fd2_ani_decoder_chunk_pixels_copy_literal @ 0x36BB2` | 64000 bytes | 換掉整個畫面 |
| 6 | `fd2_ani_decoder_chunk_pixels_decode_rle @ 0x36BCE` | RLE，解出 64000 bytes | 換掉整個畫面 |
| 7 | `fd2_ani_decoder_chunk_sparse_set_byte @ 0x36C13` | u16 筆數；每筆是 u16 位置、u8 顏色 | 改一個像素 |
| 8 | `fd2_ani_decoder_chunk_sparse_set_run_byte @ 0x36C2C` | u16 筆數；每筆是 u16 位置、u8 長度、u8 顏色 | 從該位置起連續填同一個顏色 |
| 9 | `fd2_ani_decoder_chunk_sparse_copy_literal @ 0x36C56` | u16 筆數；每筆是 u16 位置、u8 長度、長度個 bytes | 從該位置起複製像素 |

- 位置是從畫面左上角算起的 byte 數。類型 7–9 只改寫列出的像素，其餘保留上一格的畫面。
- RLE 一次讀一個 byte `b`：`b` 小於 0xC0 時就是一個輸出 byte；否則下一個 byte 重複 `b & 0x3F` 次。
- `chunk_count` 是 0 的畫格不改變畫面，只多停留一格的時間。
- 檔案只用到類型 1、4、6、7、8、9。每段的第一格是類型 1 加上一張完整畫面
  （編號 1 用類型 4，其餘用類型 6）。

動畫裡的調色盤不會影響顯示：類型 0–3 寫入的是播放函式自己配置的緩衝區，沒有程式再讀取它，
播放完就釋放。畫面的顏色由呼叫者事先設定的調色盤決定。

## 播放

`fd2_play_ani_file_animation_sequence @ 0x20421`（`src/anim/anispell.c`）是唯一讀取 ANI.DAT 的函式。
它不經過 `fd2_load_dat_resource`，而是自己開檔，一次只讀一格：

1. 清空鍵盤緩衝區，讀位移表找到動畫的起點，再讀檔頭。
2. 逐格讀入資料，直接解碼到 VGA 記憶體 0xA0000，然後等待 `per_frame_delay` 毫秒。
3. `skip_on_key` 不是 0 時，按任意鍵就結束播放，那個按鍵留在緩衝區；
   是 0 時不能跳過，播放中的按鍵會被清掉。

編號 1 另外帶有音效：載入音效庫 FDOTHER.DAT[0x4E]，畫出第一格後播放第 0 個樣本，動畫結束時停止並釋放。

片頭捲動畫面中插播的動畫經由 `fd2_load_and_fade_in_cinematic_image @ 0x1F81E`（`src/rsrc/rsrc.c`）播放：
清除畫面、載入並套用指定的調色盤、播放動畫（不能跳過），最後淡出到全黑。

## 9 段動畫

「每格」是每一格等待的毫秒數，「調色盤」是呼叫者載入的 FDOTHER.DAT 編號。

| 編號 | 畫格數 | 每格 | 調色盤 | 內容 | 播放時機 |
|---|---|---|---|---|---|
| 0 | 96 | 15 | 0（片頭） | 嵌著寶石、中央有鑰匙孔的圓盤由近而遠 | 第 21 章隱藏關解鎖動畫的中段，播完後畫面閃白；片頭捲到第 0x19 列 |
| 1 | 51 | 15 | 8 | 標題「FLAME DRAGON 2」由近而遠 | 片頭最後，主選單出現之前；可跳過 |
| 2 | 26 | 100 | 不另外載入 | 天空中的白色光球發出光芒，最後全白 | 結局的第一張圖淡入之後 |
| 3 | 28 | 90 | 0x63 | 只露出面部的巨大黑影，背景由暗紅轉亮 | 片頭的第一段動畫，在捲動畫面之前；可跳過 |
| 4 | 12 | 90 | 0x63 | 抱胸的長髮男子，閃白後由藍色剪影變成彩色 | 片頭捲到第 0x14A 列，第一段 |
| 5 | 35 | 50 | 0 | 劍士對巨龍揮劍 | 片頭捲到第 0x14A 列，第二段 |
| 6 | 12 | 90 | 0x63 | 抱胸的短髮男子，閃白後由藍色剪影變成彩色 | 片頭捲到第 0xD2 列，第一段 |
| 7 | 17 | 50 | 0 | 騎士對巨人揮動長柄武器 | 片頭捲到第 0xD2 列，第二段 |
| 8 | 12 | 90 | 0x63 | 編號 4 與 6 的兩名男子並肩 | 片頭捲到第 0x6E 列 |

- 片頭由 `fd2_title_attract_and_main_menu @ 0x1F894` 播放。捲動從第 0x217 列往第 0 列進行，
  所以插播的順序是 4、5、6、7、8、0。
- 第 21 章由 `fd2_play_chapter_21_hidden_stage_unlock_cinematic @ 0x24336` 播放編號 0，沿用當時的調色盤。
- 結局由 `fd2_play_game_ending_cinematic @ 0x2BCE5` 播放編號 2。

三個函式都在 `src/anim/aniend.c`。
