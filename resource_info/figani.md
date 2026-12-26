# FIGANI.DAT — 單位的全身姿勢動畫

戰鬥特寫、法術、劍技、召喚、轉職與結局等全螢幕演出中，單位的全身動畫都放在這個檔。
檔案大小 15,279,582 bytes，共 408 筆（0..407）。

95 初版的 FIGANI.DAT 有 4 筆內容不同，見 [version_diff.md](version_diff.md)。

## 檔案格式

外層是 LLLLLL 格式，見 [overview.md](overview.md)。每一筆是一張「姿勢表」：檔頭與位移表之後，
接著一個個姿勢，每個姿勢是一張 RLE 圖。姿勢表直接從自己的檔頭開始，沒有 `ANI.DAT` 每筆開頭的那種
AFM 工具檔頭（見 [ani.md](ani.md)）。

## 筆號公式

```
筆號 = form_id × 3 + 組內位置
```

`form_id` 是 `runtime_char` 的形態編號（+0x07），與 DATO.DAT 的頭像使用同一套編號；
408 筆正好是 136 個形態，DATO.DAT 也是 136 筆。
組內位置是 `src/include/anim.h` 的 `enum figani_sheet_slot`：

| 組內位置 | 常數 | 用途 |
|---|---|---|
| 0 | `FIGANI_SHEET_IDLE` | 待機姿勢表：登場滑入、戰鬥特寫的防守方、法術與劍技的目標、轉職演出、結局 |
| 1 | `FIGANI_SHEET_ATTACK` | 攻擊姿勢表：戰鬥特寫的攻擊方與反擊方、召喚的施法者、電腦操作的單位使用直線範圍道具、結局 |
| 2 | `FIGANI_SHEET_CAST` | 施法姿勢表：法術與劍技的施法者 |

很多形態沒有施法姿勢表，那一筆是 3 bytes 的空資源 `00 00 0A`。法術演出
（`fd2_play_spell_cast_sequence @ 0x2A6BD`）載入後發現開頭 16 bit 是 0，就改載入攻擊姿勢表；
劍技（`fd2_execute_special_attack_skill @ 0x276EC`）不做這項檢查。

## 內容統計

| 組內位置 | 有內容 | 空資源 | 有內容者的大小（bytes） | 平均大小（bytes） | 姿勢數 |
|---|---|---|---|---|---|
| 待機 | 125 | 11 | 1,025..59,313 | 23,437 | 1..4 |
| 攻擊 | 122 | 14 | 2,942..247,131 | 90,241 | 4..35 |
| 施法 | 17 | 119 | 28,595..163,120 | 78,739 | 4..19 |
| 合計 | 264 | 144 | | | |

- 沒有待機姿勢表的形態：0x30、0x39、0x42、0x43、0x4A、0x4B、0x80..0x84。
  這些形態也沒有攻擊姿勢表；0x85..0x87 只有待機姿勢表。
- 有施法姿勢表的形態：0x12、0x13、0x19、0x20、0x22、0x32、0x5A..0x5C、0x68、0x69、0x6B、0x6E、
  0x7C..0x7F。

## 姿勢表檔頭

`src/include/anim.h` 的 `anim_sheet`。前 8 bytes 是檔頭，接著是位移表：

| 位移 | 型別 | 欄位 | 意義 |
|---|---|---|---|
| +0x00 | u8 | `frame_count` | 姿勢總數；循環播放時播到這裡就回到姿勢 0 |
| +0x01 | u8 | `lead_in_scene` | 非 0 時，戰鬥特寫先把第一段當成獨立的一幕播完，再捲動到對手那一側播其餘姿勢；0 時從頭到尾一次播完，不看 `first_part_frame_count` |
| +0x02 | u8 | `first_part_frame_count` | 第一段的姿勢數；其餘到 `frame_count` 為止是第二段 |
| +0x03 | u8 | `reserved_03` | 程式不讀；檔案中只有第 13 筆是 3，其餘都是 0 |
| +0x04 | u8 | `sfx_bank_id` | 音效庫編號，從 1 起算，0 表示沒有 |
| +0x05 | u8 × 3 | `reserved_05` | 程式不讀，檔案中都是 0 |
| +0x08 | i32 × `frame_count` | `frame_offsets` | 每個姿勢的位置，從姿勢表開頭起算 |

第一段與第二段的播放方式：

- `fd2_play_figani_animation_loop @ 0x2B659`（法術、劍技、召喚共用）只播施法者姿勢表的第一段。
- 劍技接著對每個目標各播一次第二段。
- 法術演出在第一段之後，開場、命中與收尾段都停在整張表的最後一個姿勢，咒殺術則不畫施法者。
- 第 30 章結局只播攻擊姿勢表的第一段。

檔案中的實際值：

- 264 張有內容的姿勢表中，246 張的 `first_part_frame_count` 等於 `frame_count`，也就是沒有第二段。
- `lead_in_scene` 只有 0 與 1。等於 1 的有 15 張，全部有第二段：攻擊姿勢表 12 張（第 25、40、70、121、
  136、175、190、217、262、265、268、343 筆），施法姿勢表 3 張（第 56、98、104 筆）。
  程式只讀攻擊姿勢表的這個欄位。
- 其餘 3 張的 `lead_in_scene` 是 0，兩個數目卻不同：第 59 筆是 19 個姿勢、第一段 7 個；第 292 筆是
  8 個姿勢、第一段 4 個；第 355 筆是 10 個姿勢，第一段卻寫 18 個，超過總數。
