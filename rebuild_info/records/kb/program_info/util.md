# program_info/util.md

判斷者：agent
commit：9f4ee1f41

## L3-5 3:8a14cd39874e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `misc.c` 是一組彼此無關的工具，`noop.c` 只有一條返回指令 | src src/util/misc.c:22-29 fd2_debug_print_ans_and_length；src src/util/misc.c:411-414 fd2_delay_400ms；src src/util/noop.c:35-37 fd2_noop_ret_pad | 保留 | |
| 尋路檔案的說明在 pathfind.md | repo program_info/pathfind.md | 保留 | |

## L7-18 12:bf163db90185

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除錯輸出函式的位址，沒有呼叫者 | ghidra 0x16F0B-0x16F54 fd2_debug_print_ans_and_length | 保留 | |
| 0x24B14 查戰場前 16 格有沒有人持有某道具 | ghidra 0x24B14-0x24B4C fd2_any_char_has_item | 保留 | |
| 0x24BDE 與 0x33499 都查隊伍名單中有沒有某角色 | ghidra 0x24BDE-0x24C1D fd2_find_template_char_by_id；ghidra 0x33499-0x334D8 fd2_check_party_has_char_id | 保留 | |
| 0x31DBE 查必帶角色是否被選中 | ghidra 0x31DBE-0x31E7F fd2_require_char_id_in_active_party | 修改 | 原寫「檢查現役隊伍」；編成畫面中這個指標指向隊伍名單，查的是剛選中的隊員 |
| 0x320CE 數已選人數 | ghidra 0x320CE-0x320FB fd2_count_selected_chars | 保留 | |
| 0x320FC 重排名單 | ghidra 0x320FC-0x321C7 fd2_reorder_party_by_selection | 保留 | |
| 0x321C8 把必帶角色移到第 1 格 | ghidra 0x321C8-0x3231A fd2_pin_required_char_to_party_slot1 | 保留 | |
| 0x353CC 固定等待 400 毫秒 | ghidra 0x353CC-0x353D9 fd2_delay_400ms | 保留 | |
| 0x4E915 只有一條 RET | ghidra 0x4E915 fd2_noop_ret_pad | 保留 | |

## L22-23 2:57729108ed02

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 印出 ` Ans = …,   Length = …` 後等一個按鍵 | src src/util/misc.c:26-28 fd2_debug_print_ans_and_length；ghidra 0x16F18-0x16F4C fd2_debug_print_ans_and_length；ghidra 0x5014F-0x5016C | 修改 | 補上實際印出的文字（字串在 0x5014F 與 0x50152） |
| 沒有呼叫者 | ghidra 0x16F0B fd2_debug_print_ans_and_length | 保留 | |
| 這個功能的條目見 C054 | repo cut_content/code.md | 改成連結 | 原寫「遊戲中不會執行」，改成連到條目 |

## L27-32 5:35dd7fa21d89

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 `char_id`（+0x08）辨認角色 | ghidra 0x24BFA-0x24C0A fd2_find_template_char_by_id；src src/include/common.h:35-41 | 保留 |  |
| 兩個陣列的指標、筆數、容量與欄位 | repo program_info/overview.md | 改成連結 | 正本是 overview.md；原本在這裡重述一次 |
| 編成畫面期間戰場陣列的指標指向隊伍名單 | ghidra 0x2CCCC-0x2CCDB fd2_chapter_transition_menu；ghidra 0x2D161-0x2D170 fd2_enter_town_facility；repo program_info/overview.md | 改成連結 | 原文把編成畫面讀到的陣列說成「現役戰鬥隊伍」；由誰切換、何時設回 0 的細節在 overview.md |
| 第 0 格固定是索爾，兩個重排函式不動它 | src src/field/chinit.c:156-159 fd2_chapter_01_init；ghidra 0x3210E, 0x321DF-0x321E4 | 修改 | 原寫「羅特/索爾」；主角的名字是索爾，羅特不是角色名 |

## L36-39 4:2826f551d97b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐一查第 0～15 格，有人持有回傳 1，否則 −1 | ghidra 0x24B24-0x24B45 fd2_any_char_has_item；ghidra 0x31860-0x318AC fd2_find_inventory_slot_with_item | 保留 | |
| 三個呼叫者都查天空之鑰 | ghidra 0x247BC-0x247C6 fd2_chapter_23_end；ghidra 0x25184-0x2518E fd2_chapter_27_end；ghidra 0x33B3D-0x33B47 fd2_chapter_27_init；src src/include/common.h:219 | 修改 | 原寫「如天空之鑰」，像是還查別的道具；三處都只查它 |
| 兩章的我方欄位是 16 格，沒有出戰的人不查 | data FDFIELD.DAT[67]+0x1；data FDFIELD.DAT[79]+0x1；ghidra 0x1B8C1 fd2_count_occupied_inventory_slots | 修改 | 新增；原文沒有說明鑰匙要在出戰的人身上 |

