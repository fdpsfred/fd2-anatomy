# 繪圖：緩衝區、戰場合成與調色盤 (gfx)

`src/gfx/` 負責把圖畫到畫面上：基本的繪圖函式、戰場畫面的合成、狀態面板與選單，以及 VGA 調色盤。
遊戲使用 VGA mode 13h：320×200，每個像素 1 byte，是調色盤的顏色編號，畫面從線性位址 0xA0000 開始。

| 檔案 | 內容 |
|---|---|
| `rndscene.c` | 戰場畫面的合成：圖磚、游標、單位、戰鬥面板 |
| `blitspr.c` | 矩形複製、圖的解碼與繪製 |
| `blittile.c` | 24×24 圖磚與單位小圖的繪製，戰場與城鎮全景圖的縮放 |
| `palette.c` | 調色盤的寫入、淡入淡出與循環動畫，地圖動畫的相位 |
| `rndmenu.c` | 城鎮選單、商店、名單等畫面 |
| `rndstat.c` | 狀態畫面、小型狀態面板、地形資訊面板、標題選單 |

圖的編碼與各個解碼函式的差別，見 [codecs.md](../resource_info/codecs.md)。

## 緩衝區

多數畫面先在記憶體裡組合好，再一次複製到螢幕。常用的列距有三種：

| 列距 | 名稱 | 用途 |
|---|---|---|
| 320 | `SCREEN_PITCH` | 螢幕，以及與螢幕同大小的緩衝區 |
| 456 | `WORK_AREA_PITCH` | 工作區：合成戰場畫面 |
| 640 | `COMPOSITE_AREA_PITCH` | 全螢幕演出的合成區：左右並排兩個 320×200 的畫面，移動複製的起點就成為左右滑動。由演出函式自己配置，共 128,000 bytes |

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53A49 | `data_fd2_graphics_work_area_ptr` | 工作區，153,216 bytes |
| 0x53A5D | `data_fd2_battle_scene_tile_gfx_ptr` | 戰場的圖磚圖，見 [fdshap.md](../resource_info/fdshap.md) |
| 0x53A65 | `data_fd2_vga_palette_data_ptr` | 基本調色盤：256 色，每色是紅、綠、藍各 1 byte，值 0～63 |
| 0x53AFF | `data_fd2_graphics_map_bg_buffer_ptr` | 地圖後面的背景圖，見 [rsrc.md](rsrc.md) |
| 0x53B03 | `data_fd2_graphics_animated_bg_buffer_ptr` | 波動後的背景圖，見 [rsrc.md](rsrc.md) |