- `sfx_bank_id`：待機姿勢表都是 0，攻擊姿勢表是 1..6，施法姿勢表是 0、1、2、3、6。

`fd2_load_figani_sfx_bank @ 0x2BC9A` 把 `sfx_bank_id` 1..6 換成 FDOTHER.DAT 的第 0x30..0x35 筆並載入，
對照表與各音效庫的內容見 [fdother.md](fdother.md)。

## 姿勢資料塊

`frame_offsets` 指到的位置是 9 bytes 的 `anim_frame`，之後就是 RLE 圖：

| 位移 | 型別 | 欄位 | 意義 |
|---|---|---|---|
| +0x00 | u16 | `draw_x` | 圖畫到畫面時的 x 位移（像素） |
| +0x02 | u16 | `draw_y` | 圖畫到畫面時的 y 位移（列） |
| +0x04 | u8 | `kind` | 1 是觸發效果的姿勢，0 是一般姿勢；檔案中只有這兩個值 |
| +0x05 | u8 | `sfx_index` | 這個姿勢開始時播放的音效，是音效庫中的索引；0 表示不播 |
| +0x06 | u8 | `hold_count` | 姿勢停留的長度，單位是 BIOS tick |
| +0x07 | u8 | `flags` | bit 0 決定戰鬥特寫中攻防雙方的繪製先後 |
| +0x08 | u8 | `reserved_08` | 程式不讀，檔案中都是 0 |
| +0x09 | | | RLE 圖，寬與高在它自己的開頭，格式見 [codecs.md](codecs.md) |

`fd2_blit_indexed_sprite @ 0x2935B` 依 `frame_offsets`、`draw_x`、`draw_y` 把一個姿勢畫出來。

`kind` 的效果依演出而不同：

- 戰鬥特寫（`fd2_execute_combat_hit_cinematic @ 0x2939D`）：每個 `kind` 不是 0 的姿勢算一次命中，
  傷害平均分到各次命中扣除；沒有落空時對手會震動並閃成剪影。播到最後一次命中的姿勢時，中毒與暴擊會閃
  調色盤第 0 色，這一項只在 `kind` 等於 1 時發生。
- `fd2_play_figani_animation_loop`：扣除施法者的 MP。攻擊法術（編號小於 0x0A）與召喚（0x20 以上）
  另外閃光並播放該法術的音效。
- 劍技的第二段：扣除目標的 HP，目標震動並閃成剪影。

`sfx_index` 在戰鬥特寫、電腦操作的單位使用道具的演出與劍技的第二段都會播放；戰鬥特寫的命中姿勢落空時，改播音效庫的
第 0 個音效。`fd2_play_figani_animation_loop` 只在破龍擊（0x18）、淒煌斬（0x1C）、熾炎刀（0x1D）與
音速刃（0x1E）時播放，其他法術與召喚不播。

`flags` 的 bit 0 只有戰鬥特寫會讀。攻擊方是敵軍時，1 表示攻擊方畫在防守方之後（蓋在上面），0 表示先畫；
攻擊方不是敵軍時相反。

第 0 筆（形態 0 的待機姿勢表）的開頭：

```
04           frame_count = 4
00           lead_in_scene = 0
04           first_part_frame_count = 4
00           reserved_03
00           sfx_bank_id = 0
00 00 00     reserved_05
18 00 00 00  frame_offsets[0] = 0x18
91 14 00 00  frame_offsets[1] = 0x1491
0D 29 00 00  frame_offsets[2] = 0x290D
A0 3D 00 00  frame_offsets[3] = 0x3DA0

姿勢 0（+0x18）：
A7 00        draw_x = 167
4B 00        draw_y = 75
00           kind = 0
00           sfx_index = 0
02           hold_count = 2
00           flags = 0
00           reserved_08
67 00 75 00  RLE 圖的寬 103、高 117
```

## 載入 FIGANI.DAT 的函式

全程式只有下面 7 個函式載入這個檔，都經過 `fd2_load_dat_resource @ 0x111BA`：

| 函式 | 位址 | 載入的姿勢表 |
|---|---|---|
| `fd2_execute_special_attack_skill` | 0x276EC | 施法者的待機與施法，每個目標的待機 |
| `fd2_execute_summon_spell_cast` | 0x27FC9 | 施法者的待機與攻擊 |
| `fd2_play_figani_char_intro_animation` | 0x28784 | 使用道具的單位的待機與攻擊（只有電腦操作的單位使用直線範圍道具時） |
| `fd2_play_full_combat_cinematic` | 0x28A6C | 雙方的待機、攻擊方的攻擊；防守方能反擊或在劇情演出模式時，再載入防守方的攻擊 |
| `fd2_play_class_promotion_cinematic` | 0x2A2E8 | 轉職前與轉職後兩個形態的待機 |
| `fd2_play_spell_cast_sequence` | 0x2A6BD | 施法者的待機與施法（施法是空資源時改用攻擊），每個目標的待機 |
| `fd2_play_final_chapter_30_ending` | 0x2C405 | 每位隊員的攻擊與待機 |

法術在戰場地圖上的命中動畫（`fd2_animate_spell_impact_per_target`）不使用 FIGANI.DAT，
見 [anim.md](../program_info/anim.md)。
