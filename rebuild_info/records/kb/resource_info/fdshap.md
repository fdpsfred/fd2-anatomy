# resource_info/fdshap.md

判斷者：agent
commit：cfad94b41

## L3-7 4:6321b3f748ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 內容是戰場地圖的圖磚組，每組一張 24×24 圖磚圖與每個圖磚 4 bytes 的屬性表 | src src/include/rsrc.h:166-173；src src/include/battle.h:44-61；data FDSHAP.DAT[0]；data FDSHAP.DAT[1] | 修改 | 原寫「每章戰鬥場景」；結局與序章的三張地圖也各有一組 |
| 每格用哪個圖磚由 FDFIELD.DAT 的地圖決定，逐格拼出畫面 | ghidra 0x12239-0x12261, 0x121EC-0x1222E fd2_composite_battle_tile_map；src src/include/battle.h:100-124 | 修改 | 原文多一句「並非單張預算圖」，是在否定別的說法，拿掉 |
| 檔案 3,557,794 bytes、66 筆、LLLLLL archive | data FDSHAP.DAT+0x0-0x111；repo resource_info/overview.md | 保留 | |

## L11-25 12:91aaeceee3f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖磚組編號是 FDFIELD.DAT 第 chapter_id × 3 + 1 筆的第一個 byte | ghidra 0x10937-0x1096F fd2_load_chapter_battle_data；src src/include/field.h:110-111；src src/rsrc/rsrc.c:354-377 fd2_load_chapter_battle_data | 修改 | 原本稱 `shap_id`，改用 src/ 的欄位名稱 `tile_set_id` |
| 編號 × 2 是圖磚圖、× 2 + 1 是屬性表，分別載入到兩個全域指標 | ghidra 0x10942-0x10955, 0x1095C-0x1096F fd2_load_chapter_battle_data；ghidra 0x53A5D data_fd2_battle_scene_tile_gfx_ptr；ghidra 0x53A69 data_fd2_tile_attribute_table_ptr | 修改 | 屬性表原寫 `tile_attribute_flags`，程式中沒有這個名稱，改成實際的全域名稱與位址 |
| 進入地圖時兩筆都載入，讀取戰場進度時由另一個函式載入 | ghidra 0x10942-0x1096F fd2_load_chapter_battle_data；ghidra 0x10233-0x1026B fd2_load_save_and_init_engine；src src/life/main.c:450-458 fd2_load_save_and_init_engine | 修改 | 原文沒有寫載入時機，補上 |
| 全螢幕戰鬥演出先釋放圖磚圖，回到地圖時只重新載入圖磚圖 | ghidra 0x28B0B-0x28B19, 0x29075-0x29093 fd2_play_full_combat_cinematic；ghidra 0x2A856-0x2A864, 0x2B57B-0x2B59A fd2_play_spell_cast_sequence；ghidra 0x27771-0x2777F, 0x27F5D-0x27F82 fd2_execute_special_attack_skill；ghidra 0x2800C-0x2801A, 0x284AB-0x284CA fd2_execute_summon_spell_cast；ghidra 0x287C7-0x287D5, 0x289E5-0x28A04 fd2_play_figani_char_intro_animation | 修改 | 補上；檔名字串的 11 處引用全部看過，寫入屬性表指標的只有上面兩個載入函式與第 23 章結尾 |
| 第 23 章結尾直接載入 FDFIELD[69]、FDSHAP[46]、FDSHAP[47]，不經過圖磚組編號 | ghidra 0x24A3E-0x24A87 fd2_chapter_23_end；src src/field/chend2.c:592-601 fd2_chapter_23_end | 修改 | 原文用「mid-switch」「Phase 2」描述，並夾帶章節編號遞增的細節；那屬於第 23 章的文件，這裡只留與選檔有關的部分 |

## L29-29 1:e079a447080a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每張地圖用自己的一組，tile_set_id 等於 chapter_id | run 逐張讀 FDFIELD.DAT 第 chapter_id × 3 + 1 筆的第一個 byte，33 筆依序是 0–32 | 修改 | 原寫「0 unused、0 共用、完整 1:1 對應」，意思相同，改成一句白話 |

## L31-65 35:0133dcdb7ae1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 33 組的編號、圖磚數、屬性筆數 | compare 圖磚組 | 修改 | 原表只有編號，且後四欄都能互相推算；改成同時列出每組的圖磚數與屬性筆數，去掉 FDFIELD 編號（正本在 fdfield.md） |
| 地圖名稱：chapter_id 0 起是第 1 章，30 是結局地圖，31、32 是序章的第二、第一個場景 | src src/include/common.h:61-63；src src/field/chinit.c:57,102 fd2_chapter_01_init；src src/anim/aniend.c:766 fd2_play_final_chapter_30_ending | 修改 | 原寫 ch1、ending_map、prologue_map_b 等代號，改成中文 |

