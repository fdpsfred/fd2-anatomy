# cut_content/code.md

判斷者：agent
commit：87b9b4433

## L3-5 3:45ae498bb931

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔收錄的範圍 | repo cut_content/code.md | 保留 | |
| 類別的定義在 GLOSSARY.md，函式說明在 program_info/，資源格式在 resource_info/ | repo GLOSSARY.md；repo program_info/_index.md；repo resource_info/_index.md | 保留 | |

## L11-35 20:8c052c1266fc

commit：637bbae4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 底圖有標題、「NO.」欄、三個空格與一條長方形面板 | data FDOTHER.DAT[0x61]；repo resource_info/img/fdother_dead_0x61_english_title.png | 保留 | |
| 畫面函式畫底圖、兩位數題號、六個選項、已選的小人物與游標，再送到螢幕 | ghidra 0x34046, 0x34080, 0x34085, 0x340a4, 0x340cb, 0x340ff, 0x34132, 0x34145 fd2_render_password_screen；src src/gfx/rndmenu.c:1057-1103 fd2_render_password_screen | 修改 | 原寫「完整的」密碼輸入畫面，讀取按鍵與比對答案的程式其實不在，刪去「完整的」 |
| 玩家以游標選出三個小人物，依序填滿空格 | infer 畫面函式收到已選的個數、小人物與游標位置，但沒有讀取按鍵的程式可以證實，正文標明是推論 | 修改 | 原寫成事實 |
| 實際畫出時，題號、空格、選項與游標都落在底圖的格子內 | run 以 unicorn 執行 FD2.EXE 的 0x34010，見 rebuild_info/records/cut_content/C001.md「實跑」 | 保留 | |
| 產生選項的函式由一個編號算出包含它的六個選項，都在同一組 8 個之內；用途標明是推論 | ghidra 0x33fdb, 0x33ff2, 0x34006 fd2_build_password_options；src src/gfx/palette.c:587-601 fd2_build_password_options | 修改 | 沒有呼叫者可以證實用途，補上「推論」 |
| 讀取答案的函式取出答案表的一筆；用途標明是推論 | ghidra 0x4db84-0x4db9b fd2_get_password_answer_entry | 修改 | 沒有呼叫者可以證實用途，補上「推論」 |
| 答案表 100 筆，每筆三個互不相同的編號，沒有兩筆相同；64 種編號都出現過，沒有一筆的三個全在同一組 | ghidra 0x60181 data_fd2_ui_password_answer_table；src src/table/orphan.c:19 data_fd2_ui_password_answer_table；run 以 python 讀出 src/table/orphan.c 的 300 個值重數，與 rebuild_info/records/cut_content/C001.md 相同 | 保留 | |
| 英文錯誤訊息的內容與位置 | ghidra 0x502c5 | 保留 | |
| 小人物共 64 種，每 8 種一組，同組是兩種造型各四種配色 | data FDOTHER.DAT[0x60] | 保留 | |
| 答案表是 100 題的答案，題號 00～99；三個小人物不全在同一組，所以途中必須換過選項 | infer 筆數、每筆的個數與編號的範圍都和畫面吻合，但沒有讀取它的程式可以證實，正文標明是推論 | 修改 | 原把「回答一題的途中必須換過選項」放在推論之前，寫成事實；移到推論之後，表中的「答案表」也標明是推論 |
| 三個函式沒有呼叫，三筆圖沒有載入，英文訊息沒有引用 | ghidra 0x34010, 0x33fc1, 0x4db84, 0x502c5；run 以 tools/cut_content/program.py 列出全部重定位與呼叫，沒有一筆指到這四個位址；repo resource_info/fdother.md；repo tools/rsrc_unresolved/verify_dead.py | 保留 | |
| 讀取按鍵、換選項、比對答案與顯示錯誤訊息的程式找不到 | run 全部讀取按鍵的地方都屬於別的畫面（見本紀錄「除了城鎮的 G 鍵」一節），答案表與錯誤訊息圖也沒有使用者 | 保留 | |
| 防拷檢查 | infer 題號 100 個、答案是圖案、畫面沒有其他提示，正文標明是推論，原因寫判斷不出來 | 保留 | |
| 戰場上的檢查點推論是要求輸入密碼的地方 | infer 依據寫在本檔 C001b | 保留 | |
| 第 0x60 筆的小人物、數字與透明格的格號 | data FDOTHER.DAT[0x60] | 保留 | |
| 第 0x61 筆是 320×200 的底圖，第 0x62 筆是 155×30 的「密碼輸入錯誤 !!!」 | data FDOTHER.DAT[0x61]；data FDOTHER.DAT[0x62]；repo resource_info/img/fdother_dead_0x62_password_error.png | 保留 | |
| 游標是第 0x01 筆第 0x00 格，遊戲中有在用 | ghidra 0x3412a, 0x25c7d, 0x25c92；data FDOTHER.DAT[0x01] | 保留 | |
| 附的圖是第 0x01 筆第 0x00 格的游標框 | run `python tools/cut_content/media.py make code/c001a-fdother-0x01-0x00.png`，看圖 | 保留 | |
| 各部分的位置：(150, 75)、(162, 75)、從 (116, 97) 起每個 32、從 (86, 132) 起每個 25 | src src/gfx/rndmenu.c:1077-1098 fd2_render_password_screen；ghidra 0x34080, 0x340a4, 0x340cb, 0x340ff, 0x34132 fd2_render_password_screen | 保留 | |
| 推論用第 0x00 筆調色盤 | infer 畫面函式不設定調色盤，以第 0x00 筆上色時畫面自然 | 保留 | |
| 圖、答案資料與畫面程式都已做好，也能正常畫出，所以歸為殘留內容 | run 以 unicorn 執行 FD2.EXE 的 0x34010，見 rebuild_info/records/cut_content/C001.md「實跑」；repo GLOSSARY.md | 修改 | 補上歸類的理由 |

