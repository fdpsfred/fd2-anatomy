# param_fd2_load_dat_resource
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

fd2_load_dat_resource（0x111BA）第 3 個參數是 LLLLLL 封裝檔中的資源編號：0x11213-0x1121A 把它乘 4 加 6 當檔案位移，0x1121F `fseek` 後 0x1122D 讀 8 byte（本筆與下一筆的起點），兩數相減是長度。第 1 個參數是檔名字串，所以同一個編號在不同檔案中意義不同。本單位把候選中出現的資源編號依檔案各訂一個 enum，再加一個封裝格式的常數；全部放在 `src/include/rsrc.h`（載入函式在 src/rsrc/），Ghidra category `/fd2/rsrc`。本單位沒有全域、沒有 Ghidra 資料項目。

函式參數 `idx` 接受所有檔案的編號，不屬於單一 enum，所以 `fd2_load_dat_resource` 的原型不加 `/* enum */` 註解，儲存型別維持 `uint32`。

### enum dat_archive_layout：封裝格式

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `DAT_OFFSET_TABLE_POS` | 6 | 位移表在檔案中的起點：檔頭先是 6 byte 的簽名 `"LLLLLL"`（遊戲檔 FDOTHER.DAT、BG.DAT、TAI.DAT、FDTXT.DAT、FDSHAP.DAT、FDFIELD.DAT 開頭都是這 6 byte），接著每筆資源一個 4 byte 起點。0x1121A `ADD EAX,0x6` 加在編號 ×4（0x11217 `SHL EAX,0x2`）之後，0x1121D 推入成為 fseek 的位移。src/ 寫成 `index * 4 + DAT_OFFSET_TABLE_POS`；乘 4 是 stride_part（I:00011217:1，非必要），保留字面 |

### enum fdother_resource：FDOTHER.DAT 的資源編號

檔名是 0x51A4D（`data_fd2_string_resource_filename_fdother_dat`）。名稱依載入處與 asm 中的用途（寫回哪個全域、交給哪個繪製或播放函式）取；圖像與音效的內容本身沒有 asm 證據，「標題」「結局」這類場景名稱取自載入它的函式。逐筆依據見表末欄（依據的位址是載入處的 `PUSH` 與 `CALL`，以及用途指令）。

