# resource_info/overview.md

判斷者：agent
commit：a8e3b5b55

## L3-10 6:c14d24c033ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 11 個 `.DAT` 都是 LLLLLL archive | run 逐一讀遊戲檔資料夾的全部檔案，開頭是 LLLLLL 的恰好是 11 個 `.DAT` | 保留 | |
| `FDICON.B24` 的格式與 `.DAT` 不同 | data FDICON.B24+0x0-0x5；run 開頭是三個 u16：24、24、1680 | 修改 | 原來稱為「自定 archive」；它是有寬、高、張數檔頭的圖檔 |
| 執行檔內含數值表 | ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x619FD data_fd2_battle_spell_effect_table；repo assets/tables/_index.md | 修改 | 原來寫內容在「FD2.LE binary 本身」，沒有說是什麼；隨附的檔是 `FD2.EXE`，補上內容與連結 |
| Miles 音效程式庫的驅動程式、音色庫與設定檔 | run 25 個 `.MDI`、`.DIG` 的開頭都是 AIL3MDI 或 AIL3DIG；run `MDI.INI` 與 `DIG.INI` 開頭寫著 Miles Design Audio Interface Library | 保留 | |
| `FD2.SAV` 與 `FD2.TMP` 由遊戲執行時產生 | src src/save/save.c:425-430 fd2_save_current_state_to_slot；src src/rsrc/rsrc.c:520-522 fd2_place_spawn_group_and_dump_tmp | 修改 | 原來把存檔列為遊戲內容的來源；它們是執行時產生的檔 |

## L14-24 9:f43a41fb7363

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開頭 6 bytes 是 LLLLLL，位移表從 +6 開始，各筆緊接在後 | run 11 個檔的位移表都嚴格遞增，第一筆緊接在位移表之後；src src/include/rsrc.h:32 | 修改 | 原來以 N 表示位移表的項數，payload 的位置寫成 +0x06+N×4；改以 n 表示筆數，位置是 +0x0A+n×4，意思相同 |
| 位移表的最後一項等於檔案大小 | run 11 個檔都成立 | 保留 | |
| 第 i 筆的範圍是 offset[i] 到 offset[i+1] 之前 | ghidra 0x11211-0x1129D fd2_load_dat_resource | 修改 | 原來寫成 file[start..end]，看不出不含結尾；改寫清楚 |
| 筆數由位移表的長度推算 | run 11 個檔的 (offset[0] − 6) ÷ 4 都是整數，減 1 就是筆數 | 修改 | 原來只說筆數是 N − 1，沒有說 N 怎麼得到；補上 |
| `fd2_load_dat_resource` 依檔名與編號取出一筆，放進新配置的記憶體 | ghidra 0x111BA-0x112A4 fd2_load_dat_resource；src src/rsrc/rsrc.c:33-69 fd2_load_dat_resource | 保留 | |
| 不檢查開頭的 6 個字元，也不檢查編號 | ghidra 0x111D8-0x11232 fd2_load_dat_resource | 修改 | 原來沒有寫；程式開檔後直接跳到 編號 × 4 + 6 讀兩個位移 |
| 流程見 rsrc.md | repo program_info/rsrc.md | 改成連結 | 原來是純文字路徑；改成 Markdown 連結 |

