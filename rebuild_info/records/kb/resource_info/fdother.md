# resource_info/fdother.md

判斷者：agent
commit：d895fdc2b

## L3-5 3:c6cb1af837fa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收錄介面圖、背景、片頭與結局、法術演出、音效庫、字模、調色盤 | run 以 Ghidra 列出字串 0x51A4D 的全部引用，逐處讀到下一個 CALL：57 處都是 PUSH 編號、舊緩衝區、檔名後呼叫 0x111BA；run 把全部的圖畫出來逐一看過 | 修改 | 原寫「UI / portrait / SFX / cinematic 雜項資源」；這個檔沒有頭像，頭像在 DATO.DAT |
| 大小 3,382,481，第三大，次於 FIGANI.DAT 與 FDSHAP.DAT，103 筆 | data FDOTHER.DAT+0x0-0x1a5；run 列出 fd2_game_files/ 各檔大小 | 保留 |  |
| 29 筆是子封存檔，合計 176 項 | run 自寫腳本逐筆解析 fd2_game_files/FDOTHER.DAT 全部 103 筆 | 修改 | 數字不變；刪掉「可定址資源約 250」，那是把沒有子封存檔的 74 筆與 176 項相加，沒有用處 |

## L9-23 13:2f0a111b6d5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層是 LLLLLL 格式 | data FDOTHER.DAT+0x0-0x1a5；repo resource_info/overview.md | 保留 |  |
| 八種內容的筆數與佈局 | run 自寫腳本逐筆解析 fd2_game_files/FDOTHER.DAT 全部 103 筆：位移表、項數、每張圖的結尾都恰好吻合；data FDOTHER.DAT[2]+0x0-0x137；data FDOTHER.DAT[3]+0x0-0x65；data FDOTHER.DAT[18]+0x0-0x47 | 修改 | 原文只提到子封存檔與「LMI1 magic」，沒有說明其他種類；這是補充 |
| 0x02 沒有檔頭，開頭就是位移表 | src src/ui_menu/menucfg.c:437-438；src src/life/main.c:884-892；data FDOTHER.DAT[2]+0x0-0x137 | 修改 | 補充 |
| LMI1 與子封存檔的位移表都從 +6 開始，可以共用取圖與取樣的函式 | src src/gfx/blitspr.c:279-287 fd2_blit_indexed_sprite_rle；src src/audio/audio.c:196-199 fd2_play_sfx_with_handle | 修改 | 補充 |
| 28 筆動畫的 anim_sheet 只有格數與位移有內容 | src src/include/anim.h:66-74；run 檢查 28 筆動畫的檔頭：+0 等於 +2，+1 與 +3 到 +7 都是 0 | 修改 | 補充 |
| 調色盤的值 0 到 63 | run 檢查 7 筆調色盤的最大值，都是 63 | 修改 | 原寫 6-bit VGA DAC，意思相同 |

## L27-38 10:38535e06b0e5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 動畫與 0x07 是 RLE；單張圖除 0x0A、0x0F、0x37 外是 RLE | run 以三種編碼解每一張圖，取恰好在資料結尾結束的編碼，0x0F 兩種都解得出相同的圖，依程式的畫法判為 raw；src src/gfx/blitspr.c:2247-2260；src src/gfx/rndmenu.c:206-211 fd2_render_town_screen | 修改 | 補充；原文只說 0x07、0x0C、0x3F 的編碼 |
| 0x02 是 raw，0x06、0x09 是 dialog-pixel（0x06 第 0x7D 項是 raw） | run 同上；src src/ui_menu/menucfg.c:437-441；src src/anim/aniui.c:677-698 fd2_animate_party_addition_with_appear_effect | 修改 | 補充 |
| 0x05 與五個城鎮設施的圖集混用三種編碼 | run 同上 | 修改 | 原寫只有 0x0C 與 0x3F 混用；0x05、0x0D、0x0E、0x1D 也是 |
| 0x01、0x60 是 24×24 的 RLE 圖塊 | run 解開 20 與 84 個圖塊，每列都恰好在寬度處結束 | 修改 | 補充 |
| 調色盤的對照 | repo tools/media_convert/rules.md | 保留 |  |