| 常數 | 值 | 用途與依據 |
| --- | --- | --- |
| `FDOTHER_BASE_PALETTE` | 0x00 | 768 byte VGA 色盤，寫回 `data_fd2_vga_palette_data_ptr`（0x53A65）：fd2_load_save_and_init_engine 0x10129-0x1013E、fd2_main_menu_dispatcher 0x25EE0-0x25EF5（新遊戲）與 0x25F67-0x25F7C（讀檔） |
| `FDOTHER_CURSOR_SPRITES` | 0x01 | 游標精靈表（`enum cursor_sprite`），main 0x25C7D-0x25C92 寫回 `data_fd2_cursor_highlight_sprite_sheet_ptr`（0x53A4D） |
| `FDOTHER_MENU_DIALOG_BOX_SPRITES` | 0x02 | main 0x25C97-0x25CAC 寫回 `data_fd2_menu_dialog_box_sprite_sheet_ptr`（0x53A89） |
| `FDOTHER_PALETTE_REMAP_TABLES` | 0x03 | 色盤轉換表（`enum palette_remap_ramp`），main 0x25CB1-0x25CC6 寫回 `data_fd2_tile_anim_table_base`（0x53A6D） |
| `FDOTHER_CHINESE_FONT` | 0x04 | 中文字模，main 0x25CCB-0x25CE0 寫回 `data_fd2_chinese_font_sheet`（0x53A75） |
| `FDOTHER_UI_ANIM_SPRITES` | 0x05 | main 0x25CE5-0x25CFA 寫回 `data_fd2_ui_anim_sprite_sheet_ptr`（0x53A81） |
| `FDOTHER_PORTRAIT_SPRITES` | 0x06 | main 0x25D19-0x25D2E 寫回 `data_fd2_resource_portrait_sheet_ptr`（0x53AD1） |
| `FDOTHER_TITLE_MENU_SPRITES` | 0x07 | 標題主選單面板的精靈集：fd2_title_attract_and_main_menu 0x1FCB6-0x1FCCB 存進 EBX 與框架，之後畫主選單 |
| `FDOTHER_TITLE_MENU_PALETTE` | 0x08 | 主選單面板的色盤：0x1FCCF-0x1FCE4 寫回 0x53A65 |
| `FDOTHER_PARTY_JOIN_FLASH_SPRITES` | 0x09 | 角色加入時的出場閃光畫格：fd2_animate_party_addition_with_appear_effect 0x329BE-0x329CF 存框架 +4，0x32BEE-0x32BFD 以畫格編號 ×4 + 6 讀它的位移表取該畫格 |
| `FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES` | 0x0A | 章節開場畫面的疊加精靈：fd2_chapter_transition_menu 0x2CD94-0x2CDA5 寫進 `data_fd2_chapter_intro_menu_overlay_buf_ptr`（0x5413B），fd2_render_chapter_intro_overlay 以它繪製 |
| `FDOTHER_SHOP_MENU_ATLAS` | 0x0C | fd2_run_chapter_intro_menu_main（買、賣、裝備、贈送的選單）的背景圖集：0x2E35C `MOV ESI,0xc` 是預設值，開場選單狀態（`data_fd2_chapter_intro_menu_cursor_state`，0x5412B）不是 3 也不是 5 時保留，0x2E393-0x2E39F 載入到 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（0x54147） |
| `FDOTHER_CAMP_MENU_ATLAS` | 0x0D | 戰前選單（fd2_run_chapter_intro_menu_typeB：狀態、存檔、讀檔、出擊）的背景圖集，也是存檔與讀檔畫面使用的圖集：typeB 0x2FCAC-0x2FCC1、fd2_chapter_transition_menu 0x2CC9A-0x2CCAF（之後 0x2CCB6 呼叫 fd2_save_current_state_to_slot、0x2CCC4 釋放）、fd2_main_menu_dispatcher 0x25F48-0x25F5D（讀檔分支），三處都寫回 0x54147 |
| `FDOTHER_TOWN_MENU_ATLAS` | 0x0E | 城鎮服務選單（fd2_run_chapter_intro_menu_typeC：狀態、贈送、復活、轉職）的背景圖集：0x30756-0x3076B 寫回 0x54147 |
| `FDOTHER_CH10_BG` | 0x0F | 章節背景，單張：fd2_load_chapter_background_layers 在 chapter_id 9、0x18、0x19（CH10、CH25、CH26）時 0x106C9 推入，0x1085E-0x10871 載入到 `data_fd2_graphics_static_bg_buffer_ptr`（0x53AFF） |
| `FDOTHER_CH18_BG_TOP` | 0x10 | CH18（chapter_id 0x11）兩層背景的上半；下一個編號 0x11 是下半。0x1066A `MOV BL,0x10` 是 BL 的初值，只有兩層背景的路徑讀 BL（0x10749 `MOVZX EBP,BL` 後 0x1074C 推入載入上半、0x1077B `INC EBP` 後載入下半，0x1077C-0x107AF 畫在高度一半處）；CH22、CH23、CH28 在 0x1070B、0x10722、0x10734 改寫 BL，其他章節不讀 BL |
| `FDOTHER_SHOP_MENU_ATLAS_STATE_3` | 0x1D | 開場選單狀態 3 時 fd2_run_chapter_intro_menu_main 的背景圖集：0x2E375 `CMP [0x5412b],0x3`、0x2E37E `MOV ESI,0x1d` |
| `FDOTHER_COMMON_SFX_BANK` | 0x1F | 共用音效庫（`enum common_sfx`），main 0x25C63-0x25C78 寫回 `data_fd2_audio_fdother_sfx_bank_buf_ptr`（0x53EEC） |
| `FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM` | 0x22 | fd2_play_chapter_21_hidden_stage_unlock_cinematic 的精靈表：0x24374-0x24385 存 EDI，0x24392 以精靈 0 交給 fd2_blit_indexed_sprite，之後的迴圈逐張播放 |
| `FDOTHER_CH22_BG_TOP` | 0x23 | CH22（chapter_id 0x15）兩層背景的上半，0x24 是下半：0x1070B `MOV BL,0x23` |
| `FDOTHER_CH23_BG_TOP` | 0x28 | CH23（chapter_id 0x16）兩層背景的上半，0x29 是下半：0x10722 `MOV BL,0x28` |
| `FDOTHER_CH24_BG` | 0x2A | CH24（chapter_id 0x17）的文字捲動背景：0x107D4 `CMP [0x53c03],0x17`，0x107EF-0x10804 載入後 0x1081B 畫進 0x53AFF 的緩衝區，0x1083D 呼叫 fd2_scroll_text_screen_up_by_lines |
| `FDOTHER_WARD_JOIN_ANIM` | 0x2D | 渥德加入演出的精靈表：fd2_chapter_event_handler_3d__ch26_wode_recruit 0x35790-0x357A1 存 ESI，0x357B4-0x357B5 逐張交給 fd2_blit_indexed_sprite |
| `FDOTHER_CH28_BG_TOP` | 0x2E | CH28（chapter_id 0x1B）兩層背景的上半，0x2F 是下半：0x10734 `MOV BL,0x2e` |
| `FDOTHER_ENDING_SPRITES` | 0x36 | fd2_play_game_ending_cinematic 的精靈表：0x2BD76-0x2BD89 存 EDI 與 EBP，之後交給 fd2_blit_indexed_sprite |
| `FDOTHER_CH29_BG` | 0x37 | 章節背景，單張：chapter_id 0x1C、0x1D（CH29、CH30）時 0x1085C 推入，0x1085E-0x10871 載入到 0x53AFF |
| `FDOTHER_CH30_ENDING_BACKDROP` | 0x38 | fd2_play_final_chapter_30_ending 的全螢幕底圖：0x2C59B-0x2C5A8 存 EDI，0x2C5BA 以 fd2_rle_blit_sprite 畫進緩衝區，0x2C5C3 釋放 |
| `FDOTHER_ENDING_CREDITS_PALETTE` | 0x39 | 片尾名單的色盤：0x2C234-0x2C247 存框架，迴圈中 0x2C2B2-0x2C2B6 寫進 0x53A65 |
| `FDOTHER_ENDING_CREDITS_SPRITES` | 0x3A | 片尾名單每位角色一張的精靈表：0x2C220-0x2C230 存框架（第 2 個參數是 0x3C 的緩衝區，先釋放），0x2C2E3-0x2C2E7 以迴圈計數 EBX 交給 fd2_blit_indexed_sprite |
| `FDOTHER_ENDING_FINAL_IMAGE` | 0x3B | 結局最後一張圖：0x2C357-0x2C37D 載入後以 fd2_rle_blit_sprite 畫到畫面，0x2C38B 釋放 |
| `FDOTHER_ENDING_CREDITS_INTRO_IMAGE` | 0x3C | 片尾名單前的圖：0x2C1BE-0x2C1E4 載入後全螢幕畫出、淡入，0x2C1F5 換背景音樂 |
| `FDOTHER_SHOP_MENU_ATLAS_STATE_5` | 0x3F | 開場選單狀態 5 時 fd2_run_chapter_intro_menu_main 的背景圖集：0x2E385 `CMP [0x5412b],0x5`、0x2E38E `MOV ESI,0x3f`。狀態 5 由 fd2_chapter_transition_menu 在按鍵等於章節開場資料 +2 的鍵、而且游標位置等於 +1 時設定（src/field/chtrans.c 的 `data_fd2_chapter_intro_menu_cursor_state = 5`） |
| `FDOTHER_SPEED_MODE_HIT_SFX_BANK` | 0x40 | 快速模式的攻擊命中音效庫：fd2_maybe_load_speed_mode_sfx_bank 0x1A7DA-0x1A7EB 寫進 0x53B0F，fd2_animate_attack_hit_sequence 0x1EA1A-0x1EA20 交給 fd2_play_sfx_with_handle |
| `FDOTHER_TITLE_SPLASH_IMAGE` | 0x4A | 標題畫面的全螢幕圖：0x1F927-0x1F94A 載入後以 fd2_rle_blit_sprite 畫到畫面 |
| `FDOTHER_TITLE_SPLASH_PALETTE` | 0x4C | 標題畫面的色盤：0x1F8FD-0x1F912 寫回 0x53A65。0x1FBAB 也以第 2 個參數（色盤編號）把同一個值交給 fd2_display_cinematic_image_with_fade（圖像 0x4B） |
| `FDOTHER_TITLE_SFX_BANK` | 0x4D | fd2_title_attract_and_main_menu 播放的所有音效的音效庫：0x1F8D6-0x1F8E6 存框架，之後交給 fd2_play_sfx_with_handle（0x1FBCD-0x1FBD1）與 fd2_play_sfx_sample_from_bank |
| `FDOTHER_ANI_1_SFX_BANK` | 0x4E | ANI.DAT 第 1 段動畫的音效庫：fd2_play_ani_file_animation_sequence 0x2043F `CMP [ESP+0x28],0x1`（anim_idx 等於 1）時 0x20446-0x20457 載入 |
| `FDOTHER_GAME_OVER_SPRITES` | 0x4F | 遊戲結束畫面的精靈表：fd2_play_game_over_sequence 0x22E82-0x22E90 存 EBX，0x22EB7、0x22EDD 以精靈 0、1 交給 fd2_blit_indexed_sprite |
| `FDOTHER_SPELL_SFX_BANK` | 0x50 | 法術演出的音效庫：fd2_load_status_effect_sfx 0x1D4DF-0x1D4F0 寫進 `data_fd2_audio_status_effect_sfx_handle_ptr`（0x53B13）；讀 0x53B13 的是各法術演出函式（fd2_animate_spell_impact_per_target 0x1C656、fd2_cast_earthquake_spell_with_screen_shake 0x217AC、fd2_cast_screen_wide_spell_with_fade 0x2467F 等） |
| `FDOTHER_WARP_SFX_BANK` | 0x51 | 傳送動畫的音效庫：fd2_animate_warp_teleport_char 0x22269-0x2227A 存框架，0x2232B 交給 fd2_play_sfx_with_handle |
| `FDOTHER_EARTHQUAKE_SFX_BANK` | 0x58 | fd2_chapter_25_init 的地震音效庫：0x33983-0x33994 寫進 0x53B13，0x339E5-0x339EB 以樣本 1 交給 fd2_play_sfx_with_handle。src/ 中 fd2_play_spell_cast_sequence 的區域表 `intro_sfx_bank` 第 7 項（神雷術）也是 88 = 0x58（src/anim/anispell.c；這一點取自 src/，本單位沒有讀那張區域表的 asm） |
| `FDOTHER_PARTY_JOIN_SFX_BANK` | 0x5F | 角色加入演出的音效庫：fd2_animate_party_addition_with_appear_effect 0x329AA-0x329BB 存框架 +0，0x32BC0-0x32BCF 畫格 1 時以第 1 個參數交給 fd2_play_sfx_with_handle |
| `FDOTHER_ATTRACT_ANI_PALETTE` | 0x63 | 標題 attract 動畫的色盤：0x1F970-0x1F985 寫回 0x53A65，之後播放 ANI.DAT 第 3 段。0x1FB89、0x1FB9E 也以色盤編號把同一個值交給 fd2_load_and_fade_in_cinematic_image 與 fd2_display_cinematic_image_with_fade |
| `FDOTHER_ATTRACT_SCROLL_PALETTE` | 0x65 | 標題 attract 捲動畫面（以 FDOTHER.DAT 0x45～0x49 拼成的長圖）的色盤：fd2_title_attract_and_main_menu 0x1F9D2（捲動前）、0x1FB12（四個插入演出之後的共用路徑，0x1FB2C 淡入）、0x1FC0F（閃光後第 11 格換回）寫回 0x53A65；fd2_display_cinematic_image_with_fade 0x1F7C9-0x1F7DE 在顯示完插入圖後換回同一個色盤，0x1F80F 再畫捲動長圖的一個畫面 |
| `FDOTHER_ATTRACT_FLASH_PALETTE` | 0x66 | 捲動畫面閃光時換上的色盤：0x1FBD1 播音效後 0x1FBD9-0x1FBEE 寫回 0x53A65，0x1FBFC 立即套用；0x1FC08 數到 11 格後由 0x1FC0F 換回 `FDOTHER_ATTRACT_SCROLL_PALETTE` |

名稱的取捨：

- 章節背景以 CH 編號命名（`GLOSSARY.md`「章號」：chapter_id 從 0 起算，比章號小 1）：0x106AE-0x1085A 比較的是 `data_fd2_chapter_current_chapter_id`（0x53C03）。同一張背景給多章用時以最小的章號命名，其餘寫在註解。
- 第 1 階段說 0x10 是「兩層背景上半層的預設資源」；asm 中 BL 只在兩層背景路徑（chapter_id 0x11、0x15、0x16、0x1B）被讀，其中三章各自改寫，所以 0x10 實際只是 CH18 的上半層，名稱用 `FDOTHER_CH18_BG_TOP`。
- fd2_play_chapter_21_hidden_stage_unlock_cinematic 與 fd2_chapter_event_handler_3d__ch26_wode_recruit 函式名中的數字是第幾章本單位沒有核對，常數名不帶章號：`FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM`、`FDOTHER_WARD_JOIN_ANIM`（渥德依 `assets/proper_nouns.md` 是 `WARD`）。
- 0x0C、0x1D、0x3F 是同一個選單依開場選單狀態換用的三張圖集；狀態 3 與 5 在遊戲中是哪一間店，asm 只有狀態值的比較，所以名稱以狀態值區分。
- 0x58 有兩種用途（CH25 開場的地震音效、神雷術的施法前奏音效庫），本單位的候選只有 fd2_chapter_25_init 一處，名稱依它取 `FDOTHER_EARTHQUAKE_SFX_BANK`，另一用途寫在註解。