## L43-50 7:9f3904a83910

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式指令序列相同，掃描名單回傳 1 或 0，沒有副作用 | ghidra 0x24BDE-0x24C1D fd2_find_template_char_by_id；ghidra 0x33499-0x334D8 fd2_check_party_has_char_id | 修改 | 原寫「Watcom 把同一 body 展成兩個 translation unit」，沒有證據，刪去成因 |
| 第 23 章結尾問蜜蒂 | ghidra 0x24836-0x24840 fd2_chapter_23_end | 保留 | |
| 第 15 章開場與結尾問凱麗，選對話 | ghidra 0x334E9-0x334F7 fd2_chapter_15_init；ghidra 0x239C7-0x239D3 fd2_chapter_15_end | 保留 | |
| 第 17 章開場：蜜蒂不在隊伍時放出出場群組 1，也就是我方的蜜蒂 | ghidra 0x335B9-0x335CD fd2_chapter_17_init；data FDFIELD.DAT[49] | 修改 | 原文只說「對話分支」；開場決定的是她是否登場，群組 1 只有一筆，陣營 2、角色 0x12 |
| 第 17 章結尾、行動後判定 | ghidra 0x23B91-0x23B9D fd2_chapter_17_end；ghidra 0x20881-0x20891 fd2_chapter_17_post_action | 保留 | |
| 部隊總覽在第 17 章改顯示的失敗條件 | ghidra 0x1B5AC-0x1B5C3 fd2_render_party_status_overview_content | 修改 | 補上用途 |
| 編成畫面在第 17 章先問她在不在隊伍 | ghidra 0x31C40-0x31C59 fd2_run_recruitment_or_branch_screen | 修改 | 原寫「必帶角色 gate」，補上只有第 17 章 |

## L54-56 3:630e3f4dcbdc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個函式都由編成畫面與它的繪製函式使用 | ghidra 0x31A60, 0x31A74, 0x31CB9, 0x31CCA, 0x31D2A, 0x31D34 fd2_run_recruitment_or_branch_screen；ghidra 0x31ECA, 0x31ED3 fd2_render_recruitment_select_screen | 修改 | 原寫「招募/分歧畫面」；它是選出戰隊員的畫面 |
| 第 i 個 byte 對應名單第 i + 1 格，主角不列在畫面上 | ghidra 0x3214D-0x3215A fd2_reorder_party_by_selection；src src/gfx/rndmenu.c:998-1008 fd2_render_recruitment_select_screen | 保留 | |

## L58-70 13:f1c54506718e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 數前「人數 − 1」個 byte | ghidra 0x320E4-0x320F9 fd2_count_selected_chars | 修改 | 原寫「略過最後的哨兵 slot」；沒有哨兵，少的那一個是不列出的主角 |
| 顯示還要選幾人，選滿就結束選擇 | ghidra 0x31ED2-0x31EE5 fd2_render_recruitment_select_screen；ghidra 0x31A60-0x31A74 fd2_run_recruitment_or_branch_screen | 修改 | 原寫顯示「已選 N / 剩餘」；畫面顯示的是規定人數與剩餘人數 |
| 複製名單後掃描兩次，先選中、後其餘 | ghidra 0x3210E-0x321C2 fd2_reorder_party_by_selection | 保留 | |
| 檢查第 1～`max_chars` 格，是剛重排過的選中隊員 | ghidra 0x31DD9-0x31E01 fd2_require_char_id_in_active_party；ghidra 0x31A74, 0x31CCA fd2_run_recruitment_or_branch_screen | 修改 | 原寫查「現役戰鬥隊伍」而非名單；此時指標指向名單，差別只在查的範圍與有沒有提示 |
| 缺角時顯示 0x291 頁、頭像 0x4B、嵌入的角色名頁碼是編號加 1 | ghidra 0x31E0B-0x31E5E fd2_require_char_id_in_active_party；data FDTXT.DAT[0] | 修改 | 原寫把「per-char portrait slot」設成編號加 1；那是嵌入文字頁的編號，不是頭像。文字也不是「你需要[角色名]」 |
| 地圖指標設成 1 再設成 0 | ghidra 0x31E54, 0x31E68 fd2_require_char_id_in_active_party；src src/include/battle.h:176；src src/field/chtrans.c:348-351 fd2_chapter_transition_menu | 修改 | 原寫「拉起 tile-map 輸入 guard」，沒有說明意思 |
| 必帶角色移到第 1 格，其餘照順序排在後面，重載小圖快取 | ghidra 0x321E4-0x3231A fd2_pin_required_char_to_party_slot1 | 保留 | |
| 找不到時主角被複製到第 1 格、最後一人被擠出；呼叫者已先確認 | ghidra 0x321DB, 0x3223A-0x322A9 fd2_pin_required_char_to_party_slot1；ghidra 0x31CD4 fd2_run_recruitment_or_branch_screen | 修改 | 原寫「只有 0 或 1 個 match」，沒有說 0 個時的後果 |