## L42-148 106:63b1d10adb6e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編號、大小、格式與項數 | compare 全部 | 修改 | 原文分成「啟動載入」「章節載入」「Cinematic」「SFX」「nested sub-archive」「完整分類」六張互相重複的表，也沒有 0x00 與 0x64；合成一張全部 103 筆的表 |
| 每一處載入的編號 | run 以 Ghidra 列出字串 0x51A4D 的全部引用，逐處讀到下一個 CALL：57 處都是 PUSH 編號、舊緩衝區、檔名後呼叫 0x111BA，編號全部讀過 | 修改 | 原文缺 0x00、0x64，0x65 的呼叫次數也不對，次數不再列 |
| 啟動時載入 7 筆，之後留在記憶體 | ghidra 0x25C63-0x25D2E main；src src/life/main.c:84-116 main | 保留 |  |
| 0x00 的用途與載入處 | src src/life/main.c:233-261 fd2_main_menu_dispatcher；src src/life/main.c:414-417 fd2_load_save_and_init_engine；src src/anim/aniend.c:153,163,173 fd2_title_attract_and_main_menu；src src/rsrc/rsrc.c:624-629 fd2_load_and_fade_in_cinematic_image | 修改 | 原表沒有這一筆，只在圖片說明提到 |
| 0x01 是游標與範圍框 | src src/include/gfx.h:284-304；run 看過 20 張圖 | 修改 | 原寫「battle tile sprite table」，它不是地形圖塊 |
| 0x02 是選項圖示 | src src/life/main.c:884-892；run 看過 78 張圖 | 修改 | 原寫「menu dialog state」，不是狀態 |
| 0x03 換色表、0x04 字模 | src src/life/main.c:97-104 main；data FDOTHER.DAT[3] | 保留 |  |
| 0x05 的內容 | src src/include/rsrc.h:43；src src/anim/anicombt.c:535-582；src src/dialog/dialog.c:544-594；run 看過 138 張圖 | 修改 | 原只寫「UI / 動畫 sprite sheet」 |
| 0x06 的內容 | src src/anim/anicombt.c:189-191,1005；src src/spell/spellcin.c:593-595 fd2_animate_warp_teleport_char；src src/gfx/rndscene.c:745-748；run 看過 230 張圖 | 修改 | 原寫「法術命中、飄動數字、戰鬥面板」；飄動數字在 0x05 |
| 0x07、0x08 標題畫面與主選單，0x4E 是 ANI 編號 1 的音效庫 | src src/anim/aniend.c:231-243 fd2_title_attract_and_main_menu；src src/anim/anispell.c:58-62 fd2_play_ani_file_animation_sequence；src src/include/anim.h:14 | 保留 |  |
| 0x09、0x5F 是單位登場的閃光與音效 | src src/anim/aniui.c:660-698 fd2_animate_party_addition_with_appear_effect；src src/field/chinit.c:170-173 | 修改 | 原寫「角色加入動畫」；實際是第 1 章出場群組登場，敵方也用 |
| 0x0A 是城鎮畫面的招牌面板，畫在右下角 | src src/gfx/rndmenu.c:206-211 fd2_render_town_screen；src src/field/chtrans.c:427-430 fd2_chapter_transition_menu | 保留 |  |
| 0x0B、0x3D、0x3E 城鎮全景圖 | src src/field/chtrans.c:417-420 fd2_chapter_transition_menu；ghidra 0x526D7；run 看過三張圖 | 保留 |  |
| 0x0C、0x1D、0x3F 是武器店、道具店、神秘商店 | src src/ui_menu/chintro.c:123-138 fd2_run_town_shop_menu；src src/include/ui_menu.h:20-32 | 修改 | 原表漏了 0x1D |
| 0x0D 是酒店，也供存檔與讀檔畫面使用 | src src/ui_menu/chintro.c:306-309 fd2_run_town_tavern_menu；src src/field/chtrans.c:389-394 fd2_chapter_transition_menu；src src/life/main.c:252-256 fd2_main_menu_dispatcher；src src/save/save.c:653-654 | 修改 | 原寫「背景與選項圖集也用於存讀檔畫面」；存讀檔用的是清單面板 |
| 0x0E 是教會 | src src/ui_menu/chintro.c:454-458 fd2_run_town_church_menu | 保留 |  |
| 戰場背景各筆 | src src/rsrc/rsrc.c:121-187 fd2_load_chapter_background_layers；ghidra 0x1066A-0x10871 fd2_load_chapter_background_layers | 保留 | 錯誤見「戰場背景」一節 |
| 0x1F 共用音效庫 | ghidra 0x25C63-0x25C78 main；src src/include/audio.h:53-72 | 修改 | 原寫「UI/menu SFX bank」；腳步、陣亡、寶物也用它 |
| 0x22 是第 21 章取得天空之鑰的演出 | src src/anim/aniend.c:390-435 fd2_play_chapter_21_hidden_stage_unlock_cinematic；run 看過 101 格 | 修改 | 原寫「chapter intro slideshow」；它在第 21 章結束時播放 |
| 0x2D 是渥德加入的演出 | src src/field/chevt2.c:646-653 fd2_chapter_event_handler_3d__ch26_ward_recruit | 保留 |  |
| 0x36、0x39 到 0x3C 是結局演出、製作人員名單、STAFF 與 THE END | src src/anim/aniend.c:519-522,632-645,680-684 fd2_play_game_ending_cinematic；run 看過這些圖 | 修改 | 原寫 0x3B、0x3C「是圖」，補上內容 |
| 0x38 是逐一介紹隊員時的背景 | src src/anim/aniend.c:798-802 fd2_play_final_chapter_30_ending；run 看過這張圖 | 修改 | 原寫「final chapter 30 ending image」 |
| 0x40 是快速模式的命中音效 | src src/ui_menu/menucfg.c:468-478 fd2_maybe_load_speed_mode_sfx_bank；src src/anim/anicombt.c:982-990 | 修改 | 原在另一表寫「speed_mode_overlay」，它不是圖 |
| 0x45 到 0x49 是片頭捲動畫面的五段 | ghidra 0x1FA1F-0x1FA2B fd2_title_attract_and_main_menu；src src/anim/aniend.c:130-137 fd2_title_attract_and_main_menu | 保留 |  |
| 0x4A 到 0x4D、0x63 到 0x66 是片頭的圖、調色盤與音效庫 | src src/anim/aniend.c:97-126,150-210 fd2_title_attract_and_main_menu；src src/anim/anicine.c:122-150 fd2_display_cinematic_image_with_fade；run 看過 0x4A、0x4B、0x64 | 修改 | 補上原表沒有的 0x64；0x63 也是 0x64 的調色盤 |
| 0x4F 是倒地的人物與 GAME OVER | src src/anim/aniend.c:346-363 fd2_play_game_over_sequence；run 看過兩格 | 修改 | 原只寫「game over screen (2-frame)」 |
| 0x50 是地圖上法術動畫的音效庫 | src src/audio/audio.c:117-124 fd2_load_spell_sfx_bank | 保留 |  |
| 0x51 是傳送的音效庫 | src src/spell/spellcin.c:580-582,599-602 fd2_animate_warp_teleport_char | 修改 | 原在一處寫「warp teleport 動畫」，它是音效庫 |
| 0x58 用在第 25 章地震與神雷術 | src src/field/chinit.c:1097-1098 fd2_chapter_25_init；ghidra 0x525CC-0x525D5 | 保留 |  |
| 法術與召喚各筆的用途 | compare 法術；compare 召喚 | 保留 |  |
| 0x30 到 0x35 是 FIGANI.DAT 的音效庫 | ghidra 0x525D6-0x525DB；src src/audio/audio.c:298-316 fd2_load_figani_sfx_bank | 保留 |  |
| 0x60 到 0x62 沒有使用 | run 以 Ghidra 列出字串 0x51A4D 的全部引用，逐處讀到下一個 CALL：57 處都是 PUSH 編號、舊緩衝區、檔名後呼叫 0x111BA | 保留 |  |

