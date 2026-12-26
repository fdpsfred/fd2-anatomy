# FDOTHER.DAT — 介面圖、背景、演出、音效庫與調色盤

其他資源檔不收的東西都放在這裡：介面圖、戰場背景、片頭與結局的圖、法術演出的圖、音效庫、中文字模與調色盤。
檔案大小 3,382,481 bytes，是第三大的資源檔（次於 FIGANI.DAT 與 FDSHAP.DAT），共 103 筆（0x00..0x66）。
其中 29 筆自己又是一個 LLLLLL 檔，裡面合計 176 項。

## 檔案格式

外層是 LLLLLL 格式，見 [overview.md](overview.md)。各筆的內容有下列幾種，程式不檢查種類，由使用它的函式決定怎麼讀：

| 種類 | 筆數 | 佈局 |
|---|---|---|
| 子封存檔 | 29 | 與外層相同的 LLLLLL 格式，位移從這一筆的開頭起算 |
| LMI1 | 7 | `LMI1` 4 bytes、u16 項數、從 +6 起的 u32 位移表；位移表比項數多一個，最後一個是這一筆的大小 |
| 動畫 | 28 | `anim_sheet`：第一個 byte 是格數，+8 起是 i32 位移表；每一格是 9 bytes 的 `anim_frame` 加一張圖，見 [figani.md](figani.md) |
| 單張圖 | 28 | 寬、高（各 u16），接著是像素 |
| 24×24 圖塊 | 2 | u16 寬、u16 高、u16 項數，從 +6 起的 u32 位移表 |
| 圖集 | 1 | 0x02：沒有檔頭，開頭就是 78 個 u32 位移 |
| 字模 | 1 | 0x04：沒有檔頭，每字 32 bytes |
| 調色盤 | 7 | 768 bytes，256 色，每色是紅、綠、藍各 1 byte，值 0..63 |

子封存檔與 LMI1 的位移表都從 +6 開始，所以取一張圖或一個取樣的函式可以共用。
`anim_sheet` 有一部分欄位只用在 FIGANI.DAT，這個檔的 28 筆動畫裡都沒有用到：第一段格數等於格數，其餘檔頭欄位是 0。

### 圖的編碼

編碼的內容見 [codecs.md](codecs.md)。

| 圖 | 編碼 |
|---|---|
| 動畫、標題選單 0x07 | RLE 4-op |
| 單張圖 | RLE 4-op，除了 0x0A 是 dialog-pixel，0x0F 與 0x37 是 raw |
| 0x01、0x60 | RLE 4-op 的 24×24 圖塊 |
| 0x02 | raw |
| 0x06、0x09 | dialog-pixel，除了 0x06 的第 0x7D 項是 raw |
| 0x05、城鎮設施的圖集（0x0C、0x0D、0x0E、0x1D、0x3F） | 三種混用 |

每張圖用哪一張調色盤見 [`tools/media_convert/rules.md`](../tools/media_convert/rules.md)。

## 全部 103 筆

`main @ 0x25BF4` 在啟動時載入的 7 筆整個執行期間都留在記憶體，其他的要用時才載入。