### enum bg_resource：BG.DAT 的固定資源

BG.DAT（0x52381，`data_fd2_string_resource_filename_bg_dat`）的資源編號大多是 `tile_attribute.cinematic_terrain` 的值（動態載入，不在本單位）。三個演出把固定的第 0、1、2 筆載入 `data_fd2_battle_special_cinematic_bg_layers` 的第 0、1、2 項當三層背景：fd2_execute_special_attack_skill 0x278F4-0x27939、fd2_play_full_combat_cinematic 0x28DAF-0x28DF8、fd2_play_class_promotion_cinematic 0x2A321-0x2A350（第 0 筆在 0x2A30D 以 `PUSH EBP`（0）推入，沒有立即數）。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `BG_SPECIAL_CINEMATIC_LAYER_0` | 0 | 寫進 `data_fd2_battle_special_cinematic_bg_layers[0]`（0x5410B）：0x27905、0x28DC4、0x2A31C |
| `BG_SPECIAL_CINEMATIC_LAYER_1` | 1 | 寫進第 1 項（0x5410F）：0x2791F、0x28DDE、0x2A336 |
| `BG_SPECIAL_CINEMATIC_LAYER_2` | 2 | 寫進第 2 項（0x54113）：0x27939、0x28DF8、0x2A350 |

遊戲檔中這三筆都是 320×100 的 RLE 圖（開頭 `40 01 64 00`），內容互不相同。`cinematic_terrain` 的值 0 在 FDSHAP.DAT 的圖塊屬性中也大量出現，所以 BG.DAT 第 0 筆同時是地形 0 的背景；enum 只命名這三個固定載入的用途。

### enum tai_resource：TAI.DAT 的固定資源

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `TAI_EMPTY` | 3 | 不畫任何像素的佔位資源。遊戲檔 TAI.DAT 第 3 筆只有 7 byte：`0A 00 03 00 C9 C9 C9`，也就是寬 10、高 3，三個命令 byte 0xC9 的高 2 bit 是 0b11（跳過、透明）、長度 (0xC9 & 0x3F)+1 = 10，每列整列跳過（RLE 4-op 的編碼見 `resource_info/codecs.md`）。三個固定載入處：fd2_play_figani_char_intro_animation 0x28833-0x2883C；fd2_play_full_combat_cinematic 在劇本演出、而且條件成立（0x28C35 `CMP [ESP+0x10],0x37` 等）時 0x28C3C `MOV EAX,0x3` 取代地形編號，0x28C41-0x28C4B 載入；fd2_play_final_chapter_30_ending 0x2C584-0x2C58F |

### enum fdtxt_resource：FDTXT.DAT 的固定資源

| 常數 | 值 | 意義與依據 |
| --- | --- | --- |
| `FDTXT_ALL_GAME_TEXT` | 0 | main 0x25CFF-0x25D14 以檔名 0x51A43（`data_fd2_string_resource_filename_fdtxt_dat`）載入後寫回 `data_fd2_all_game_text_ptr`（0x53A7D）。各章自己的文字是 chapter_id + 1（fd2_load_chapter_battle_data，不在本單位） |

### enum fdfield_resource 與 enum fdshap_resource：每章與每個圖塊組的資源組

FDFIELD.DAT（0x51A59）每章三筆，資源編號是 chapter_id ×3 + 組內位置；FDSHAP.DAT（0x51A65）每個圖塊組兩筆，資源編號是 `chapter_battle_setup.tile_set_id` ×2 + 組內位置。依據：fd2_load_chapter_battle_data 0x108CD-0x10907、0x1093C-0x1095A，fd2_load_chapter_portraits_and_dump_tmp 0x10B9E-0x10BC2，fd2_load_save_and_init_engine 0x1014C-0x1016A。寫法比照 `enum figani_sheet_slot`（組內位置加每組筆數）。

| 常數 | 值 | 意義 |
| --- | --- | --- |
| `FDFIELD_TILE_MAP` | 0 | `battle_tile_map`，寫進 `data_fd2_battle_tile_map_ptr`（0x53A51） |
| `FDFIELD_BATTLE_SETUP` | 1 | `chapter_battle_setup`，寫進 `data_fd2_tile_event_data_table_ptr`（0x53A55） |
| `FDFIELD_SPAWN_POS_TABLE` | 2 | `char_spawn_pos_table`，寫進 `data_fd2_chapter_char_spawn_pos_table`（0x53A59） |
| `FDFIELD_RESOURCES_PER_CHAPTER` | 3 | 每章的資源數（乘數） |
| `FDSHAP_TILE_SHEET` | 0 | 圖塊圖形，寫進 `data_fd2_battle_scene_tile_gfx_ptr`（0x53A5D） |
| `FDSHAP_TILE_ATTRIBUTES` | 1 | `tile_attribute` 陣列，寫進 `data_fd2_tile_attribute_flags_buffer_ptr`（0x53A69） |
| `FDSHAP_RESOURCES_PER_TILE_SET` | 2 | 每個圖塊組的資源數（乘數） |

fd2_chapter_23_end 以固定編號換上另一張地圖：0x24A3E `PUSH 0x45` 載入 FDFIELD.DAT（0x24A46 `PUSH 0x51a59`）寫回 0x53A51，0x24A58 `PUSH 0x2e`、0x24A72 `PUSH 0x2f` 載入 FDSHAP.DAT（0x24A60、0x24A7A `PUSH 0x51a65`）寫回 0x53A5D、0x53A69，0x24A8C-0x24A92 交給 fd2_battle_reset_tile_transient_state。0x45 = 0x17×3 是 CH24（chapter_id 0x17）的地圖；遊戲檔 FDFIELD.DAT 第 0x46 筆（CH24 的 `chapter_battle_setup`）+0x00 的 `tile_set_id` 是 0x17，0x2E = 0x17×2、0x2F = 0x17×2+1 是同一個圖塊組。src/ 寫成 `CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP`、`0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET`、`0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES`；圖塊組編號沒有列舉，0x17 保留字面並在註解寫明它是 CH24 的圖塊組。`CH24` 是 object2_00053a81 設計、加在 `src/include/common.h` 的 `enum chapter_id`。

## 型別、長度、邊界與依據

- 全部是 enum 常數，不改任何儲存型別。資源編號在 asm 中都是 32 位元的 `PUSH imm8`（符號擴展成 dword，值都小於 0x80）或 `MOV r32,imm`／`MOV BL,imm8` 後 `MOVZX`（0x10749），交給 `uint32` 參數；enum 常數換掉字面後值與型別不變，Watcom 9.5a 摺成同一個立即數。沒有任何比較用到這些常數，沒有號性問題。
- 運算式 `CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP` = 0x45、`0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET` = 0x2E、`0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES` = 0x2F，都是整數常數運算式，編譯期摺疊。
- `data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE`（rsrc.c）：乘數 3 換成值為 3 的 enum 常數，codegen 不變（9.5a 對常數乘 3 一樣產生 `SHL 2`、`SUB`，0x10BA6-0x10BA9）。
- 各 enum 的成員只收本單位候選中確定用途的編號；表格驅動或算出來的 FDOTHER 編號（0x45～0x49 捲動長圖、0x0B／0x3D／0x3E 開場面板、0x30～0x35 FIGANI 音效庫、0x52～0x5E 施法與召喚音效庫）不在本單位，見「交出的事項」。

## 後續事項

followups.tsv 沒有線索。其他單位交給本單位的事項：

