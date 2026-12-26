# program_info/overview.md

判斷者：agent
commit：a024ac956

## L3-4 2:cfcbc52bdb5a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 32 位元 DOS 程式，靠 DOS/4GW 在保護模式執行 | data FD2.EXE+0x28b8；repo rebuild_info/link/le_layout.md；ghidra 0x3CA6C-0x3CAB3 _cstart_ | 保留 |  |
| 以 Watcom C/C++ 編譯 | data FD2.EXE+0x3d766；repo rebuild_info/original_compiler.md | 修改 | 原寫確定是 9.5a。9.5a 是由執行期程式庫的版本推論，遊戲程式本身分不出 9.5a～9.5c，改成不寫版本並連到編譯器的判定 |
| 畫面用 mode 13h | src src/life/main.c:122-123 main；ghidra 0x25D66-0x25D7B main | 保留 |  |
| 聲音由連結進執行檔的 AIL 播放 | src src/life/main.c:62-83 main；ghidra 0x379EE AIL_startup | 保留 |  |

## L6-7 2:b382b80d00e9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔的範圍；各系統見 _index.md | repo program_info/_index.md | 改成連結 | 原本有一張子系統對照表與跨系統事件機制的一段，內容與 _index.md 和各文件重複，部分函式還放錯文件（地圖小圖快取列在 dialog.md），改成連結 |
| 編譯器的判定見 original_compiler.md | repo rebuild_info/original_compiler.md | 改成連結 | 原本連到程式庫的識別紀錄，編譯器的判定現在有專門的文件 |

## L11-17 6:ab31c2e1fc65

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個區段的範圍 | ghidra 0x10000, 0x4EBD8, 0x50000, 0x556AF, 0x60000, 0x634D1；run Ghidra list_segments，列出 .object1 10000-4ebd8、.object2 50000-556af、.object3 60000-634d1 | 保留 |  |
| .object1 是全部的程式碼，遊戲與兩種程式庫都在其中 | ghidra 0x25BF4 main；ghidra 0x3C964 _cstart_；ghidra 0x379EE AIL_startup | 保留 |  |
| .object2 是字串、大部分全域變數與較小的表，最後 4 KB 是堆疊 | ghidra 0x51A4D；ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x5239B data_fd2_battle_job_crit_rate_table；ghidra 0x546B0 data_crt_program_stack_4kb | 修改 | 原寫「低位址是字串與表、高位址是執行時的變數」，實際上唯讀表與變數互相穿插；補上堆疊。開頭的 0x50000 是執行期程式庫的 4 bytes，細節在 le_layout.md |
| .object3 是主要資料表與少數全域變數 | ghidra 0x602AD data_fd2_battle_item_effect_table；ghidra 0x61DA1 data_fd2_battle_character_base_table；ghidra 0x627B8 data_fd2_shared_rng_seed | 修改 | 原寫只有遊戲資料表，其實也有亂數種子等全域變數 |

## L19-21 3:9597c115929f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 細部排列見 le_layout.md | repo rebuild_info/link/le_layout.md | 改成連結 | 原本列出部分變數，與 le_layout.md 重複 |
| 不能只看位址分辨函式的來源，判別方式見 pool_classification.md | repo rebuild_info/equivalence/pool_classification.md；ghidra 0x36CD0；ghidra 0x379EE AIL_startup | 改成連結 | 原本在本檔重述判別方法，而且同一件事寫了兩次 |
| 資料表見 table.md 與 assets/tables/ | repo program_info/table.md；repo assets/tables/_index.md | 改成連結 | 原本有兩份資料表清單，與這兩處重複；魔法傷害比例表是 fd2_calc_magic_damage 的區域陣列，不該列在全域資料表中 |

## L25-25 1:c8b922784435

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 進入點是 _cstart_，到 main 之前都是程式庫的程式 | ghidra 0x3C964 _cstart_；ghidra 0x45D9A __InitRtns；ghidra 0x45D4B __CMain | 保留 |  |

## L27-29 3:39f0509b4d5b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| _cstart_ 判斷 DOS extender 的種類 | ghidra 0x3C9FA-0x3CAB3 _cstart_ | 修改 | 刪掉各種 extender 的代號，讀者用不到 |
| 取得命令列與環境變數 | ghidra 0x3CAC1-0x3CB46 _cstart_ | 保留 |  |
| 把沒有初值的全域變數清成 0 | ghidra 0x3CB52-0x3CB6C | 保留 |  |
| __InitRtns 執行程式庫的初始化函式 | ghidra 0x45D9E-0x45DD6 __InitRtns；ghidra 0x539B0-0x539DF；run 讀 FD2.EXE 中 0x539B0 起的 8 筆，函式是 0x36CD0、0x3DC9F、0x45E20、0x3CBCC、0x460D5、0x46114、0x468F8、0x4CBFD，都是 CRT | 保留 |  |
| __CMain 呼叫 main，返回後以 exit 結束 | ghidra 0x45D7B-0x45D95 __CMain | 保留 |  |