| 編號 | 大小 | 內容 | 用途 | 載入函式 |
|---|---|---|---|---|
| 0x00 | 768 | 調色盤 | 地圖、選單、戰鬥與結局的基本調色盤；也用於片頭插入的部分動畫 | `fd2_main_menu_dispatcher`、`fd2_load_save_and_init_engine`、`fd2_load_and_fade_in_cinematic_image` |
| 0x01 | 2235 | 24×24 圖塊，20 項 | 戰場游標與範圍框 | `main` |
| 0x02 | 37680 | 圖集，78 項 | 十字選單、是／否與遊戲設定的選項圖示 | `main` |
| 0x03 | 5990 | LMI1，23 項 | 換色表 | `main` |
| 0x04 | 58368 | 字模，1824 字 | 中文字模 | `main` |
| 0x05 | 44181 | LMI1，138 項 | 對話框的框線、狀態面板、數字、陣亡動畫、回合橫幅等介面圖 | `main` |
| 0x06 | 33415 | LMI1，230 項 | 地圖上的攻擊與法術命中圖、傳送門、交戰雙方的 HP 面板 | `main` |
| 0x07 | 23377 | 子封存檔，7 項 | 標題畫面與主選單的選項 | `fd2_title_attract_and_main_menu` |
| 0x08 | 768 | 調色盤 | 標題主選單的調色盤 | `fd2_title_attract_and_main_menu` |
| 0x09 | 3999 | LMI1，12 項 | 單位登場的閃光 | `fd2_animate_party_addition_with_appear_effect` |
| 0x0A | 274 | 單張圖，62×26 | 城鎮畫面右下角的招牌面板 | `fd2_chapter_transition_menu` |
| 0x0B | 53587 | 單張圖，320×200 | 城鎮全景圖，類別 0 | `fd2_chapter_transition_menu` |
| 0x0C | 51759 | 子封存檔，28 項 | 武器店的背景與選單圖 | `fd2_run_town_shop_menu` |
| 0x0D | 53210 | LMI1，28 項 | 酒店的背景與選單圖；存檔、讀檔畫面也用它的清單面板 | `fd2_run_town_tavern_menu`、`fd2_chapter_transition_menu`、`fd2_main_menu_dispatcher` |
| 0x0E | 51157 | LMI1，32 項 | 教會的背景與選單圖 | `fd2_run_town_church_menu` |
| 0x0F | 64004 | 單張圖，320×200 | 第 10、25、26 章的戰場背景 | `fd2_load_chapter_background_layers` |
| 0x10 | 1950 | 單張圖，462×113 | 第 18 章戰場背景的上半 | `fd2_load_chapter_background_layers` |
| 0x11 | 34664 | 單張圖，462×113 | 第 18 章戰場背景的下半 | `fd2_load_chapter_background_layers` |
| 0x12 | 9466 | 動畫，16 格 | 火炎術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x13 | 15998 | 動畫，30 格 | 烈炎術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x14 | 9565 | 動畫，16 格 | 火炎術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x15 | 18376 | 動畫，30 格 | 烈炎術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x16 | 8866 | 動畫，14 格 | 電擊術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x17 | 9904 | 動畫，14 格 | 電擊術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x18 | 15344 | 動畫，12 格 | 落雷術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x19 | 16882 | 動畫，12 格 | 落雷術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x1A | 121579 | 動畫，18 格 | 炎龍術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x1B | 168844 | 動畫，18 格 | 炎龍術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x1C | 38751 | 動畫，32 格 | 聖光彈的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x1D | 48030 | LMI1，24 項 | 道具店的背景與選單圖 | `fd2_run_town_shop_menu` |
| 0x1E | 38238 | 動畫，32 格 | 聖光彈的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x1F | 31771 | 子封存檔，13 項 | 共用音效庫 | `main` |
| 0x20 | 12485 | 動畫，10 格 | 轟雷術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x21 | 14113 | 動畫，10 格 | 轟雷術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x22 | 102345 | 動畫，101 格 | 第 21 章取得天空之鑰的演出 | `fd2_play_chapter_21_hidden_stage_unlock_cinematic` |
| 0x23 | 1936 | 單張圖，408×138 | 第 22 章戰場背景的上半 | `fd2_load_chapter_background_layers` |
| 0x24 | 31008 | 單張圖，408×138 | 第 22 章戰場背景的下半 | `fd2_load_chapter_background_layers` |
| 0x25 | 9181 | 動畫，5 格 | 神雷術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x26 | 11079 | 動畫，5 格 | 神雷術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x27 | 48466 | 動畫，33 格 | 天火術的效果圖，施法者不是敵方 | `fd2_play_spell_cast_sequence` |
| 0x28 | 1796 | 單張圖，408×128 | 第 23 章戰場背景的上半 | `fd2_load_chapter_background_layers` |
| 0x29 | 30868 | 單張圖，408×128 | 第 23 章戰場背景的下半 | `fd2_load_chapter_background_layers` |
| 0x2A | 59412 | 單張圖，312×192 | 第 24 章的戰場背景 | `fd2_load_chapter_background_layers` |
| 0x2B | 57305 | 動畫，33 格 | 天火術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x2C | 227904 | 動畫，31 格 | 咒殺術的效果圖，施法者是敵方 | `fd2_play_spell_cast_sequence` |
| 0x2D | 2073 | 動畫，59 格 | 第 26 章渥德加入的演出 | `fd2_chapter_event_handler_3d__ch26_ward_recruit` |
| 0x2E | 16482 | 單張圖，462×122 | 第 28 章戰場背景的上半 | `fd2_load_chapter_background_layers` |
| 0x2F | 17927 | 單張圖，462×122 | 第 28 章戰場背景的下半 | `fd2_load_chapter_background_layers` |
| 0x30 | 24183 | 子封存檔，6 項 | FIGANI.DAT 姿勢動畫的音效庫 1 | `fd2_load_figani_sfx_bank` |
| 0x31 | 27871 | 子封存檔，7 項 | FIGANI.DAT 姿勢動畫的音效庫 2 | `fd2_load_figani_sfx_bank` |
| 0x32 | 31429 | 子封存檔，5 項 | FIGANI.DAT 姿勢動畫的音效庫 3 | `fd2_load_figani_sfx_bank` |
| 0x33 | 28106 | 子封存檔，5 項 | FIGANI.DAT 姿勢動畫的音效庫 4 | `fd2_load_figani_sfx_bank` |
| 0x34 | 26164 | 子封存檔，6 項 | FIGANI.DAT 姿勢動畫的音效庫 5 | `fd2_load_figani_sfx_bank` |
| 0x35 | 19394 | 子封存檔，4 項 | FIGANI.DAT 姿勢動畫的音效庫 6 | `fd2_load_figani_sfx_bank` |
| 0x36 | 263655 | 動畫，111 格 | 結局演出的動畫圖 | `fd2_play_game_ending_cinematic` |
| 0x37 | 64004 | 單張圖，320×200 | 第 29、30 章的戰場背景 | `fd2_load_chapter_background_layers` |
| 0x38 | 13609 | 單張圖，320×200 | 結局逐一介紹隊員時的背景 | `fd2_play_final_chapter_30_ending` |
| 0x39 | 768 | 調色盤 | 製作人員名單的調色盤 | `fd2_play_game_ending_cinematic` |
| 0x3A | 45921 | 動畫，20 格 | 製作人員名單，每格一項職務 | `fd2_play_game_ending_cinematic` |
| 0x3B | 3278 | 單張圖，320×200 | 結局最後的「THE END」 | `fd2_play_game_ending_cinematic` |
| 0x3C | 2849 | 單張圖，320×200 | 製作人員名單開頭的「STAFF」 | `fd2_play_game_ending_cinematic` |
| 0x3D | 54727 | 單張圖，320×200 | 城鎮全景圖，類別 1 | `fd2_chapter_transition_menu` |
| 0x3E | 43434 | 單張圖，320×200 | 城鎮全景圖，類別 2 | `fd2_chapter_transition_menu` |
| 0x3F | 60972 | 子封存檔，30 項 | 神秘商店的背景與選單圖 | `fd2_run_town_shop_menu` |
| 0x40 | 18791 | 子封存檔，6 項 | 快速模式的攻擊命中音效庫 | `fd2_maybe_load_speed_mode_sfx_bank` |
| 0x41 | 118996 | 動畫，5 格 | 熾天使的召喚動畫 | `fd2_execute_summon_spell_cast` |
| 0x42 | 18460 | 動畫，14 格 | 風妖精的召喚動畫 | `fd2_execute_summon_spell_cast` |
| 0x43 | 20245 | 動畫，9 格 | 破壞神的召喚動畫 | `fd2_execute_summon_spell_cast` |
| 0x44 | 97950 | 動畫，9 格 | 暗邪鬼的召喚動畫 | `fd2_execute_summon_spell_cast` |
| 0x45 | 10482 | 單張圖，320×147 | 片頭捲動畫面，由上往下第 1 段 | `fd2_title_attract_and_main_menu` |
| 0x46 | 11095 | 單張圖，320×147 | 片頭捲動畫面，由上往下第 2 段 | `fd2_title_attract_and_main_menu` |
| 0x47 | 7308 | 單張圖，320×147 | 片頭捲動畫面，由上往下第 3 段 | `fd2_title_attract_and_main_menu` |
| 0x48 | 10915 | 單張圖，320×147 | 片頭捲動畫面，由上往下第 4 段 | `fd2_title_attract_and_main_menu` |
| 0x49 | 10930 | 單張圖，320×147 | 片頭捲動畫面，由上往下第 5 段 | `fd2_title_attract_and_main_menu` |
| 0x4A | 6585 | 單張圖，320×200 | 片頭的公司標誌 | `fd2_title_attract_and_main_menu` |
| 0x4B | 37776 | 單張圖，320×200 | 片頭捲動快結束時插入的圖 | `fd2_display_cinematic_image_with_fade` |
| 0x4C | 768 | 調色盤 | 公司標誌與 0x4B 的調色盤 | `fd2_title_attract_and_main_menu`、`fd2_display_cinematic_image_with_fade` |
| 0x4D | 52031 | 子封存檔，4 項 | 片頭與標題的音效庫 | `fd2_title_attract_and_main_menu` |
| 0x4E | 6492 | 子封存檔，1 項 | ANI.DAT 編號 1（標題出現的動畫）的音效庫 | `fd2_play_ani_file_animation_sequence` |
| 0x4F | 6801 | 動畫，2 格 | 遊戲結束畫面：倒地的人物與「GAME OVER」 | `fd2_play_game_over_sequence` |
| 0x50 | 116165 | 子封存檔，16 項 | 地圖上的法術動畫音效庫 | `fd2_load_spell_sfx_bank` |
| 0x51 | 18710 | 子封存檔，2 項 | 傳送動畫的音效庫 | `fd2_animate_warp_teleport_char` |
| 0x52 | 20003 | 子封存檔，2 項 | 火炎術、烈炎術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x53 | 33848 | 子封存檔，4 項 | 炎龍術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x54 | 24389 | 子封存檔，3 項 | 天火術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x55 | 13959 | 子封存檔，2 項 | 電擊術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x56 | 11670 | 子封存檔，2 項 | 落雷術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x57 | 20143 | 子封存檔，4 項 | 轟雷術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x58 | 14953 | 子封存檔，2 項 | 第 25 章開場的地震音效，也是神雷術的音效庫 | `fd2_chapter_25_init`、`fd2_play_spell_cast_sequence` |
| 0x59 | 15308 | 子封存檔，3 項 | 聖光彈的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x5A | 26591 | 子封存檔，3 項 | 咒殺術的音效庫 | `fd2_play_spell_cast_sequence` |
| 0x5B | 33581 | 子封存檔，3 項 | 熾天使的召喚音效庫 | `fd2_execute_summon_spell_cast` |
| 0x5C | 20247 | 子封存檔，2 項 | 風妖精的召喚音效庫 | `fd2_execute_summon_spell_cast` |
| 0x5D | 20247 | 子封存檔，2 項 | 破壞神的召喚音效庫 | `fd2_execute_summon_spell_cast` |
| 0x5E | 33581 | 子封存檔，3 項 | 暗邪鬼的召喚音效庫 | `fd2_execute_summon_spell_cast` |
| 0x5F | 10458 | 子封存檔，1 項 | 單位登場的音效庫 | `fd2_animate_party_addition_with_appear_effect` |
| 0x60 | 24156 | 24×24 圖塊，84 項 | 沒有使用，見「沒有使用的內容」 | — |
| 0x61 | 39358 | 單張圖，320×200 | 沒有使用，見「沒有使用的內容」 | — |
| 0x62 | 3273 | 單張圖，155×30 | 沒有使用，見「沒有使用的內容」 | — |
| 0x63 | 768 | 調色盤 | 片頭動畫與 0x64 的調色盤 | `fd2_title_attract_and_main_menu`、`fd2_load_and_fade_in_cinematic_image`、`fd2_display_cinematic_image_with_fade` |
| 0x64 | 15746 | 單張圖，320×200 | 片頭捲動開始不久插入的圖 | `fd2_display_cinematic_image_with_fade` |
| 0x65 | 768 | 調色盤 | 片頭捲動畫面的調色盤 | `fd2_title_attract_and_main_menu`、`fd2_display_cinematic_image_with_fade` |
| 0x66 | 768 | 調色盤 | 片頭捲動畫面閃光時的調色盤 | `fd2_title_attract_and_main_menu` |

