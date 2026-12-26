# program_info/rsrc.md

判斷者：agent
commit：4f5d16f7f

## L3-4 2:a0760a6b92cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `src/rsrc/rsrc.c` 負責把資源檔搬進記憶體：共用載入函式、進入戰場的載入、戰場背景、地圖小圖快取 | src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource；src src/rsrc/rsrc.c:335-453 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:102-189 fd2_load_chapter_background_layers；src src/rsrc/rsrc.c:226-296 fd2_load_map_sprites_to_cache | 修改 | 原本列舉六個 DAT 檔，漏了 FIGANI、BG、TAI；檔案清單改由檔名字串表列出 |
| 資源檔的格式與編號見 overview.md | repo resource_info/overview.md | 改成連結 | 原本只寫檔名，沒有連結 |

## L6-10 4:e1390e63c4b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 大部分資源檔經由 `fd2_load_dat_resource`，ANI.DAT、FDICON.B24、FD2.TMP 由使用的函式自己開檔 | ghidra 0x2049C fd2_play_ani_file_animation_sequence；ghidra 0x10A25 fd2_load_chapter_battle_data；ghidra 0x10C23 fd2_place_spawn_group_and_dump_tmp；run 列出 fopen（0x36FCC）的全部交叉參考，遊戲程式共 22 處 | 修改 | 原寫「所有從資源檔取資料的路徑最終都經過核心載入器」，ANI.DAT 與 FDICON.B24 都不經過它 |
| ANI.DAT 邊讀邊播 | src src/anim/anispell.c:70-80 fd2_play_ani_file_animation_sequence；repo resource_info/ani.md | 改成連結 | 細節在 ani.md |
| 有八個函式會開 FDICON.B24 | run 0x36FCC 的交叉參考中開 FDICON.B24 的有 0x10351、0x10A25、0x10B69、0x2CBA9、0x3036D、0x3159E、0x31BEF、0x322CC，共八個函式 | 修改 | 原本只說 FDICON.B24 直接開檔，補上函式數與連結 |
| FD2.TMP 是地圖小圖快取的暫存檔 | ghidra 0x10C23-0x10C3B fd2_place_spawn_group_and_dump_tmp；ghidra 0x2912C-0x29151 fd2_restore_map_sprite_cache_from_tmp | 保留 | |