## L31-31 1:977a98a3bd0a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| main 的位址與檔案 | src src/life/main.c:55 main；ghidra 0x25BF4 main | 保留 |  |

## L33-45 11:9bf04ed1a4c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 啟動 AIL、安裝音樂與音效驅動程式，細節見 audio.md | src src/life/main.c:62-83 main；repo program_info/audio.md | 改成連結 | 原本列出 handle 的細節，audio.md 已有 |
| 載入 FDOTHER.DAT 第 0x1F 與 1～6 筆、FDTXT.DAT 第 0 筆，全程使用 | src src/life/main.c:85-116 main；ghidra 0x25C63-0x25D2E main；repo resource_info/fdother.md；repo resource_info/fdtxt.md | 改成連結 | 原本列出各筆的內容，而且有誤（第 3 筆是調色盤的對照表、不是圖磚動畫；第 6 筆是特效的圖、不是頭像）。改成連結 |
| 三塊記憶體的指標、大小與用途 | src src/life/main.c:118-120 main；ghidra 0x25D33-0x25D61 main；ghidra 0x53AD5 data_fd2_chapter_event_state_ptr；ghidra 0x53A49 data_fd2_graphics_work_area_ptr；ghidra 0x53BF7 data_fd2_shared_menu_party_roster_buffer_ptr | 修改 | 原寫「踩格事件已觸發旗標」「大型遊戲狀態緩衝區」；前者也存計數與其他章節狀態，後者是合成畫面的工作區 |
| 隊伍名單 32 筆 | src src/include/common.h:40；ghidra 0x25D54 main | 保留 |  |
| 切換到 mode 13h | src src/life/main.c:122-123 main | 保留 |  |
| 推進亂數產生器，見 battle.md | repo program_info/battle.md；src src/life/main.c:125-134 main | 改成連結 | 原本另有一節說明，與 battle.md 重複 |

## L49-58 7:c94cafbbad55

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 外層播放標題音樂並呼叫 fd2_main_menu_dispatcher | src src/life/main.c:139-141 main；ghidra 0x25DB1-0x25DBD main | 保留 |  |
| 各選項見 save.md | repo program_info/save.md；src src/life/main.c:217-340 fd2_main_menu_dispatcher | 改成連結 | 原寫 CONTINUE 讀 slot、「其他」是 LOAD，兩者寫反了：LOAD 讀 slot，CONTINUE 讀戰場存檔 |
| 取消 slot 選擇時重新執行外層 | src src/life/main.c:174-178 main；ghidra 0x25E88-0x25E91 main | 修改 | 原本沒寫 |
| 內層反覆呼叫 fd2_game_main_loop，每次返回後檢查結束碼 | src src/life/main.c:143-171 main；ghidra 0x25DCE-0x25E76 main；ghidra 0x53ECC data_fd2_battle_end_code | 保留 |  |
| 戰敗回到外層，繼續戰鬥或過關後留在內層 | src src/life/main.c:145-170 main；ghidra 0x25DDE-0x25E57 main | 保留 |  |
| 結束碼的值與處理、回合的進行 | repo program_info/field.md | 改成連結 | 正本是 field.md；原本在這裡重述三個值的處理 |
| 戰鬥中的操作 | repo program_info/ui_menu.md | 改成連結 | 原本寫每次呼叫處理一個畫格；主迴圈每次處理的是一個按鍵 |
| 選擇離開時兩層都結束，關閉 AIL、切回 mode 3、返回 | src src/life/main.c:160-182 main；src src/ui_menu/menu.c:255-263 fd2_game_main_loop；src src/ui_menu/chintro.c:348-356 fd2_run_town_tavern_menu；ghidra 0x25E7C-0x25EB6 main | 保留 |  |