- 0x5B 與 0x5E、0x5C 與 0x5D 的內容完全相同。
- 0x07 與 TITLE.DAT 整個檔的內容完全相同，見 [title.md](title.md)。
- 95 初版與 98 合輯版只有 0x04 不同，見 [version_diff.md](version_diff.md)。

## 啟動時載入的資源

| 編號 | 存放位置 |
|---|---|
| 0x01 | `data_fd2_cursor_highlight_sprite_sheet_ptr @ 0x53A4D` |
| 0x02 | `data_fd2_menu_dialog_box_sprite_sheet_ptr @ 0x53A89` |
| 0x03 | `data_fd2_graphics_palette_remap_tables_base @ 0x53A6D` |
| 0x04 | `data_fd2_chinese_font_sheet @ 0x53A75` |
| 0x05 | `data_fd2_ui_anim_sprite_sheet_ptr @ 0x53A81` |
| 0x06 | `data_fd2_resource_effect_sheet_ptr @ 0x53AD1` |
| 0x1F | `data_fd2_audio_fdother_sfx_bank_buf_ptr @ 0x53EEC` |

- 0x02 每個選項有 3 張圖：平常、選取時閃爍的另一格、不能選。
- 0x03 是 23 張換色表，每張 256 bytes，把一個顏色編號換成另一個。以基本調色盤來看，第 0x00..0x0A 張往白色調亮，
  第 0x0B..0x0E 張偏紅，第 0x0F..0x12 張偏藍，都是第一張最強；第 0x13..0x16 張與第 0x04、0x06、0x08、0x0A 張相同。