## L67-69 3:08b50d9cf52f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖放置的圖磚編號都在圖磚數與屬性筆數的範圍內 | run 解析 FDFIELD.DAT 33 張地圖的每一格（tile_word 低 10 bit），與同一組的圖磚數、屬性筆數比較，33 張都在範圍內 | 修改 | 原文把第 1 章的「288 個圖磚」與「300 筆屬性」分寫兩處而沒有說明為何不同，補上 |
| 結局地圖的圖磚圖與第 11 章相同，屬性表不同 | data FDSHAP.DAT[20]；data FDSHAP.DAT[60]；data FDSHAP.DAT[21]；data FDSHAP.DAT[61] | 修改 | 原寫每組獨佔、沒有共用；編號確實不共用，但內容有重複，補上 |
| 結局地圖與序章第二個場景的屬性表相同，200 筆全是 0 | data FDSHAP.DAT[61]；data FDSHAP.DAT[63] | 修改 | 補上 |

## L73-82 9:6bf20cdd6737

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔頭是寬、高、圖磚數三個 u16，之後是每個圖磚的 int32 位置，從本筆開頭算起 | ghidra 0x139AC-0x139B5, 0x13A10-0x13A1C fd2_convert_battle_tiles_to_24px；src src/include/gfx.h:586-598；run 解析 33 張圖磚圖，寬高都是 24，第一個位置都等於 6 + 4 × 圖磚數 | 保留 | |
| 像素資料依編號順序緊接排列 | run 逐一解碼 33 張圖磚圖的每個圖磚，每一列都恰好在第 24 欄結束，資料結尾等於下一個圖磚的開頭或本筆結尾 | 修改 | 原本只說第 1 章的 288 個圖磚都解得開；33 張全部解過，並補上排列方式 |
| 圖磚是 RLE 4-op 指令流，沒有寬高檔頭 | ghidra 0x4DEDA-0x4DF4B fd2_tile_blit_24x24_passthrough；repo resource_info/codecs.md | 改成連結 | 編碼的正本在 `codecs.md`；原文重複說了三次 |

## L84-86 3:164edd4e666d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 平常的地圖直接從壓縮資料逐格畫 | ghidra 0x121EC-0x12225 fd2_composite_battle_tile_map | 修改 | 原寫由 `fd2_convert_battle_tiles_to_24px` 消費圖磚圖；平常畫地圖不經過它，它只供縮放繪製使用 |
| 兩個以縮放方式畫地圖的函式先把整張圖磚圖解開，每個圖磚 576 bytes | ghidra 0x2004B fd2_open_tactical_overview_zoom；ghidra 0x21586 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x1399C-0x13A3F fd2_convert_battle_tiles_to_24px；src src/ui_menu/menufld.c:490,517 fd2_open_tactical_overview_zoom；src src/spell/spellcin.c:89,117-123 fd2_cast_earthquake_spell_with_screen_shake | 修改 | 同上；全程式只有這兩處呼叫它 |

## L90-100 9:c4bf54b7a513

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有檔頭，每個圖磚 4 bytes，以圖磚編號為索引 | ghidra 0x12E7D-0x12E8E fd2_read_tile_attribute_at_pos；src src/include/battle.h:53-68 | 保留 | |
| terrain_class 的值是 0–5，cinematic_terrain 是 0–0x37，reserved_03 都是 0 | run 讀 33 張屬性表共 9366 筆，+1 出現 0–5，+2 出現 0–0x37 之間的 40 種值，+3 全部是 0 | 修改 | 數值範圍沒有錯；欄位改用 src/ 的名稱，並拿掉「恰落在」「純結構補齊」之類的說法 |
| reserved_03 沒有程式使用，見 C029 | repo cut_content/story.md；src src/battle/battle.c:815-834 fd2_read_tile_attribute_at_pos；src src/include/battle.h:61；ghidra 0x12247 fd2_composite_battle_tile_map；ghidra 0x12B52 fd2_blit_animated_tile_at_pos；ghidra 0x4E17B-0x4E182 fd2_flood_fill_neighbor_step；ghidra 0x4E33D-0x4E344 fd2_pathfind_neighbor_step_with_tiebreak | 改成連結 | 補上連結；查詢函式會抄出這一格，但沒有呼叫者讀它，細節在 C029 |
| 依座標查一格的函式填 8 bytes：圖磚編號、事件編號、屬性 4 bytes | ghidra 0x12E46-0x12EA2 fd2_read_tile_attribute_at_pos；src src/include/battle.h:139-153 | 修改 | 原寫 +2 是「5-bit terrain_class」；它是地圖格子上的事件編號，與地形類別無關 |