## L62-67 5:036adc8c80a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個單位 0x50 bytes，定義在 common.h | src src/include/common.h:664-700；ghidra 0x10C6F-0x10C7F fd2_init_runtime_char_for_battle | 保留 |  |
| 戰場陣列的指標、筆數與容量 96 | ghidra 0x53A45 data_fd2_battle_runtime_char_array_ptr；ghidra 0x53BEB data_fd2_battle_runtime_char_count；src src/rsrc/rsrc.c:393-394 fd2_load_chapter_battle_data；src src/include/common.h:39 | 修改 | 補上容量 |
| 名單的指標、筆數與容量 32 | ghidra 0x53BF7 data_fd2_shared_menu_party_roster_buffer_ptr；ghidra 0x53BFB data_fd2_shared_menu_party_member_count；src src/include/common.h:40 | 修改 | 原本只提戰場陣列，隊伍名單也是同一種紀錄 |

## L69-74 6:a05c50b512b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 筆數包含三方與陣亡的單位 | src src/rsrc/rsrc.c:385-386 fd2_load_chapter_battle_data；src src/battle/btl_init.c:257 fd2_init_runtime_char_for_battle；src src/battle/btl_turn.c:81-89 fd2_tick_status_effects_and_show_messages | 修改 | 補上說明，0x53BEB 不是我方人數 |
| 最前面 0x53BE7 筆是我方，從名單複製；空的格子清 0 並標記陣亡 | ghidra 0x53BE7 data_fd2_battle_party_slot_count；src src/rsrc/rsrc.c:422-447 fd2_load_chapter_battle_data；ghidra 0x10B06-0x10B13 fd2_load_chapter_battle_data | 修改 | 原本沒寫 |
| 加入新的一筆不檢查容量 | src src/battle/btl_init.c:256-257 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:352-353 fd2_init_runtime_char_from_base_growth；ghidra 0x1100B fd2_init_runtime_char_for_battle；ghidra 0x1144C fd2_init_runtime_char_from_base_growth | 修改 | 原本沒寫 |
| 結果依 char_id 寫回名單 | src src/save/save.c:41-69 fd2_save_runtime_char_to_template；ghidra 0x11506 fd2_save_runtime_char_to_template | 修改 | 原本沒寫 |
| 城鎮設施與出戰編成時指標指向名單，離開後設成 0 | src src/field/chtrans.c:399-402 fd2_chapter_transition_menu；src src/field/chtrans.c:603-606,620-621,669 fd2_enter_town_facility；ghidra 0x2CCCC-0x2CCDB fd2_chapter_transition_menu；ghidra 0x2D161-0x2D170, 0x2D190-0x2D195, 0x2D30A fd2_enter_town_facility | 修改 | 離開後設成 0 原本寫在 town_menu.md 與 util.md，收到這裡 |

## L76-112 37:cb729569a5f6