1. object2_00053a4d 交出 I:00025c7d:0（0x25C7D `PUSH 0x1`）：讀過 0x25C7D-0x25C92，是 FDOTHER.DAT 第 1 筆，寫回 0x53A4D，認領為 `FDOTHER_CURSOR_SPRITES`。
2. object2_00053a6d 交出 I:00025cb1:0、I:00025ccb:0（0x25CB1、0x25CCB）：FDOTHER.DAT 第 3、4 筆，寫回 0x53A6D、0x53A75，認領為 `FDOTHER_PALETTE_REMAP_TABLES`、`FDOTHER_CHINESE_FONT`。
3. object2_00053a7d 交出 I:00025cff:0（0x25CFF）：第 1 個參數是 0x25D07 `PUSH 0x51a43`（FDTXT.DAT），認領為 `FDTXT_ALL_GAME_TEXT`。
4. object2_00053a81 交出 I:00025c63:0、I:00025c97:0、I:00025ce5:0、I:00025d19:0（0x25C63、0x25C97、0x25CE5、0x25D19）：FDOTHER.DAT 第 0x1F、2、5、6 筆，認領為 `FDOTHER_COMMON_SFX_BANK`、`FDOTHER_MENU_DIALOG_BOX_SPRITES`、`FDOTHER_UI_ANIM_SPRITES`、`FDOTHER_PORTRAIT_SPRITES`。
5. object2_00053a81 交出 I:00010bab:1（不在本單位候選中）：0x10BAB `ADD EAX,0x2` 加在 chapter_id ×3（0x10B9E-0x10BA9）之後，0x10BAE 推入、0x10BB5 檔名 0x51A59，結果 0x10BC2 寫回 0x53A59，是 FDFIELD.DAT 每章資源組的出場位置表，認領為 `FDFIELD_SPAWN_POS_TABLE`（見「個別決定」）。

## 重大翻案

- 知識庫 `resource_info/tai.md` 說 TAI.DAT 第 3 筆是「角色登場名牌 sprite」與「第 30 章結局 backdrop sprite」；實際上第 3 筆是 7 byte 的空白佔位資源（`0A 00 03 00 C9 C9 C9`，三列都是透明跳過），三個固定載入處（0x28833、0x28C3C、0x2C584）載入它等於不畫前景。src/ 的 fd2_play_final_chapter_30_ending 標頭也稱它為 backdrop sprite。
- 知識庫 `resource_info/fdother.md` 與 src/rsrc/rsrc.c fd2_load_chapter_background_layers 的標頭說其他章節預設載入 FDOTHER.DAT 0x10；實際上其他章節在 0x1085A `JNZ 0x10888` 直接返回、不載入任何背景，0x10 只是 CH18（chapter_id 0x11）兩層背景的上半層（0x1066A、0x10749）。

## 交出的事項

- 給 rest_rsrc_rsrc：fd2_load_chapter_battle_data 的 D:000108d4:1（+2，0x108D4）、D:000108f0:1（+1，0x108F0）是 `FDFIELD_SPAWN_POS_TABLE`、`FDFIELD_BATTLE_SETUP`，乘 3（0x108CD-0x108D2）可寫 `FDFIELD_RESOURCES_PER_CHAPTER`；同函式 FDSHAP 的 `scene_id * 2`、`* 2 + 1`（0x1093C-0x1095A）可寫 `FDSHAP_RESOURCES_PER_TILE_SET`、`FDSHAP_TILE_ATTRIBUTES`。fd2_load_chapter_background_layers 標頭「all others -> idx 0x10」與 asm 不符（0x1085A-0x10888），改寫函式時更正。
- 給 rest_life_main：fd2_load_save_and_init_engine 的 I:00010153:1（+2，0x10153）是 `FDFIELD_SPAWN_POS_TABLE`；0x101FB-0x10214 的乘 3 與 0x10233-0x10256 的 FDSHAP ×2、×2+1 同上。
- 給持有 fd2_display_cinematic_image_with_fade 與 fd2_load_and_fade_in_cinematic_image 參數的單位：fd2_title_attract_and_main_menu 傳入的色盤編號 0x63（0x1FB89、0x1FB9E）與 0x4C（0x1FBAB）是 `FDOTHER_ATTRACT_ANI_PALETTE`、`FDOTHER_TITLE_SPLASH_PALETTE`；圖像編號 0x64（0x1FBA0）、0x4B（0x1FBAD）也是 FDOTHER.DAT 的資源編號，應加進 `enum fdother_resource`。
- 給 rest_anim_anispell：fd2_play_ani_file_animation_sequence 讀 ANI.DAT 位移表的 `anim_idx * 4 + 6`（0x204AE-0x204B1）是同一個封裝格式，6 可寫 `DAT_OFFSET_TABLE_POS`；同檔 fd2_play_spell_cast_sequence 的區域表 `intro_sfx_bank`（82～90）與施法者底座精靈表的 FDOTHER 編號應加進 `enum fdother_resource`。
- 給 rest_anim_aniend：fd2_title_attract_and_main_menu 以 `iVar4 + 0x45` 載入捲動長圖的五段（src/anim/aniend.c，FDOTHER.DAT 0x45～0x49），0x45 可加成 `enum fdother_resource` 的成員；fd2_play_final_chapter_30_ending 標頭把 TAI.DAT[3] 稱為 backdrop sprite（見「重大翻案」，0x2C584），改寫函式時更正。
- 給 FDOTHER 編號表的持有單位：`data_fd2_chapter_intro_panel_resource_idx_per_metadata_category_table`（0x526D7，0x0B／0x3D／0x3E）、`data_fd2_battle_summon_spell_sfx_bank_index_table`（0x5255B）、`data_fd2_audio_figani_sfx_bank_fdother_index_lut`（0x525D6）的元素是 FDOTHER.DAT 的資源編號，可用 `enum fdother_resource` 註明並補成員。
- 給知識庫翻新：`resource_info/tai.md` 第 3 筆的用途、`resource_info/fdother.md`「其他 (default) 0x10」一列、0x07／0x0D 的用途描述（主選單面板、戰前選單與存讀檔圖集，見本紀錄的表）依本紀錄更正。
- 給命名一致性檢查：fd2_chapter_event_handler_3d__ch26_wode_recruit 函式名的 wode 依 `assets/proper_nouns.md` 應為 ward（0x35790）。

## 套用

src/ 的修改只是新增 enum，以及把字面值換成值相同的 enum 常數或常數運算式。不改任何運算，FD2.EXE 預期完全不變。函式標頭註解（函式定義前以函式名開頭的區塊）與其他註解一律不動。行號以本紀錄寫成時的 src/ 為準，已移動時以原文定位。本設計依賴 object2_00053a81 加在 `src/include/common.h` 的 `enum chapter_id`（`CH24`）；套用時它必須已存在，不存在就停下回報 blocked。

1. `src/include/rsrc.h`：在 `enum portrait_sprite_cache_layout { ... };` 之後、`/* Spawn position table:` 註解之前加入下面整段（前後各空一行）：