## L150-152 3:245baeabde87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x5B 與 0x5E、0x5C 與 0x5D 相同 | run 比較全部 103 筆的內容，相同的只有這兩對 | 修改 | 補充 |
| 0x07 與 TITLE.DAT 相同 | run 逐 byte 比較，相同；data TITLE.DAT+0x0-0x5b50 | 修改 | 補充 |
| 兩個版本只有 0x04 不同 | run 與 95 初版的 FDOTHER.DAT 逐筆比較，只有第 4 筆不同；repo resource_info/version_diff.md | 改成連結 | 原文重述字模重新編號的說明，正本在 version_diff.md |

## L156-171 15:ee8a4d4d505d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 七個存放位置 | ghidra 0x25C63-0x25D2E main；ghidra 0x53A4D data_fd2_cursor_highlight_sprite_sheet_ptr；ghidra 0x53A89 data_fd2_menu_dialog_box_sprite_sheet_ptr；ghidra 0x53A6D data_fd2_graphics_palette_remap_tables_base；ghidra 0x53A75 data_fd2_chinese_font_sheet；ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；ghidra 0x53AD1 data_fd2_resource_effect_sheet_ptr；ghidra 0x53EEC data_fd2_audio_fdother_sfx_bank_buf_ptr | 保留 |  |
| 0x02 每個選項 3 張圖 | src src/life/main.c:889-891；run 看過 78 張圖 | 修改 | 補充 |
| 0x03 是 23 張換色表，與各張的色調 | data FDOTHER.DAT[3]+0x0-0x65；run 以基本調色盤算出每張表的平均色差並比較各表是否相同 | 修改 | 原只寫「換色表」 |
| 字模的編碼與畫法 | repo resource_info/chinese_glyph_encoding.md | 改成連結 | 原文重述字模的大小計算與陰影畫法，正本在字模文件 |
| 飄動數字在 0x05 | ghidra 0x1DF58 fd2_animate_floating_damage_queue；src src/anim/anicombt.c:640-650；src src/table/btltab2.c:51-57 | 修改 | 原寫在 0x06 |
| 0x1F 的 13 個取樣見 enum common_sfx | src src/include/audio.h:58-72；data FDOTHER.DAT[31] | 修改 | 補充 |