- 0x04 是 1824 個 16×16 的 1bpp 字模，編碼與畫法見 [chinese_glyph_encoding.md](chinese_glyph_encoding.md)。
- 0x05 包含飄動的傷害與回復數字，不在 0x06。
- 0x1F 的 13 個取樣各在什麼時候播放，見 `src/include/audio.h` 的 `enum common_sfx`。

## 城鎮

城鎮全景圖的編號由 `fd2_chapter_transition_menu @ 0x2CAD7` 的區域陣列 `town_picture_resource`（初值在 0x526D7）
以該章城鎮資料的類別 0..2 查出，類別見 [chapter_town_metadata.md](../assets/tables/chapter_town_metadata.md)。

五個城鎮設施的圖集編排相同，前 0x17 項的尺寸也都相同，只有背景與選項的圖案隨設施改變：

| 項 | 內容 |
|---|---|
| 0x00 | 320×200 的全螢幕背景 |
| 0x01 | 金錢框 |
| 0x02 | 直排的數字，金額增減時用來捲動金錢框的數字 |
| 0x03..0x0A | 四個選項，每個 2 張：平常、選取 |
| 0x0B..0x0E | 清單的向上箭頭 2 張、向下箭頭 2 張 |
| 0x0F | 價格前的 `$` 符號 |
| 0x10 | 清單的面板 |
| 0x11 | 清單不能再捲動時蓋在箭頭位置的底色 |
| 0x12..0x16 | AP、DP、HIT、EV 的標籤與向右箭頭 |
| 0x17 起 | 交易或服務完成時的動畫：武器店 5 張、道具店 1 張、教會 9 張、神秘商店 7 張 |