commit：df27f573e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 全部欄位的位移、長度與順序 | src src/include/common.h:664-700；ghidra /fd2/common/runtime_char | 修改 | 原本的欄位名是舊名，還把狀態、AI 參數、移動力等切成 block 陣列；依現在的定義重寫 |
| 座標、快取編號 | src src/battle/btl_init.c:202-204 fd2_init_runtime_char_for_battle；src src/gfx/rndscene.c:288-342 fd2_paint_char_sprite_at_world_pos | 保留 |  |
| 面向 0～3 是下、左、上、右 | src src/include/common.h:44-50；src src/gfx/rndscene.c:305-313 fd2_paint_char_sprite_at_world_pos | 修改 | 原本只寫 0 是下 |
| walk_phase 從 1 起算，0 是站著 | src src/anim/aniwalk.c:107-142 fd2_walk_step_down；src src/gfx/rndscene.c:317-327 fd2_paint_char_sprite_at_world_pos | 保留 |  |
| flags 三個位元；0x04 只有檢查 | src src/include/common.h:72-76；src src/battle/btl_ai.c:676 fd2_enemy_turn_action_dispatcher；src src/battle/btl_turn.c:208 fd2_mark_char_acted_this_turn；ghidra 0x11832, 0x170E4, 0x13ACA；run 搜尋 src/ 對 runtime_char.flags 的寫入，沒有一處設 0x04 | 修改 | 補上沒有程式設定 0x04 |
| team 三種值 | src src/include/common.h:79-83；src src/rsrc/rsrc.c:439 fd2_load_chapter_battle_data | 保留 |  |
| form_id 是目前形態，用來選頭像、小圖、成長資料與等級上限 | src src/battle/btl_turn.c:1127-1150 fd2_process_xp_and_level_up_for_char；src src/rsrc/rsrc.c:435-436 fd2_load_chapter_battle_data；ghidra 0x3157A | 修改 | 原寫只是頭像的編號；它是轉職時會改變的形態編號 |
| char_id 轉職時不變，用來顯示名稱與找角色 | src src/gfx/rndstat.c:232-234 fd2_render_full_char_stat_panel；src src/battle/btl_turn.c:179-186 fd2_find_char_by_id_or_template；ghidra 0x31573-0x3157A | 修改 | 原寫的編號範圍與「值 0 觸發夾擊加成」等用途已刪 |
| +0x09 出場時寫 0，找不到武器時會被當成道具編號讀出 | src src/battle/battle.c:788-799 fd2_get_inventory_slot_item_id；src src/battle/battle.c:1250-1271 fd2_find_equipped_item_by_kind；ghidra 0x10F02, 0x11349；repo program_info/battle.md | 修改 | 原寫完全沒有讀取；以 −1 當格號時會讀到它 |
| 背包 8 格與兩個旗標 | src src/include/common.h:646-649；src src/battle/btl_init.c:213-232 fd2_init_runtime_char_for_battle；ghidra 0x1B7A7-0x1B7B9 fd2_recalculate_combat_stats | 保留 |  |
| 法術的位元排列 | src src/spell/spellsel.c:86-99 fd2_grant_spell_to_char | 修改 | 補上位元的順序 |
| +0x1F 是種族 | src src/battle/btl_init.c:180,194 fd2_init_runtime_char_for_battle；src src/gfx/rndstat.c:235-236 fd2_render_full_char_stat_panel；ghidra 0x10DD8, 0x10E7E | 修改 | 原寫是 boss／NPC 種類的旗標；它是種族編號 |
| job_id、level；轉職後等級是 1 | src src/battle/btl_init.c:181,195,238 fd2_init_runtime_char_for_battle；src src/ui_menu/promote.c:362 fd2_execute_class_promotion_with_dialog | 保留 |  |
| 六種狀態的剩餘回合數與順序 | src src/include/common.h:359-367；src src/battle/btl_turn.c:83-103 fd2_tick_status_effects_and_show_messages；ghidra 0x1A97A-0x1A9A8 fd2_tick_status_effects_and_show_messages；ghidra 0x10F6B-0x10F77 fd2_init_runtime_char_for_battle | 修改 | 原本分成三段，寫成增益旗標、「狀態 A」與麻痹、沉默；它是一個 6 格的回合數陣列，名稱是麻痺與封咒 |
| +0x28 九個 byte 沒有用到 | src src/include/common.h:681；run 搜尋 src/ 中的 reserved_28，只有定義 | 保留 |  |
| drop 的組成與種類 | src src/include/common.h:379-385,655-658；src src/battle/btl_turn.c:904-990 fd2_process_battle_drop_entries；ghidra 0x10FA8-0x10FB2 fd2_init_runtime_char_for_battle；repo program_info/battle.md | 修改 | 原名 bPickup_kind，沒寫種類的意義；它是陣亡時留下的東西 |
| ai_class 的低 4 位元與兩個旗標 | src src/include/common.h:387-406；src src/battle/btl_ai.c:680 fd2_enemy_turn_action_dispatcher；src src/battle/btl_aisc.c:93 fd2_score_spell_candidate；repo program_info/battle.md | 修改 | 原寫位元 0 是回復加倍的旗標；它是類別編號的一部分。0x80 也不是「高價值目標」，只影響回復道具的評分 |
| ai_param1、ai_param2 的用途 | src src/battle/btl_ai.c:681-803 fd2_enemy_turn_action_dispatcher | 修改 | 原寫「移動參數」與「AI 目標位置」；依類別是角色編號或目的地 |
| base_ap、base_dp、base_dx 不含裝備與狀態，有正負號 | ghidra 0x1B776-0x1B786 fd2_recalculate_combat_stats；src src/battle/battle.c:924-926 fd2_recalculate_combat_stats | 保留 |  |
| 移動力，有些職業轉職時增加 | src src/battle/btl_init.c:185,198 fd2_init_runtime_char_for_battle；src src/ui_menu/promote.c:348-358 fd2_execute_class_promotion_with_dialog | 保留 |  |
| 經驗值滿 100 升一級，剩下的留到之後；我方新加入時 0、其他 0xFF | src src/battle/btl_init.c:245-249 fd2_init_runtime_char_for_battle；src src/battle/btl_init.c:345 fd2_init_runtime_char_from_base_growth；src src/rsrc/rsrc.c:429 fd2_load_chapter_battle_data；src src/battle/btl_turn.c:1156-1211 fd2_process_xp_and_level_up_for_char；ghidra 0x10FD2-0x10FDD fd2_init_runtime_char_for_battle | 修改 | 原寫我方初值是 0；隊伍名單中的角色進入戰場時整筆複製，會保留上一場剩下的經驗值 |
| +0x3D 是類別 5 的寶物編號 | src src/battle/btl_ai.c:683,734-746 fd2_enemy_turn_action_dispatcher；src src/battle/btl_init.c:244 fd2_init_runtime_char_for_battle | 修改 | 原寫 AI 的目標角色編號；它是要去拿的寶物的格事件編號 |
| HP、MP 四欄 | src src/battle/btl_init.c:251-254 fd2_init_runtime_char_for_battle | 保留 |  |
| ap、dp、hit、evade 的組成 | src src/battle/battle.c:924-957 fd2_recalculate_combat_stats；ghidra 0x1B78E-0x1B838 fd2_recalculate_combat_stats | 修改 | 原本把 +0x4C 叫做 DX；它是命中，另外補上速度提升加 15 |
| 0x04 不能行動的旗標見 C055 | repo cut_content/units.md | 改成連結 | 新增的連結 |
| `reserved_09` 沒有自己的用途，見 C093 | repo cut_content/units.md | 改成連結 | 新增的連結 |
| `reserved_28` 見 C104 | repo cut_content/units.md | 改成連結 | 新增的連結 |