滑入式對話框另有三塊緩衝區，見 [dialog.md](dialog.md#滑入式對話框)。

### 工作區

工作區有 456×336 像素，也就是 19×14 個圖磚。`main` 啟動時配置（0x25D42），整塊都是像素：

- 戰場視窗是 13×8 個圖磚，即 312×192 像素，左上角在工作區的 +0x8088（第 72 列第 72 欄）。視窗外的邊緣讓只露出一部分的圖
  可以整張畫，不必裁切。
- 視窗顯示在螢幕的第 4 列第 4 欄（0xA0504）。
- 所以螢幕座標 (0, 0) 對應到工作區的 +0x7964。以螢幕座標定位的內容用這個原點，或先把座標減 4 再從 +0x8088 算起，
  例如戰鬥面板（0x1E64F～0x1E6BC）。

有些畫面借用同一塊記憶體，改以列距 320 使用開頭的 64,000 bytes：`fd2_blit_scaled_tile_map_view`（0x1F558，戰術俯瞰與地震法術）
與 `fd2_blit_scaled_town_picture`（0x2FB9F，進出城鎮設施時的縮放）。

## 基本繪圖函式

| 位址 | 名稱 | 用途 |
|---|---|---|
| 0x11EB0 | `fd2_blit_rectangle` | 逐列複製矩形，來源與目的各有自己的列距。參數依序是目的、目的列距、來源、來源列距、每列 bytes、列數 |
| 0x4E63D | `fd2_rle_blit_sprite` | 畫 RLE 4-op 的圖，可原樣畫、染成漸層或畫成單色剪影 |
| 0x4E583 | `fd2_rle_blit_with_palette_remap` | 畫 RLE 4-op 的圖，每個像素先經換色表 |
| 0x16886 | `fd2_blit_indexed_sprite_rle` | 從圖集取一張 RLE 4-op 的圖，原樣畫出 |
| 0x2935B | `fd2_blit_indexed_sprite` | 從 FIGANI 格式的圖集取一格。每格自帶 x、y 位置，畫在目的位址加上這個位置；格式見 [figani.md](../resource_info/figani.md) |
| 0x1685C | `fd2_blit_sheet_sprite_at_offset` | 從圖集取一張 raw 的圖，不透明 |
| 0x4DEDA | `fd2_tile_blit_24x24_passthrough` | 畫一張 24×24 的圖，原樣，有透明處；圖磚、單位與游標都用它 |
| 0x4DCC6 | `fd2_tile_blit_24x24_remap` | 畫一張 24×24 的圖，經換色表；只用來畫範圍內的圖磚，見下一節 |
| 0x15E9E | `fd2_blit_indexed_sprite_with_alloc` | 先把會被蓋住的畫面存進新配置的緩衝區，再畫一張 raw 的圖，回傳那塊緩衝區。它的參數是圖的位址，不是圖集與編號 |
| 0x15F0E | `fd2_alloc_and_blit_indexed_sprite_chunk` | 同上，但從圖集取一張 dialog-pixel 的圖 |
| 0x15E71 | `fd2_cleanup_dialog_sprite_buffer` | 把前兩個函式存下的畫面貼回去，並釋放緩衝區 |

頭像由 `fd2_dialog_sprite_blit_normal`（0x4E8AF）與左右翻轉的 `fd2_dialog_sprite_blit_mirrored`（0x4E8E1）繪製，
用哪一個與說話者是敵是友無關，見 [dialog.md](dialog.md)。

## 合成一格戰場畫面：`fd2_composite_battle_frame` @ 0x11CAC

重畫戰場時都呼叫這個函式。它依序執行：

1. `fd2_tick_map_anim_phases`（0x1297D）：推進地圖動畫的相位。
2. `fd2_update_palette_cycle_anim`（0x4DFCC）：推進調色盤循環。唯一的參數 `skip_palette_cycle` 不是 0 時略過這一步。
3. `fd2_composite_battle_tile_map`（0x11EEE）：畫背景與 13×8 格圖磚。
4. `fd2_paint_cursor_overlay_pattern`（0x122DC）：畫游標或效果範圍的外框。
5. `fd2_composite_all_chars_overlay`（0x127A9）：畫單位，再重畫會蓋住單位的圖磚。
6. `fd2_render_terrain_info_hud_panel`（0x1ACF3）：畫地形資訊面板。
7. `fd2_blit_rectangle`：把 312×192 的視窗從工作區複製到螢幕的 0xA0504。

前六步都不碰螢幕上的像素，只有第 2 步會立刻改變螢幕的顏色。

### 動畫的節拍

動畫依 BIOS tick（約 55 毫秒）推進，只在重畫時檢查，所以停止重畫時動畫也停止。

| 位址 | 名稱 | 值 | 何時前進 | 用途 |
|---|---|---|---|---|
| 0x53C07 | `data_fd2_graphics_walk_anim_phase` | 0～3 | 每次呼叫 `fd2_tick_map_anim_phases` | 走路中的單位 |
| 0x53C0B | `data_fd2_graphics_ambient_anim_phase` | 0～3 | 距離上次至少 5 個 tick | 站著的單位、較慢的圖磚動畫 |
| 0x53A40 | `data_fd2_graphics_tile_anim_flip_flag` | 0、1 | tick 改變 | 圖磚動畫 |
| 0x539FC | `data_fd2_graphics_bg_animation_frame_idx` | 0～15 | tick 改變 | 波動的背景 |
| 0x53C1F | `data_fd2_battle_tile_map_anim_frame_counter` | 0～19 | 距離上次至少 3 個 tick | 範圍的變色 |

單位的相位怎麼對應到圖，見 [fdicon.md](../resource_info/fdicon.md#圖的編號)。

### 背景與圖磚：`fd2_composite_battle_tile_map` @ 0x11EEE

部分章節在地圖後面有一張背景，圖磚的透明處會露出它。畫法有三種：

| 章 | 畫法 |
|---|---|
| 10、25、26、29、30 | 波動：`fd2_blit_buffer_with_per_row_offset`（0x4EB90）依 16 項的位移表 `data_fd2_graphics_shimmer_offset_table_16b`（0x627C8），把每一列往左移 0～4 像素；每次重做時整個波形往上移一列 |
| 18、22、23、28 | 遠景：背景比視窗大，移動得比地圖慢。視窗每移一格（24 像素），背景橫向只移 3 像素，縱向只移 2 列 |
| 24 | 捲動：每次把背景往下捲，底部的列從頂端繞回 |

其他章節沒有背景。波動與捲動都在 tick 改變時才推進一次。各章的圖見 [fdother.md](../resource_info/fdother.md#戰場背景)。

第 24 章由 `fd2_scroll_map_bg_down_by_rows`（0x24D22）捲動：參數是 0 就捲動一次，不是 0 就只設定每次捲動的列數
`data_fd2_graphics_map_bg_scroll_row_count`（0x51A10）。初值是 1 列，結束場景把它逐步加到 14 列（0x24C5A～0x24CF3）。

接著逐格畫圖磚。圖磚動畫、蓋住單位的圖磚與屬性的各個位元，見 [fdshap.md](../resource_info/fdshap.md#flags0)。

**範圍的變色**：格子的 `range_mark` 是 0xFF 時原樣畫；其他值表示這一格在範圍內，圖磚的每個像素都經過換色表，透明處則把已經畫好的
背景換色。`range_mark` 由誰寫入，見 [pathfind.md](pathfind.md)。換色表取自 FDOTHER.DAT[3]，以 0x53C1F 為索引查
`data_fd2_graphics_range_mark_remap_table_idx_lookup`（0x51A97）的 20 項：0、1、…、10、9、…、1。第 0 張最亮，所以範圍由亮漸暗，再由暗漸亮，
一輪至少 60 個 tick，約 3.3 秒。重畫蓋住單位的圖磚時用同一張換色表。

`data_fd2_graphics_forced_tile_anim_frame`（0x51A93）可以固定 0x53C1F 的值，但它的初值是 −1（不固定），全程式沒有寫入它，所以沒有作用，見 [cut_content/code.md 的 C006](../cut_content/code.md#c006-讓範圍標示停止明暗變化的設定)。
電腦使用直線範圍的道具時，`fd2_execute_ai_item_use` 直接改寫 0x53C1F：先設成 0，把道具經過的格子標成範圍內，再從 1 加到 8，
讓這條線由亮變暗（0x15271～0x152BE）。

### 游標與效果範圍

`data_fd2_battle_cursor_overlay_mode`（0x51A83）決定畫什麼：

| 值 | 畫法 |
|---|---|
| 0 | 不畫 |
| 1 | 游標：四個角的括號 |
| 2 | 效果範圍 0：游標那一格的方框 |
| 3、4、5 | 效果範圍 1、2、3：半徑 1、2、3 的菱形外框，中心是游標。半徑 3 時，中心上下左右的四格不畫 |
| 6 | 不畫，把游標那一格的 `range_mark` 設成 0，也就是標成範圍內 |
| 7、9、11 | 不畫。電腦施放範圍 5、7、9 的法術時會出現這三個值 |

視窗外的格子不畫。游標圖是 FDOTHER.DAT[1]。

### 單位

單位依戰場單位陣列的順序畫，編號大的蓋住編號小的，已陣亡的不畫。`fd2_paint_char_sprite_at_world_pos`（0x127E0）的規則：

- 圖畫在比所在格子高 6 像素的位置。走路時每個步伐往前移 4 像素。
- 麻痺的單位固定用第 0 格，並在 tick 改變時左右抖動 1 像素。
- 已行動的單位畫成灰暗的顏色。

全部畫完後，`fd2_redraw_terrain_tiles_under_chars`（0x129EC）對每個單位所在的格子與上面一格，重畫會蓋住單位的圖磚，例如屋頂；
走路中的單位還包括正要走進的格子。飛行與已陣亡的單位略過，所以飛行單位不會因為自己的位置而被蓋住，但和別的單位重疊時仍可能被一起蓋住。

### 地形資訊面板

面板在視窗的左下角或右下角，顯示游標那一格的圖磚、地形的 AP 與 DP 修正，以及站在上面的單位與它的 HP。
站在上面的如果是沼澤怪物或友軍的龍，就不顯示單位，見 [races.md](../assets/races.md)。

面板平常留在上次的位置，游標移到視窗最下面兩列時才避開：游標在最左三欄就移到右邊，在最右三欄就移到左邊（0x1AD2A～0x1AD5A）。

兩個旗標都不是 0 才畫：

- `data_fd2_ui_terrain_hud_user_enabled`（0x51AAB）：玩家的選項。
- `data_fd2_ui_play_active_flag`（0x51AAC）：現在是否由玩家操作。全程式只有這個面板讀它（0x1AD1B）。玩家回合結束後的其他陣營行動
  （0x135B4、0x1726B）、玩家使用「行軍」（命令全體移動，0x170BA）、戰敗與過關的演出（0x25DDE、0x25E0B），以及開始新遊戲或讀取存檔欄位時的章節開場
  （0x25F04、0x260DE）都先把它設成 0，結束後再設回 1。

## 調色盤

`data_fd2_vga_palette_data_ptr` 是基準。下列函式以它計算出顏色，寫進 VGA 的 0x3C8、0x3C9 埠，都不改動它本身。

| 位址 | 名稱 | 作用 |
|---|---|---|
| 0x11D40 | `fd2_set_vga_palette_range` | 每個分量減去指定的量，最低 0；減 0 就是還原 |
| 0x11DF2 | `fd2_set_vga_palette_range_with_add` | 每個分量加上指定的量，最高 63 |
| 0x286BD | `fd2_interpolate_palette_range_toward_color` | 與指定的顏色混合，算法見下。不含結束編號，而呼叫者都傳 255，所以第 255 色不會變 |
| 0x1F882 | `fd2_play_palette_fade_to_black` | 淡出到黑：減去的量由 0 加到 63，每步等 2 毫秒，共 64 步 |
| 0x1F525 | `fd2_play_palette_fade_in` | 從黑淡入：減去的量由 64 減到 0，每步等 2 毫秒，共 65 步 |
| 0x25052 | `fd2_palette_overbright_settle_step_loop` | 先變亮再逐步還原；只用在第 27 章的結束場景 |

`fd2_interpolate_palette_range_toward_color` 算出的每個顏色分量是 `(原色 − 目標色) × blend ÷ 0x28 + 目標色`，所以 `blend` 是 0x28 時為原色，
0 時為目標色。它只改寫一次調色盤，漸變由呼叫者逐步改變 `blend` 產生。

`fd2_set_full_vga_palette_to_color`（0x203BD）不看基本調色盤，把 256 色全部設成同一個顏色。
`fd2_apply_palette_remap_run`（0x4DB9C）改的不是調色盤，而是把緩衝區裡的一段像素經換色表換色。

### 水面的循環動畫：`fd2_update_palette_cycle_anim` @ 0x4DFCC

距離上次至少 2 個 tick 時前進一步，共 16 步。每一步把第 0xE0～0xEF 色改寫成
`data_fd2_animation_palette_cycle_rgb_table`（0x60003）中連續的 16 色，起點每步往後一色，所以顏色會流動。

表中 31 個顏色都是相近的藍色。使用這 16 色的主要是地圖上的水面，例如第 1、3、15、17 章，另外還有第 29、30 章的背景。

除了合成戰場畫面，等待按鍵的函式與走路動畫也會呼叫它，所以停在對話框或選單時水面仍然流動。