酒店的 0x0D 也有第 0x17..0x1B 項，畫的是武器店老闆的眼睛，像素與 0x0C 的同編號各項相同。
播放這段動畫的 `fd2_animate_shop_transaction_feedback @ 0x2F4C6` 不處理酒店，所以這 5 張圖不會出現，屬於殘留內容。

## 戰場背景

只有下列章節在地圖後面另外畫一張背景，由 `fd2_load_chapter_background_layers @ 0x10652` 依章節載入；其他章節不載入任何背景。

| 章 | 編號 | 背景大小 | 內容 |
|---|---|---|---|
| 10、25、26 | 0x0F | 320×200 | 火焰，畫面會波動 |
| 18 | 0x10 與 0x11 | 462×226 | 天空與遠山 |
| 22 | 0x23 與 0x24 | 408×276 | 天空與遠山 |
| 23 | 0x28 與 0x29 | 408×256 | 天空與遠山 |
| 24 | 0x2A | 312×192 | 重複的森林圖樣，沒有文字，往下捲動 |
| 28 | 0x2E 與 0x2F | 462×244 | 雲 |
| 29、30 | 0x37 | 320×200 | 藍色的雲霧，畫面會波動 |

兩個編號的，前一筆是上半、後一筆是下半，載入時上下接成一張。

## 法術

`fd2_play_spell_cast_sequence @ 0x2A6BD` 以法術編號查三個區域陣列，決定載入哪一筆。施法者是不是敵方，效果圖不同：

| 法術編號 | 法術 | 音效庫 | 施法者不是敵方 | 施法者是敵方 |
|---|---|---|---|---|
| 0x00 | 火炎術 | 0x52 | 0x12 | 0x14 |
| 0x01 | 烈炎術 | 0x52 | 0x13 | 0x15 |
| 0x02 | 炎龍術 | 0x53 | 0x1A | 0x1B |
| 0x03 | 天火術 | 0x54 | 0x27 | 0x2B |
| 0x04 | 電擊術 | 0x55 | 0x16 | 0x17 |
| 0x05 | 落雷術 | 0x56 | 0x18 | 0x19 |
| 0x06 | 轟雷術 | 0x57 | 0x20 | 0x21 |
| 0x07 | 神雷術 | 0x58 | 0x25 | 0x26 |
| 0x08 | 聖光彈 | 0x59 | 0x1C | 0x1E |
| 0x09 | 咒殺術 | 0x5A | — | 0x2C |

