# resource_info/save_format.md

判斷者：agent
commit：3b55d2678

## L3-6 3:91f0d6790dcb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案固定 22987 bytes（0x59CB，SAVE_FILE_SIZE） | src src/include/save.h:14-17；ghidra 0x1A116-0x1A11F fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x3014F-0x30158 fd2_save_current_state_to_slot；run 讀 fd2_game_files/FD2.SAV 與 tests/saves/ 的 38 個存檔，大小都是 0x59CB | 修改 | 加註常數名 |
| 每次讀寫都是整個檔案 | ghidra 0x10079-0x10082 fd2_load_save_and_init_engine；ghidra 0x19FA3-0x19FAC fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1FDB0-0x1FDB9 fd2_title_attract_and_main_menu；ghidra 0x25FCF-0x25FD8 fd2_main_menu_dispatcher；ghidra 0x30049-0x30052 fd2_save_current_state_to_slot；ghidra 0x3022A-0x30233 fd2_load_state_from_selected_slot | 修改 | 原來沒有寫，補上 |
| 磁碟上的內容經過加擾，要先還原才能讀欄位 | ghidra 0x1A108-0x1A11F fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30141-0x30158 fd2_save_current_state_to_slot；data FD2.SAV+0x0-0x59CA | 保留 | |
| 分兩個獨立區段 | src src/include/save.h:29-32,113-127 | 保留 | |

## L8-11 4:ce193de6927a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前段是戰場存檔，只有一份，由戰場選單的存檔寫入 | ghidra 0x19FE9-0x1A0DD fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:303-339 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原來稱「CONTINUE／遊戲中存檔用的 live-state 區」，改用看得懂的中文名稱 |
| 戰場存檔由 fd2_load_save_and_init_engine 讀回，標題選單第 3 個選項與戰場選單的讀檔會呼叫它 | ghidra 0x26124-0x26130 fd2_main_menu_dispatcher；ghidra 0x1A251 fd2_field_menu_status_save_load_quit_dispatch；src src/life/main.c:331-338 fd2_main_menu_dispatcher；src src/include/anim.h:398-402 | 修改 | 原來稱它是「還原整個引擎狀態的路徑」，沒有寫從哪裡呼叫 |
| slot 由 fd2_save_current_state_to_slot 寫入，城鎮酒店的存檔與沒有城鎮的章節在戰前的詢問會呼叫它 | ghidra 0x2CCB4 fd2_chapter_transition_menu；ghidra 0x2FD92 fd2_run_town_tavern_menu；src src/field/chtrans.c:371-394 fd2_chapter_transition_menu；src src/ui_menu/chintro.c:333-338 fd2_run_town_tavern_menu | 修改 | 原來只寫「章節選單的 4-slot 存檔」，沒有這個選單；實際有兩處呼叫 |
| slot 由標題選單第 2 個選項與城鎮酒店的讀檔讀回 | ghidra 0x25F3F-0x26098 fd2_main_menu_dispatcher；ghidra 0x302F9-0x30347 fd2_load_state_from_selected_slot；src src/ui_menu/chintro.c:337-338 fd2_run_town_tavern_menu | 修改 | 原來漏了標題選單這一條，只寫 fd2_load_state_from_selected_slot |

## L13-16 3:d14f1dfb557d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫入前先讀入並還原舊檔，只覆寫自己的那一段 | ghidra 0x19F8B-0x1A0DD fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x30031-0x30116 fd2_save_current_state_to_slot | 修改 | 原來沒有寫，讀者看不出另一段是否會被清掉，補上 |
| 沒有檔案時存 slot 會把整個緩衝區填 0xFF，戰場存檔也因此是「沒有」 | ghidra 0x30073-0x3007E fd2_save_current_state_to_slot；ghidra 0x1FDFC-0x1FE05 fd2_title_attract_and_main_menu；ghidra 0x30495-0x304C0 fd2_render_save_slot_grid | 修改 | 原來沒有寫，補上 |
| 沒有檔案時存戰場只設 4 個 slot 的章節 byte，其他沒寫到的位置是殘留內容 | ghidra 0x19F7A-0x19FA1, 0x19FCD-0x19FE2 fd2_field_menu_status_save_load_quit_dispatch；src src/ui_menu/menufld.c:289-301 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原來沒有寫，補上 |