## L175-194 17:f3087afee92b

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮全景圖由 town_picture_resource 查出 | ghidra 0x526D7-0x526D9；ghidra 0x2CAF3-0x2CAFE, 0x2CD49 fd2_chapter_transition_menu；src src/field/chtrans.c:330-334,417-420 fd2_chapter_transition_menu | 保留 |  |
| 五個設施的圖集前 0x17 項編排與尺寸相同 | run 比較五筆前 0x17 項的尺寸，全部相同，其中第 0x01、0x02、0x0B 到 0x16 項連內容都相同 | 修改 | 原寫 0x0C 與 0x3F「近乎重複」，沒有提到其他三個；五個其實是同一種編排 |
| 各項的用途 | src src/include/ui_menu.h:207-214；src src/ui_menu/chintro.c:139-166 fd2_run_town_shop_menu；src src/gfx/blitspr.c:341-357 fd2_blit_money_digit_sprite；src src/anim/aniui.c:160-211 fd2_animate_money_increment；src src/gfx/rndmenu.c:107,367,578-615；src src/save/save.c:653-654；src src/input/input.c:362-370；run 看過五筆的全部圖 | 修改 | 補充 |
| 交易動畫的張數 | src src/anim/aniui.c:559-608 fd2_animate_shop_transaction_feedback；run 看過第 0x17 項以後的圖 | 修改 | 補充 |
| 酒店的 5 張交易動畫在酒店不會出現，玩家在武器店看得到同樣的圖 | src src/anim/aniui.c:559-608 fd2_animate_shop_transaction_feedback；run 比較 0x0C 與 0x0D 第 0x17 到 0x1B 項，像素相同；run 在 src/ 找圖集指標的全部使用處，其餘都只取 0x17 以前的項；ghidra 0x2F4D1-0x2F508 fd2_animate_shop_transaction_feedback | 修改 | 改正：原寫這 5 張圖「不會出現，屬於殘留內容」；武器店的 0x0C 有像素相同的圖而且會播放，所以不算殘留內容 |

