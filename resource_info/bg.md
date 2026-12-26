# BG.DAT — 戰鬥演出的背景圖

BG.DAT 存放全螢幕戰鬥演出（物理攻擊、法術、劍技、召喚、AI 使用直線範圍的道具）與轉職演出的背景圖，例如草原、
森林、城牆、雪地、熔岩。檔案大小 624,564 bytes，共 56 筆（編號 0–55）。

## 檔案格式

外層是 LLLLLL archive，格式見 [overview.md](overview.md)。每筆是一張 RLE 4-op 圖（寬、高各一個
u16，之後是指令流），編碼見 [codecs.md](codecs.md)。

| 種類 | 筆數 | 編號 | 內容 |
|---|---|---|---|
| 橫條紋圖 | 3 | 0–2 | 320×100，藍黑相間的橫條紋，三張的條紋位置不同，輪流顯示就像高速移動 |
| 場景圖 | 43 | 其餘編號 | 320×100；例外是 34 為 318×100，36 與 37 為 320×101（最後一列全部透明） |
| 空白圖 | 10 | 11–13、15、20、23、26、39、46、54 | 固定 7 bytes：`0A 00 03 00 C9 C9 C9` |

空白圖寬 10、高 3，全部是透明像素，畫了也看不到任何東西；它與 TAI.DAT 的空白圖內容相同
（見 [tai.md](tai.md)）。

## 選用哪一張

全程式有 16 處載入 BG.DAT，分布在 6 個函式，都經由 `fd2_load_dat_resource`，檔名字串是
`data_fd2_string_resource_filename_bg_dat` @ 0x52381：

| 載入的函式 | 場景圖的載入處 | 場景圖的編號 | 橫條紋圖 0、1、2 的載入處 |
|---|---|---|---|
| `fd2_play_full_combat_cinematic` @ 0x28A6C | 0x28CCC | 攻擊者是敵方時用攻擊者的地形，否則用防守者的地形 | 0x28DBC、0x28DD6、0x28DF0 |
| 同上，雙方分成兩幕時 | 0x28DA2 | 另一方的地形 | 同上 |
| `fd2_play_spell_cast_sequence` @ 0x2A6BD | 0x2A91C | 施法者是敵方時用施法者的地形，否則用目標的地形 | 不載入 |
| `fd2_execute_special_attack_skill` @ 0x276EC | 0x2788B | 施法者的地形 | 0x278FD、0x27917、0x27931 |
| 同上 | 0x278C5 | 目標的地形 | 同上 |
| `fd2_execute_summon_spell_cast` @ 0x27FC9 | 0x28078 | 施法者的地形 | 不載入 |
| `fd2_play_figani_char_intro_animation` @ 0x28784 | 0x28894 | 使用直線範圍道具的單位的地形 | 不載入 |
| `fd2_play_class_promotion_cinematic` @ 0x2A2E8 | 無 | 無 | 0x2A314、0x2A32E、0x2A348 |

表中的「地形」平常是單位所站格子的地形屬性 +2 byte（`cinematic_terrain`，見
[fdshap.md](fdshap.md)），直接當作 BG.DAT 的編號。

**飛行單位**：物理攻擊的雙方、法術的施法者與目標、劍技的目標如果是飛行單位，改用
`data_fd2_chapter_combat_cinematic_default_terrain_table` @ 0x52363 中該章的預設值；預設值是 0 時仍用格子的地形。
第 25、26、27、29、30 章的預設值是 0，其他各章是 3，也就是天空與遠山的圖。劍技的施法者、召喚與使用道具
一律用格子的地形。哪些單位算飛行單位，見 [races.md](../assets/races.md#種族的影響)；
目標有好幾個時怎麼決定，見 [tai.md](tai.md#選用哪一張)。

**片尾對打**：`fd2_play_game_ending_cinematic` 的 20 組對打逐組指定編號，不看格子，依序是
4、3、51、14、25、18、40、53、22、24、28、17、30、31、50、33、34、52、36、47。

各地圖的屬性表都沒有用到 10 筆空白圖，也沒有用到場景圖 3、24、38、45。其中 3 由飛行單位與片尾使用，24 只在片尾
出現，38 與 45 沒有任何地方會載入。空白圖見 [cut_content/battle_assets.md 的 C005](../cut_content/battle_assets.md#c005-十個沒有畫面的戰鬥場景編號)，38 與 45 見 [C004](../cut_content/battle_assets.md#c004-兩個從未出現的戰鬥場景無樹的草原與城門前的木橋)。

## 繪製

背景用 `fd2_rle_blit_sprite` @ 0x4E63D 畫在 320×200 畫面的 (0, 0x32)，也就是從第 50 列開始的橫幅；
畫之前整個畫面先清成顏色 0。施放法術或召喚時，背景會用換色表重畫成別的色調，時機見
[tai.md](tai.md#繪製)。

三張橫條紋圖載入到 `data_fd2_battle_special_cinematic_bg_layers` @ 0x5410B，每畫一格換下一張，用在兩種地方：

- **兩幕之間的捲動**：雙方不在同一個畫面時，畫面從一方橫向捲到另一方，中間經過橫條紋。往左側單位捲用
  `fd2_animate_bg_scroll_right_transition` @ 0x29C90，往右側單位捲用 `fd2_animate_bg_scroll_left_transition` @ 0x29DED。
  物理攻擊只有攻擊者的攻擊姿勢表 `lead_in_scene` 不為 0 時才分成兩幕（見 [figani.md](figani.md)），否則不載入
  橫條紋圖與另一方的背景。劍技對每個目標各捲動一次；淒煌斬例外，從頭到尾都用目標的背景，不捲動。
- **轉職演出的背景**：`fd2_play_class_promotion_cinematic` 與它呼叫的 `fd2_cycle_sprite_anim_with_bg_frames` @ 0x2A5D0
  在角色後方輪流顯示三張圖。

## 工具

`tools/decoders/bg_tai_decoder.py` 的 `--list` 列出 BG.DAT 與 TAI.DAT 每一筆的大小與開頭 bytes，
`--decode-bg N` 把 BG.DAT 第 N 筆解成 PGM 圖檔（以顏色編號當灰階，沒有套用調色盤）。
