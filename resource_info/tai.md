# TAI.DAT — 戰鬥演出的地形底座圖

TAI.DAT 存放全螢幕戰鬥演出（物理攻擊、法術、必殺技、召喚）中，畫面右側單位腳下的地形底座。
站在右側的是非敵方單位，敵方單位站在左側，沒有底座。每張底座是一個橢圓形平台，表面是草地、
泥土、木板、石板、雪地等地形材質。

檔案大小 94,917 bytes，共 56 筆（編號 0–55）。檔案裡只有圖，沒有調色盤或戰鬥數值。

## 檔案格式

外層是 LLLLLL archive，格式見 [overview.md](overview.md)。每筆是一張 RLE 4-op 圖（寬、高各一個
u16，之後是指令流），編碼見 [codecs.md](codecs.md)。

| 種類 | 筆數 | 編號 | 內容 |
|---|---|---|---|
| 底座圖 | 40 | 其餘編號 | 寬 153–155、高 39–42 像素 |
| 空白圖 | 16 | 0–3、11–13、15、20、23、25、26、39、46、48、54 | 固定 7 bytes：`0A 00 03 00 C9 C9 C9` |

空白圖寬 10、高 3，三列都是一個「跳過 10 像素」的指令，所以畫了也看不到任何東西。
載入空白圖就等於不畫底座。

## 選用哪一張

編號與 BG.DAT（見 [bg.md](bg.md)）共用同一套地形編號，平常取自單位所站格子的地形屬性 +2 byte
（`cinematic_terrain`，見 [fdshap.md](fdshap.md)）。全程式有 6 處載入 TAI.DAT，都經由
`fd2_load_dat_resource`，檔名字串是 `data_fd2_string_resource_filename_tai_dat` @ 0x52393：

| 載入的函式 | 載入處 | 編號 |
|---|---|---|
| `fd2_play_full_combat_cinematic` @ 0x28A6C | 0x28C4B | 非敵方單位腳下的地形；飛行單位與片尾對打另有規則，見下 |
| `fd2_play_spell_cast_sequence` @ 0x2A6BD | 0x2A93A | 施法者是敵方時用目標的地形，否則用施法者的地形；飛行單位見下 |
| `fd2_execute_special_attack_skill` @ 0x276EC | 0x278A9 | 施法者腳下的地形 |
| `fd2_execute_summon_spell_cast` @ 0x27FC9 | 0x2805D | 施法者腳下的地形 |
| `fd2_play_figani_char_intro_animation` @ 0x28784 | 0x2883C | 固定 3（空白圖） |
| `fd2_play_final_chapter_30_ending` @ 0x2C405 | 0x2C58F | 固定 3（空白圖） |

**飛行單位**：前兩個函式對飛行單位改用 `data_fd2_chapter_combat_cinematic_default_terrain_table` @ 0x52363
中該章的預設值，只有 0 與 3 兩種，各章的值見 [bg.md](bg.md#選用哪一張)。哪些單位會飛行，見
[races.md](../assets/races.md#種族的影響)。

- 物理攻擊直接拿這個值當編號。0 與 3 都是空白圖，所以飛行單位腳下一律沒有底座。
- 法術在預設值是 0 時改用格子的地形，所以預設值是 0 的五章中，飛行單位仍可能有底座；其他各章沒有。
  目標有好幾個時，由 `fd2_resolve_terrain_for_aoe_targets` @ 0x2B5E1 從最後一個目標往前逐一決定：
  不飛行的目標一定換成自己腳下的地形，飛行的目標只在目前的值是 0 時才換。

**片尾對打**：`fd2_play_game_ending_cinematic` 逐組指定地形編號，
`fd2_play_full_combat_cinematic` 直接用它當編號。攻擊者是聖寇拉斯或轉職成龍騎士的亞雷斯，
或防守者是轉職成龍騎士的洛娜時，改用 3，不畫底座。

## 繪製

底座的定位是 (0xA4, 0x9D)，疊在畫於 (0, 0x32) 的 BG.DAT 背景上，再由右側單位的圖蓋在上面。
非敵方單位滑入畫面時，底座跟著單位一起從右邊移到定位，每格 10 像素
（`fd2_play_char_intro_slide_in_anim` @ 0x29164）。敵方單位滑入時底座先畫好、不移動；
右側沒有單位時就不畫。

一般用 `fd2_rle_blit_sprite` 畫。法術與召喚把背景染色時，底座也用
`fd2_rle_blit_with_palette_remap` 以同一張換色表重畫：

- `fd2_play_figani_animation_loop` @ 0x2B659：施法動作到達命中格時染色。
- `fd2_play_spell_cast_sequence`：法術結束時連續三格依序換用三張換色表，最後畫回原色。

## 與 BG.DAT 的差別

- 同一次演出的背景與底座不一定同號。雙方同在一個畫面的物理攻擊與法術，背景依左側單位的地形、
  底座依右側單位的地形；召喚的背景與底座都依施法者的地形。
- BG.DAT 的空白圖內容相同，但只有 10 筆。編號 0–3、25、48 在 BG.DAT 有背景圖，在 TAI.DAT 是空白圖。

## 工具

`tools/decoders/bg_tai_decoder.py` 的 `--list` 列出兩個檔每一筆的大小與開頭 bytes，`--tai-summary`
統計 TAI.DAT 各筆的大小。它只能把 BG.DAT 解成圖，沒有輸出底座圖的功能。