## L39-43 4:c4160fb41311

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範圍內的格子分 20 步循環明暗；設定不是 −1 時亮度固定在那一步 | ghidra 0x12106-0x1215F fd2_composite_battle_tile_map；ghidra 0x51A97 data_fd2_graphics_range_mark_remap_table_idx_lookup | 保留 | |
| 0 最亮，10 幾乎和沒有標示一樣，11～19 與 9～1 相同 | ghidra 0x51A97-0x51AAA data_fd2_graphics_range_mark_remap_table_idx_lookup；data FDOTHER.DAT[3]；run 固定成 0、10、15 的畫面，見 rebuild_info/records/cut_content/C006.md「實跑」 | 保留 | |
| 直線範圍道具的亮度變化也會被蓋掉 | ghidra 0x15271, 0x152A0-0x152BE fd2_execute_ai_item_use；ghidra 0x1215A-0x1215F fd2_composite_battle_tile_map | 保留 | |
| 初值是 −1，只有畫戰場地圖的函式讀它，沒有寫入 | ghidra 0x51A93 data_fd2_graphics_forced_tile_anim_frame；ghidra 0x12106, 0x1215A fd2_composite_battle_tile_map；src src/gfx/rndscene.c:66 data_fd2_graphics_forced_tile_anim_frame | 保留 | |
| 用途是檢查動畫的開關或取消的顯示選項 | infer 只有「固定步數」的功能可以推想，沒有按鍵、選單或文字與它相連，正文標明是推論 | 保留 | |
| 明暗變化的做法 | repo program_info/gfx.md | 保留 | |