## L72-84 11:07fc0e94eaf7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 我方依名單順序放進戰場陣列 | ghidra 0x10A6D-0x10B17 fd2_load_chapter_battle_data | 保留 | |
| 章節的勝敗判定以格號指定這些角色 | src src/field/chpost.c:475-480；src src/field/chpost.c:590-595 | 保留 | |
| 各章移到第 1 格的角色 | ghidra 0x31CDD-0x31D39 fd2_run_recruitment_or_branch_screen；src src/include/common.h:422-442 | 修改 | 原文只舉第 22、23、26、27、28 章為例，改成完整的表；「亞奇梅吉」改成名稱表正名「亞齊梅吉」 |
| 第 17、19 章只檢查不移動 | ghidra 0x31C57-0x31C88, 0x31CDD-0x31D3C fd2_run_recruitment_or_branch_screen | 修改 | 新增；原文沒有寫 |
| 城鎮章隊伍沒有超過 16 人時不開編成畫面，第 28 章起戰前沒有城鎮 | ghidra 0x2D13D-0x2D15F fd2_enter_town_facility；src src/table/chtab3.c:34-37 data_fd2_chapter_no_town_flag_table；ghidra 0x2CCCC-0x2CCE7 fd2_chapter_transition_menu | 修改 | 新增；原文把重排寫成每章都會發生 |

## L88-90 3:5665a753b930

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `delay` 是 CRT 的函式，0x375B2 只有一條 JMP | ghidra 0x375B2 delay；ghidra 0x3DCCD __delay；ext Watcom 9.5a 的 H/I86.H 第 204 行 | 保留 | |
| 各系統都直接呼叫 | src src/ui_menu/chintro.c:142 fd2_run_town_shop_menu；src src/dialog/dialog.c:392 fd2_play_dialog_open_animation；src src/battle/btl_turn.c:713 fd2_run_full_turn_cycle；src src/battle/btl_ai.c:327 fd2_execute_ai_offensive_spell | 保留 | |
| 以重複呼叫 INT 21h AH=2Ch 消耗時間 | ghidra 0x3DCD2-0x3DD02 __delay；ghidra 0x3DC9F-0x3DCC4 __delay_init | 修改 | 新增；原文沒有寫延遲怎麼算 |

## L92-100 7:93de0be07d08

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 白光過場以 JMP 進入 | ghidra 0x35893 fd2_cinematic_place_spawn_group_with_white_flash；src src/field/chevt2.c:281 fd2_cinematic_place_spawn_group_with_white_flash | 修改 | 原寫「呼叫」；原版是跳進來共用結尾 |
| 第 24 章事件直接接續進來，第 26 章事件先跳到 0x353C4 | ghidra 0x353C0-0x353C9 fd2_chapter_event_handler_36__ch24_reinforcement；ghidra 0x354F5-0x354F9 fd2_chapter_event_handler_39__ch26_reinforcement | 修改 | 原文漏了第 26 章 |
| 第 8、9 章事件跳到 0x353D1，毫秒數 100 與 200 | ghidra 0x34A07-0x34A09 fd2_chapter_event_handler_1b__ch8_reinforcement；ghidra 0x34BD8-0x34BDD fd2_chapter_event_handler_1f__ch9_reinforcement | 修改 | 新增；原文沒有寫 |
| 這四個函式在 src 寫成 delay | src src/field/chevt2.c:348 fd2_chapter_event_handler_36__ch24_reinforcement；src src/field/chevt2.c:465 fd2_chapter_event_handler_39__ch26_reinforcement；src src/field/chevt1.c:1188 fd2_chapter_event_handler_1b__ch8_reinforcement；src src/field/chevt1.c:1365 fd2_chapter_event_handler_1f__ch9_reinforcement | 修改 | 新增 |

## L104-107 4:ca2ae3f2a452

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一條 RET，沒有參照 | ghidra 0x4E915 fd2_noop_ret_pad | 保留 | |
| 前後是兩個手寫組語函式 | ghidra 0x4E8E1-0x4E914 fd2_dialog_sprite_blit_mirrored；ghidra 0x4E916 fd2_decode_dialog_pixel_byte | 保留 | |
| 0x4DB84 之後沒有函式帶堆疊探測 | run 列出 Ghidra 中 0x36CD7 的全部 541 個參照，最後一個在 0x360DD | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 消費端是 promote.c 與各章節 handler | src src/ui_menu/promote.c:716-831 fd2_run_recruitment_or_branch_screen | 刪除 | 原在「驗證對象」；各函式的段落已寫出呼叫者，不重複列 |
| portrait_id 在 +0x07 | src src/ui_menu/promote.c:783 fd2_run_recruitment_or_branch_screen | 刪除 | 原在名冊說明；欄位現名是 `form_id`，欄位表的正本是 overview.md |
| `delay(0x50)` 約 80 毫秒 | ghidra 0x3DCCD __delay | 刪除 | 原在「延遲包裝」；只是單位換算，沒有內容 |
| 交叉引用一節 | repo program_info/overview.md；repo program_info/town_menu.md；repo program_info/field.md | 刪除 | 連結已寫在內文；音效程式庫的記憶體函式在 ail.md，與本檔無關 |