## L20-34 13:f619e2451e84

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 戰場存檔 0x312B bytes，之後是 4 個 0xA28 bytes 的 slot，起點 0x312B、0x3B53、0x457B、0x4FA3 | src src/include/save.h:29-37,66,127；ghidra 0x300AA-0x300C6 fd2_save_current_state_to_slot；ghidra 0x19FCD-0x19FE2 fd2_field_menu_status_save_load_quit_dispatch；ghidra /fd2/save/save_battle_state；ghidra /fd2/save/save_slot_record；data FD2.SAV+0x312B-0x59CA | 保留 | |
| checksum 是 +0x59C7 的 u32，檔案的最後 4 bytes | ghidra 0x3013B fd2_save_current_state_to_slot；ghidra 0x1A102 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x100B5 fd2_load_save_and_init_engine；data FD2.SAV+0x59C7-0x59CA | 修改 | 加註常數名；原來引用 save.c 的行號，行號已過時，刪去 |
| 0x312B + 4 × 0xA28 = 0x59CB，checksum 落在 slot 3 的 +0xA24..+0xA27 | src src/include/save.h:14-17,29-37；run 0x312B + 3 × 0xA28 + 0xA24 = 0x59C7 | 保留 | |
| struct 與常數定義在 src/include/save.h | src src/include/save.h:14-127 | 修改 | 原來沒有寫 struct 名稱，補上 |

## L38-64 26:5144495b0579

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| struct 是 save_battle_state 與 save_battle_scalars | src src/include/save.h:74-127；ghidra /fd2/save/save_battle_state | 修改 | 原來沒有 struct 名與欄位名，補上 |
| battle_setup、roster、battle_chars、chapter_event_state 四段的位移、大小與來源 | ghidra 0x19FE9-0x1A04C fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1010F-0x10121, 0x101C3-0x101CF, 0x102F3-0x10328 fd2_load_save_and_init_engine | 保留 | |
| roster 是 32 筆、battle_chars 是 96 筆，每筆 0x50 bytes 的 runtime_char | src src/include/common.h:35-41；src src/include/save.h:113-120；ghidra 0x102B6 fd2_load_save_and_init_engine | 保留 | |
| +0x30C3 到 +0x30CC 各一個 byte 的來源 | ghidra 0x1A054-0x1A0B0 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x10143-0x10147, 0x10296-0x1029A, 0x103DC-0x1041E fd2_load_save_and_init_engine | 保留 | |
| +0x30CD 金錢 4 bytes，有號 | ghidra 0x1A0B3-0x1A0B9 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x10423-0x10426 fd2_load_save_and_init_engine；ghidra 0x53BF3 data_fd2_shared_party_total_gold；src src/include/save.h:85 | 修改 | 原來寫 u32，全域與欄位都是有號整數 |
| +0x30D1 遊戲速度、+0x30D2 地形資訊、+0x30D3 音樂、+0x30D4 音效 | ghidra 0x1A0BC-0x1A0DD fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1042B-0x10446 fd2_load_save_and_init_engine | 保留 | |
| +0x30D5 起 0x56 bytes 沒有程式單獨讀寫 | ghidra 0x19FE9-0x1A0DD fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x1010F-0x10446 fd2_load_save_and_init_engine | 保留 | |

## L66-69 4:7c5b1d17bb0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| battle_chars 只存取前 runtime_char_count 筆，其餘是舊檔的內容 | ghidra 0x1A017-0x1A035, 0x19FA3-0x19FBA fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x102F3-0x10311 fd2_load_save_and_init_engine | 修改 | 補上其餘位置的內容從哪裡來 |
| runtime_char_count 是戰場角色陣列的筆數，不是隊伍人數 | src src/battle/btl_init.c:256-257 fd2_init_runtime_char_for_battle；src src/rsrc/rsrc.c:385-386；ghidra 0x1100B fd2_init_runtime_char_for_battle | 修改 | 原來沒有說明，兩個人數容易混淆，補上 |
| chapter_id 是 0xFF 時沒有戰場存檔，標題選單不出現第 3 個選項 | ghidra 0x1FDD8, 0x1FDF4-0x1FE07 fd2_title_attract_and_main_menu；src src/anim/aniend.c:252-267 fd2_title_attract_and_main_menu | 修改 | 原來沒有寫，補上 |
| 地圖不在存檔裡，讀檔時從 FDFIELD.DAT 重新載入 | ghidra 0x101FB-0x1021C fd2_load_save_and_init_engine；src src/life/main.c:443-447 fd2_load_save_and_init_engine | 修改 | 原來只寫 roster「不是地圖／地形資料」，改成直接說明地圖從哪裡來 |

## L73-87 14:a95ae6eebe00

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| slot n 從 0x312B + n × 0xA28 開始，struct 是 save_slot_record | ghidra 0x300AA-0x300C6 fd2_save_current_state_to_slot；ghidra 0x3028E-0x302AB fd2_load_state_from_selected_slot；src src/include/save.h:45-66；ghidra /fd2/save/save_slot_record | 修改 | 補上 struct 名與欄位名；原來引用的 save.c 行號已過時，刪去 |
| roster 0xA00 bytes，與戰場存檔的 roster 同一種內容 | ghidra 0x300C8-0x300D4 fd2_save_current_state_to_slot；ghidra 0x302F9-0x30305 fd2_load_state_from_selected_slot；ghidra 0x19FFD-0x1A00F fd2_field_menu_status_save_load_quit_dispatch | 保留 | |
| +0xA00 到 +0xA09 各欄位的位移與來源 | ghidra 0x300DC-0x30116 fd2_save_current_state_to_slot；ghidra 0x3030D-0x30347 fd2_load_state_from_selected_slot；ghidra 0x2605E-0x26098 fd2_main_menu_dispatcher；data FD2.SAV+0x3B2B-0x3B34 | 保留 | |
| +0xA02 金錢有號 | ghidra 0x53BF3 data_fd2_shared_party_total_gold；src src/include/save.h:49 | 修改 | 原來寫 u32 |
| +0xA0A 起 0x1E bytes 沒有程式單獨讀寫 | ghidra 0x300C8-0x30116 fd2_save_current_state_to_slot；ghidra 0x302F9-0x30347 fd2_load_state_from_selected_slot；ghidra 0x2604A-0x26098 fd2_main_menu_dispatcher | 保留 | |