## L47-60 11:81af4feda88f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每一格由幾個區塊組成，類型編號 0～9 由分派表選處理函式 | ghidra 0x36CB2-0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x5276A data_fd2_animation_ani_decoder_frame_dispatch_table；src src/table/anitab.c:76 data_fd2_animation_ani_decoder_frame_dispatch_table | 保留 | |
| 類型 0 填滿調色盤 | ghidra 0x36AE7-0x36B00 fd2_ani_decoder_chunk_palette_fill_byte | 保留 | |
| 類型 2 載入壓縮過的調色盤 | ghidra 0x36B0F-0x36B50 fd2_ani_decoder_chunk_palette_load_rle | 保留 | |
| 類型 3 只換幾段顏色 | ghidra 0x36B51-0x36B89 fd2_ani_decoder_chunk_palette_load_run_pairs | 保留 | |
| 類型 5 直接載入整張畫面 | ghidra 0x36BB2-0x36BCD fd2_ani_decoder_chunk_pixels_copy_literal | 保留 | |
| 類型 0、2、3 改寫的調色盤暫存區沒有拿去顯示 | ghidra 0x2045B-0x2048A, 0x20571-0x20575 fd2_play_ani_file_animation_sequence；ghidra 0x52766 data_fd2_animation_ani_decoder_palette_buf | 保留 | |
| 只能由類型編號選到；解碼程式只播放 ANI.DAT | ghidra 0x36CBC fd2_ani_decoder_decode_frame_bytes；ghidra 0x20497, 0x20533 fd2_play_ani_file_animation_sequence；ghidra 0x501C7 | 保留 | |
| 9 段共 289 格，只有類型 1、4、6、7、8、9 | data ANI.DAT+0x2E-0x2531AA；run 逐區塊走完 289 格，見 rebuild_info/records/cut_content/C008.md | 保留 | |
| 檔頭的工具名稱、版本與作者 | data ANI.DAT+0x2E-0x7E | 保留 | |
| 製作人員名單的「動畫程式」是羅元聰 | data FDOTHER.DAT[0x3A] | 保留 | |
| 格式支援而沒有用到；兩者是同一人；解碼程式配合他的工具寫成；如果是外來程式庫就不成立 | infer 姓名拼音與職務相符，但解碼程式沒有作者或版權文字，正文標明是推論 | 保留 | |
| 區塊的格式 | repo resource_info/ani.md | 保留 | |

## L64-68 4:acc863dd3e5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 個參數選武器類（編號小於 0x80）或防具類（0x80 以上），回傳道具欄的格號或 −1 | ghidra 0x1B868-0x1B8A5 fd2_find_equipped_item_by_kind；src src/battle/battle.c:1256-1277 fd2_find_equipped_item_by_kind | 保留 | |
| 找防具的一半能正常運作 | run 以 30 個戰場存檔的 1411 個單位執行原版指令，見 rebuild_info/records/cut_content/C043.md「實跑」 | 保留 | |
| 八個呼叫點的第 2 個參數都是 0 | ghidra 0x1428B, 0x18DD1, 0x1DF24, 0x1E88F, 0x1E9A7, 0x1ED54, 0x1F153, 0x2A02C；run 以 tools/cut_content/program.py 列出呼叫引數：七處 PUSH 0，一處 PUSH EBP；ghidra 0x1ECD8-0x1ED54 fd2_execute_attack_damage_calculation | 保留 | |
| 能力值加總全部已裝備道具，換裝備與商店預覽各自檢查道具欄 | ghidra 0x1B7A7-0x1B7E5 fd2_recalculate_combat_stats；ghidra 0x1C178-0x1C1BB fd2_equip_item_in_slot；ghidra 0x2F030-0x2F08E fd2_compute_equipped_stats_with_item_preview | 保留 | |
| 為了完整而寫，或曾打算在攻擊時查看防具 | infer 只有函式的功能可以推想，沒有呼叫者、資料或文字，正文標明是推論 | 保留 | |

## L72-76 4:b2be18ec5ac9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 曲號 −1 以四秒淡出 | ghidra 0x2599C-0x259B9 fd2_set_bgm_track_with_fade；src src/audio/audio.c:34-46 fd2_set_bgm_track_with_fade | 保留 | |
| 第二種做法先停止樂曲，曲號是 −1 就結束 | ghidra 0x259C9-0x259E5 fd2_set_bgm_track_with_fade | 保留 | |
| 第二次檢查只有曲號不是 −1 時才會執行到 | ghidra 0x259A1, 0x259B9, 0x259BA-0x259E5 fd2_set_bgm_track_with_fade | 保留 | |
| 第二次檢查是要立刻停下音樂；先後或是否重複保險判斷不出來 | infer 「停止樂曲後遇到 −1 就結束」的寫法能完成這件事，沒有先後的證據，正文標明是推論 | 保留 | |
| 播放音樂的流程 | repo program_info/audio.md | 保留 | |

