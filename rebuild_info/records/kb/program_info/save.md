# program_info/save.md

判斷者：agent
commit：4f5d16f7f

## L3-6 3:2a884b13f2dd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一個檔案分成一份戰場存檔與 4 個 slot；佈局、加擾與 checksum 的算法見 save_format.md | repo resource_info/save_format.md | 改成連結 | 原有「FD2.SAV 檔案結構」與「加密與 checksum」兩節（含 0x59CB、0x59C7 等位移與讀寫流程）；格式的正本已有同樣內容與常數名稱，不再重複 |
| 戰場存檔在戰場選單存讀，CONTINUE 也讀它 | ghidra 0x1A251 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x26130 fd2_main_menu_dispatcher；src src/ui_menu/menufld.c:333-339 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原寫「game-time 與 main-menu 兩條入口」，沒有分清楚兩種存檔 |
| slot 在酒店或沒有城鎮的章節開戰前存，由 LOAD 或酒店讀回 | ghidra 0x2CCB6 fd2_chapter_transition_menu；ghidra 0x2FD93, 0x2FDA9 fd2_run_town_tavern_menu；ghidra 0x26019 fd2_main_menu_dispatcher | 修改 | 原文沒有寫 slot 由哪裡存讀 |

## L10-22 13:67f8c00a77cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場選單函式：狀態、存檔、讀檔、離開 | src src/ui_menu/menufld.c:223-265 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x19DF7 fd2_field_menu_status_save_load_quit_dispatch | 保留 | |
| 0x10010 讀取戰場存檔並重新載入那一章的資源 | src src/life/main.c:376-520 fd2_load_save_and_init_engine；ghidra 0x10010 fd2_load_save_and_init_engine | 修改 | 原寫「載入所有 DAT」；只載入那一章用到的資源 |
| 標題畫面函式檢查檔案決定選項數 | src src/anim/aniend.c:251-267 fd2_title_attract_and_main_menu；ghidra 0x1F894 fd2_title_attract_and_main_menu | 保留 | |
| 0x25EBB 執行標題選單的項目，LOAD 的讀取寫在這裡 | src src/life/main.c:217-337 fd2_main_menu_dispatcher；ghidra 0x25EBB fd2_main_menu_dispatcher | 修改 | 原寫「NEW GAME / CONTINUE」；畫面上的選項是 START、LOAD、CONTINUE |
| slot 寫入 | src src/save/save.c:379-449 fd2_save_current_state_to_slot；ghidra 0x30012 fd2_save_current_state_to_slot | 保留 | |
| 酒店的讀檔 | src src/save/save.c:494-590 fd2_load_state_from_selected_slot；ghidra 0x2FDA9 fd2_run_town_tavern_menu | 修改 | 原寫「從選定 slot 載入」；它只有城鎮酒店一個呼叫者，標題選單的 LOAD 不經過它 |
| slot 選擇畫面有三個呼叫者 | ghidra 0x26019, 0x30097, 0x30274；src src/save/save.c:635-712 fd2_save_slot_selector_ui | 保留 | |
| 畫 4 列文字的函式 | src src/gfx/rndmenu.c:647-700 fd2_render_save_slot_grid；ghidra 0x30437 fd2_render_save_slot_grid | 修改 | 原表沒有列，補上 |
| checksum 與加擾函式 | ghidra 0x4DBB9-0x4DBD7 fd2_save_compute_checksum；ghidra 0x4DBD8-0x4DBFB fd2_save_crypt_buffer；run 依 asm 自寫腳本還原 fd2_game_files/FD2.SAV，算出的總和與檔尾儲存的值同為 0x24A5FB | 保留 | |
| 0x11506 把角色狀態寫回隊伍名單，不讀寫檔案 | src src/save/save.c:34-70 fd2_save_runtime_char_to_template；ghidra 0x11506-0x115B4 fd2_save_runtime_char_to_template | 修改 | 原來只在檔案說明中提到「章末角色狀態回存」，沒有列出函式 |