## L114-115 2:1bcd5036dc93

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個計算函式，名單的不計狀態 | src src/battle/battle.c:863-883 fd2_recompute_runtime_char_total_stats；src src/battle/battle.c:919-953 fd2_recalculate_combat_stats；ghidra 0x1145A fd2_recompute_runtime_char_total_stats；ghidra 0x1B750 fd2_recalculate_combat_stats | 修改 | 原本沒寫名單用的函式 |
| 出場時的來源見 battle.md | repo program_info/battle.md | 改成連結 | 原本在各欄註記初值來源，改成連結 |

## L117-117 1:2e8ba4e76d86

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0xFF 超過 100，被加上經驗值就會立刻升級 | src src/battle/btl_turn.c:1147-1199 fd2_process_xp_and_level_up_for_char；ghidra 0x10FDD fd2_init_runtime_char_for_battle | 修改 | 原本沒寫這個後果 |
| 原版的 bug 見 known_bugs.md | repo program_info/known_bugs.md | 改成連結 | 新增的連結，完整說明在 known_bugs.md |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」一節的 src 與位址清單 | repo program_info/overview.md | 刪除 | 原在開頭；仍有用的位址已寫進正文，其餘在各文件 |
| 遊戲沒有獨立的 battle_loop 函式 | repo program_info/battle.md | 刪除 | 原在「啟動與主迴圈」；battle.md「戰鬥的進行方式」已說明 |
| 勝敗的一般判定與各章的覆寫 | repo program_info/field.md | 刪除 | 原在「啟動與主迴圈」；正本在 field.md「勝敗判定」 |
| 子系統對照表 | repo program_info/_index.md | 刪除 | 原在「遊戲子系統概觀」；與 _index.md 重複，anim、dialog 等列的描述也過時 |
| AI 有 12 種類別，類別 11 是「智者」 | repo program_info/battle.md；src src/battle/btl_ai.c:783-792 fd2_enemy_turn_action_dispatcher | 刪除 | 原在「關鍵遊戲機制」；類別 11 先法術再物理，沒有「智者」的依據。正本在 battle.md |
| 擊倒目標的分數：物理與道具 18、法術 24 | repo program_info/battle.md | 刪除 | 原在「關鍵遊戲機制」；評分的正本在 battle.md |
| 待機回復 20% 是重型敵人「拖不死」的根源 | src src/battle/btl_aitg.c:423 fd2_ai_pass_turn_with_heal；repo program_info/battle.md | 刪除 | 原在「關鍵遊戲機制」；沒有依據，也漏了中毒與麻痺時不回復 |
| 敵方回合分兩輪 | repo program_info/battle.md | 刪除 | 原在「關鍵遊戲機制」；正本在 battle.md，「戰術設計」的說法沒有依據 |
| 友軍的對話頭像左右相反 | src src/dialog/dialog.c:205-222 fd2_display_dialog_scene；ghidra 0x1657E；repo program_info/dialog.md | 刪除 | 原在「關鍵遊戲機制」；頭像是否左右相反只看它在畫面上方或下方，不分敵我 |
| AIL 混音的 20-bit pitch state | ghidra 0x538B4 data_ail_mix_pitch_low | 刪除 | 原在「關鍵遊戲機制」；這是廠商程式庫的內部變數，與遊戲的架構無關，連結的 audio.md 也沒有這項內容 |
| 存檔的加擾與 checksum | repo resource_info/save_format.md | 刪除 | 原在「關鍵遊戲機制」；正本在 save_format.md |