## L80-84 4:f013a8b63cae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 手寫組合語言，把未壓縮的圖畫成任何寬高並保留透明 | ghidra 0x4EAE6-0x4EB8F fd2_blit_sprite_scaled_with_skip；src src/gfx/blitspr.c:2047 fd2_blit_sprite_scaled_with_skip | 保留 | |
| 能正常運作 | run 以 unicorn 執行 0x4EAE6，見 rebuild_info/records/cut_content/C053.md「實跑」 | 保留 | |
| 14 byte 的專用變數從 0x627BA 開始 | ghidra 0x627BA data_fd2_graphics_sprite_blit_scaler_loop_state；ghidra 0x627C0, 0x627C2, 0x627C4, 0x627C6 | 保留 | |
| 沒有呼叫、跳躍或指標通往它 | ghidra 0x4EAE6；run 掃描全部重定位與相對跳躍，見 rebuild_info/records/cut_content/C053.md | 保留 | |
| 原本用在寬 320 的畫面；初值會先被蓋掉 | infer 變數初值是 320，沒有呼叫的程式可以對照，正文標明是推論；ghidra 0x4EAF0-0x4EAF3 fd2_blit_sprite_scaled_with_skip | 保留 | |
| 地圖縮放與城鎮圖縮放用另外兩個不處理透明的函式 | src src/gfx/blittile.c:180-252 fd2_blit_scaled_tile_map_view；ghidra 0x2FC76-0x2FC79 fd2_blit_scaled_town_picture | 保留 | |

## L88-92 4:6c0d79d94f78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 印出整數的文字與字數，再等一個按鍵；負號算一個字 | ghidra 0x16F0B-0x16F54 fd2_debug_print_ans_and_length；ghidra 0x50152；src src/util/misc.c:22-29 fd2_debug_print_ans_and_length | 保留 | |
| 沒有任何呼叫、跳躍或指標指到它，兩個格式字串只有它使用 | ghidra 0x16F0B, 0x16F1C, 0x16F3F；run 以 tools/cut_content/program.py 列出引用：函式沒有呼叫點，0x5014F 與 0x50152 只有這個函式使用 | 保留 | |
| 傷害數字也是先轉成文字再以長度決定位數 | ghidra 0x1E170-0x1E1BB fd2_show_damage_number | 保留 | |
| 看得出是檢查數值用；可能是試驗數字轉文字的做法 | infer 印完就停住等人看，兩處用同樣的步驟，沒有直接證據，正文標明是推論 | 保留 | |

## L96-100 4:8e240dfbbb79

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 插播動畫前清空畫面、換上調色盤；−1 時跳過這兩步，播完照樣淡出 | ghidra 0x1F828-0x1F88F；src src/rsrc/rsrc.c:622-635 fd2_load_and_fade_in_cinematic_image | 保留 | |
| 只有片頭呼叫，六段的調色盤編號三段是 0x63、三段是 0 | ghidra 0x1FAE8, 0x1FB49, 0x1FB6C fd2_title_attract_and_main_menu；run 以 tools/cut_content/program.py 列出呼叫引數，0 與 0x63 各三個 | 保留 | |
| 每一段播完一定淡出到全黑 | ghidra 0x1F87F-0x1F88F | 保留 | |
| 連著播的兩組，前後兩段的調色盤不同 | ghidra 0x1FB43, 0x1FB51, 0x1FB66, 0x1FB74 fd2_title_attract_and_main_menu；data FDOTHER.DAT[0]；data FDOTHER.DAT[99] | 保留 | |
| 給畫面與顏色已經準備好的場合用 | infer 依跳過的兩個步驟推測，沒有呼叫點可以佐證，正文標明是推論 | 保留 | |
| 插播的動畫 | repo resource_info/ani.md | 保留 | |

