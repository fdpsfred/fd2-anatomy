# FDICON.B24 — 24×24 地圖小圖

戰場地圖、城鎮畫面與隊伍清單上的角色與單位小圖。檔案大小 624,010 bytes（0x9858A），
內含 1680 張 24×24 的圖。遊戲隨附的 11 個 `.DAT` 資源檔都是 LLLLLL 封存檔
（見 [`overview.md`](overview.md)），這個檔不是，有自己的檔頭。

## 檔案格式

```
+0x0000  u16 LE          圖的寬度 = 24
+0x0002  u16 LE          圖的高度 = 24
+0x0004  u16 LE          圖的張數 = 1680
+0x0006  u32 LE × 1681   每張圖在檔案中的位移；最後一項是檔案大小
+0x1A4A  ...             1680 張圖的像素資料，依序緊接
```

位移嚴格遞增，第一張圖的位移是 0x1A4A。每張圖佔 24 到 509 bytes。

像素是 8-bit 的調色盤索引，不是 24-bit 色彩。編碼是沒有寬高檔頭的 24×24 RLE 4-op，
見 [`codecs.md`](codecs.md) 的「24×24 圖塊」。遊戲以 `src/gfx/blittile.c` 的 `fd2_tile_blit_24x24_*`
函式畫這些圖。

## 圖的編號

1680 張圖分成 140 個形態，每個形態 12 張，是四個方向各三格：

```
圖的編號 = form_id × 12 + 方向 × 3 + 格
```

- `form_id`：0 到 139，即 `runtime_char.form_id`。0x00–0x1F 是角色的基本形態，0x20–0x43 是轉職後的形態，
  0x44–0x87 是其他單位，包含只有對話頭像的說話者。0x88–0x8B 沒有對應的角色或單位，圖也是空白的。
- 方向：0 下、1 左、2 上、3 右。
- 格：0 到 2。動畫的節拍是 0 到 3，一般依 0、1、2、1 的順序顯示。法術與狀態效果的三個動畫函式
  （`fd2_animate_status_effect_overlay_flicker`、`fd2_animate_spell_overlay_blink`、
  `fd2_composite_chars_with_spell_effect_overlay`）在節拍 3 改畫第 2 格，而且一律畫朝下的圖；
  播放期間節拍不前進，所以整段動畫停在同一格。

有些形態缺圖，缺的圖是整張透明的：

| 形態 | 缺的圖 |
|------|--------|
| 0x27、0x39、0x68、0x69、0x79、0x7F、0x80–0x84、0x88–0x8B | 12 張全部 |
| 0x30、0x42、0x43、0x4A、0x4B | 左、上、右三個方向，只有朝下的三張有內容 |

其中 0x68 火龍、0x69 雷龍、0x79 沼澤怪物、0x7F 暗黑龍在 FDFIELD.DAT 有出場紀錄，但它們的地圖小圖是空白的。

## 載入

`fd2_load_map_sprites_to_cache @ 0x11019`（`src/rsrc/rsrc.c`）每次載入一個形態的 12 張圖。
它略過 6 bytes 的檔頭，讀入 0x1A40 bytes 的位移表（1680 項，不含最後一項），
取出這個形態的 12 個位移與下一個形態的第一個位移，兩端相減就是 12 張圖的總長度。
檔案中最後一個形態（0x8B）的下一個位移沒有讀進來，會取到緩衝區外的值，但沒有角色或單位使用這個形態。
檔頭的寬、高與張數都不使用，尺寸與張數寫死在程式裡。

圖載入到記憶體中的地圖小圖快取 `data_fd2_map_sprite_cache`，已在快取中的形態不重複載入。
快取的佈局與管理見 [`program_info/rsrc.md`](../program_info/rsrc.md)，快取的暫存檔見 [`fd2_tmp.md`](fd2_tmp.md)。

遊戲不經 `fd2_load_dat_resource`，而是在下列八個函式中直接以 `fopen` 開檔，載入需要的形態後關檔。
除了 `fd2_place_spawn_group_and_dump_tmp` 是把新單位的形態加進現有的快取以外，其他七個都先釋放舊快取再重建。

| 函式 | 時機 | 載入的形態 |
|------|------|------|
| `fd2_load_chapter_battle_data @ 0x1088D` | 章節的戰場初始化 | 上場的隊員 |
| `fd2_place_spawn_group_and_dump_tmp @ 0x10B4E` | 出場群組進場 | 這一群組的單位 |
| `fd2_load_save_and_init_engine @ 0x10010` | 讀取戰場存檔 | 戰場上的全部單位 |
| `fd2_chapter_transition_menu @ 0x2CAD7` | 進入城鎮選單或出戰準備之前 | 全部隊員 |
| `fd2_load_state_from_selected_slot @ 0x301F4` | 在城鎮的酒店讀取存檔 | 全部隊員 |
| `fd2_run_class_promotion_menu_main @ 0x31385` | 隊員轉職之後 | 全部隊員 |
| `fd2_run_recruitment_or_branch_screen @ 0x318AD` | 確認出戰名單之後 | 全部隊員 |
| `fd2_pin_required_char_to_party_slot1 @ 0x321C8` | 把必須上場的角色排到隊伍的第二位之後 | 全部隊員 |

## 工具

- `tools/decoders/fdicon_decoder.py`：列出檔頭與大小統計，把指定編號的圖解成灰階圖。
- `tools/media_convert/convert.py`：把一張圖轉成彩色 PNG，例如
  `python tools/media_convert/convert.py FDICON.B24 0 3` 是形態 0 朝左的第一格。