## L104-111 8:f18d613cfd8e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x04、0x08 是兩格動畫，圖磚編號加 n 或 2n | ghidra 0x12250-0x12261, 0x121E2-0x121E6 fd2_composite_battle_tile_map | 修改 | 原寫每 tick 加 1、加 2，會讓人以為一直累加；其實是在兩張圖之間來回切換 |
| 0x10 是較慢的兩格動畫，編號加相位的一半，相位 0–3 | ghidra 0x121CB-0x121DD fd2_composite_battle_tile_map；ghidra 0x53C0B data_fd2_graphics_ambient_anim_phase；src src/gfx/palette.c:318-331 fd2_tick_map_anim_phases | 修改 | 原寫「palette half-step」；它換的是圖磚，不是調色盤 |
| 0x20 是寶箱，0x40 是埋藏的寶物 | ghidra 0x190E6-0x19148 fd2_handle_tile_event_interaction；src src/include/battle.h:80-89 | 修改 | 原本只寫「event-class」 |
| 0x80 是會蓋住角色的圖磚，例如屋頂、柱子、火焰 | ghidra 0x12B6B-0x12B7A fd2_blit_animated_tile_at_pos；data FDSHAP.DAT[0]；data FDSHAP.DAT[18]；data FDSHAP.DAT[40] | 修改 | 原寫「renderable（是否畫這個圖磚）」；畫底圖時每個圖磚都會畫，這個位元只決定角色畫完後要不要再蓋上去。例子是把圖磚解碼後看圖得到的 |

## L113-114 2:d07cd8a22fbb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依 0x08、0x10、0x04 的順序測試，只套用第一個成立的 | ghidra 0x12250-0x12261, 0x121CB-0x121E6 fd2_composite_battle_tile_map；src src/gfx/rndscene.c:1512-1521 fd2_composite_battle_tile_map | 修改 | 原本只列消費者，沒有寫優先順序 |
| n 在 BIOS tick 改變後的下一次執行切換 | ghidra 0x11F04-0x11F1E fd2_composite_battle_tile_map；ghidra 0x53A40 data_fd2_graphics_tile_anim_flip_flag | 修改 | 補上 |

## L116-121 6:49d57bf5b2f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 角色畫完後重畫角色附近的格子 | src src/gfx/rndscene.c:379-418 fd2_redraw_terrain_tiles_under_chars | 修改 | 補上 0x80 的用途 |
| 只畫有 0x80 的圖磚，畫的是編號 + 1 的那一張 | ghidra 0x12B6B-0x12B7E fd2_blit_animated_tile_at_pos；src src/gfx/blittile.c:121-125 fd2_blit_animated_tile_at_pos | 修改 | 補上；位移 0xA 比底圖的 0x6 多一筆 |
| 那一張只留下會蓋住角色的部分，其餘透明，整格都蓋住的沒有透明處 | run 解碼 33 張地圖用到的每個 0x80 圖磚與它的下一張，比對透明像素：多數下一張有透明處，其餘整格不透明 | 修改 | 補上 |
| 動畫位元中只處理 0x08，不處理 0x10 與 0x04 | ghidra 0x12B58-0x12B6E fd2_blit_animated_tile_at_pos | 修改 | 原寫消費者時沒有說明兩個函式處理的位元不同 |
| 底圖不看 0x80 | ghidra 0x12239-0x12261, 0x121CB-0x12225 fd2_composite_battle_tile_map | 修改 | 同上 |
| 去背版與底圖只有三種圖磚的不透明像素不同：第 1 章 278、第 2 章 74、第 5 章 76 | ghidra 0x12B6B-0x12B7E fd2_blit_animated_tile_at_pos；run 逐格解碼 33 張地圖放置的 0x80 圖磚與下一張，只有這三種的不透明像素不同；run 以未修改的原版在這幾格放單位，畫面與解碼結果一致 | 保留 |  |

## L123-126 4:d43734df2aee

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x20 與 0x40 決定訊息是開寶箱還是挖寶 | ghidra 0x190D0-0x190EB, 0x19125-0x19148 fd2_handle_tile_event_interaction；src src/ui_menu/menufld.c:57-76 fd2_handle_tile_event_interaction | 修改 | 補上 |
| 有任一位元時事件編號指的是寶物，走上去不觸發踩格事件 | ghidra 0x13A5C-0x13A7D fd2_check_tile_event_post_action；src src/ui_menu/menufld.c:83-84 fd2_handle_tile_event_interaction | 修改 | 補上 |
| 寶箱取走後圖磚編號加 1，換成打開的寶箱；埋藏的寶物不換圖 | ghidra 0x12291-0x122D0 fd2_tick_tile_event_animations；data FDSHAP.DAT[0]；data FDSHAP.DAT[24] | 修改 | 補上；寶箱與下一張打開的寶箱是解碼後看圖確認的 |