## L104-108 4:40194a131de7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個聲道各有播放函式，編號 −1 只停止聲道 | ghidra 0x25A96-0x25B44 fd2_play_sfx_with_handle；ghidra 0x25B45-0x25BF3 fd2_play_sfx_sample_from_bank；src src/audio/audio.c:238 fd2_play_sfx_sample_from_bank | 保留 | |
| 第一聲道有 8 個地方傳 −1 | ghidra 0x1D50A, 0x1FF5E, 0x20595, 0x27F2C, 0x2855A, 0x28A40, 0x290D4, 0x2B4D7 | 保留 | |
| 第二聲道的 11 個呼叫點，編號都是 1、2、3、7 或 12 | ghidra 0x13D13, 0x191A9, 0x1FD24, 0x2695B, 0x26D16, 0x271EE, 0x273C1, 0x275A1, 0x276C4, 0x282BD, 0x31A4C；ghidra 0x273B4-0x273BA；run 以 tools/cut_content/program.py 列出呼叫引數，一處是剛比較過等於 1 的 EBX，其餘是立即數 | 保留 | |
| 三處結束時只停止第一聲道，就釋放共用的音效資料 | ghidra 0x2B4CF-0x2B4E5 fd2_play_spell_cast_sequence；ghidra 0x28552-0x28568 fd2_execute_summon_spell_cast；ghidra 0x1FF58-0x1FF6A fd2_title_attract_and_main_menu | 保留 | |
| 功能跟著第一聲道的寫法做出來；最像是該用它的地方 | infer 兩個函式除了聲道變數完全相同，沒有開發者的說明，正文標明是推論 | 保留 | |
| 兩個聲道的用途 | repo program_info/audio.md | 保留 | |

## L112-116 4:2291075472f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種商店共用一個選單函式，游標停在酒店時離開就回傳 1 | ghidra 0x2E69E-0x2E6AF fd2_run_town_shop_menu；src src/ui_menu/chintro.c:109 fd2_run_town_shop_menu | 保留 | |
| 回傳 1 會一路傳回主程式，結束遊戲並切回文字模式 | ghidra 0x2CF42-0x2CF65 fd2_chapter_transition_menu；ghidra 0x25E2A-0x25E33, 0x25E88-0x25EB1 main；ghidra 0x260E5-0x260EE fd2_main_menu_dispatcher | 保留 | |
| 酒店選擇離開會先問「要離開戰場嗎？」 | ghidra 0x2FDB3-0x2FE52 fd2_run_town_tavern_menu；data FDTXT.DAT[0] | 保留 | |
| 游標是酒店時打開酒店選單，不打開商店 | ghidra 0x2D28C-0x2D2EB fd2_enter_town_facility | 保留 | |
| 商店開著時沒有程式改變游標 | ghidra 0x2CD3C, 0x2CE91, 0x2CEA0, 0x2CEC3, 0x2CED2, 0x2CEF7 fd2_chapter_transition_menu；run 見 rebuild_info/records/cut_content/C101.md，改寫游標的指令只有這 6 個 | 保留 | |
| 酒店與商店的選單流程和縮放動畫幾乎相同 | ghidra 0x2E5B0-0x2E694 fd2_run_town_shop_menu；ghidra 0x2FEAE-0x2FF92 fd2_run_town_tavern_menu | 保留 | |
| 買東西的四種對話，酒店那一格沒有可用的頁碼 | ghidra 0x526FA, 0x52706, 0x52712, 0x5271E；data FDTXT.DAT[0] | 保留 | |
| 曾經共用一個函式或由另一個複製；可能來自一代 | infer 只有流程相近，沒有文字、資料或其他程式可以證實，正文標明是推論與判斷不出來 | 保留 | |
| 城鎮選單的操作 | repo program_info/town_menu.md | 保留 | |

## L122-129 7:2c61b7d4a8a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場按空白鍵或 Enter，前三次倒數，第四次進入檢查的迴圈；最多檢查一次 | ghidra 0x11884, 0x11892, 0x1189B, 0x118A3, 0x118AC fd2_game_main_loop；ghidra 0x51A42 data_fd2_ui_confirm_check_skip_count；src src/ui_menu/menu.c:245-255 fd2_game_main_loop；src src/ui_menu/menu.c:676 data_fd2_ui_confirm_check_skip_count | 保留 | |
| 檢查只把記號設成已通過 | ghidra 0x33FAF-0x33FB9 fd2_set_confirm_check_done_flag；ghidra 0x53A44 data_fd2_ui_confirm_check_done_flag；src src/battle/btl_init.c:470-473 fd2_set_confirm_check_done_flag | 保留 | |
| 這裡是要求輸入密碼的位置，原始碼裡留著走不到的密碼檢查 | infer 依據是正文列出的三項間接證據，正文標明是推論 | 保留 | |
| 堆疊需求比內容需要的大；走不到的 7 個引數的呼叫編出同樣的數值 | ghidra 0x33FAF fd2_set_confirm_check_done_flag；run 以 WPP386 9.5a 編譯小型測試，見 rebuild_info/records/cut_content/C001.md「實跑」 | 保留 | |
| 畫密碼畫面的函式有 7 個引數 | src src/gfx/rndmenu.c:1057-1060 fd2_render_password_screen | 保留 | |
| 英文錯誤訊息在字串區的位置落在包含這個函式的範圍內 | ghidra 0x502C5, 0x502BA, 0x502E8；ghidra 0x322C7 fd2_pin_required_char_to_party_slot1；ghidra 0x34052 fd2_render_password_screen | 保留 | |
| 走不到的程式，字串仍會留在執行檔 | run 以 WPP386 9.5a 編譯，見 rebuild_info/records/cut_content/C001.md「實跑」 | 保留 | |