## L26-34 7:98e6c6cb501d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只讀取不寫入 | ghidra 0x1FD81-0x1FE1B fd2_title_attract_and_main_menu | 保留 | |
| 檔案不存在或 checksum 不符時只有 START | ghidra 0x1FD95-0x1FD97, 0x1FDEC-0x1FDF2 fd2_title_attract_and_main_menu；src src/anim/aniend.c:251-267 fd2_title_attract_and_main_menu | 修改 | 原寫顯示 2 或 3 個選項，漏了只有 1 個的情形 |
| checksum 正確時 2 個，有戰場存檔時 3 個 | ghidra 0x1FDF4-0x1FE07 fd2_title_attract_and_main_menu | 修改 | 原寫「通關旗標」；讀的是戰場存檔的 chapter_id，與通關無關 |
| +0x30C5 是戰場存檔的 chapter_id，0xFF 代表沒有 | ghidra 0x1FDD8, 0x1FDFC-0x1FE05 fd2_title_attract_and_main_menu；ghidra 0x1A06B-0x1A071 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 同上 |
| 三個選項的文字是 START、LOAD、CONTINUE | data FDOTHER.DAT[7]；src src/gfx/rndstat.c:944-970 fd2_render_title_menu_options；run 解出 FDOTHER.DAT 第 7 筆的第 1 至 6 張圖並讀圖 | 修改 | 原寫 NEW GAME / CONTINUE |

## L36-42 5:6d8c8752ad24

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| START 設成第 1 章、人數 0、執行開場 | ghidra 0x25ED1-0x25F10 fd2_main_menu_dispatcher；src src/life/main.c:232-250 fd2_main_menu_dispatcher | 修改 | 原文沒有寫選項各做什麼 |
| LOAD 開啟選擇畫面，還原後進入 fd2_chapter_transition_menu；Esc 回標題 | ghidra 0x2600C-0x2611E fd2_main_menu_dispatcher；src src/life/main.c:172-179 main；ghidra 0x2CAD7 fd2_chapter_transition_menu | 修改 | 同上 |
| CONTINUE 讀取戰場存檔 | ghidra 0x26124-0x26151 fd2_main_menu_dispatcher | 修改 | 同上 |
| 先複製再檢查空 slot；取消後選 START，四個選項設定沿用空 slot 的值，金錢、章節、人數會重設 | ghidra 0x2602C-0x260A9, 0x25ED6, 0x25EFA fd2_main_menu_dispatcher；ghidra 0x32969 fd2_chapter_01_init；run 查 0x53AF9、0x51AAB、0x51E61、0x51E62 的全部引用，寫入的只有三個讀檔函式與選項選單，新遊戲的流程不寫；run 未修改的原版，在標題選空 slot 後按 Esc 再選 START：四個設定沿用空 slot 的值，速度與地形各切換兩次都沒有變成 0（空 slot 是 0xFF 與記憶體殘留值兩種各跑一次） | 修改 | 新增；原版 bug，已以 runtime 確認 |
| 遊戲速度與地形資訊以 XOR 1 切換，0xFF 變不回 0 | ghidra 0x173A5, 0x173BA fd2_game_options_menu_loop；src src/battle/btl_ai.c:198 fd2_execute_ai_physical_attack；src src/gfx/rndstat.c:724 fd2_render_terrain_info_hud_panel | 修改 | 新增；讀取端都只看是不是 0 |

## L48-50 2:cb538fea9b30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有活著的單位行動過時不能存檔 | ghidra 0x19E79-0x19EAC fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:247-257 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原文沒有寫，補上 |
| 詢問、讀舊檔、寫入、checksum、加擾、寫檔、顯示已記錄 | ghidra 0x19F7A-0x1A155 fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:291-345 fd2_field_menu_status_save_load_quit_dispatch；data FDTXT.DAT[0]+0x1056；data FDTXT.DAT[0]+0x1066 | 修改 | 原「寫流程」漏了先讀回舊檔這一步 |

