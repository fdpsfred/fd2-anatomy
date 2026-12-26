# 資源載入模組 (rsrc)

`src/rsrc/rsrc.c` 負責把資源檔搬進記憶體：共用的 `.DAT` 載入函式、進入戰場時的整批載入、戰場背景，以及地圖小圖快取。
資源檔本身的格式與編號見 [`resource_info/overview.md`](../resource_info/overview.md)。

大部分資源檔都經由 `fd2_load_dat_resource` 載入。下列三個檔不經過它，由使用它們的函式自己開檔：

- ANI.DAT：`fd2_play_ani_file_animation_sequence` @ 0x20421 邊讀邊播，見 [`ani.md`](../resource_info/ani.md#播放)。
- FDICON.B24：地圖小圖，有八個函式會開它，見 [`fdicon.md`](../resource_info/fdicon.md#載入)。
- FD2.TMP：地圖小圖快取的暫存檔，見 [`fd2_tmp.md`](../resource_info/fd2_tmp.md)。

## 主要函式

| 位址 | 名稱 | 用途 |
|---|---|---|
| 0x111BA | `fd2_load_dat_resource` | 從 `.DAT` 檔取出一筆資源，放進新配置的記憶體 |
| 0x1088D | `fd2_load_chapter_battle_data` | 載入一張戰場地圖需要的全部資料，並建立戰場上的單位陣列 |
| 0x10652 | `fd2_load_chapter_background_layers` | 載入地圖後面的背景圖，只有部分章節有 |
| 0x10B4E | `fd2_place_spawn_group_and_dump_tmp` | 讓一個出場群組進場，再把地圖小圖快取寫進 FD2.TMP |
| 0x11019 | `fd2_load_map_sprites_to_cache` | 確保一個形態的地圖小圖在快取中，回傳它的格號 |
| 0x29117 | `fd2_restore_map_sprite_cache_from_tmp` | 從 FD2.TMP 讀回整個地圖小圖快取 |
| 0x1956B | `fd2_dialog_open_speaker_portrait` | 載入說話者的頭像，並讓對話框從畫面下方滑入 |
| 0x1F81E | `fd2_load_and_fade_in_cinematic_image` | 播放一段 ANI.DAT 動畫，再淡出到全黑 |
| 0x2D392 | `fd2_load_chapter_shop_item_ids` | 取出目前商店的商品清單 |

## 共用載入函式 `fd2_load_dat_resource` @ 0x111BA

```c
uint32 fd2_load_dat_resource(uint32 fname, uint32 buf, uint32 index);
```

`fname` 是檔名字串的位址，`index` 是第幾筆（從 0 起算），回傳值是新配置的緩衝區。`buf` 不是 0 時會先被釋放，呼叫者通常傳入
即將被換掉的舊指標。流程如下：

1. 釋放 `buf`，以 `rb` 模式開檔。
2. 移到 `index × 4 + 6`，讀出兩個 4-byte 位移：這一筆的起點，以及下一筆的起點。兩者相減就是大小。
3. 把大小寫進 `data_fd2_resource_last_loaded_resource_size` @ 0x53BFF，並配置同樣大小的記憶體。
4. 移到起點，讀入整筆資料，關檔。

它不檢查 `index` 是否超出筆數。開檔失敗時印出 `File not found`，配置不到放資料的記憶體時印出 `Out of Memory at Load`，兩者都
以 `exit(1)` 結束程式，而且不先切回文字模式。原版在這兩處都跳到 `fd2_load_save_and_init_engine` 裡的 `exit(1)`（0x1005E）；
`src/` 直接寫成呼叫。

本函式以外，只有 `fd2_set_bgm_track_with_fade` 讀取 `data_fd2_resource_last_loaded_resource_size`：載入樂曲之後，拿它當作
`VMM_lock` 要鎖定的記憶體長度（0x25A07）。

### 檔名字串

| 位址 | 名稱 | 檔案 |
|---|---|---|
| 0x51A43 | `data_fd2_string_resource_filename_fdtxt_dat` | [FDTXT.DAT](../resource_info/fdtxt.md) |
| 0x51A4D | `data_fd2_string_resource_filename_fdother_dat` | [FDOTHER.DAT](../resource_info/fdother.md) |
| 0x51A59 | `data_fd2_string_resource_filename_fdfield_dat` | [FDFIELD.DAT](../resource_info/fdfield.md) |
| 0x51A65 | `data_fd2_string_resource_filename_fdshap_dat` | [FDSHAP.DAT](../resource_info/fdshap.md) |
| 0x51A70 | `data_fd2_string_resource_filename_dato_dat` | [DATO.DAT](../resource_info/dato.md) |
| 0x51A79 | `data_fd2_string_resource_filename_fdmus_dat` | [FDMUS.DAT](../resource_info/fdmus.md) |
| 0x52381 | `data_fd2_string_resource_filename_bg_dat` | [BG.DAT](../resource_info/bg.md) |
| 0x52388 | `data_fd2_string_resource_filename_figani_dat` | [FIGANI.DAT](../resource_info/figani.md) |
| 0x52393 | `data_fd2_string_resource_filename_tai_dat` | [TAI.DAT](../resource_info/tai.md) |

## 進入戰場 `fd2_load_chapter_battle_data` @ 0x1088D

參數是 `chapter_id`（比章號小 1）。呼叫它的有三處：`fd2_init_battle_state_for_chapter`（0x205FF）、第 30 章的結束場景
`fd2_chapter_30_end`（0x25870），以及結局 `fd2_play_final_chapter_30_ending`（0x2C437）。流程如下：

1. 呼叫 `fd2_load_chapter_background_layers`。它不接受參數，依 `data_fd2_chapter_current_chapter_id` @ 0x53C03 決定背景。
2. 載入 FDTXT.DAT 第 `chapter_id + 1` 筆，也就是這一章的文字。
3. 載入 FDFIELD.DAT 的三筆：出場位置表（`chapter_id × 3 + 2`）、戰場設定（`+ 1`）、地圖格子（`+ 0`），並從地圖格子的開頭取得
   地圖的寬與高。
4. 依戰場設定的 `tile_set_id` 載入 FDSHAP.DAT 的圖磚圖（`tile_set_id × 2`）與圖磚屬性表（`+ 1`）。
5. 呼叫 `fd2_battle_reset_tile_transient_state`，清掉地圖格子上執行時才使用的標記。
6. 從戰場設定取得我方欄位數 `party_slot_count` 與出場紀錄數 `spawn_record_count`。目前的單位數先設成我方欄位數。
7. 釋放舊的地圖小圖快取與單位陣列，重新配置 0x1E00 bytes 的單位陣列，可放 96 個 0x50-byte 的 `runtime_char`。
8. 開啟 FDICON.B24，依序填滿我方欄位（見下）。
9. 釋放出場位置表，呼叫 `fd2_place_spawn_group_and_dump_tmp(0)`，讓一開始就在場上的單位進場。

單位陣列配置失敗或 FDICON.B24 開檔失敗時，先以 INT 10h 切回文字模式，再印出訊息並以 `exit(1)` 結束。

我方欄位依隊伍名單的順序，一格放一名隊員：複製他的 `runtime_char`，放到下一個出場位置，載入地圖小圖，清除狀態效果與掉落物，
並重新計算戰鬥數值。隊員的出場位置排在位置表中所有出場紀錄的位置之後。下列兩種欄位留空，整筆清為 0 並標記為陣亡，
也不佔用出場位置：

- 名單已經用完。
- 第 1～13 章的第 7 格（索引 6），而且輪到的隊員不是鐵諾。這一格固定留給鐵諾，輪到的隊員改放下一格。

三筆 FDFIELD.DAT 資料的欄位見 [`fdfield.md`](../resource_info/fdfield.md)。讀取戰場存檔時不經過本函式，由
`fd2_load_save_and_init_engine` @ 0x10010 自己載入，見
[`overview.md`](../resource_info/overview.md#進入戰場地圖時載入的資源)。

### 出場群組 `fd2_place_spawn_group_and_dump_tmp` @ 0x10B4E

參數是出場群組編號。流程是開啟 FDICON.B24，重新載入目前章節的出場位置表，再逐筆比較出場紀錄的 `spawn_group`（+0x15），相等的才呼叫
`fd2_init_runtime_char_for_battle` @ 0x10C50 建立單位（0x10BE4～0x10BEE）。最後把整個地圖小圖快取寫進 FD2.TMP。

群組 0 由 `fd2_load_chapter_battle_data` 放置，其他群組由各章的開場、事件與結束場景在需要時放置，見
[`fdfield.md`](../resource_info/fdfield.md#出場紀錄-char_spawn_record0x1a-bytes)。

## 戰場背景 `fd2_load_chapter_background_layers` @ 0x10652

先釋放兩個背景緩衝區並把指標清為 0，再依目前章節載入 FDOTHER.DAT 的背景圖。沒有背景的章節到此為止，兩個指標維持 0。
哪一章用哪一筆、圖的大小與內容見 [`fdother.md`](../resource_info/fdother.md#戰場背景)。

| 章 | `data_fd2_graphics_map_bg_buffer_ptr` @ 0x53AFF | `data_fd2_graphics_animated_bg_buffer_ptr` @ 0x53B03 |
|---|---|---|
| 10、25、26、29、30 | 原樣載入的圖，含 4 bytes 的寬高檔頭 | 320×200 的工作緩衝區，繪圖時存放波動後的畫面 |
| 18、22、23、28 | 比戰場視窗大的圖，由上下兩筆資源解碼後拼成 | 只在解碼時暫放資源，之後釋放並清為 0 |
| 24 | 312×192 的森林圖，已解碼 | 同上 |

第 24 章載入後立刻呼叫 `fd2_scroll_map_bg_down_by_rows(0)` @ 0x24D22，把背景往下捲動一次。

除了 `fd2_load_chapter_battle_data`，讀取戰場存檔的 `fd2_load_save_and_init_engine`（0x101D7）與第 23 章的結束場景
`fd2_chapter_23_end`（0x24A9A）也呼叫本函式；後者已先把目前章節加 1，所以載入的是第 24 章的背景。兩個緩衝區由
`fd2_composite_battle_tile_map` 畫到地圖後面，見 [`gfx.md`](gfx.md)。

## 地圖小圖快取

戰場、城鎮與隊伍清單上的 24×24 小圖都從一塊 0x32A00 bytes 的快取取用，指標是 `data_fd2_map_sprite_cache` @ 0x53A61。快取
分成最多 40 格，每格放一個形態（`form_id`）的 12 張小圖；開頭是位移表，後面依載入順序放圖。佈局見
[`fd2_tmp.md`](../resource_info/fd2_tmp.md#內容佈局)。

快取的使用情形記在另外三個全域：

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53BDF | `data_fd2_resource_map_sprite_cache_count` | 已使用的格數 |
| 0x539EC | `data_fd2_resource_map_sprite_cache_buffer_used` | 已使用的 bytes，含位移表；下一個形態的圖從這裡開始放 |
| 0x53B17 | `data_fd2_resource_map_sprite_cache_form_id_list` | 每一格是哪個 `form_id` |

### 載入一個形態 `fd2_load_map_sprites_to_cache` @ 0x11019

參數是 `form_id` 與已開啟的 FDICON.B24。每次呼叫都先略過 6 bytes 的檔頭、讀入檔案的位移表，算出這個形態的 12 張圖在檔案中的
位置與總長度，接著分成三種情形：

- 已使用的格數是 0：配置快取，把圖放在位移表之後，回傳格號 0。
- `form_id` 已在快取中：回傳原來的格號，不再讀取圖。
- 其他情形：把圖接在現有資料後面，回傳新的格號。

呼叫者把格號存進單位的 `sprite_slot`；城鎮等處依隊伍名單的順序載入，不使用回傳值。要重建快取的函式先釋放舊快取，
再把格數設成 0，下一次呼叫就會重新配置。

函式不檢查格數與快取容量，也不檢查配置與讀檔是否成功。

### 與 FD2.TMP 的往返

全螢幕的戰鬥、法術與劍技演出開始時會釋放快取，結束時由 `fd2_restore_map_sprite_cache_from_tmp` 重新配置，並從
FD2.TMP 讀回全部內容。這段期間上表的三個全域保持不變，所以讀回之後格號仍然有效，也能繼續加入新的形態。
結局的劇情對戰例外，既不釋放也不讀回。
哪些函式寫入、哪些函式讀回，見 [`fd2_tmp.md`](../resource_info/fd2_tmp.md)。

## 其他載入函式

### 說話者頭像 `fd2_dialog_open_speaker_portrait` @ 0x1956B

從 DATO.DAT 載入參數指定的頭像，左右翻轉後與對話框畫在一起，再讓對話框從畫面下方滑入。用到的緩衝區、滑入與收起的方式見
[`dialog.md`](dialog.md#滑入式對話框)。

編號 0x80～0x84 是城鎮設施的說話者，頭像畫在畫面上半部各自的固定位置；其他編號一律畫在下方對話框。編號與位置見
[`dato.md`](../resource_info/dato.md#顯示位置)。

### 片頭插播的動畫 `fd2_load_and_fade_in_cinematic_image` @ 0x1F81E

只有 `fd2_title_attract_and_main_menu` 呼叫它，用來在片頭的捲動畫面中插播 ANI.DAT 的動畫。`palette_idx` 不是 −1 時，先清除畫面，
再從 FDOTHER.DAT 載入這一筆調色盤；−1 則沿用目前的畫面與調色盤，但沒有呼叫者這樣傳，見 [cut_content/code.md 的 C061](../cut_content/code.md#c061-片頭插播動畫時沿用目前顏色與畫面的設定)。接著以原亮度套用調色盤、播放動畫，最後
淡出到全黑。

名稱雖然有 fade in，實際上只有淡出。原版的函式結尾沒有 `RET`，直接接著執行後面的 `fd2_play_palette_fade_to_black`
@ 0x1F882；`src/` 寫成呼叫。

### 商品清單 `fd2_load_chapter_shop_item_ids` @ 0x2D392

依城鎮選單的游標 `data_fd2_ui_town_menu_cursor` 選擇清單：1 是武器店，最多 12 項；3 是道具店，最多 8 項；其他值是神秘商店，
最多 8 項。清單取自 `data_fd2_chapter_town_active_metadata_entry_ptr` 指向的城鎮資料，遇到 0xFF 就停止，回傳複製的項數。
唯一的呼叫者是 `fd2_run_town_shop_menu`。

各章的商品見 [`chapter_town_metadata.md`](../assets/tables/chapter_town_metadata.md)，商店的操作流程見
[`town_menu.md`](town_menu.md)。