## L133-137 4:4aa4f0c74613

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場主迴圈單獨比對 G 鍵，符合就直接返回 | ghidra 0x119B5-0x119B8, 0x11AA3-0x11AA7 fd2_game_main_loop；src src/ui_menu/menu.c:308-311 fd2_game_main_loop | 保留 | |
| 沒有用途的鍵走到同一個出口 | ghidra 0x11A87-0x11A8A, 0x11AA3 fd2_game_main_loop | 保留 | |
| 城鎮選單的 G 鍵輪播樂曲 | ghidra 0x2CE4D-0x2CE72 fd2_chapter_transition_menu | 保留 | |
| 可能是測試功能或預留位置 | infer 只有比對留下來，城鎮的 G 鍵可以類推，正文標明是推論 | 保留 | |

## L141-145 4:dd5a7524b8f7

commit：2b8caa88b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 樂曲檔 20 筆，這五筆各 3 byte，內容是空格加換行 | data FDMUS.DAT[0]；data FDMUS.DAT[2]；data FDMUS.DAT[5]；data FDMUS.DAT[7]；data FDMUS.DAT[9]；data FDMUS.DAT+0x6-0x59 | 保留 | |
| G 鍵依序播放 1～9 再回到 0，沒有提示 | ghidra 0x2CAFF, 0x2CE4D-0x2CE72 fd2_chapter_transition_menu；src src/field/chtrans.c:462-468 fd2_chapter_transition_menu | 保留 | |
| 輪到空的編號時，上一首從頭再播，第 8 號連續重播兩次 | run 見 rebuild_info/records/cut_content/C044.md「實跑」；ghidra 0x25A24-0x25A32 fd2_set_bgm_track_with_fade | 保留 | |
| 其他播放音樂的地方與配樂表都不用這五個編號 | ghidra 0x51E63-0x51E9E；ghidra 0x25977 fd2_set_bgm_track_with_fade；run 見 rebuild_info/records/cut_content/C044.md，32 個呼叫點逐一看過 | 保留 | |
| 編號先排好，曲子沒有放進來或被拿掉；可能來自一代 | infer 五個編號夾在有曲子的編號之間，正文標明是推論與判斷不出來 | 保留 | |
| 現象的成因與全部曲目 | repo program_info/known_bugs.md；repo resource_info/fdmus.md | 保留 | |

## L149-153 4:fa4139ed932e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 捲動之前釋放舊的陣列，配置兩筆單位大小的空間 | ghidra 0x1FA5C-0x1FA80 fd2_title_attract_and_main_menu；ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x1FA73 fd2_title_attract_and_main_menu；ghidra 0x2C25E, 0x2C27F fd2_play_game_ending_cinematic | 保留 | |
| 片頭與主選單沒有讀寫這塊空間 | ghidra 0x1FA5C, 0x1FA65, 0x1FA80 fd2_title_attract_and_main_menu；run 比對片頭能呼叫到的全部函式與 0x53A45 的引用，見 rebuild_info/records/cut_content/C046.md | 保留 | |
| 之後的程式先釋放它，沒有它也能正常進行 | ghidra 0x1029F, 0x109B7, 0x2CB04 | 保留 | |
| 製作人員名單只填前兩筆再播放對打 | ghidra 0x2C258-0x2C2AA fd2_play_game_ending_cinematic | 保留 | |
| 片頭插播兩段一對一戰鬥，火龍與亞雷斯和戰鬥圖一致，是錄好的動畫 | ghidra 0x1FB36-0x1FB7A fd2_title_attract_and_main_menu；data ANI.DAT[5]；data ANI.DAT[7]；run 逐點比對 FIGANI.DAT 的戰鬥圖，見 rebuild_info/records/cut_content/C046.md | 保留 | |
| 可能打算即時演出兩名角色對打 | infer 依空間剛好兩筆、製作人員名單的用法與動畫內容推測，正文標明是推論且沒有直接證據 | 保留 | |