## L54-62 7:0c163dc7ad55

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 讀檔只看檔案開不開得起來 | ghidra 0x19E25-0x19E71 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原來只寫「存在性探測」，補上它的作用 |
| checksum 不符時顯示訊息後仍繼續載入 | ghidra 0x100A7-0x1010A fd2_load_save_and_init_engine | 修改 | 原寫不符就顯示錯誤，沒有說會繼續載入 |
| 取回名單、章節、戰場設定，重新載入資源；地圖不在存檔裡 | ghidra 0x1010A-0x1027B fd2_load_save_and_init_engine；src src/life/main.c:411-464 fd2_load_save_and_init_engine | 保留 | |
| 取回單位與事件狀態，重建快取並寫 FD2.TMP | ghidra 0x102F3-0x103D9 fd2_load_save_and_init_engine | 修改 | 原來漏了這一處也會寫 FD2.TMP |
| 取回單一數值 | ghidra 0x103DC-0x10446 fd2_load_save_and_init_engine | 保留 | |
| 播放音樂、淡入、顯示回合數 | src src/life/main.c:512-535 fd2_load_save_and_init_engine | 修改 | 原文沒有寫，補上 |
| 不檢查 chapter_id 是不是 0xFF；只存過 slot 時在戰場讀檔會以 0xFF 當章節編號載入資源，印出記憶體不足後結束 | ghidra 0x10143-0x10147 fd2_load_save_and_init_engine；ghidra 0x30073-0x3007E fd2_save_current_state_to_slot；ghidra 0x19E25-0x19E71, 0x1A251 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1014C-0x10162 fd2_load_save_and_init_engine；ghidra 0x1125A-0x11273 fd2_load_dat_resource；run 未修改的原版，以只有 slot 的存檔進第 2 章戰場選讀檔：印出 Out of Memory at Load FDFIELD.DAT Number:767!! 後結束 | 修改 | 新增；原版 bug，已以 runtime 確認 |

## L68-73 4:9ee62cbd853c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個呼叫者：酒店、沒有城鎮的章節 | ghidra 0x2FD93 fd2_run_town_tavern_menu；ghidra 0x2CBF2-0x2CCB6 fd2_chapter_transition_menu；data FDTXT.DAT[0]+0x1056 | 修改 | 原文沒有寫呼叫者 |
| 沒有城鎮的是第 23、24、25、28、29、30 章 | ghidra 0x526B9-0x526D6 data_fd2_chapter_no_town_flag_table | 修改 | 新增；表的索引是章號減 1，值為 1 的是 22、23、24、27、28、29 |
| 寫入的欄位、寫完再開啟選擇畫面、Esc 才離開 | ghidra 0x30090-0x301E6 fd2_save_current_state_to_slot；src src/save/save.c:397-446 fd2_save_current_state_to_slot | 修改 | 原來只寫「寫當前狀態到選定 slot」 |
| 有城鎮的章節才顯示儲存完畢 | ghidra 0x30177-0x301D5 fd2_save_current_state_to_slot；data FDTXT.DAT[0]+0x1DC4 | 修改 | 新增 |

## L77-87 8:f33ad0b61d45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩處還原同樣的欄位 | ghidra 0x2604A-0x26098 fd2_main_menu_dispatcher；ghidra 0x302F9-0x30347 fd2_load_state_from_selected_slot | 修改 | 原文沒有寫，補上 |
| 空的 slot 重新選擇 | ghidra 0x2609D-0x260B2 fd2_main_menu_dispatcher；ghidra 0x302AD-0x302B9, 0x30421-0x30424 fd2_load_state_from_selected_slot | 修改 | 同上 |
| 酒店拒絕沒有城鎮的章節，標題選單不拒絕 | ghidra 0x302BF-0x302F4 fd2_load_state_from_selected_slot；ghidra 0x2609D-0x260A9 fd2_main_menu_dispatcher；data FDTXT.DAT[0]+0x142C | 修改 | 同上 |
| 讀取後顯示讀取完畢 | ghidra 0x303C9-0x3041C fd2_load_state_from_selected_slot；data FDTXT.DAT[0]+0x141C | 修改 | 同上 |
| 酒店自己重建小圖快取並換城鎮資料；標題選單由 fd2_chapter_transition_menu 做 | ghidra 0x3034C-0x303C4 fd2_load_state_from_selected_slot；src src/field/chtrans.c:352-372,412-415 fd2_chapter_transition_menu | 修改 | 同上 |
| 兩者都不比對 checksum | ghidra 0x25FCF-0x2600C fd2_main_menu_dispatcher；ghidra 0x3022A-0x30267 fd2_load_state_from_selected_slot；run 查 0x4DBB9 的呼叫者，只有 0x100AD、0x1A0FA、0x1FDE4、0x30133 四處 | 修改 | 原「讀流程」寫成一律比對；讀 slot 的兩處都沒有 |