三個陣列在 `src/anim/anispell.c` 是 `sfx_banks`、`player_side_sprites`、`enemy_sprites`，初值在 0x525CC、0x525B9、0x525C2。
`player_side_sprites` 只有 9 項，沒有咒殺術的。

召喚法術由 `fd2_execute_summon_spell_cast @ 0x27FC9` 載入。動畫是法術編號加 0x21，音效庫查區域陣列 `sfx_bank_index`（初值在 0x5255B）：

| 法術編號 | 召喚 | 動畫 | 音效庫 |
|---|---|---|---|
| 0x20 | 熾天使 | 0x41 | 0x5B |
| 0x21 | 風妖精 | 0x42 | 0x5C |
| 0x22 | 破壞神 | 0x43 | 0x5D |
| 0x23 | 暗邪鬼 | 0x44 | 0x5E |

## 音效庫

29 個子封存檔中，0x07、0x0C、0x3F 是圖集（合計 65 張），其餘 26 個都是音效庫，合計 111 個取樣。
取樣沒有檔頭，是 8-bit 無號、單聲道、11025 Hz 的 PCM。

`fd2_play_sfx_with_handle @ 0x25A96` 與 `fd2_play_sfx_sample_from_bank @ 0x25B45` 播放音效庫的一個取樣，
從 +6 的位移表取第 i 與第 i+1 個位移，前者是取樣的開頭，兩者的差是長度。兩個函式各用一個播放槽，所以兩個音效可以同時播放。

FIGANI.DAT 姿勢動畫的音效庫由 `fd2_load_figani_sfx_bank @ 0x2BC9A` 載入，姿勢表的 `sfx_bank_id` 1..6 依序對應 0x30..0x35，
對照表是它的區域陣列 `fdother_index`（初值在 0x525D6）。

## 沒有使用的內容

程式中引用 `FDOTHER.DAT` 檔名字串（0x51A4D）的 57 處全都是呼叫 `fd2_load_dat_resource @ 0x111BA`，
把每一處可能的編號列出來，只有 0x60、0x61、0x62 沒有任何地方載入，屬於殘留內容。
`tools/rsrc_unresolved/verify_dead.py` 可以從 `src/` 重新檢查這三筆。

**0x61**：英文標題「FLAME DRAGON II」，下面有「NO.」欄位、三個空格與一條長方形的面板，最下面是 1994、1995 年的版權字樣：

![0x61 英文標題](img/fdother_dead_0x61_english_title.png)

**0x60**：84 個圖塊，前 64 個是小人物，接著 10 個是數字 0 到 9，最後 10 個是空白：

![0x60 小人物與數字](img/fdother_dead_0x60_char_icons_digits.png)

**0x62**：「密碼輸入錯誤 !!!」的訊息：

![0x62 密碼輸入錯誤](img/fdother_dead_0x62_password_error.png)

推論：三筆屬於同一個沒有使用的密碼輸入畫面。0x62 是 155×30，和 0x61 下方的長方形面板一樣大；0x61 的三個空格放得下 24×24 的小人物，
數字則可以填在「NO.」欄位。

畫這個畫面的是 `fd2_render_password_screen @ 0x34010`，沒有任何程式呼叫它。它在一張底圖上畫兩位數的題號（圖塊 0x40 加數字）、
六個可選的小人物、已經選好的小人物與游標。六個選項由 `fd2_build_password_options @ 0x33FC1` 從答案所在的 8 個一組中產生；
答案推論是 `data_fd2_ui_password_answer_table`（0x60181）的 100 筆，每筆三個小人物。
載入這三筆圖、讀按鍵與比對答案的程式在執行檔中找不到。

上面三張圖用 0x00 的調色盤上色，是推論；0x61 用到的顏色在 0x00、0x63、0x66 裡都相同。

## 工具

- 把圖存成 PNG、音效存成 WAV：[`tools/media_convert/`](../tools/media_convert/_index.md)
- 列出 LLLLLL 檔的各筆位移與大小：`tools/decoders/dat_header_parser.py`
- 解開 RLE 4-op 與 dialog-pixel 的圖：`tools/decoders/rle_decoder.py`