## L28-47 18:d8e1a8f12568

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 11 個檔的大小與筆數 | run 讀每個檔的大小與位移表，全部相符 | 保留 | |
| FDTXT.DAT 是以中文字模顯示的文字；第 0 筆共用，chapter_id + 1 是該章的對話 | ghidra 0x25CFF-0x25D14 main；ghidra 0x108AB-0x108C4 fd2_load_chapter_battle_data；data FDTXT.DAT[0]；data FDTXT.DAT[1] | 修改 | 原來只寫「對話文字（dialog VM bytecode）」；第 0 筆是名稱與系統文字，不只對話 |
| FDOTHER.DAT 的內容種類 | src src/include/rsrc.h:45-110；src src/life/main.c:84-118 main；data FDOTHER.DAT[4] | 修改 | 原來列有 portrait；頭像在 DATO.DAT，刪除，並補上背景與中文字模 |
| 29 筆本身又是 LLLLLL archive，合計 176 項 | run 逐筆檢查 FDOTHER.DAT 的 103 筆，29 筆是 LLLLLL，項數合計 176 | 修改 | 原來只寫「103 (+176 nested)」，沒有說明是什麼 |
| FDFIELD.DAT 每個 chapter_id 三筆：地圖格子、戰場設定、出場位置 | ghidra 0x108C9-0x10920 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:355-364 fd2_load_chapter_battle_data；src src/include/field.h:110-118 | 修改 | 原來用舊名 tile_event 與 char spawn；依型別的內容改寫 |
| FDSHAP.DAT 是 24×24 圖磚圖與圖磚屬性表，編號 tile_set_id × 2 + 0、1 | ghidra 0x10937-0x1096F fd2_load_chapter_battle_data；data FDSHAP.DAT[0]+0x0-0x5；src src/include/field.h:111 | 修改 | 原來稱編號為 shap_id，現在的欄名是 tile_set_id |
| DATO.DAT 是 80×80 頭像，每筆 4 個畫格，編號是 form_id | run 136 筆都是 4 個位移加 4 張 80×80 的圖；src src/gfx/rndstat.c:125-127；src src/dialog/dialog.c:189-193 | 修改 | 原來寫「4 表情」；4 個畫格是說話時的嘴形與閉眼，不是表情 |
| 畫格 1、2 是嘴形，畫格 3 是閉眼 | ghidra 0x164E8 fd2_portrait_blink_animation_step；ghidra 0x16559 fd2_paint_portrait_to_dialog_area；data DATO.DAT[0] | 修改 | 同上 |
| FDMUS.DAT 是 XMIDI 音樂，編號就是曲號 | src src/audio/audio.c:58-70 fd2_set_bgm_track_with_fade；data FDMUS.DAT[1]+0x0-0x20 | 保留 | |
| FIGANI.DAT 是單位的全身姿勢動畫，用於戰鬥、法術、轉職與結局演出 | src src/anim/anicine.c:443-452；src src/anim/anispell.c:338-344 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:714-734 fd2_play_spell_cast_sequence；src src/anim/aniend.c:818-823；run 解出第 0、1、54、300 筆的第一張圖，都是單位的全身像 | 修改 | 原來寫「必殺技／召喚動畫」；一般戰鬥、法術、轉職與結局都用它 |
| FIGANI.DAT 的編號是 form_id × 3 加待機、攻擊、施法 | src src/include/anim.h:37-42 | 修改 | 原來沒有寫編號的意義；補上 |
| BG.DAT 是全螢幕戰鬥演出與轉職演出的背景圖 | src src/anim/anicine.c:456-498；src src/anim/anispell.c:328-335 fd2_play_class_promotion_cinematic；src src/anim/anispell.c:699-700 fd2_play_spell_cast_sequence；run 解出第 3、4、14 筆，是山、村外與岩地的風景 | 修改 | 原來寫「320×100 cinematic / battle BG」；有 3 張尺寸不同、10 張是空白圖，尺寸改由 bg.md 說明 |
| BG.DAT 的 0–2 是移動用的橫條紋，其餘是地形編號 | src src/include/rsrc.h:143；src src/spell/spellcin.c:1076-1093 fd2_execute_special_attack_skill；data BG.DAT[0] | 修改 | 原來沒有寫；補上 |
| TAI.DAT 是右側單位腳下的地形底座，與 BG.DAT 共用地形編號 | src src/anim/anicine.c:640-657；src src/spell/spellcin.c:1078-1079 fd2_execute_special_attack_skill；run 解出第 4、14、17、18 筆，都是橢圓形的地面平台 | 修改 | 原來寫「cinematic 前景 sprite 覆蓋層」；程式先畫底座、再把單位畫在上面，不是覆蓋在前景 |
| TITLE.DAT 與 FDOTHER.DAT 第 0x07 筆逐 byte 相同 | data FDOTHER.DAT[7]；data TITLE.DAT+0x0-0x5B50；run 整檔逐 byte 比較，相同 | 修改 | 原來沒有寫；補上 |
| ANI.DAT 是 320×200 全螢幕動畫 | ghidra 0x2047F-0x2048A fd2_play_ani_file_animation_sequence；data ANI.DAT[0]+0xA7-0xAC | 修改 | 原來寫「多 frame RLE delta 動畫序列」，改成白話的用途 |
| chapter_id 比章號小 1；tile_set_id 是戰場設定的第一個 byte | ghidra 0x10AE1 fd2_load_chapter_battle_data；src src/include/field.h:111 | 修改 | 原來沒有解釋欄中的名稱；補上 |
| ANI.DAT 自己開檔，一個畫格一個畫格邊讀邊播 | ghidra 0x20492-0x20571 fd2_play_ani_file_animation_sequence | 修改 | 補上邊讀邊播 |
| 其他 9 個檔都經由 `fd2_load_dat_resource` 載入 | ghidra 0x51A43；ghidra 0x51A4D；ghidra 0x51A59；ghidra 0x51A65；ghidra 0x51A70；ghidra 0x51A79；ghidra 0x52381；ghidra 0x52388；ghidra 0x52393；run 搜尋 src/ 的全部呼叫，檔名參數都是這 9 個字串之一 | 保留 | |
| TITLE.DAT 是沒有用到的複本，執行檔裡沒有這個檔名，標題畫面用 FDOTHER.DAT 的那一份 | run 不分大小寫搜尋 FD2.EXE 與 FD2.LE 的「title」，都是 0 處；src src/anim/aniend.c:233-238 | 修改 | 改正：原稱「殘留內容」；它與遊戲使用的 FDOTHER.DAT 第 0x07 筆逐 byte 相同，沒有玩家看不到的內容，所以改稱複本（C056） |
| 圖像的編碼見 codecs.md | repo resource_info/codecs.md | 改成連結 | 原來在表中各列零散寫 RLE、dialog-pixel；編碼的正本是 codecs.md |