## L89-91 3:5ee887ea7387

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| chapter_id 是 0xFF（SAVE_SLOT_EMPTY）代表空的 slot | ghidra 0x302AD-0x302B9 fd2_load_state_from_selected_slot；ghidra 0x2609D-0x260A9 fd2_main_menu_dispatcher；src src/include/save.h:22-24 | 保留 | |
| 地形資訊與遊戲速度的順序和戰場存檔相反 | ghidra 0x300F9-0x30106 fd2_save_current_state_to_slot；ghidra 0x1A0BC-0x1A0CB fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原來兩張表都對，但沒有提醒順序不同，補上 |
| slot 3 尾端 4 bytes 是 checksum，每次存檔都改寫 | ghidra 0x1A102 fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x3013B fd2_save_current_state_to_slot | 保留 | |

## L95-106 9:5492e509e3fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整檔 XOR，狀態從 0xA5 起，每個 byte 先做 state = ROL16(state + 0x9014, 3) 再取低 8 bits | ghidra 0x4DBE5-0x4DBF6 fd2_save_crypt_buffer；run 照這個算法還原 fd2_game_files/FD2.SAV 與 tests/saves/ 的 38 個存檔，checksum 全部相符 | 修改 | 原來只寫「演算法見 program_info/save.md」，但那裡沒有寫出算法；沒有它就無法解讀檔案，所以寫在這裡 |
| 再做一次就還原，加擾與還原是同一個函式 | ghidra 0x4DBE5-0x4DBF6 fd2_save_crypt_buffer；run 對 39 個存檔還原後再加擾，與原檔逐 byte 相同 | 保留 | |
| checksum 是還原後 0x0000..0x59C6 每個無號 byte 的 32-bit 總和 | ghidra 0x4DBC3-0x4DBD2 fd2_save_compute_checksum；run 39 個存檔全部相符 | 保留 | |

## L108-114 6:89c049eb33c4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寫入的順序 | ghidra 0x1A0F4-0x1A11F fd2_field_menu_status_save_load_quit_dispatch；ghidra 0x3012D-0x30158 fd2_save_current_state_to_slot | 保留 | |
| 標題選單：checksum 不符時只有新遊戲一個選項 | ghidra 0x1F8A5, 0x1FDEC-0x1FE07 fd2_title_attract_and_main_menu；src src/anim/aniend.c:252-270 fd2_title_attract_and_main_menu | 修改 | 原來寫讀檔一律比對、不符就顯示錯誤對話框；標題選單不顯示訊息 |
| 讀戰場存檔：不符時顯示訊息，按鍵後仍繼續載入 | ghidra 0x100A7-0x1010A fd2_load_save_and_init_engine；data FDTXT.DAT[0]；src src/life/main.c:400-414 fd2_load_save_and_init_engine | 修改 | 原來只寫「顯示錯誤對話框」；訊息說放棄讀取，程式其實沒有中止 |
| 讀 slot：不比對 checksum | ghidra 0x25FB7-0x26098 fd2_main_menu_dispatcher；ghidra 0x30212-0x30347 fd2_load_state_from_selected_slot；run 查 0x4DBB9 的呼叫處，只有 0x100AD、0x1A0FA、0x1FDE4、0x30133 四處，不在這兩個函式裡 | 修改 | 原來寫讀檔一律比對 |
| 存讀檔的流程與開啟 FD2.SAV 的位置 | repo program_info/save.md | 改成連結 | 原來分兩處寫「見 program_info/save.md」並重述字串出現次數，合併成一個連結 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 加擾與 checksum 只是完整性檢查與防作弊，不是密碼學上的安全 | infer 程式裡看不出設計目的 | 刪除 | 原在開頭；用途是猜測，與檔案格式無關 |
| 每個位址都用 Ghidra 語意 global 名、兩端互相印證 | infer 只是描述核對方法，沒有格式內容 | 刪除 | 原在戰場存檔一節；是工作過程的說明 |
| 開啟檔案的字串有 9 處、對應 6 個函式 | repo program_info/save.md | 刪除 | 原在最後一節；正本在 program_info/save.md |