## L157-161 4:81c8d8105afd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 動畫開始時三個記錄歸零，前後兩個是圖號與停留的次數 | ghidra 0x26575, 0x2657C, 0x26583 fd2_tick_cast_anim_flame_dragon；ghidra 0x53F7E data_fd2_battle_cast_anim_flame_dragon_sprite_idx；ghidra 0x53F80 data_fd2_battle_cast_anim_flame_dragon_hold_tick_counter；src src/anim/anisummn.c:702 data_fd2_battle_cast_anim_flame_dragon_aux_state_byte_unread | 保留 | |
| 全程式只有歸零的那一條指令指到它 | ghidra 0x53F7F data_fd2_battle_cast_anim_flame_dragon_aux_state_byte_unread；ghidra 0x2657C fd2_tick_cast_anim_flame_dragon；run 比對全部重定位，見 rebuild_info/records/cut_content/C064.md | 保留 | |
| 預留或忘了刪掉，可能來自一代 | infer 沒有資料可以分辨，正文寫判斷不出來 | 保留 | |

## L165-169 4:b8251173d8bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 裝備武器的單位每評估一次就配置 32 byte，結束時釋放 | ghidra 0x14293-0x14301, 0x145AB-0x145AF fd2_ai_score_physical_attack；src src/battle/btl_aisc.c:566 fd2_ai_score_physical_attack | 保留 | |
| 沒有程式讀寫它；評估只決定格子、目標與分數 | ghidra 0x14301, 0x145AB, 0x144DD, 0x144E6, 0x144EF, 0x144F4 fd2_ai_score_physical_attack | 保留 | |
| 走位的函式在相同的步驟配置同樣大小的一塊來放路徑，並自己重新找路 | ghidra 0x14BBA-0x14C0E, 0x14D28-0x14D2C, 0x14EBB-0x14EC4 fd2_ai_walk_to_target_tile；src src/battle/btl_aitg.c:508 fd2_ai_walk_to_target_tile | 保留 | |
| 它是用來放移動路徑的；來由與是否來自一代判斷不出來 | infer 大小與前後步驟都和走位函式相同，沒有使用它的程式可以證實，正文標明是推論 | 保留 | |