## L198-210 11:a539fa708b26

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有這些章節載入背景，其他不載入 | ghidra 0x10652-0x10888 fd2_load_chapter_background_layers；src src/rsrc/rsrc.c:121-187 fd2_load_chapter_background_layers | 修改 | 原寫其他章節預設載入 0x10；實際上什麼都不載入，0x10 只是第 18 章的上半 |
| 10、25、26 章與 29、30 章是 320×200 | data FDOTHER.DAT[15]+0x0-0x3；data FDOTHER.DAT[55]+0x0-0x3 | 修改 | 原寫 0x1CE×0xE2，那是第 18 章的大小 |
| 雙圖背景的大小 | src src/include/gfx.h:78-91；run 讀出上下兩半的寬高，相加相同 | 修改 | 數值不變，改成十進位；章節改寫成章號 |
| 第 24 章是森林圖樣、沒有文字、往下捲動 | data FDOTHER.DAT[42]；run 看過這張圖；src src/rsrc/rsrc.c:168-180 fd2_load_chapter_background_layers；ghidra 0x24D41-0x24DDE fd2_scroll_map_bg_down_by_rows | 保留 | 交接說原文寫文字、向上捲，現況已經是往下捲動；補上「沒有文字」 |
| 10、25、26、29、30 章的背景會波動 | src src/gfx/rndscene.c:1410-1425；src src/gfx/blitspr.c:2178-2247 | 修改 | 補充 |
| 圖的內容 | run 看過各筆的圖 | 修改 | 補充 |
| 前一筆上半、後一筆下半 | ghidra 0x10749-0x107AF fd2_load_chapter_background_layers | 保留 |  |

## L214-239 22:e230960d2c9e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以法術編號查三個區域陣列，依施法者是不是敵方選圖 | ghidra 0x2AA28-0x2AA40, 0x2AAB2-0x2AAE0 fd2_play_spell_cast_sequence；src src/anim/anispell.c:591-627,719-740 fd2_play_spell_cast_sequence | 保留 |  |
| 每個法術的編號 | compare 法術 | 修改 | 原文以三張表的項次各自列出，還有一張「誤判回收」表；合成一張 |
| 法術名稱 | repo assets/proper_nouns.md；compare 法術 | 修改 | 原文只寫 spell 0、spell 1 |
| 三個陣列的初值位址，player_side_sprites 只有 9 項 | ghidra 0x525B9-0x525C1；ghidra 0x525C2-0x525CB；ghidra 0x525CC-0x525D5；src src/anim/anispell.c:591-627 fd2_play_spell_cast_sequence | 修改 | 補上初值位址 |
| 召喚動畫是法術編號加 0x21，音效庫查 sfx_bank_index | ghidra 0x28117-0x2814E fd2_execute_summon_spell_cast；ghidra 0x5255B-0x5255E；src src/spell/spellcin.c:1315,1363-1370 fd2_execute_summon_spell_cast | 保留 |  |
| 召喚的編號 | compare 召喚 | 保留 |  |