## L14-24 11:95b62c39fa98

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_load_dat_resource` 取出一筆資源，放進新配置的記憶體 | ghidra 0x111BA fd2_load_dat_resource | 保留 | |
| `fd2_load_chapter_battle_data` 載入一張戰場地圖的全部資料並建立單位陣列 | ghidra 0x1088D fd2_load_chapter_battle_data | 保留 | |
| `fd2_load_chapter_background_layers` 載入背景圖，只有部分章節有 | ghidra 0x10652 fd2_load_chapter_background_layers；ghidra 0x1084A-0x10888 fd2_load_chapter_background_layers | 修改 | 原本沒說其他章節不載入 |
| `fd2_place_spawn_group_and_dump_tmp` 讓出場群組進場並寫 FD2.TMP | ghidra 0x10B4E fd2_place_spawn_group_and_dump_tmp | 保留 | |
| `fd2_load_map_sprites_to_cache` 確保一個形態的小圖在快取中並回傳格號 | ghidra 0x11019 fd2_load_map_sprites_to_cache | 保留 | |
| `fd2_restore_map_sprite_cache_from_tmp` 讀回整個快取 | ghidra 0x29117 fd2_restore_map_sprite_cache_from_tmp | 保留 | |
| `fd2_dialog_open_speaker_portrait` 載入頭像並滑入對話框 | ghidra 0x1956B fd2_dialog_open_speaker_portrait | 保留 | |
| `fd2_load_and_fade_in_cinematic_image` 播放一段 ANI.DAT 動畫再淡出到全黑 | ghidra 0x1F81E fd2_load_and_fade_in_cinematic_image；src src/anim/aniend.c:153-182 fd2_title_attract_and_main_menu | 修改 | 原寫「結局過場」，實際只用在片頭 |
| `fd2_load_chapter_shop_item_ids` 取出目前商店的商品清單 | ghidra 0x2D392 fd2_load_chapter_shop_item_ids | 保留 | |

## L28-38 9:2e45d02648f3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原型與三個參數的意義，`buf` 不是 0 時先釋放 | src src/rsrc/rsrc.c:33-40 fd2_load_dat_resource；ghidra 0x111C7-0x111D5 fd2_load_dat_resource | 修改 | 參數名原為 `old_buf`，改成 `src/` 的 `buf` |
| 以 `rb` 開檔，移到 `index × 4 + 6` 讀兩個 4-byte 位移，相減是大小 | ghidra 0x111D8-0x1123A fd2_load_dat_resource | 保留 | |
| 大小寫進 0x53BFF，再配置同樣大小的記憶體 | ghidra 0x1123C-0x11255 fd2_load_dat_resource；ghidra 0x53BFF data_fd2_resource_last_loaded_resource_size | 保留 | |
| 移到起點讀入整筆資料，關檔 | ghidra 0x11278-0x1129F fd2_load_dat_resource | 保留 | |

## L40-45 5:14412d4a0e7d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不檢查 `index` 是否超出筆數 | ghidra 0x11213-0x1123A fd2_load_dat_resource | 修改 | 原本沒有寫，補上 |
| 開檔失敗與配置不到放資料的記憶體時印出訊息並結束，不先切回文字模式 | ghidra 0x111EB-0x11200, 0x1125A-0x11273 fd2_load_dat_resource；ghidra 0x500E1, 0x500FC | 修改 | 原寫訊息是 `Out of Memory`，補上完整開頭，並補上不切回文字模式 |
| 兩處都跳到 `fd2_load_save_and_init_engine` 的 `exit(1)`，`src/` 寫成呼叫 | ghidra 0x1005E fd2_load_save_and_init_engine；src src/rsrc/rsrc.c:43-46,60-63 fd2_load_dat_resource | 修改 | 原本用一長句說明哪一段共用、與 `main` 無關，改成一句 |
| 本函式以外只有 `fd2_set_bgm_track_with_fade` 讀取大小，當作 `VMM_lock` 的長度 | ghidra 0x25A07 fd2_set_bgm_track_with_fade；run 0x53BFF 的交叉參考只有 0x1123C、0x1124A、0x11285、0x25A07；src src/audio/audio.c:63-65 fd2_set_bgm_track_with_fade | 修改 | 原寫 DPMI lock，改成實際呼叫的函式名 |

## L49-59 11:abb7e8f031c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDTXT、FDOTHER、FDFIELD、FDSHAP、DATO、FDMUS 檔名字串的位址 | ghidra 0x51A43 data_fd2_string_resource_filename_fdtxt_dat；ghidra 0x51A4D data_fd2_string_resource_filename_fdother_dat；ghidra 0x51A59 data_fd2_string_resource_filename_fdfield_dat；ghidra 0x51A65 data_fd2_string_resource_filename_fdshap_dat；ghidra 0x51A70 data_fd2_string_resource_filename_dato_dat；ghidra 0x51A79 data_fd2_string_resource_filename_fdmus_dat | 修改 | 原寫以 table.md 為正本，但 table.md 只列一個代表，改成在這裡逐一列出 |
| BG、FIGANI、TAI 檔名字串的位址 | ghidra 0x52381 data_fd2_string_resource_filename_bg_dat；ghidra 0x52388 data_fd2_string_resource_filename_figani_dat；ghidra 0x52393 data_fd2_string_resource_filename_tai_dat | 修改 | 原本漏列這三個檔 |

## L63-64 2:6ee997abb9cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數是 `chapter_id`；呼叫它的有三處 | ghidra 0x205FF fd2_init_battle_state_for_chapter；ghidra 0x25870 fd2_chapter_30_end；ghidra 0x2C437 fd2_play_final_chapter_30_ending；run 0x1088D 的交叉參考只有這三處 | 修改 | 原寫「每章開戰前呼叫一次」，但第 30 章結束場景與結局也會呼叫 |

## L66-75 10:63616331faa0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先載入背景，背景依目前章節的全域決定 | ghidra 0x108A6 fd2_load_chapter_battle_data；ghidra 0x106AE fd2_load_chapter_background_layers；ghidra 0x53C03 data_fd2_chapter_current_chapter_id | 修改 | 補上它不看參數 |
| FDTXT.DAT 第 `chapter_id + 1` 筆 | ghidra 0x108AB-0x108C4 fd2_load_chapter_battle_data | 保留 | |
| FDFIELD.DAT 三筆的編號，以及地圖寬高的來源 | ghidra 0x108C9-0x10932 fd2_load_chapter_battle_data | 修改 | 區段名稱是舊的，改用 `src/` 的說法 |
| 依 `tile_set_id` 載入 FDSHAP.DAT 的兩筆 | ghidra 0x10937-0x1096F fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:371-377 fd2_load_chapter_battle_data | 修改 | 原本稱為 `scene_id` |
| 呼叫 `fd2_battle_reset_tile_transient_state` | ghidra 0x10974-0x1097A fd2_load_chapter_battle_data | 保留 | |
| 我方欄位數與出場紀錄數的來源，單位數先設成我方欄位數 | ghidra 0x10982-0x1099A fd2_load_chapter_battle_data | 修改 | 原寫「出戰人數」「field char 記錄數」，並補上單位數的初值 |
| 釋放舊快取與單位陣列，配置 0x1E00 bytes（96 × 0x50） | ghidra 0x109A0-0x109DB fd2_load_chapter_battle_data；src src/include/common.h:36,39 | 保留 | |
| 開啟 FDICON.B24，依序填滿我方欄位 | ghidra 0x10A1B-0x10B17 fd2_load_chapter_battle_data | 保留 | |
| 釋放出場位置表，再放置群組 0 | ghidra 0x10B24-0x10B3E fd2_load_chapter_battle_data | 保留 | |

## L77-84 6:6f0b36c5821f

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單位陣列配置失敗或 FDICON.B24 開檔失敗時，先切回文字模式再印訊息並結束 | ghidra 0x109E0-0x10A06, 0x10A30-0x10A56 fd2_load_chapter_battle_data | 保留 | |
| 每格複製一名隊員並重設位置、小圖、狀態、掉落物，重新計算數值 | ghidra 0x10A77-0x10AD5 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:429-444 fd2_load_chapter_battle_data | 修改 | 原寫「從共用選單隊伍樣板複製角色」，改成隊伍名單並補上重設的項目 |
| 隊員的出場位置排在所有出場紀錄的位置之後 | ghidra 0x10A5B-0x10A6A fd2_load_chapter_battle_data | 修改 | 原本沒有寫 |
| 留空的欄位清為 0 並標記為死亡，不佔用出場位置 | ghidra 0x10B06-0x10B17 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:423-446 fd2_load_chapter_battle_data | 修改 | 原本只說空格清零並標記為死 |
| 兩種留空的條件：名單用完；第 1～13 章的第 7 格留給鐵諾 | ghidra 0x10AE1-0x10B00 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:423-425 fd2_load_chapter_battle_data | 修改 | 原本沒有寫出條件 |

## L86-88 3:6eae3fa8741f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三筆資料的欄位見 fdfield.md | repo resource_info/fdfield.md | 改成連結 | 原本列出舊的區段名稱並只寫檔名 |
| 讀取戰場存檔時由 `fd2_load_save_and_init_engine` 自己載入 | ghidra 0x10156-0x10270 fd2_load_save_and_init_engine；repo resource_info/overview.md | 改成連結 | 原本沒有提到這條路徑 |

## L92-96 4:1982aec2ef6a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開啟 FDICON.B24，重新載入目前章節的出場位置表 | ghidra 0x10B5F-0x10BC2 fd2_place_spawn_group_and_dump_tmp | 修改 | 原本沒有寫 |
| 逐筆比較出場紀錄 +0x15 的 `spawn_group`，相等才建立單位 | ghidra 0x10BCC-0x10BF6 fd2_place_spawn_group_and_dump_tmp；ghidra 0x10C50 fd2_init_runtime_char_for_battle | 修改 | 原本只說放置指定群組的單位，補上判斷方式；這個欄位不是種族 |
| 最後把整個快取寫進 FD2.TMP | ghidra 0x10C19-0x10C44 fd2_place_spawn_group_and_dump_tmp | 保留 | |
| 群組 0 由進入戰場時放置，其他由開場、事件與結束場景放置 | ghidra 0x10B3E fd2_load_chapter_battle_data；run 0x10B4E 的呼叫者有各章的 init、end 與事件函式；repo resource_info/fdfield.md | 改成連結 | 原寫「章節 init 與各章事件 handler」，漏了結束場景 |

## L100-107 7:bb3f79f56d27

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先釋放並清空兩個緩衝區；沒有背景的章節不載入任何東西 | ghidra 0x1066C-0x106A4, 0x1084A-0x10888 fd2_load_chapter_background_layers | 修改 | 原寫「其餘用 idx 0x10」，其實 0x10 只是第 18 章的初值，其他章節直接返回 |
| 哪一章用哪一筆、大小與內容見 fdother.md | repo resource_info/fdother.md | 改成連結 | 原本在這裡重複列出編號與大小 |
| 第 10、25、26、29、30 章：圖原樣載入，另配 320×200 的工作緩衝區 | ghidra 0x106AE-0x106CB, 0x1085E-0x10883 fd2_load_chapter_background_layers；ghidra 0x4EB96-0x4EB9C fd2_blit_buffer_with_per_row_offset；ghidra 0x11F6A-0x11F70 fd2_composite_battle_tile_map；data FDOTHER.DAT[0xF]；data FDOTHER.DAT[0x37] | 修改 | 原本以 chapter_id 當章號，改用章號 |
| 第 18、22、23、28 章：上下兩筆解碼後拼成比視窗大的圖，另一個緩衝區只暫放資源 | ghidra 0x106F8-0x107C5 fd2_load_chapter_background_layers | 修改 | 原本以 chapter_id 當章號，改用章號 |
| 第 24 章：312×192 的森林圖 | ghidra 0x107DD-0x10831 fd2_load_chapter_background_layers；data FDOTHER.DAT[0x2A] | 修改 | 原本以 chapter_id 0x17 當章號，改用章號 |
| 兩個緩衝區的位址 | ghidra 0x53AFF data_fd2_graphics_map_bg_buffer_ptr；ghidra 0x53B03 data_fd2_graphics_animated_bg_buffer_ptr | 保留 | |

## L109-113 4:8a31ecedf3ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 24 章載入後立刻往下捲動一次 | ghidra 0x1083B-0x1083D fd2_load_chapter_background_layers；ghidra 0x24D22 fd2_scroll_map_bg_down_by_rows；src src/dialog/dialog.c:1142-1150 fd2_scroll_map_bg_down_by_rows | 保留 | |
| 讀取戰場存檔與第 23 章的結束場景也呼叫本函式，後者載入第 24 章的背景 | ghidra 0x101D7 fd2_load_save_and_init_engine；ghidra 0x24A9A fd2_chapter_23_end；src src/field/chend2.c:568,603 fd2_chapter_23_end | 修改 | 原本沒有寫這兩個呼叫者 |
| 由 `fd2_composite_battle_tile_map` 畫到地圖後面 | src src/gfx/rndscene.c:1407-1472 fd2_composite_battle_tile_map；ghidra 0x11FB3, 0x1203A, 0x120D5 fd2_composite_battle_tile_map | 保留 | |

## L117-119 3:fda7edc790b5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快取 0x32A00 bytes，戰場、城鎮、隊伍清單的小圖都取自這裡 | ghidra 0x110A3-0x110B0 fd2_load_map_sprites_to_cache；ghidra 0x53A61 data_fd2_map_sprite_cache；src src/gfx/rndscene.c:341-342；src src/gfx/rndmenu.c:157-160 | 保留 | |
| 最多 40 格，每格 12 張，開頭是位移表 | src src/include/rsrc.h:13-16；ghidra 0x1102E, 0x110FA fd2_load_map_sprites_to_cache；repo resource_info/fd2_tmp.md | 改成連結 | 原本重複寫出完整佈局 |

## L121-127 6:8e94d3a10cb5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個全域的位址與內容 | ghidra 0x53BDF data_fd2_resource_map_sprite_cache_count；ghidra 0x539EC data_fd2_resource_map_sprite_cache_buffer_used；ghidra 0x53B17 data_fd2_resource_map_sprite_cache_form_id_list；ghidra 0x11105-0x1110B, 0x11138, 0x11198-0x111AB fd2_load_map_sprites_to_cache | 修改 | 原本沒有位址，改成表格 |

## L131-136 5:fadef5afcda2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次呼叫都先讀檔案的位移表，算出 12 張圖的位置與總長度 | ghidra 0x11033-0x11088 fd2_load_map_sprites_to_cache；data FDICON.B24+0x0 | 修改 | 原寫已在快取時「不做 I/O」，其實讀完位移表才查找；開頭 6 bytes 原寫 magic，其實是寬、高、張數三個 uint16 |
| 格數是 0 時配置快取，圖放在位移表之後，回傳 0 | ghidra 0x11090-0x11112 fd2_load_map_sprites_to_cache | 保留 | |
| 已在快取時回傳原來的格號，不再讀圖 | ghidra 0x11117-0x11133 fd2_load_map_sprites_to_cache | 保留 | |
| 其他情形接在尾端，回傳新格號 | ghidra 0x11138-0x111B0 fd2_load_map_sprites_to_cache | 保留 | |

## L138-141 3:5d726abc6d1c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 格號存進 `sprite_slot`；城鎮等處依隊伍名單載入，不使用回傳值 | src src/rsrc/rsrc.c:435 fd2_load_chapter_battle_data；src src/battle/btl_init.c:204 fd2_init_runtime_char_for_battle；src src/life/main.c:484-487 fd2_load_save_and_init_engine；src src/field/chtrans.c:359-368 fd2_chapter_transition_menu；src src/save/save.c:563-573 fd2_load_state_from_selected_slot | 修改 | 原本沒有寫 |
| 重建快取時先釋放，再把格數設成 0 | src src/field/chtrans.c:353-358 fd2_chapter_transition_menu；src src/util/misc.c:379-381 fd2_pin_required_char_to_party_slot1；ghidra 0x10A11 fd2_load_chapter_battle_data | 修改 | 原本沒有寫 |
| 不檢查格數、容量、配置與讀檔 | ghidra 0x11043-0x1105E, 0x110A3-0x110D9, 0x11138-0x11166 fd2_load_map_sprites_to_cache | 修改 | 原本沒有寫 |

## L145-148 4:3eac489abed4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 演出開始時釋放快取，結束時重新配置並讀回 | src src/anim/anicine.c:387-388,576 fd2_play_full_combat_cinematic；src src/anim/anispell.c:670,973 fd2_play_spell_cast_sequence；src src/spell/spellcin.c:1042,1221 fd2_execute_special_attack_skill；ghidra 0x29136-0x29151 fd2_restore_map_sprite_cache_from_tmp | 修改 | 原寫演出會「釋放並改寫」快取，其實只有釋放 |
| 這段期間三個全域保持不變 | run 0x53BDF、0x539EC、0x53B17 的交叉參考中，遊戲程式的寫入只在載入函式與重建快取的函式，演出函式都不寫 | 修改 | 原本沒有寫 |
| 結局的劇情對戰不釋放也不讀回 | src src/anim/anicine.c:387-392,569-576 fd2_play_full_combat_cinematic；ghidra 0x29098 fd2_play_full_combat_cinematic | 修改 | 原本沒有寫這個例外 |
| 寫入與讀回的函式見 fd2_tmp.md | repo resource_info/fd2_tmp.md | 改成連結 | 原本重複說明，而且漏了讀取戰場存檔時的寫入 |

## L154-158 4:949232d9a249

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三塊緩衝區、滑入的畫格與收起的方式 | repo program_info/dialog.md | 改成連結 | 正本是 dialog.md；原本在這裡重述一次 |
| 載入頭像，左右翻轉後畫上去，再滑入對話框 | ghidra 0x1966A-0x196C7 fd2_dialog_open_speaker_portrait | 修改 | 補上左右翻轉 |
| 0x80～0x84 是城鎮設施的說話者，位置固定在上半部，其他編號畫在下方對話框 | ghidra 0x195FC-0x19660 fd2_dialog_open_speaker_portrait；src src/include/common.h:515-519；repo resource_info/dato.md | 改成連結 | 原寫「五個固定座標的劇情角色特例」，其實是城鎮設施的說話者 |

## L162-167 5:f70e47db5aa9

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有 `fd2_title_attract_and_main_menu` 呼叫，用在片頭 | ghidra 0x1FAE8, 0x1FB49, 0x1FB6C fd2_title_attract_and_main_menu；run 0x1F81E 的交叉參考只有這三處 | 修改 | 原寫「用於結局過場」 |
| `palette_idx` 不是 −1 時清畫面並載入調色盤；沒有呼叫者傳 −1 | ghidra 0x1F828-0x1F85A fd2_load_and_fade_in_cinematic_image；ghidra 0x1FAE2, 0x1FB43, 0x1FB51, 0x1FB66, 0x1FB74, 0x1FB89 fd2_title_attract_and_main_menu；src src/anim/aniend.c:153-182 fd2_title_attract_and_main_menu | 修改 | 補上沒有呼叫者傳 −1 |
| 套用調色盤、播放動畫，再淡出到全黑 | ghidra 0x1F85F-0x1F87F fd2_load_and_fade_in_cinematic_image | 保留 | |
| 結尾沒有 `RET`，直接接著執行 `fd2_play_palette_fade_to_black`，`src/` 寫成呼叫 | ghidra 0x1F87F fd2_load_and_fade_in_cinematic_image；ghidra 0x1F882 fd2_play_palette_fade_to_black；src src/rsrc/rsrc.c:634 fd2_load_and_fade_in_cinematic_image | 保留 | |
| 沒有用到的 −1 設定見 C061 | repo cut_content/code.md | 改成連結 | 新增的連結 |

## L171-176 5:188205b97a8a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依游標選清單，1 武器店最多 12 項、3 道具店最多 8 項、其他神秘商店最多 8 項 | ghidra 0x2D3A0-0x2D3CA fd2_load_chapter_shop_item_ids；src src/include/ui_menu.h:24-29 | 保留 | |
| 取自目前城鎮的資料，遇到 0xFF 停止，回傳項數 | ghidra 0x2D3CF-0x2D3F8 fd2_load_chapter_shop_item_ids；ghidra 0x54137 data_fd2_chapter_town_active_metadata_entry_ptr | 修改 | 原稱「章節 intro metadata」，是舊名稱 |
| 唯一的呼叫者是 `fd2_run_town_shop_menu` | ghidra 0x2E4E9 fd2_run_town_shop_menu；run 0x2D392 的交叉參考只有這一處 | 修改 | 原本沒有寫 |
| 各章商品與商店流程的正本 | repo assets/tables/chapter_town_metadata.md；repo program_info/town_menu.md | 改成連結 | 原本只寫檔名 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」清單 | src src/rsrc/rsrc.c:33 fd2_load_dat_resource | 刪除 | 與函式表及各節重複；函式與資料的位址都保留在各自的段落 |
| 事件與出場紀錄各區段的舊名稱，以及「章節生命週期與事件派遣見 `field.md`」 | repo resource_info/fdfield.md | 刪除 | 原在「章節資源總管」結尾；區段名稱已過時，欄位與事件流程都由 fdfield.md 說明並連結 |
| 「為何不把所有 caller 都歸到資源系統」整節 | src src/life/main.c:376 fd2_load_save_and_init_engine | 刪除 | 說的是文件怎麼分類，不是遊戲行為；其中說讀檔函式與載入函式的呼叫者分布在 save、CRT、battle 等模組，也與 `src/` 的位置不符 |