## L175-197 18:121126213582

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 啟動程式拆開命令列交給 main，main 不讀取 | ghidra 0x45D80-0x45D86 __CMain；ghidra 0x46114 __Init_Argv；ghidra 0x25BF4 main；run 以 tools/cut_content/program.py 列出 main 的全部指令，以 ESP 定址的只有呼叫後的堆疊調整，沒有使用 EBP | 保留 | |
| 其他遊戲程式沒有引用命令列 | run 列出命令列相關變數（0x527F8、0x527FC、0x52808、0x54628、0x5462C）的全部引用，都在 CRT 的 __Init_Argv 與 __CMain，另有一筆是啟動程式的資料，PSP 的選擇子 0x52810 也只有 CRT 使用 | 保留 | |
| 以 BIOS 讀取按鍵的指令共 11 處 | ghidra 0x11B0A, 0x12DF9, 0x16DE3, 0x17995, 0x19D74, 0x1FE5B, 0x202FA, 0x2CE25, 0x2D9BA, 0x30661, 0x32081；run 列出 int386 的 22 個呼叫點與第一個引數：INT 16h 有 11 處，INT 10h 8 處，INT 31h 3 處 | 保留 | |
| 兩個函式直接查看或清空鍵盤緩衝區 | ghidra 0x1062F, 0x1063A fd2_check_keyboard_buffer_nonempty；ghidra 0x4E032 fd2_clear_keyboard_buffer；run 搜尋全部指令中的 0x41A 與 0x41C | 保留 | |
| 另外只剩 C054 等待按鍵的一處 | ghidra 0x16F4C fd2_debug_print_ans_and_length；run getch 只有這一個呼叫點，getche 只在 CRT 讀取標準輸入時使用，遊戲讀取的都是自己開啟的檔案 | 保留 | |
| 沒有直接讀鍵盤硬體、攔截鍵盤中斷或查看 Shift、Ctrl、Alt | run 列出全部 IN 與 INT 指令：IN 只有 AIL 等待垂直同步的兩處，改中斷向量的只有 CRT 的浮點模擬與 AIL 的驅動程式（INT 66h），沒有指令使用 0x417、0x418、0x496、0x497 | 保留 | |
| 比對過的鍵都在表中，每次只比對一個鍵 | run 逐一讀過 11 處讀鍵之後與全部呼叫者的比較指令，掃描碼只有 0x01、0x1C、0x22、0x2C、0x39、0x3B、0x3C、0x47～0x49、0x4B～0x4D、0x50、0x52、0x53、0xE0，字元碼只有 0x0D 與 0x20，另外就是城鎮資料的熱鍵；src src/include/input.h:24-40 | 保留 | |
| 方向鍵、Enter、空白鍵、Esc 的用途；Insert、Delete、數字鍵盤 Enter 換成別的鍵 | ghidra 0x115B6 fd2_wait_for_action_target_input；ghidra 0x177FC fd2_settings_menu_input_step；ghidra 0x11B19-0x11B38 fd2_wait_for_input_with_idle | 保留 | |
| Z、數字鍵盤 5 的用途，戰場主迴圈中 Esc 相同 | ghidra 0x117F8, 0x117FD, 0x11802 fd2_game_main_loop；ghidra 0x1176B, 0x11770 fd2_wait_for_action_target_input | 保留 | |
| F1、PgUp 與 F2、Home 的用途 | ghidra 0x119BE-0x119D7 fd2_game_main_loop | 保留 | |
| G 鍵的兩個用途 | ghidra 0x119B5 fd2_game_main_loop；ghidra 0x2CE4D-0x2CE72 fd2_chapter_transition_menu | 保留 | |
| 神秘商店的隱藏熱鍵是 Shift、Ctrl 或 Alt 加 F1～F10，寫在城鎮資料中 | ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu；ghidra 0x6238D data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 保留 | |
| 城鎮的 G 鍵像是測試音樂用的 | infer 沒有提示，又會輪到沒有曲子的編號，正文以「像是」標明 | 保留 | |
| AIL_DEBUG 設成檔名時，AIL 把呼叫紀錄寫進那個檔案 | ghidra 0x37A07-0x37A4D AIL_startup；ghidra 0x50313 | 保留 | |

## L201-211 7:ce4065c4bf22

commit：d3449b5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個資料區段中讀得出來的英文字串逐一核對引用 | run 以 tools/cut_content/program.py 讀出 0x50000 與 0x60000 兩個區段：連續四個以上可顯示字元的片段，以及 Ghidra 標成字串或字元陣列的全部項目，逐一比對 7940 筆重定位，沒有引用的片段除了 0x502C5，都是數值表中剛好可以顯示的 byte | 保留 | |
| 中文文字放在 FDTXT.DAT | data FDTXT.DAT[0]；repo resource_info/fdtxt.md | 保留 | |
| 唯一沒有引用的遊戲字串是 0x502C5 | ghidra 0x502C5 | 保留 | |
| 0x5014F、0x50152 與 0x502E8 只由不會執行的函式使用 | ghidra 0x16F1C, 0x16F3F fd2_debug_print_ans_and_length；ghidra 0x34052 fd2_render_password_screen；run 對 0x50004～0x502EF 的每個字串列出使用的函式，其餘的函式都能從程式進入點走到 | 保留 | |
| 0x51555 的「T」加空格沒有引用，前後都是 AIL 的字串 | ghidra 0x51555, 0x5152C, 0x51558；run 比對全部重定位，沒有一筆指到 0x51555 | 保留 | |
| 共用文字中看不到的頁列在 global_text.md | repo assets/text/global_text.md | 改成連結 | 新增 |
| 有引用的字串也不一定看得到：六句錯誤訊息與第三方程式庫的訊息 | repo cut_content/_index.md | 改成連結 | 新增；正本在排除清單 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| AIL_DEBUG | AIL 讀取的環境變數名稱，不是識別字；字串在 0x50313 |