```c
/* LLLLLL archive layout read by fd2_load_dat_resource: a 6-byte "LLLLLL"
 * signature, then one 4-byte start offset per resource (the next entry's
 * start is the end), then the resource data. */
enum dat_archive_layout {
    DAT_OFFSET_TABLE_POS = 6  /* file offset of the start-offset table */
};

/* Resource indices of FDOTHER.DAT (data_fd2_string_resource_filename_fdother_dat)
 * loaded with a fixed index. Named after the code that loads them. */
enum fdother_resource {
    FDOTHER_BASE_PALETTE                  = 0x00, /* VGA palette of maps and menus, into data_fd2_vga_palette_data_ptr */
    FDOTHER_CURSOR_SPRITES                = 0x01, /* data_fd2_cursor_highlight_sprite_sheet_ptr (enum cursor_sprite) */
    FDOTHER_MENU_DIALOG_BOX_SPRITES       = 0x02, /* data_fd2_menu_dialog_box_sprite_sheet_ptr */
    FDOTHER_PALETTE_REMAP_TABLES          = 0x03, /* data_fd2_tile_anim_table_base (enum palette_remap_ramp) */
    FDOTHER_CHINESE_FONT                  = 0x04, /* data_fd2_chinese_font_sheet */
    FDOTHER_UI_ANIM_SPRITES               = 0x05, /* data_fd2_ui_anim_sprite_sheet_ptr */
    FDOTHER_PORTRAIT_SPRITES              = 0x06, /* data_fd2_resource_portrait_sheet_ptr */
    FDOTHER_TITLE_MENU_SPRITES            = 0x07, /* title main-menu panel */
    FDOTHER_TITLE_MENU_PALETTE            = 0x08, /* palette of the title main-menu panel */
    FDOTHER_PARTY_JOIN_FLASH_SPRITES      = 0x09, /* appear-flash frames of fd2_animate_party_addition_with_appear_effect */
    FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES = 0x0A, /* data_fd2_chapter_intro_menu_overlay_buf_ptr */
    FDOTHER_SHOP_MENU_ATLAS               = 0x0C, /* fd2_run_chapter_intro_menu_main, intro-menu states other than 3 and 5 */
    FDOTHER_CAMP_MENU_ATLAS               = 0x0D, /* fd2_run_chapter_intro_menu_typeB; also the save and load screens */
    FDOTHER_TOWN_MENU_ATLAS               = 0x0E, /* fd2_run_chapter_intro_menu_typeC */
    FDOTHER_CH10_BG                       = 0x0F, /* chapter background of CH10, CH25 and CH26 */
    FDOTHER_CH18_BG_TOP                   = 0x10, /* top half of the CH18 background; the next index is the bottom half */
    FDOTHER_SHOP_MENU_ATLAS_STATE_3       = 0x1D, /* fd2_run_chapter_intro_menu_main, intro-menu state 3 */
    FDOTHER_COMMON_SFX_BANK               = 0x1F, /* data_fd2_audio_fdother_sfx_bank_buf_ptr (enum common_sfx) */
    FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM      = 0x22, /* sprite sheet of fd2_play_chapter_21_hidden_stage_unlock_cinematic */
    FDOTHER_CH22_BG_TOP                   = 0x23, /* top half of the CH22 background; the next index is the bottom half */
    FDOTHER_CH23_BG_TOP                   = 0x28, /* top half of the CH23 background; the next index is the bottom half */
    FDOTHER_CH24_BG                       = 0x2A, /* text-scroll background of CH24 */
    FDOTHER_WARD_JOIN_ANIM                = 0x2D, /* sprite sheet of the 渥德 joining scene */
    FDOTHER_CH28_BG_TOP                   = 0x2E, /* top half of the CH28 background; the next index is the bottom half */
    FDOTHER_ENDING_SPRITES                = 0x36, /* sprite sheet of fd2_play_game_ending_cinematic */
    FDOTHER_CH29_BG                       = 0x37, /* chapter background of CH29 and CH30 */
    FDOTHER_CH30_ENDING_BACKDROP          = 0x38, /* full-screen image of fd2_play_final_chapter_30_ending */
    FDOTHER_ENDING_CREDITS_PALETTE        = 0x39, /* palette of the ending credit roll */
    FDOTHER_ENDING_CREDITS_SPRITES        = 0x3A, /* one sprite per credit-roll entry */
    FDOTHER_ENDING_FINAL_IMAGE            = 0x3B, /* last image of the ending */
    FDOTHER_ENDING_CREDITS_INTRO_IMAGE    = 0x3C, /* image shown before the credit roll */
    FDOTHER_SHOP_MENU_ATLAS_STATE_5       = 0x3F, /* fd2_run_chapter_intro_menu_main, intro-menu state 5 */
    FDOTHER_SPEED_MODE_HIT_SFX_BANK       = 0x40, /* data_fd2_audio_speed_mode_attack_sfx_bank_buf_ptr */
    FDOTHER_TITLE_SPLASH_IMAGE            = 0x4A, /* title splash image */
    FDOTHER_TITLE_SPLASH_PALETTE          = 0x4C, /* palette of the title splash image */
    FDOTHER_TITLE_SFX_BANK                = 0x4D, /* SFX bank of fd2_title_attract_and_main_menu */
    FDOTHER_ANI_1_SFX_BANK                = 0x4E, /* SFX bank of ANI.DAT animation 1 */
    FDOTHER_GAME_OVER_SPRITES             = 0x4F, /* sprite sheet of fd2_play_game_over_sequence */
    FDOTHER_SPELL_SFX_BANK                = 0x50, /* data_fd2_audio_status_effect_sfx_handle_ptr: SFX bank of the spell animations */
    FDOTHER_WARP_SFX_BANK                 = 0x51, /* SFX bank of fd2_animate_warp_teleport_char */
    FDOTHER_EARTHQUAKE_SFX_BANK           = 0x58, /* earthquake SFX of fd2_chapter_25_init; also the cast-intro bank of 神雷術 */
    FDOTHER_PARTY_JOIN_SFX_BANK           = 0x5F, /* SFX bank of fd2_animate_party_addition_with_appear_effect */
    FDOTHER_ATTRACT_ANI_PALETTE           = 0x63, /* palette of the title attract ANI.DAT animation 3 */
    FDOTHER_ATTRACT_SCROLL_PALETTE        = 0x65, /* palette of the title attract scroll panel */
    FDOTHER_ATTRACT_FLASH_PALETTE         = 0x66  /* palette swapped in for a flash of the attract scroll panel */
};

/* Fixed resource indices of BG.DAT (data_fd2_string_resource_filename_bg_dat).
 * Other BG.DAT loads index it by tile_attribute.cinematic_terrain. */
enum bg_resource {
    BG_SPECIAL_CINEMATIC_LAYER_0 = 0, /* data_fd2_battle_special_cinematic_bg_layers[0] */
    BG_SPECIAL_CINEMATIC_LAYER_1 = 1, /* data_fd2_battle_special_cinematic_bg_layers[1] */
    BG_SPECIAL_CINEMATIC_LAYER_2 = 2  /* data_fd2_battle_special_cinematic_bg_layers[2] */
};

/* Fixed resource indices of TAI.DAT (data_fd2_string_resource_filename_tai_dat).
 * Other TAI.DAT loads index it by tile_attribute.cinematic_terrain. */
enum tai_resource {
    TAI_EMPTY = 3  /* 10x3 sprite whose rows are all skipped: draws nothing */
};

/* Fixed resource indices of FDTXT.DAT (data_fd2_string_resource_filename_fdtxt_dat).
 * The text of chapter_id is resource chapter_id + 1. */
enum fdtxt_resource {
    FDTXT_ALL_GAME_TEXT = 0  /* data_fd2_all_game_text_ptr */
};

/* FDFIELD.DAT (data_fd2_string_resource_filename_fdfield_dat) holds three
 * resources per chapter: index chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + slot. */
enum fdfield_resource {
    FDFIELD_TILE_MAP              = 0, /* battle_tile_map, data_fd2_battle_tile_map_ptr */
    FDFIELD_BATTLE_SETUP          = 1, /* chapter_battle_setup, data_fd2_tile_event_data_table_ptr */
    FDFIELD_SPAWN_POS_TABLE       = 2, /* char_spawn_pos_table, data_fd2_chapter_char_spawn_pos_table */
    FDFIELD_RESOURCES_PER_CHAPTER = 3
};

/* FDSHAP.DAT (data_fd2_string_resource_filename_fdshap_dat) holds two
 * resources per tile set: index chapter_battle_setup.tile_set_id *
 * FDSHAP_RESOURCES_PER_TILE_SET + slot. */
enum fdshap_resource {
    FDSHAP_TILE_SHEET             = 0, /* tile images, data_fd2_battle_scene_tile_gfx_ptr */
    FDSHAP_TILE_ATTRIBUTES        = 1, /* tile_attribute per tile id, data_fd2_tile_attribute_flags_buffer_ptr */
    FDSHAP_RESOURCES_PER_TILE_SET = 2
};
```