## L130-144 12:09c64faf9713

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻擊者的 AP 與防守者的 DP 依所站格子加減百分比，飛行單位不受影響 | ghidra 0x1ED8C-0x1EDBF, 0x1EDC7-0x1EDFF fd2_execute_attack_damage_calculation；ghidra 0x2A062-0x2A098, 0x2A0A0-0x2A0DD fd2_calculate_combat_hit_outcome；src src/battle/battle.c:541-549 fd2_calculate_combat_hit_outcome | 修改 | 原文沒有寫飛行單位不套用，補上 |
| 規則與公式見 battle.md | repo program_info/battle.md | 改成連結 | 傷害公式與 AI 評分的正本在 `battle.md`，原本列出的結算與 AI 函式清單改成連結 |
| 地形資訊面板顯示這兩個數值 | ghidra 0x1AD9D-0x1AE02 fd2_render_terrain_info_hud_panel | 保留 | |
| 也是職業移動花費表的欄號 | ghidra 0x4E17B-0x4E188 fd2_flood_fill_neighbor_step；ghidra 0x4E33D-0x4E34A fd2_pathfind_neighbor_step_with_tiebreak | 修改 | 原文只寫戰鬥修正，並說消費者都讀 out+5；漏掉直接讀屬性表的移動範圍與尋路 |
| 兩張修正表的數值、型別與位址 | ghidra 0x51A12-0x51A29 data_fd2_battle_tile_attr_ap_modifier_table；ghidra 0x51A2A-0x51A41 data_fd2_battle_tile_attr_dp_modifier_table；src src/include/battle.h:329-330 | 保留 | |

## L148-149 2:d48f39ee25dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰鬥演出用這個編號選 BG.DAT 背景與 TAI.DAT 底座 | ghidra 0x28BAD-0x28C4B fd2_play_full_combat_cinematic；ghidra 0x2A8B8-0x2A90D fd2_play_spell_cast_sequence；ghidra 0x27861-0x278A9 fd2_execute_special_attack_skill；ghidra 0x2804E-0x2805D fd2_execute_summon_spell_cast；ghidra 0x2B62C-0x2B649 fd2_resolve_terrain_for_aoe_targets | 修改 | 原寫由施法者腳下的格子決定；物理攻擊與法術還會用對方的格子 |
| 選圖規則見 bg.md 與 tai.md | repo resource_info/bg.md；repo resource_info/tai.md | 改成連結 | 正本在這兩份文件 |

## L153-154 2:698540700a42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 工具的兩個選項與輸出 | repo tools/decoders/fdshap_decoder.py；run `python tools/decoders/fdshap_decoder.py --list` 與 `--shap-id 0`，列出 66 筆並輸出拼圖與 JSON | 修改 | 原本只寫工具能解碼什麼，補上用法 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 1 章的樣本：圖磚圖 147,740 bytes、288 個圖磚，屬性表 1200 bytes、300 筆 | data FDSHAP.DAT[0]；data FDSHAP.DAT[1] | 刪除 | 原在兩個格式段落的結尾；內容沒錯，數量已列在對照表 |
| 「驗證」一節：第 1 章的 288 個圖磚都還原成草地、水、泥路等圖磚 | data FDSHAP.DAT[0] | 刪除 | 這是驗證過程，不是格式說明；驗證結果寫在本紀錄 |
| 第 23 章結尾先把目前章節編號從 22 加到 23 | src src/field/chend2.c:513-601 fd2_chapter_23_end | 刪除 | 原在對照表之後；屬於章節流程，`chapters/chapter_23.md` 已有 |

## 比對 圖磚組

```toml
kind = "table"
basis = "FDFIELD.DAT 第 i×3+1 筆的第一個 byte 是 tile_set_id（0x10937-0x10941）；圖磚圖 +4 的 u16 是圖磚數；屬性表每筆 4 bytes（tile_attribute）。地圖名稱由判斷者依 enum chapter_id 寫"
heading = "33 組圖磚對照表"
indexes = 'range(33)'

[columns]
"地圖" = 'f"第 {i + 1} 章" if i < 30 else v["extra"][i - 30]'
"chapter_id" = 'i'
"tile_set_id" = 'u8(dat("FDFIELD.DAT", i * 3 + 1), 0)'
"圖磚圖編號" = 'u8(dat("FDFIELD.DAT", i * 3 + 1), 0) * 2'
"圖磚數" = 'u16(dat("FDSHAP.DAT", u8(dat("FDFIELD.DAT", i * 3 + 1), 0) * 2), 4)'
"屬性表編號" = 'u8(dat("FDFIELD.DAT", i * 3 + 1), 0) * 2 + 1'
"屬性筆數" = 'len(dat("FDSHAP.DAT", u8(dat("FDFIELD.DAT", i * 3 + 1), 0) * 2 + 1)) // 4'

[values]
extra = ["結局地圖", "序章第二個場景", "序章第一個場景"]
```
