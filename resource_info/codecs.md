# FD2 圖像編碼 (codecs)

FD2 的 sprite 與背景圖用三種像素編碼：RLE 4-op、dialog-pixel、raw。本檔是這三種編碼的唯一正本；
各資源檔的文件只描述自己的檔頭、索引與用途，像素解碼一律引用本檔。

除了 24×24 的圖塊（見「24×24 圖塊」），每張圖都以同一種 4 byte 檔頭開始，像素資料緊接在後：

```
+0  u16 LE  width    每列的像素數
+2  u16 LE  height   列數
+4  ...     像素資料
```

檔頭沒有標示編碼，用哪一種由繪圖的函式決定，拿錯就會解出亂碼。

| 編碼 | 解碼函式 | 使用的資源 |
|------|---------|---------|
| RLE 4-op，有檔頭 | `fd2_rle_blit_sprite @ 0x4E63D`、`fd2_rle_blit_with_palette_remap @ 0x4E583` | BG.DAT、TAI.DAT、FIGANI.DAT、FDOTHER.DAT 的部分圖 |
| RLE 4-op，24×24 圖塊，沒有檔頭 | `fd2_tile_blit_24x24_*`（7 個） | FDSHAP.DAT 的地形圖塊、FDICON.B24、FDOTHER.DAT[1] 的游標 |
| dialog-pixel | `fd2_decode_dialog_pixel_byte @ 0x4E916` | DATO.DAT、FDOTHER.DAT 的部分圖 |
| raw | `fd2_blit_sprite_raw_with_header @ 0x4E9BB`、`fd2_blit_sprite_with_stride_setup @ 0x4E9E4` 等 | FDOTHER.DAT 的部分圖 |

FDOTHER.DAT 的圖集常常混用三種編碼，見 [`fdother.md`](fdother.md)。不屬於這三種的有兩類：
ANI.DAT 的動畫畫格（見 [`ani.md`](ani.md)）與 1bpp 的中文字模
（見 [`chinese_glyph_encoding.md`](chinese_glyph_encoding.md)）。

以下函式除另外註明的以外都在 `src/gfx/blitspr.c`。

---

## A. RLE 4-op

### command byte

像素資料是一串 command byte。高 2 bit 選操作，低 6 bit 是長度減 1：

```
len = (cmd & 0x3F) + 1        (1..64)
```

| 高 2 bit | 操作 | 行為 | 用掉的欄數 |
|---------|-----|------|-----------|
| `0b00` | fill | 讀下一個 byte 當顏色，連續寫 `len` 個像素 | `len` |
| `0b01` | spaced fill | 讀下一個 byte 當顏色，重複 `len` 次「跳過一個像素、寫一個像素」；跳過的像素保持原樣 | `2 * len` |
| `0b10` | copy | 接下來的 `len` 個 byte 依序是 `len` 個像素的顏色 | `len` |
| `0b11` | skip（透明） | 前進 `len` 個像素，不寫入 | `len` |

### 換列

兩個全域變數記錄尺寸，只在繪圖期間有效：

- `data_fd2_graphics_blit_width @ 0x627B4`：圖的寬度，畫每一列之前從這裡重新載入欄數。
- `data_fd2_graphics_blit_row_count @ 0x627B6`：剩下的列數，每畫完一列減 1，到 0 結束。

每個 command 從欄數扣掉它用掉的欄數，恰好扣到 0 才換列，目的位址再加上 `stride - width`。
函式不檢查也不裁切：command 超出列尾時欄數會繞回，繼續在同一列讀下去。上表的資源檔裡，
每一列都恰好在寬度處結束。

### palette_op 三種模式

`fd2_rle_blit_sprite` 的第 6 個引數 `palette_op` 決定寫入的顏色，command 的解讀方式不變。

| `palette_op` | 模式 | 寫入的顏色 |
|----------------|------|---------|
| `0xFFFFFFFF`（比對全部 32 bit） | passthrough | 來源 byte 原樣 |
| 其他，低 16 bit 大於 `0xFF` | tint | `((src + (bit 8-15)) & 7) + (bit 0-7)`：換成從 bit 0-7 那個顏色開始的 8 色漸層 |
| 其他，低 16 bit 不大於 `0xFF` | silhouette | 每個不透明像素都是 bit 0-7 那個顏色；來源 byte 只跳過，不使用 |

- 遊戲中絕大多數的圖用 passthrough。
- tint 只用在 `fd2_play_spell_cast_sequence @ 0x2A6BD`（`src/anim/anispell.c`）：法術命中時，目標的精靈染成漸層色並逐格輪轉。
- silhouette 只用在 `fd2_execute_combat_hit_cinematic @ 0x2939D`（`src/anim/anicine.c`）與
  `fd2_execute_special_attack_skill @ 0x276EC`（`src/spell/spellcin.c`）：被打中的一方閃成顏色 `0x21` 的剪影。

### 換色表版本

`fd2_rle_blit_with_palette_remap @ 0x4E583` 的檔頭、command 與換列都和 `fd2_rle_blit_sprite` 相同，
但每個不透明像素都經過一張 256 byte 的換色表：

```
out = remap_table[src]
```