## L243-250 6:681f160822e8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 3 筆圖集共 65 張、26 個音效庫共 111 個取樣 | run 自寫腳本逐筆解析 fd2_game_files/FDOTHER.DAT 全部 103 筆 | 保留 |  |
| 取樣是 8-bit 無號、單聲道、11025 Hz | ghidra 0x411F0-0x41204 AIL_internal_init_sample_inner；src src/audio/audio.c:201-206 fd2_play_sfx_with_handle；repo tools/media_convert/rules.md | 修改 | 原只寫 8-bit 無號，補上取樣率與聲道 |
| 從位移表取開頭與長度 | ghidra 0x25AE7-0x25AFA fd2_play_sfx_with_handle；src src/audio/audio.c:196-203 fd2_play_sfx_with_handle；src src/audio/audio.c:258-265 fd2_play_sfx_sample_from_bank | 保留 |  |
| 兩個函式各用一個播放槽 | src src/audio/audio.c:193-206 fd2_play_sfx_with_handle；src src/audio/audio.c:252-268 fd2_play_sfx_sample_from_bank | 修改 | 補充 |
| sfx_bank_id 1 到 6 對應 0x30 到 0x35 | ghidra 0x525D6-0x525DB；src src/audio/audio.c:298-316 fd2_load_figani_sfx_bank | 保留 |  |

## L254-272 11:64ca2099af9a

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 57 處引用全都呼叫 fd2_load_dat_resource，只有三筆沒有載入處 | run 以 Ghidra 列出字串 0x51A4D 的全部引用，逐處讀到下一個 CALL：57 處都是 PUSH 編號、舊緩衝區、檔名後呼叫 0x111BA，再加上查表與計算編號的各處能產生的值，缺的恰好是 0x60、0x61、0x62；run `python tools/rsrc_unresolved/verify_dead.py`，三筆都判定沒有載入 | 修改 | 結論不變；拿掉「屬於殘留內容」，分類寫在 C001a |
| 0x61 的內容 | data FDOTHER.DAT[97]；run 解出的圖與文件附圖像素相同 | 修改 | 補上三個空格與面板的描述 |
| 0x60 是 64 個小人物、10 個數字、10 個空白 | data FDOTHER.DAT[96]；run 看過 84 個圖塊 | 修改 | 原寫「約 64 個」，並漏了最後 10 個空白 |
| 0x62 的內容 | data FDOTHER.DAT[98]；run 看過這張圖 | 保留 |  |
| 三筆都屬於一個沒有使用的密碼輸入畫面 | repo cut_content/code.md；ghidra 0x34010 fd2_render_password_screen；ghidra 0x33FC1 fd2_build_password_options；ghidra 0x4DB84 fd2_get_password_answer_entry | 改成連結 | 原列出尺寸的推論、畫面函式、選項函式與答案表，搬到 C001a；原標為推論，C001 以原版機器碼畫出整個畫面，0x60 的圖塊落在 0x61 的欄位與面板中 |
| 用 0x00 上色是推論，0x61 的顏色在三張調色盤中相同 | infer 沒有程式使用這三筆；run 比較 0x61 用到的 18 種顏色在 0x00、0x63、0x66 都相同 | 修改 | 原文把 0x00 當成已證明的正確調色盤 |

## L276-278 3:28af405cf89c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 轉成 PNG 與 WAV | repo tools/media_convert/_index.md | 保留 |  |
| 列出各筆位移與大小 | repo tools/decoders/dat_header_parser.py | 保留 |  |
| 解開兩種編碼 | repo tools/decoders/rle_decoder.py | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他章節預設載入 0x10 | ghidra 0x10652-0x10888 fd2_load_chapter_background_layers | 刪除 | 原在章節背景表最後一列；其他章節不載入背景 |
| 只掃立即數會漏掉查表載入、17 筆與 9 筆曾誤判後回收、舊的 12 筆結論 | ghidra 0x51A4D data_fd2_string_resource_filename_fdother_dat | 刪除 | 原在「Table/LUT-driven idx」與「Dead idx」；是分析過程的流水帳，現在的結論已經涵蓋 |
| 「完整分類」計數表 | run 逐筆核對載入處 | 刪除 | 分類是依當時的搜尋方法，不是資源的性質；全表已經列出每一筆的載入處 |
| 0x60 沿用 FDSHAP 的檔頭格式、皆合法資源、非隨機殘料 | data FDOTHER.DAT[96]+0x0-0x5 | 刪除 | 檔頭格式已列在「檔案格式」；其餘是沒有內容的評語 |
| 靜音值 0x80 | ghidra 0x411F0-0x41204 AIL_internal_init_sample_inner | 刪除 | 8-bit 無號取樣的常識，已由格式說明涵蓋 |