## L51-55 5:068903f1ae78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FDICON.B24 有 1680 張 24×24 地圖小圖，有自己的檔頭 | data FDICON.B24+0x0-0x5；run 位移表第 1681 項等於檔案大小 624010 | 修改 | 原來寫「唯一非 LLLLLL」；只與 11 個 `.DAT` 相比才成立，改寫成有自己的檔頭 |
| 由各個使用它的函式自己開檔 | ghidra 0x10A1B-0x10A25 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:488 fd2_place_spawn_group_and_dump_tmp；src src/life/main.c:481 fd2_load_save_and_init_engine；src src/util/misc.c:380 | 保留 | |
| FD2.SAV 固定 22,987 bytes，前段戰場存檔、後段 4 個 slot、最後 4 bytes 是 checksum | src src/include/save.h:15-16,30-36；data FD2.SAV+0x0-0x59CA | 修改 | 原來稱「live-state header」，內容寫成「tile-event 資料」；前段是一份戰場存檔，開頭是整塊章節戰場設定，細節留給 save_format.md |
| FD2.TMP 在出場群組進場與讀取戰場存檔時寫入 | src src/rsrc/rsrc.c:520-522 fd2_place_spawn_group_and_dump_tmp；src src/life/main.c:490-492 fd2_load_save_and_init_engine | 修改 | 原來寫「由 chapter handler 使用」，漏了讀取戰場存檔時的寫入 |
| 三個全螢幕演出函式結束時讀回 | src src/anim/anicine.c:576；src src/anim/anispell.c:973 fd2_play_spell_cast_sequence；src src/spell/spellcin.c:1221 fd2_execute_special_attack_skill；ghidra 0x29117-0x29163 fd2_restore_map_sprite_cache_from_tmp | 修改 | 原來沒有寫讀回；補上 |