它用在施放法術的動畫：`fd2_play_figani_animation_loop @ 0x2B659` 與 `fd2_play_spell_cast_sequence @ 0x2A6BD`
以 FDOTHER.DAT[3] 的換色表重畫 BG.DAT 背景與 TAI.DAT 地形底座，讓畫面閃色再逐步恢復。

### 24×24 圖塊

地形圖塊、地圖小圖與游標固定為 24×24，每張圖只有 command byte，沒有寬高檔頭。
command 與換列的規則和上面相同，由 `src/gfx/blittile.c` 的 7 個函式繪製，差別在寫入的顏色與 `0b11` 的處理：

| 函式 | 寫入的顏色 | `0b11` |
|------|---------|------|
| `fd2_tile_blit_24x24_passthrough @ 0x4DEDA` | 來源 byte 原樣 | 跳過 |
| `fd2_tile_blit_24x24_with_tint_offset @ 0x4DC34` | `((src + tint_offset) & 7) + color_base` | 跳過 |
| `fd2_tile_blit_24x24_dimmed_grayscale @ 0x4DE56` | `(src & 7) + 0x18` | 跳過 |
| `fd2_tile_blit_24x24_solid_color @ 0x4DDD7` | 單一顏色，值是 stride 引數的低 8 bit | 跳過 |
| `fd2_tile_blit_24x24_with_remap_table @ 0x4DD52` | `remap_table[src]` | 跳過 |
| `fd2_tile_blit_24x24_remap @ 0x4DCC6` | `palette_remap[src]` | 把目的處原有的 `len` 個像素也各自換色 |
| `fd2_tile_blit_24x24_with_dialog_bg_fill @ 0x4DF4C` | 來源 byte 原樣 | 寫入 `len` 個顏色 `0x49`（選單清單的底色） |

---

## B. dialog-pixel

`fd2_decode_dialog_pixel_byte @ 0x4E916` 每呼叫一次產生一個像素，並記住目前這段重複還剩幾個像素。

| byte 範圍 | 意義 |
|----------|------|
| `0x00..0xC0` | 一個像素，值就是這個 byte |
| `0xC1..0xFF` | 重複標記 `b`：下一個 byte 是像素值，共畫 `(b - 0xC1) + 1` 個（1..63） |

因此像素值 `0xC1..0xFF` 只能寫在重複標記之後，單獨一個也一樣。重複狀態只在整張圖開始時清除一次，
所以一段重複可以跨過列尾，接到下一列。

有三個函式呼叫它，差別在怎麼寫入：

| 函式 | 值 0 | 用途 |
|------|------|------|
| `fd2_dialog_sprite_blit_normal @ 0x4E8AF` | 照寫 | 對話與選單的頭像、面板、捲動箭頭 |
| `fd2_dialog_sprite_blit_mirrored @ 0x4E8E1` | 照寫 | 左右翻轉的頭像；目的位址是第一列最右邊的像素，往左寫 |
| `fd2_blit_sprite_with_decoded_pixels @ 0x4E85B` | 透明，不寫入 | 疊在戰場畫面上的特效圖 |

DATO.DAT 的頭像由前兩個函式繪製，檔案佈局見 [`dato.md`](dato.md)。第三個函式畫的都是 FDOTHER.DAT 的圖：

- 特效圖集 FDOTHER.DAT[6]：法術命中、傳送門、戰鬥面板。
- UI 圖集 FDOTHER.DAT[5]：飄動的傷害數字、陣亡動畫、回合數與敵我回合的橫幅。
- FDOTHER.DAT[9]：新角色登場的閃光。

---

## C. raw

檔頭之後是 `width × height` 個未壓縮的像素 byte，逐列緊接。值 0 的意義由繪圖函式決定：

| 函式 | 值 0 | 用途 |
|------|------|------|
| `fd2_blit_sprite_raw_with_header @ 0x4E9BB` | 照寫 | 對話框的框線與底、狀態面板的小圖、金幣圖示 |
| `fd2_blit_sprite_with_stride_setup @ 0x4E9E4`（迴圈在 `fd2_blit_sprite_with_stride_loop @ 0x4E9FF`） | 透明，不寫入 | 十字選單與是／否的選項、城鎮選單的選項、對話框開啟與關閉時在畫面上滑動的圖 |

另外，下面兩個函式直接讀 raw 圖的一部分，不看檔頭的寬高：`fd2_blit_money_digit_sprite @ 0x2D620`
從選單圖集的數字長條取金錢數字；`fd2_blit_buffer_with_per_row_offset @ 0x4EB90`
從 320×200 的戰場背景 FDOTHER.DAT[0x0F] 或 FDOTHER.DAT[0x37] 複製出波動的畫面。

`fd2_blit_palette_remap_with_sprite_mask @ 0x4E445` 與 `fd2_blit_sprite_scaled_with_skip @ 0x4EAE6`
也讀 raw 圖，但遊戲不會執行到它們。

---

## 工具

三種編碼中 RLE 4-op 與 dialog-pixel 的解碼程式在 `tools/decoders/rle_decoder.py`：
`rle_decode`（沒有檔頭）、`rle_decode_sized`（有檔頭）與 `dialog_pixel_decode`。
用法見 [`tools/decoders/_index.md`](../tools/decoders/_index.md)。