2. 字面值換成常數（只改程式碼中 `fd2_load_dat_resource` 呼叫的索引引數或指定給索引變數的值；同一行的其他內容不動）：
   - `src/rsrc/rsrc.c` fd2_load_dat_resource：`fseek(fp, (long)(index * 4 + 6), SEEK_SET);` 改成 `fseek(fp, (long)(index * 4 + DAT_OFFSET_TABLE_POS), SEEK_SET);`。
   - `src/rsrc/rsrc.c` fd2_load_chapter_background_layers：`fdother_idx = 0x10;`（函式開頭）與 `idx_base = 0x10;` 都改成 `FDOTHER_CH18_BG_TOP`；`fdother_idx = 0xf;` 改 `FDOTHER_CH10_BG`；`idx_base = 0x23;` 改 `FDOTHER_CH22_BG_TOP`；`idx_base = 0x28;` 改 `FDOTHER_CH23_BG_TOP`；`idx_base = 0x2e;` 改 `FDOTHER_CH28_BG_TOP`；`data_fd2_graphics_animated_bg_buffer_ptr, 0x2a);` 的 `0x2a` 改 `FDOTHER_CH24_BG`；`fdother_idx = 0x37;` 改 `FDOTHER_CH29_BG`。
   - `src/rsrc/rsrc.c` fd2_load_chapter_portraits_and_dump_tmp：`data_fd2_chapter_current_chapter_id * 3 + 2);`（第 454 行附近）改成 `data_fd2_chapter_current_chapter_id * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_SPAWN_POS_TABLE);`。
   - `src/life/main.c` main：第 76、80、84、88、92、96、100、104 行的索引 `0x1F`、`1`、`2`、`3`、`4`、`5`、`0`、`6` 依序改成 `FDOTHER_COMMON_SFX_BANK`、`FDOTHER_CURSOR_SPRITES`、`FDOTHER_MENU_DIALOG_BOX_SPRITES`、`FDOTHER_PALETTE_REMAP_TABLES`、`FDOTHER_CHINESE_FONT`、`FDOTHER_UI_ANIM_SPRITES`、`FDTXT_ALL_GAME_TEXT`、`FDOTHER_PORTRAIT_SPRITES`。
   - `src/life/main.c` fd2_main_menu_dispatcher：第 210、233 行 `(uint32)data_fd2_vga_palette_data_ptr, 0);` 的 `0` 改 `FDOTHER_BASE_PALETTE`；第 228 行 `0xD);` 改 `FDOTHER_CAMP_MENU_ATLAS);`。
   - `src/life/main.c` fd2_load_save_and_init_engine：第 358 行 `(uint32)data_fd2_vga_palette_data_ptr, 0);` 的 `0` 改 `FDOTHER_BASE_PALETTE`。
   - `src/field/chend2.c` fd2_chapter_23_end：`(uint32)data_fd2_battle_tile_map_ptr, 0x45);` 改 `(uint32)data_fd2_battle_tile_map_ptr, CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP);`；`(uint32)data_fd2_battle_scene_tile_gfx_ptr, 0x2E);` 改 `(uint32)data_fd2_battle_scene_tile_gfx_ptr, 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET);`；`(uint32)data_fd2_tile_attribute_flags_buffer_ptr, 0x2F);` 改 `(uint32)data_fd2_tile_attribute_flags_buffer_ptr, 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES);`，並在第一個呼叫的上一行加註解 `    /* swap in the CH24 map; 0x17 is the tile set of CH24 (its chapter_battle_setup.tile_set_id) */`。
   - `src/field/chtrans.c` fd2_chapter_transition_menu：第 352 行 `fdother_dat, 0, 10);` 的 `10` 改 `FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES`；第 432 行 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr, 0xd);` 的 `0xd` 改 `FDOTHER_CAMP_MENU_ATLAS`。
   - `src/ui_menu/chintro.c`：fd2_run_chapter_intro_menu_main 的 `fdother_idx = 0x1d;`、`fdother_idx = 0x3f;`、`fdother_idx = 0x0c;` 改成 `FDOTHER_SHOP_MENU_ATLAS_STATE_3`、`FDOTHER_SHOP_MENU_ATLAS_STATE_5`、`FDOTHER_SHOP_MENU_ATLAS`；第 296 行 `0x0d);` 改 `FDOTHER_CAMP_MENU_ATLAS);`；第 448 行 `0x0e);` 改 `FDOTHER_TOWN_MENU_ATLAS);`。
   - `src/anim/aniend.c` fd2_title_attract_and_main_menu：第 90 行 `0x4D` 改 `FDOTHER_TITLE_SFX_BANK`；第 94 行 `0x4C` 改 `FDOTHER_TITLE_SPLASH_PALETTE`；第 97 行 `0x4A` 改 `FDOTHER_TITLE_SPLASH_IMAGE`；第 107 行 `0x63` 改 `FDOTHER_ATTRACT_ANI_PALETTE`；第 117、152、166、179、191、217 行的 `0x65` 改 `FDOTHER_ATTRACT_SCROLL_PALETTE`；第 210 行 `0x66` 改 `FDOTHER_ATTRACT_FLASH_PALETTE`；第 242 行 `0, 7);` 改 `0, FDOTHER_TITLE_MENU_SPRITES);`；第 245 行 `8);` 改 `FDOTHER_TITLE_MENU_PALETTE);`。第 124 行 `iVar4 + 0x45` 與 fd2_display_cinematic_image_with_fade、fd2_load_and_fade_in_cinematic_image 的引數不動。
   - `src/anim/aniend.c` 其他函式：fd2_play_game_over_sequence 第 359 行 `0x4F` 改 `FDOTHER_GAME_OVER_SPRITES`；fd2_play_chapter_21_hidden_stage_unlock_cinematic 第 408 行 `0x22` 改 `FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM`；fd2_play_game_ending_cinematic 第 529 行 `0x36` 改 `FDOTHER_ENDING_SPRITES`、第 651 行 `0x3C` 改 `FDOTHER_ENDING_CREDITS_INTRO_IMAGE`、第 660 行 `0x3A` 改 `FDOTHER_ENDING_CREDITS_SPRITES`、第 664 行 `0x39` 改 `FDOTHER_ENDING_CREDITS_PALETTE`、第 701 行 `0x3B` 改 `FDOTHER_ENDING_FINAL_IMAGE`；fd2_play_final_chapter_30_ending 第 813 行 `tai_dat, 0, 3);` 的 `3` 改 `TAI_EMPTY`、第 815 行 `0x38` 改 `FDOTHER_CH30_ENDING_BACKDROP`。
   - `src/anim/anicine.c`：fd2_display_cinematic_image_with_fade 第 171 行 `0x65` 改 `FDOTHER_ATTRACT_SCROLL_PALETTE`；fd2_play_figani_char_intro_animation 第 238 行 `tai_dat, 0, 3);` 的 `3` 改 `TAI_EMPTY`；fd2_play_full_combat_cinematic 第 442 行 `banner_idx = 3;` 改 `banner_idx = TAI_EMPTY;`，第 495、499、503 行的索引 `0`、`1`、`2` 改 `BG_SPECIAL_CINEMATIC_LAYER_0`、`BG_SPECIAL_CINEMATIC_LAYER_1`、`BG_SPECIAL_CINEMATIC_LAYER_2`。
   - `src/anim/anispell.c`：fd2_play_ani_file_animation_sequence 第 61 行 `0x4e` 改 `FDOTHER_ANI_1_SFX_BANK`；fd2_play_class_promotion_cinematic 第 295、298、301 行的索引 `0`（`bg_dat, 0, 0);` 的最後一個 `0`）、`1`、`2` 改 `BG_SPECIAL_CINEMATIC_LAYER_0`、`BG_SPECIAL_CINEMATIC_LAYER_1`、`BG_SPECIAL_CINEMATIC_LAYER_2`（第 0 筆在 asm 是 `PUSH EBP`，換成值 0 的常數不改 codegen）。
   - `src/spell/spellcin.c`：fd2_animate_warp_teleport_char 第 658 行 `0x51` 改 `FDOTHER_WARP_SFX_BANK`；fd2_execute_special_attack_skill 第 1137 行 `bg_dat, 0, 0);` 的最後一個 `0`、第 1140 行 `1`、第 1143 行 `2` 改 `BG_SPECIAL_CINEMATIC_LAYER_0`、`BG_SPECIAL_CINEMATIC_LAYER_1`、`BG_SPECIAL_CINEMATIC_LAYER_2`。
   - `src/anim/aniui.c` fd2_animate_party_addition_with_appear_effect：第 672 行 `0x5F` 改 `FDOTHER_PARTY_JOIN_SFX_BANK`；第 674 行 `0, 9);` 改 `0, FDOTHER_PARTY_JOIN_FLASH_SPRITES);`。
   - `src/field/chevt2.c` fd2_chapter_event_handler_3d__ch26_wode_recruit：第 682 行 `0x2D` 改 `FDOTHER_WARD_JOIN_ANIM`。
   - `src/field/chinit.c` fd2_chapter_25_init：第 1402 行 `0x58` 改 `FDOTHER_EARTHQUAKE_SFX_BANK`。
   - `src/audio/audio.c` fd2_load_status_effect_sfx：第 104 行 `0, 0x50);` 的 `0x50` 改 `FDOTHER_SPELL_SFX_BANK`。
   - `src/ui_menu/menucfg.c` fd2_maybe_load_speed_mode_sfx_bank：第 415 行 `0x40` 改 `FDOTHER_SPEED_MODE_HIT_SFX_BANK`。
3. tests/：沒有改名，不必改。
4. build 後以關卡確認 FD2.EXE identical。

### 手動

無：本單位沒有腳本不做的 Ghidra 修改（新 enum 由 ghidra_apply.py 依 header 建在 /fd2/rsrc）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| param:fd2_load_dat_resource#2 | 0x0 | 6 | FDOTHER_BASE_PALETTE | 00010129, 00010136, 00025ee0, 00025eed, 00025f67, 00025f74 | FDOTHER.DAT 色盤；BG.DAT 與 FDTXT.DAT 的成員見個別決定 |
| param:fd2_load_dat_resource#2 | 0x1 | 4 | BG_SPECIAL_CINEMATIC_LAYER_1 | 0002790a, 0002791f, 00028dc9, 00028dde, 0002a321, 0002a336 | BG.DAT 第 1 層；0x25C7D 見個別決定 |
| param:fd2_load_dat_resource#2 | 0x2 | 4 | BG_SPECIAL_CINEMATIC_LAYER_2 | 00027924, 00027939, 00028de3, 00028df8, 0002a33b, 0002a350 | BG.DAT 第 2 層；0x25C97 見個別決定 |
| param:fd2_load_dat_resource#2 | 0x3 | 4 | TAI_EMPTY | 00028833, 0002883c, 00028c3c, 00028c4b, 0002c584, 0002c58f | TAI.DAT 空白佔位；0x25CB1 見個別決定 |
| param:fd2_load_dat_resource#2 | 0x65 | 4 | FDOTHER_ATTRACT_SCROLL_PALETTE | 0001f7c9, 0001f7de, 0001f9d2, 0001fb12, 0001fc0f | |
| param:fd2_load_dat_resource#2 | 0xd | 3 | FDOTHER_CAMP_MENU_ATLAS | 0002cc9a, 0002ccb6, 00025f48, 0002fcac | |
| param:fd2_load_dat_resource#2 | 0x6 | 2 | FDOTHER_PORTRAIT_SPRITES | 00025d19, 00025d2e | 0x1121A 見個別決定 |
| param:fd2_load_dat_resource#2 | 0x2e | 2 | FDOTHER_CH28_BG_TOP | 0001072f, 00010734, 00010749 | 0x24A58 見個別決定 |
| param:fd2_load_dat_resource#2 | 0x4 | 1 | FDOTHER_CHINESE_FONT | 00025ccb, 00025ce0 | |
| param:fd2_load_dat_resource#2 | 0x5 | 1 | FDOTHER_UI_ANIM_SPRITES | 00025ce5, 00025cfa | |
| param:fd2_load_dat_resource#2 | 0x7 | 1 | FDOTHER_TITLE_MENU_SPRITES | 0001fcb6, 0001fcc6 | |
| param:fd2_load_dat_resource#2 | 0x8 | 1 | FDOTHER_TITLE_MENU_PALETTE | 0001fccf, 0001fce4 | |
| param:fd2_load_dat_resource#2 | 0x9 | 1 | FDOTHER_PARTY_JOIN_FLASH_SPRITES | 000329be, 000329cf, 00032bee-00032bfd | |
| param:fd2_load_dat_resource#2 | 0xa | 1 | FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES | 0002cd94, 0002cda5 | |
| param:fd2_load_dat_resource#2 | 0xc | 1 | FDOTHER_SHOP_MENU_ATLAS | 0002e35c, 0002e393, 0002e39f | |
| param:fd2_load_dat_resource#2 | 0xe | 1 | FDOTHER_TOWN_MENU_ATLAS | 00030756, 0003076b | |
| param:fd2_load_dat_resource#2 | 0xf | 1 | FDOTHER_CH10_BG | 000106ae-000106c9, 0001085e, 00010871 | |
| param:fd2_load_dat_resource#2 | 0x10 | 1 | FDOTHER_CH18_BG_TOP | 0001066a, 00010749, 0001074c, 0001077b | |
| param:fd2_load_dat_resource#2 | 0x1d | 1 | FDOTHER_SHOP_MENU_ATLAS_STATE_3 | 0002e375, 0002e37e, 0002e393 | |
| param:fd2_load_dat_resource#2 | 0x1f | 1 | FDOTHER_COMMON_SFX_BANK | 00025c63, 00025c78 | |
| param:fd2_load_dat_resource#2 | 0x22 | 1 | FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM | 00024374, 00024385, 00024392 | |
| param:fd2_load_dat_resource#2 | 0x23 | 1 | FDOTHER_CH22_BG_TOP | 000106f8, 0001070b, 00010749 | |
| param:fd2_load_dat_resource#2 | 0x28 | 1 | FDOTHER_CH23_BG_TOP | 0001070f, 00010722, 00010749 | |
| param:fd2_load_dat_resource#2 | 0x2a | 1 | FDOTHER_CH24_BG | 000107d4, 000107ef, 00010804 | |
| param:fd2_load_dat_resource#2 | 0x2d | 1 | FDOTHER_WARD_JOIN_ANIM | 00035790, 000357a1, 000357b5 | |
| param:fd2_load_dat_resource#2 | 0x2f | 1 | 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES | 00024a72, 00024a7a, 00024a87 | FDSHAP.DAT 圖塊組 0x17（CH24 的圖塊組）的圖塊屬性 |
| param:fd2_load_dat_resource#2 | 0x36 | 1 | FDOTHER_ENDING_SPRITES | 0002bd76, 0002bd84 | |
| param:fd2_load_dat_resource#2 | 0x37 | 1 | FDOTHER_CH29_BG | 0001084a-0001085c, 00010871 | |
| param:fd2_load_dat_resource#2 | 0x38 | 1 | FDOTHER_CH30_ENDING_BACKDROP | 0002c59b, 0002c5a8, 0002c5ba | |
| param:fd2_load_dat_resource#2 | 0x39 | 1 | FDOTHER_ENDING_CREDITS_PALETTE | 0002c234, 0002c247, 0002c2b6 | |
| param:fd2_load_dat_resource#2 | 0x3a | 1 | FDOTHER_ENDING_CREDITS_SPRITES | 0002c220, 0002c230, 0002c2e7 | |
| param:fd2_load_dat_resource#2 | 0x3b | 1 | FDOTHER_ENDING_FINAL_IMAGE | 0002c357, 0002c37d | |
| param:fd2_load_dat_resource#2 | 0x3c | 1 | FDOTHER_ENDING_CREDITS_INTRO_IMAGE | 0002c1be, 0002c1e4 | |
| param:fd2_load_dat_resource#2 | 0x3f | 1 | FDOTHER_SHOP_MENU_ATLAS_STATE_5 | 0002e385, 0002e38e, 0002e393 | |
| param:fd2_load_dat_resource#2 | 0x40 | 1 | FDOTHER_SPEED_MODE_HIT_SFX_BANK | 0001a7da, 0001a7eb, 0001ea1a | |
| param:fd2_load_dat_resource#2 | 0x45 | 1 | CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP | 00024a3e, 00024a46, 00024a53 | FDFIELD.DAT CH24 的地圖 |
| param:fd2_load_dat_resource#2 | 0x4a | 1 | FDOTHER_TITLE_SPLASH_IMAGE | 0001f927, 0001f94a | |
| param:fd2_load_dat_resource#2 | 0x4c | 1 | FDOTHER_TITLE_SPLASH_PALETTE | 0001f8fd, 0001f912 | |
| param:fd2_load_dat_resource#2 | 0x4d | 1 | FDOTHER_TITLE_SFX_BANK | 0001f8d6, 0001f8e6, 0001fbd1 | |
| param:fd2_load_dat_resource#2 | 0x4e | 1 | FDOTHER_ANI_1_SFX_BANK | 0002043f, 00020446, 00020457 | |
| param:fd2_load_dat_resource#2 | 0x4f | 1 | FDOTHER_GAME_OVER_SPRITES | 00022e82, 00022eb8, 00022ede | |
| param:fd2_load_dat_resource#2 | 0x50 | 1 | FDOTHER_SPELL_SFX_BANK | 0001d4df, 0001d4f0 | |
| param:fd2_load_dat_resource#2 | 0x51 | 1 | FDOTHER_WARP_SFX_BANK | 00022269, 0002227a, 0002232b | |
| param:fd2_load_dat_resource#2 | 0x58 | 1 | FDOTHER_EARTHQUAKE_SFX_BANK | 00033983, 00033994, 000339eb | |
| param:fd2_load_dat_resource#2 | 0x5f | 1 | FDOTHER_PARTY_JOIN_SFX_BANK | 000329aa, 000329bb, 00032bcf | |
| param:fd2_load_dat_resource#2 | 0x63 | 1 | FDOTHER_ATTRACT_ANI_PALETTE | 0001f970, 0001f985 | |
| param:fd2_load_dat_resource#2 | 0x66 | 1 | FDOTHER_ATTRACT_FLASH_PALETTE | 0001fbd9, 0001fbee, 0001fbfc | |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:000278f4:0 | BG_SPECIAL_CINEMATIC_LAYER_0 | 檔名 0x278F8 是 BG.DAT，回傳 0x27905 寫進 `data_fd2_battle_special_cinematic_bg_layers[0]` |
| I:00028daf:0 | BG_SPECIAL_CINEMATIC_LAYER_0 | 檔名 0x28DB7 是 BG.DAT，回傳 0x28DC4 寫進第 0 項 |
| I:00025cff:0 | FDTXT_ALL_GAME_TEXT | 檔名 0x25D07 是 FDTXT.DAT，回傳 0x25D14 寫回 0x53A7D |
| I:00025c7d:0 | FDOTHER_CURSOR_SPRITES | 檔名 0x25C85 是 FDOTHER.DAT，回傳 0x25C92 寫回 0x53A4D |
| I:00025c97:0 | FDOTHER_MENU_DIALOG_BOX_SPRITES | 檔名 0x25C9F 是 FDOTHER.DAT，回傳 0x25CAC 寫回 0x53A89 |
| I:00025cb1:0 | FDOTHER_PALETTE_REMAP_TABLES | 檔名 0x25CB9 是 FDOTHER.DAT，回傳 0x25CC6 寫回 0x53A6D |
| I:0001121a:1 | DAT_OFFSET_TABLE_POS | 不是資源編號：0x1121A 加在編號 ×4 之後，是位移表在檔案中的起點 |
| I:00024a58:0 | 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET | 檔名 0x24A60 是 FDSHAP.DAT，回傳 0x24A6D 寫回 0x53A5D；圖塊組 0x17 是 CH24 的圖塊組 |
| I:00010bab:1 | FDFIELD_SPAWN_POS_TABLE | object2_00053a81 交來：0x10BAB 加在 chapter_id ×3 之後，0x10BB5 檔名 FDFIELD.DAT，0x10BC2 寫回 0x53A59 |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:00010129:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 色盤；BG.DAT 與 FDTXT.DAT 的成員見個別決定 |
| I:0001066a:1 | FDOTHER_CH18_BG_TOP |  |
| I:000106c9:0 | FDOTHER_CH10_BG |  |
| I:0001070b:1 | FDOTHER_CH22_BG_TOP |  |
| I:00010722:1 | FDOTHER_CH23_BG_TOP |  |
| I:00010734:1 | FDOTHER_CH28_BG_TOP | 0x24A58 見個別決定 |
| I:000107ef:0 | FDOTHER_CH24_BG |  |
| I:0001085c:0 | FDOTHER_CH29_BG |  |
| I:00010bab:1 | FDFIELD_SPAWN_POS_TABLE | object2_00053a81 交來：0x10BAB 加在 chapter_id ×3 之後，0x10BB5 檔名 FDFIELD.DAT，0x10BC2 寫回 0x53A59 |
| I:0001121a:1 | DAT_OFFSET_TABLE_POS | 不是資源編號：0x1121A 加在編號 ×4 之後，是位移表在檔案中的起點 |
| I:0001a7da:0 | FDOTHER_SPEED_MODE_HIT_SFX_BANK |  |
| I:0001d4df:0 | FDOTHER_SPELL_SFX_BANK |  |
| I:0001f7c9:0 | FDOTHER_ATTRACT_SCROLL_PALETTE |  |
| I:0001f8d6:0 | FDOTHER_TITLE_SFX_BANK |  |
| I:0001f8fd:0 | FDOTHER_TITLE_SPLASH_PALETTE |  |
| I:0001f927:0 | FDOTHER_TITLE_SPLASH_IMAGE |  |
| I:0001f970:0 | FDOTHER_ATTRACT_ANI_PALETTE |  |
| I:0001f9d2:0 | FDOTHER_ATTRACT_SCROLL_PALETTE |  |
| I:0001fb12:0 | FDOTHER_ATTRACT_SCROLL_PALETTE |  |
| I:0001fbd9:0 | FDOTHER_ATTRACT_FLASH_PALETTE |  |
| I:0001fc0f:0 | FDOTHER_ATTRACT_SCROLL_PALETTE |  |
| I:0001fcb6:0 | FDOTHER_TITLE_MENU_SPRITES |  |
| I:0001fccf:0 | FDOTHER_TITLE_MENU_PALETTE |  |
| I:00020446:0 | FDOTHER_ANI_1_SFX_BANK |  |
| I:00022269:0 | FDOTHER_WARP_SFX_BANK |  |
| I:00022e82:0 | FDOTHER_GAME_OVER_SPRITES |  |
| I:00024374:0 | FDOTHER_HIDDEN_STAGE_UNLOCK_ANIM |  |
| I:00024a3e:0 | CH24 * FDFIELD_RESOURCES_PER_CHAPTER + FDFIELD_TILE_MAP | FDFIELD.DAT CH24 的地圖 |
| I:00024a58:0 | 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_SHEET | 檔名 0x24A60 是 FDSHAP.DAT，回傳 0x24A6D 寫回 0x53A5D；圖塊組 0x17 是 CH24 的圖塊組 |
| I:00024a72:0 | 0x17 * FDSHAP_RESOURCES_PER_TILE_SET + FDSHAP_TILE_ATTRIBUTES | FDSHAP.DAT 圖塊組 0x17（CH24 的圖塊組）的圖塊屬性 |
| I:00025c63:0 | FDOTHER_COMMON_SFX_BANK |  |
| I:00025c7d:0 | FDOTHER_CURSOR_SPRITES | 檔名 0x25C85 是 FDOTHER.DAT，回傳 0x25C92 寫回 0x53A4D |
| I:00025c97:0 | FDOTHER_MENU_DIALOG_BOX_SPRITES | 檔名 0x25C9F 是 FDOTHER.DAT，回傳 0x25CAC 寫回 0x53A89 |
| I:00025cb1:0 | FDOTHER_PALETTE_REMAP_TABLES | 檔名 0x25CB9 是 FDOTHER.DAT，回傳 0x25CC6 寫回 0x53A6D |
| I:00025ccb:0 | FDOTHER_CHINESE_FONT |  |
| I:00025ce5:0 | FDOTHER_UI_ANIM_SPRITES |  |
| I:00025cff:0 | FDTXT_ALL_GAME_TEXT | 檔名 0x25D07 是 FDTXT.DAT，回傳 0x25D14 寫回 0x53A7D |
| I:00025d19:0 | FDOTHER_PORTRAIT_SPRITES | 0x1121A 見個別決定 |
| I:00025ee0:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 色盤；BG.DAT 與 FDTXT.DAT 的成員見個別決定 |
| I:00025f48:0 | FDOTHER_CAMP_MENU_ATLAS |  |
| I:00025f67:0 | FDOTHER_BASE_PALETTE | FDOTHER.DAT 色盤；BG.DAT 與 FDTXT.DAT 的成員見個別決定 |
| I:000278f4:0 | BG_SPECIAL_CINEMATIC_LAYER_0 | 檔名 0x278F8 是 BG.DAT，回傳 0x27905 寫進 `data_fd2_battle_special_cinematic_bg_layers[0]` |
| I:0002790a:0 | BG_SPECIAL_CINEMATIC_LAYER_1 | BG.DAT 第 1 層；0x25C7D 見個別決定 |
| I:00027924:0 | BG_SPECIAL_CINEMATIC_LAYER_2 | BG.DAT 第 2 層；0x25C97 見個別決定 |
| I:00028833:0 | TAI_EMPTY | TAI.DAT 空白佔位；0x25CB1 見個別決定 |
| I:00028c3c:1 | TAI_EMPTY | TAI.DAT 空白佔位；0x25CB1 見個別決定 |
| I:00028daf:0 | BG_SPECIAL_CINEMATIC_LAYER_0 | 檔名 0x28DB7 是 BG.DAT，回傳 0x28DC4 寫進第 0 項 |
| I:00028dc9:0 | BG_SPECIAL_CINEMATIC_LAYER_1 | BG.DAT 第 1 層；0x25C7D 見個別決定 |
| I:00028de3:0 | BG_SPECIAL_CINEMATIC_LAYER_2 | BG.DAT 第 2 層；0x25C97 見個別決定 |
| I:0002a321:0 | BG_SPECIAL_CINEMATIC_LAYER_1 | BG.DAT 第 1 層；0x25C7D 見個別決定 |
| I:0002a33b:0 | BG_SPECIAL_CINEMATIC_LAYER_2 | BG.DAT 第 2 層；0x25C97 見個別決定 |
| I:0002bd76:0 | FDOTHER_ENDING_SPRITES |  |
| I:0002c1be:0 | FDOTHER_ENDING_CREDITS_INTRO_IMAGE |  |
| I:0002c220:0 | FDOTHER_ENDING_CREDITS_SPRITES |  |
| I:0002c234:0 | FDOTHER_ENDING_CREDITS_PALETTE |  |
| I:0002c357:0 | FDOTHER_ENDING_FINAL_IMAGE |  |
| I:0002c584:0 | TAI_EMPTY | TAI.DAT 空白佔位；0x25CB1 見個別決定 |
| I:0002c59b:0 | FDOTHER_CH30_ENDING_BACKDROP |  |
| I:0002cc9a:0 | FDOTHER_CAMP_MENU_ATLAS |  |
| I:0002cd94:0 | FDOTHER_CHAPTER_INTRO_OVERLAY_SPRITES |  |
| I:0002e35c:1 | FDOTHER_SHOP_MENU_ATLAS |  |
| I:0002e37e:1 | FDOTHER_SHOP_MENU_ATLAS_STATE_3 |  |
| I:0002e38e:1 | FDOTHER_SHOP_MENU_ATLAS_STATE_5 |  |
| I:0002fcac:0 | FDOTHER_CAMP_MENU_ATLAS |  |
| I:00030756:0 | FDOTHER_TOWN_MENU_ATLAS |  |
| I:000329aa:0 | FDOTHER_PARTY_JOIN_SFX_BANK |  |
| I:000329be:0 | FDOTHER_PARTY_JOIN_FLASH_SPRITES |  |
| I:00033983:0 | FDOTHER_EARTHQUAKE_SFX_BANK |  |
| I:00035790:0 | FDOTHER_WARD_JOIN_ANIM |  |