## L59-62 4:1d832fd29f19

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_load_chapter_battle_data` 依 chapter_id 載入文字、三筆戰場資料、圖磚圖與屬性表 | ghidra 0x1088D-0x1096F fd2_load_chapter_battle_data | 修改 | 原來把編號與全域變數逐項列出；編號併入上面的表，全域變數在 fdfield.md 與 fdshap.md |
| 部分章節才有的戰場背景 | ghidra 0x108A6 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:102-189 fd2_load_chapter_background_layers | 修改 | 原來漏列；補上 |
| 出場單位的地圖小圖 | ghidra 0x10A92-0x10AA2 fd2_load_chapter_battle_data；src src/rsrc/rsrc.c:502-515 fd2_place_spawn_group_and_dump_tmp | 保留 | |
| 讀取戰場存檔時由 `fd2_load_save_and_init_engine` 載入同樣的資源，戰場設定取自存檔 | src src/life/main.c:419-458,481-488 fd2_load_save_and_init_engine | 修改 | 原來寫每章開戰前都由 `fd2_load_chapter_battle_data` 載入，漏了讀檔的情形 |
| 流程見 rsrc.md，各地圖對應的編號見 fdfield.md 與 fdshap.md | repo program_info/rsrc.md；repo resource_info/fdfield.md；repo resource_info/fdshap.md | 改成連結 | 原來是純文字檔名；改成 Markdown 連結 |

## L66-74 7:f64dbe5e849a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音樂在 FDMUS.DAT，音效在 FDOTHER.DAT | src src/audio/audio.c:58-62 fd2_set_bgm_track_with_fade；ghidra 0x25C63-0x25C78 main | 修改 | 原來沒有寫；補上以便和驅動程式區分 |
| `*.MDI` 是音樂、`*.DIG` 是數位音效的驅動程式 | run 16 個 `.MDI` 開頭都是 AIL3MDI，9 個 `.DIG` 開頭都是 AIL3DIG；src src/life/main.c:64-81 main | 保留 | |
| `SAMPLE.AD` 與 `SAMPLE.OPL` 內容相同 | data SAMPLE.AD+0x0-0xCA9；data SAMPLE.OPL+0x0-0xCA9；run 逐 byte 比較，相同 | 修改 | 原來沒有寫；補上 |
| 是 FM 音效卡用的音色庫，用哪一個由驅動程式指定 | ghidra 0x4387A-0x438F4 AIL_internal_mdi_driver_setup_full；ghidra 0x53698；run 搜尋 16 個 `.MDI`，AdLib、Sound Blaster、Pro Audio Spectrum 與 OPL3 的 9 個檔內有 AD 或 OPL，其他 7 個沒有 | 修改 | 原來只寫 instrument patch；程式把「SAMPLE」接上驅動程式檔中的 AD 或 OPL |
| `SAMPLE.BNK` 推論是音色庫，隨附的執行檔與驅動程式都沒有提到這個副檔名 | infer 檔頭是 AdLib 音色庫格式的「ADLIB-」，檔名與另外兩個音色庫相同；run 搜尋遊戲檔資料夾的全部檔案，沒有一個含有「BNK」 | 修改 | 原來與另外兩個一起直接寫成 instrument patch；沒有找到讀取它的程式，改寫成推論 |
| `SETSOUND.EXE` 依 `AILDRVR.LST` 讓玩家選擇驅動程式，寫進 `MDI.INI` 與 `DIG.INI` | data AILDRVR.LST+0x0-0x3F02；run SETSOUND.EXE 內有 AILDRVR.LST、MDI.INI、DIG.INI 三個檔名，以及與兩個 INI 檔開頭相同的文字 | 修改 | 原來只寫「vendor 配置工具」與「driver 清單」；補上三者的關係 |
| 遊戲啟動時依這兩個檔載入驅動程式 | ghidra 0x25C06-0x25C2B main；ghidra 0x43EF0-0x43F42 AIL_internal_install_MDI_INI_inner；ghidra 0x41070-0x410C2 AIL_internal_install_DIG_INI_inner | 修改 | 原來沒有寫；補上 |
| 驅動程式清單見 audio.md | repo program_info/audio.md | 改成連結 | 原來指向 `rebuild_info/ail/inventory.md`，那裡只是再指到 audio.md；直接連到正本 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| BG.DAT 由 fd2_rle_blit_sprite 解碼、DATO.DAT 是 dialog-pixel | repo resource_info/codecs.md | 刪除 | 原在資源檔的表；編碼與解碼函式在 codecs.md，不重複 |
| 各筆載入後放進哪個全域變數 | ghidra 0x108C4 fd2_load_chapter_battle_data；ghidra 0x10955 fd2_load_chapter_battle_data；ghidra 0x1096F fd2_load_chapter_battle_data | 刪除 | 原在「與 program 端的對應」；fdfield.md、fdshap.md 與 rsrc.md 已有 |