## L91-100 7:5fa3316209fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 面板從下方滑入，列出 4 個 slot | ghidra 0x30550-0x3063C fd2_save_slot_selector_ui；src src/save/save.c:652-666 fd2_save_slot_selector_ui | 保留 | |
| 每列是編號、章數、副標；空的顯示無儲存記錄；游標列換顏色 | ghidra 0x30437-0x3054B fd2_render_save_slot_grid；src src/gfx/rndmenu.c:647-700 fd2_render_save_slot_grid；data FDTXT.DAT[0]+0x167C；data FDTXT.DAT[0]+0x1690；data FDTXT.DAT[0]+0x17EC | 修改 | 新增 |
| 上下鍵不繞回；Enter、Space 確定，Esc 取消；Insert、Delete 等的對應 | ghidra 0x30669-0x3071D fd2_save_slot_selector_ui；src src/input/input.c:702-712 fd2_wait_for_input_dialog_with_blink | 修改 | 原來只寫上下鍵、Enter/Space、ESC；補上不繞回與等同的按鍵 |
| 選中的編號留在游標變數，回傳 1 或 -1 | ghidra 0x30711-0x3072A fd2_save_slot_selector_ui；ghidra 0x53C57 data_fd2_ui_menu_cursor_idx | 修改 | 新增 |
| 第一次從 slot 0 開始，重新開啟停在上次的位置 | ghidra 0x2600C, 0x260B2 fd2_main_menu_dispatcher；ghidra 0x30086, 0x301E0 fd2_save_current_state_to_slot；ghidra 0x30267, 0x30424 fd2_load_state_from_selected_slot | 修改 | 新增 |
| 第二個參數決定讀鍵方式 | ghidra 0x3063E-0x30661 fd2_save_slot_selector_ui；ghidra 0x26016 fd2_main_menu_dispatcher；ghidra 0x2CCB4 fd2_chapter_transition_menu；ghidra 0x2FD92 fd2_run_town_tavern_menu；ghidra 0x30271 fd2_load_state_from_selected_slot；src src/input/input.c:616-712 fd2_wait_for_input_dialog_with_blink | 修改 | 新增 |
| 由呼叫者收起面板並釋放緩衝區 | src src/dialog/dialog.c:1179-1193 fd2_close_intro_dialog_with_slide_out；ghidra 0x2D31B-0x2D391 fd2_close_intro_dialog_with_slide_out | 修改 | 新增 |
| 換過 slot 後滑出時反白跳回開啟時的那一列 | ghidra 0x305F0-0x305FD, 0x306BD-0x30705 fd2_save_slot_selector_ui；ghidra 0x2D32D-0x2D34C fd2_close_intro_dialog_with_slide_out | 修改 | 新增；移動游標只畫到 0xA0000，滑出讀的是開啟時組好的影像 |