## 比對 全部

```toml
kind = "table"
basis = "FDOTHER.DAT 第 i 筆的長度與開頭的格式：LLLLLL 子封存檔的位移表比項數多一個（+6）；LMI1 的項數是 +4 的 u16；0x02 開頭的第一個位移除以 4 是項數（0x17513）；0x01、0x60 的項數是 +4 的 u16；anim_sheet 的格數是 +0 的 u8；單張圖開頭是寬、高各 u16，依判斷者看過的編號清單區分單張圖與動畫。用途與載入函式由判斷者核對"
heading = "全部 103 筆"
indexes = 'range(103)'

[columns]
"編號" = 'i'
"大小" = 'len(dat("FDOTHER.DAT", i))'
"內容" = '''(lambda b: "調色盤" if len(b) == 768 else f"子封存檔，{(u32(b, 6) - 6) // 4 - 1} 項" if b[:6] == b"LLLLLL" else f"LMI1，{u16(b, 4)} 項" if b[:4] == b"LMI1" else f"字模，{len(b) // 32} 字" if i == 4 else f"圖集，{u32(b, 0) // 4} 項" if i == 2 else f"24×24 圖塊，{u16(b, 4)} 項" if i in (1, 0x60) else f"單張圖，{u16(b, 0)}×{u16(b, 2)}" if i in v["single"] else f"動畫，{u8(b, 0)} 格")(dat("FDOTHER.DAT", i))'''

[skip]
"用途" = "由判斷者看過程式與圖後核對，逐項寫在引用的段落"
"載入函式" = "由判斷者讀過 57 處載入後核對，逐項寫在引用的段落"

[values]
single = [0x0A, 0x0B, 0x0F, 0x10, 0x11, 0x23, 0x24, 0x28, 0x29, 0x2A, 0x2E, 0x2F, 0x37, 0x38, 0x3B, 0x3C, 0x3D, 0x3E, 0x45, 0x46, 0x47, 0x48, 0x49, 0x4A, 0x4B, 0x61, 0x62, 0x64]
```

## 比對 法術

```toml
kind = "table"
basis = "fd2_play_spell_cast_sequence 以 spell_id 0 到 9 查三張表（0x2AA28、0x2AAC1、0x2AACB）；非敵方的表只有 9 項。名稱是 FDTXT 第 0 筆第 0x1B9 頁起"
heading = "法術"
indexes = 'range(10)'

[columns]
"法術編號" = 'i'
"法術" = 'text(0x1B9 + i)'
"音效庫" = 'table("data_fd2_battle_spell_intro_sfx_bank_index_table")[i]'
"施法者不是敵方" = 'table("data_fd2_battle_spell_player_side_sprite_sheet_resource_table")[i] if i < 9 else "—"'
"施法者是敵方" = 'table("data_fd2_battle_spell_enemy_sprite_sheet_resource_table")[i]'
```

## 比對 召喚

```toml
kind = "table"
basis = "fd2_execute_summon_spell_cast 載入 spell_id + 0x21（0x28120）與 sfx_bank_index[spell_id - 0x20]（0x28149）。名稱是 FDTXT 第 0 筆第 0x1B9 頁起"
heading = "法術"
table = 2
index = '0x20 + row'
indexes = 'range(0x20, 0x24)'

[columns]
"法術編號" = 'i'
"召喚" = 'text(0x1B9 + i)'
"動畫" = 'i + 0x21'
"音效庫" = 'table("data_fd2_battle_summon_spell_sfx_bank_index_table")[i - 0x20]'
```