## L104-112 6:103f84eab93c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場上每個單位複製到名單中 char_id 相同的那一筆 | ghidra 0x11519-0x11576 fd2_save_runtime_char_to_template；src src/save/save.c:41-60 fd2_save_runtime_char_to_template | 修改 | 原來只提到「章末角色狀態回存」，補上內容 |
| 第 1 到 29 章的結束函式都會執行；第 27 章只有接第 28 章時 | run 查 0x11506 的呼叫者，24 處分屬第 1-5、7、10-21、23-27、29 章；ghidra 0x232E3 fd2_chapter_06_end；ghidra 0x235B7 fd2_chapter_08_end；ghidra 0x235F4 fd2_chapter_09_end；ghidra 0x24613 fd2_chapter_22_end；ghidra 0x25487 fd2_chapter_28_end；src src/field/chend2.c:896-961 fd2_chapter_27_end；src src/field/chend2.c:1192 fd2_chapter_30_end | 修改 | 新增；第 6、8、9、22、28 章以 JMP 共用別章的結尾 |
| 清除六種狀態、旗標只留陣亡、HP 與 MP 補滿、重算屬性 | ghidra 0x1157E-0x115AC fd2_save_runtime_char_to_template；src src/save/save.c:60-67 fd2_save_runtime_char_to_template | 修改 | 新增 |
| 索爾陣亡時他的資料不變 | ghidra 0x11561-0x11570 fd2_save_runtime_char_to_template | 修改 | 新增 |

## L116-130 13:a394a5da9952

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 處 fopen，分屬 6 個函式 | data FD2.LE+0x4D563；data FD2.LE+0x4D7CD；run 搜尋 FD2.LE 中的 FD2.SAV 字串得 9 處，逐一查 9 個位址的引用，各只有一處 | 修改 | 原來列的是檔名字串的位址；改列 fopen 呼叫的位址，讀者可以直接找到程式 |
| 0x1006F 讀戰場存檔 | ghidra 0x10065-0x1006F fd2_load_save_and_init_engine | 保留 | |
| 0x19E2F、0x19F95、0x1A0EA 的模式與用途 | ghidra 0x19E25-0x19E2F, 0x19F8B-0x19F95, 0x1A0E0-0x1A0EA fd2_field_menu_status_save_load_quit_dispatch | 保留 | |
| 0x1FD8B | ghidra 0x1FD81-0x1FD8B fd2_title_attract_and_main_menu | 保留 | |
| 0x25FC1 | ghidra 0x25FB7-0x25FC1 fd2_main_menu_dispatcher | 保留 | |
| 0x3003B、0x30123 | ghidra 0x30031-0x3003B, 0x30119-0x30123 fd2_save_current_state_to_slot | 保留 | |
| 0x3021C | ghidra 0x30212-0x3021C fd2_load_state_from_selected_slot | 保留 | |
| 兩處 wb 不檢查開檔結果 | ghidra 0x1A0EA-0x1A128 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30123-0x30161 fd2_save_current_state_to_slot | 修改 | 新增 |

## L132-132 1:3e28d9c83360

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| FD2.TMP 是地圖小圖快取的暫存檔，時機見 fd2_tmp.md | repo resource_info/fd2_tmp.md | 改成連結 | 原有一節只寫了出場群組進場與過場後讀回，漏了讀取戰場存檔也會寫；又把 0x53A61 說成快取區本身，其實是指向 malloc 區塊的指標（0x103C5、0x29143）。正本已寫對 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」一節（src 檔、對象與資源檔清單） | repo program_info/save.md | 刪除 | 原在開頭；與「主要 functions」重複，有用的部分併入「相關函式」 |
| 標題畫面函式「與結局動畫播放、main 退出條件直接耦合」 | src src/anim/aniend.c:60-326 fd2_title_attract_and_main_menu | 刪除 | 原在函式表之後；函式只傳回選中的選項，沒有播放結局，也不決定程式是否結束 |
| 加密與 checksum 用途是防作弊、不是密碼學安全 | ghidra 0x4DBB9-0x4DBFB | 刪除 | 原在「加密與 checksum」；作者的用意無從證實，演算法本身在 save_format.md 已說明 |
| `data_fd2_map_sprite_cache` @ 0x53A61 是 0x32A00-byte 快取區 | ghidra 0x103C5 fd2_load_save_and_init_engine；ghidra 0x29136-0x29143 fd2_restore_map_sprite_cache_from_tmp | 刪除 | 原在「驗證對象」；它是指標，內容由 malloc 配置 |
