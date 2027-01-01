# chapters/chapter_06.md

判斷者：agent
commit：bb18ecae1

## L3-4 2:8ca04fe6a53e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 來找約拿，瑪琳的護衛艾迪．沙林斯被巡邏的士兵認出是通緝犯而開戰 | data FDTXT.DAT[6]+0x10-0x40D；ghidra 0x3315A-0x33164 fd2_chapter_06_init | 保留 | |
| 戰後貝克威說約拿兩天前已離開、約在亞克斯王國的王城碰面，大家一起前往 | data FDTXT.DAT[6]+0x722-0xC73；ghidra 0x232E1 fd2_chapter_06_end | 修改 | 原只寫「章末由貝克威帶路赴亞克斯王城」，補上前往的原因 |

## L8-12 4:fef02bb9f056

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 貝克威在結尾加入，沒有條件 | ghidra 0x232A0-0x232A7 fd2_chapter_06_end；src src/field/chend1.c:268-280 fd2_chapter_06_end | 保留 | |
| 加入時是等級 9，帶長弓、魔法皮甲與回復劑，取自出場紀錄 39 | data FDFIELD.DAT[16]+0x479-0x492；data FDTXT.DAT[0]；ghidra 0x11555-0x1157B fd2_save_runtime_char_to_template；repo assets/characters.md | 改成連結 | 原文沒有寫；結尾先加入名單再寫回戰場單位，所以名單中的是出場紀錄的值。14 名角色的全表在 characters.md |

## L16-17 2:e43fb7477757

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄在 FDFIELD.DAT 第 16 筆，共 40 筆 | data FDFIELD.DAT[16]+0x2 | 保留 | |
| 我方固定佔單位 0～7，群組 0 是單位 0x08～0x20 | data FDFIELD.DAT[16]+0x1；src src/rsrc/rsrc.c:381-386,422-452 fd2_load_chapter_battle_data；ghidra 0x10C69, 0x1100B fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫；隊員不足時空位也保留，所以編號固定 |
| AI 類別與單位數值 | repo program_info/battle.md；repo assets/enemies.md | 改成連結 | 原在表中寫 aggressive_physical、default_attacker，是舊的類別名稱 |

## L19-42 19:1a0fcf9894cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 40 筆紀錄的單位、等級、數量、AI 類別與群組 | data FDFIELD.DAT[16]+0x83-0x492 | 修改 | 原表以 enemy_data 編號列出，沒有出場群組，也漏了紀錄 39 的貝克威 |
| 單位名稱 | data FDTXT.DAT[0]；repo assets/proper_nouns.md:30-106 | 保留 | |
| 群組 0 在載入戰場時放 | src src/rsrc/rsrc.c:452 fd2_load_chapter_battle_data；ghidra 0x33155 fd2_chapter_06_init | 修改 | 原寫「含初始佈署與各回合援軍波次」，沒有說哪一批何時出場 |
| 群組 1、2、3 分別由事件 0x16、事件 0x17 與結尾放 | ghidra 0x34835-0x34837 fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x34890-0x34892 fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x232AA-0x232AC fd2_chapter_06_end | 修改 | 原文沒有寫 |

## L44-46 3:db290f0797f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄 0 的精英戰士是小隊長，單位 0x08；兩個事件看他是否活著，他倒下觸發另一個 | data FDFIELD.DAT[16]+0x83-0x9C；data FDTXT.DAT[6]；ghidra 0x347E3-0x347EF fd2_chapter_event_handler_15__ch6_dialog；ghidra 0x34823-0x3482F fd2_chapter_event_handler_16__ch6_reinforcement | 修改 | 原文沒有寫 |
| 紀錄 38 是史恩，演完就離場，不會交戰 | data FDFIELD.DAT[16]+0x45F-0x478；ghidra 0x34890-0x348EF fd2_chapter_event_handler_17__ch6_captain_defeat；data FDTXT.DAT[6]+0x670-0x721 | 修改 | 原把「士兵 LV5 ×1」與一般敵人並列 |
| 四名傭兵是瑪琳的護衛，其中一人是艾迪．沙林斯 | data FDTXT.DAT[6]+0x10-0x40D；repo rebuild_info/records/dialog_speakers/entry_06.tsv；data FDFIELD.DAT[16]+0x2A5-0x30C | 修改 | 原只寫「友軍 NPC」 |
| 對白以 0x46 指定，顯示第一個活著的傭兵，開場時是單位 0x1D | ghidra 0x12C89-0x12CAC fd2_find_char_by_id_or_template；data FDFIELD.DAT[16]+0x2A5 | 修改 | 原文沒有寫；我方 8 格加上紀錄 21，等於 0x1D |

## L50-66 14:597b56258fd3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 寶箱在 (19,13)，內容魔法水；埋藏在 (7,15)，內容紅寶石 | data FDFIELD.DAT[15]；data FDSHAP.DAT[11]；data FDFIELD.DAT[16]+0x53-0x58 | 修改 | 原寫「走上寶物格拾取」，沒有位置；寶物要調查才拿得到。(19,13) 的圖磚屬性是 0x20，(7,15) 是 0x40 |
| 兩個寶物由玩家調查後取得，依圖磚屬性分寶箱與埋藏 | src src/ui_menu/menufld.c:60-100 fd2_handle_tile_event_interaction | 保留 | |
| 紀錄 0、2、4、7、8 的掉落 | data FDFIELD.DAT[16]+0x83-0x16C | 修改 | 原漏了紀錄 0 的事件 0x17，也沒有寫是誰帶的 |
| 12 名突擊騎兵各掉一把短劍 | data FDFIELD.DAT[16]+0x327-0x45E；ghidra 0x1AC6C-0x1ACCC fd2_process_battle_drop_entries；ghidra 0x1B6F3-0x1B717 fd2_collect_pending_death_drops | 修改 | 原文漏列；種類 0、內容 0 會當成道具 0x00 發給我方 |
| 史恩與貝克威也填了短劍，但不會被打倒 | data FDFIELD.DAT[16]+0x45F-0x492；ghidra 0x348EF fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x32993 fd2_mark_char_as_dead；ghidra 0x232AC-0x232E3 fd2_chapter_06_end | 修改 | 原文沒有寫 |

## L70-74 4:eb9f064207cc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本章用第 4 筆，出戰前有城鎮 | ghidra 0x4E4BC-0x4E4CD fd2_get_chapter_town_metadata_entry；ghidra 0x526BE data_fd2_chapter_no_town_flag_table | 修改 | 原寫第 5 筆，那是第 7 章的商店 |
| 三家店的品項 | ghidra 0x6240C-0x62427 data_fd2_chapter_town_metadata_table；data FDTXT.DAT[0] | 修改 | 原列的是第 7 章的品項；0xC0 原寫「草藥」，名稱表是藥草 |
| 神秘商店要停在教會時按 Ctrl+F5 | ghidra 0x6240A-0x6240B data_fd2_chapter_town_metadata_table；repo assets/tables/chapter_town_metadata.md | 修改 | 原寫 Alt+F6，也沒有寫游標要停在哪裡；這一筆的值是 4 與 0x62 |

## L78-86 9:7dd005d44143

commit：400e9ba2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 勝敗條件只用一般判定 | ghidra 0x51B2D data_fd2_chapter_post_action_handler_table；ghidra 0x205B4 fd2_check_battle_end_default_handler；repo program_info/field.md | 改成連結 | 原只寫「失敗條件：索爾死亡」，在三處重複 |
| 開場的敵人不主動靠近，只在攻擊得到對手時行動 | data FDFIELD.DAT[16]+0x83-0x2A4；src src/battle/btl_ai.c:699-703 | 修改 | 原文把這些敵人寫成 aggressive_physical |
| 小隊長倒下後其餘敵人主動進攻 | ghidra 0x3484E-0x34854 fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x341C8-0x341D0 fd2_set_combat_aux_block_byte_d_low4_for_char_range | 修改 | 原文沒有寫 |
| 第 15 回合我方行動前打倒他，援軍就不出現，也拿不到短劍 | data FDFIELD.DAT[16]+0x9-0xB；ghidra 0x34823-0x34837 fd2_chapter_event_handler_16__ch6_reinforcement | 修改 | 原文沒有寫援軍的條件 |
| 小隊長死於中毒時事件 0x17 不執行 | ghidra 0x1B6ED-0x1B6F1 fd2_collect_pending_death_drops；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 貝克威有時不會走進場 | ghidra 0x62BE5-0x62BE9；ghidra 0x232C0-0x232C2 fd2_chapter_06_end；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 傭兵打倒敵人時掉落消失，攻擊可能讓敵人升級 | ghidra 0x1AC7B-0x1AC82 fd2_process_battle_drop_entries；ghidra 0x10FDD fd2_init_runtime_char_for_battle；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 哈諾沒有加入時，第 0、6 頁中他的台詞顯示索爾的頭像 | data FDTXT.DAT[6]+0xCC-0xCF；data FDTXT.DAT[6]+0xB24-0xB27；ghidra 0x12C77, 0x12CB2-0x12CE1 fd2_find_char_by_id_or_template；ghidra 0x161A7, 0x1628C fd2_display_dialog_scene；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；全章只有這兩處以哈諾的編號指定說話者 |

## L92-97 5:98c72f6ea241

commit：400e9ba2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式 0x3314B，30 bytes | ghidra 0x3314B-0x33164 fd2_chapter_06_init | 修改 | 原寫 79 bytes；函式本體是 0x3314B～0x33168 |
| 結尾函式 0x23296，82 bytes | ghidra 0x23296-0x232E3 fd2_chapter_06_end | 保留 | |
| 兩個函式最後跳進別章的函式 | ghidra 0x33164 fd2_chapter_06_init；ghidra 0x3344D fd2_chapter_12_init；ghidra 0x232E3 fd2_chapter_06_end；ghidra 0x231DF fd2_chapter_04_end | 修改 | 原文沒有寫 |

## L101-106 5:9118070e6e29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場的四個步驟，沒有過場走位 | ghidra 0x33155-0x33164 fd2_chapter_06_init；ghidra 0x3344D-0x33466 fd2_chapter_12_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；ghidra 0x33140-0x33142 fd2_chapter_05_init；src src/field/chinit.c:420-427 fd2_chapter_06_init | 修改 | 原寫三步，漏了隱藏游標 |
| 第 0 頁的內容 | data FDTXT.DAT[6]+0x10-0x40D | 保留 | |

## L110-116 7:521f61fb2db1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 結尾的步驟、順序與參數 | ghidra 0x232A0-0x232E3 fd2_chapter_06_end；ghidra 0x231DF-0x231F8 fd2_chapter_04_end；src src/field/chend1.c:268-278 fd2_chapter_06_end | 保留 | |
| 腳本 0x1B 讓單位 0x22 往上走 3 格 | ghidra 0x62844；ghidra 0x62BE5-0x62BE9 | 修改 | 原只寫腳本編號 |
| 放出史恩之後貝克威才會是單位 0x22 | data FDFIELD.DAT[16]+0x1；ghidra 0x34892 fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x232AC fd2_chapter_06_end；ghidra 0x1100B fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫；0x08～0x20 是群組 0，0x21 是史恩 |
| 貝克威先加入，所以出場紀錄也寫進名單 | ghidra 0x11555-0x1157B fd2_save_runtime_char_to_template | 修改 | 原文沒有寫 |

## L120-131 11:2780a930920e

commit：400e9ba2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 6 筆共 8 頁 | data FDTXT.DAT[6]+0x0-0xF | 保留 | |
| 第 0、6 頁由開場與結尾顯示；頁碼在 0x33464 與 0x232E1 傳入 | ghidra 0x33164 fd2_chapter_06_init；ghidra 0x33464-0x33466 fd2_chapter_12_init；ghidra 0x232E1-0x232E3 fd2_chapter_06_end | 修改 | 原表沒有寫位置 |
| 第 1～5 頁由四個事件顯示，各自的條件與傳入頁碼的位置 | ghidra 0x347D2-0x347D4 fd2_chapter_event_handler_14__ch6_dialog；ghidra 0x347EF-0x347F1, 0x34808 fd2_chapter_event_handler_15__ch6_dialog；ghidra 0x3482F-0x3483F fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x34873, 0x34883-0x3488A, 0x348C7 fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x3491D fd2_show_dialog_page_3 | 修改 | 原表只列第 0、6 頁 |
| 第 7 頁沒有任何地方顯示 | data FDFIELD.DAT[16]+0x3-0x492；ghidra 0x33164 fd2_chapter_06_init；ghidra 0x232E1 fd2_chapter_06_end；ghidra 0x3484E-0x348F7 fd2_chapter_event_handler_17__ch6_captain_defeat；repo cut_content/story.md | 改成連結 | 原文沒有寫；本章的出場紀錄沒有對話類的掉落，開場、結尾與四個事件都不顯示它 |

## L135-143 8:7f46eb9ca177

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個回合事件、一個擊倒事件，沒有踩格事件，寶物不是事件 | data FDFIELD.DAT[16]+0x3-0x82；data FDFIELD.DAT[16]+0x99-0x9B | 修改 | 原漏了擊倒小隊長的事件 0x17 |
| 回合 5、10、15，都在我方行動前 | data FDFIELD.DAT[16]+0x3-0xB | 保留 | |
| 編號與函式的對應 | ghidra 0x51BE1-0x51BF0 data_fd2_chapter_event_handler_table；src src/table/btltab.c:96-99 data_fd2_chapter_event_handler_table | 修改 | 原表只寫位址，沒有函式名稱與 0x17 |
| 事件 0x14 只顯示第 1 頁，小隊長已經倒下也照樣說話 | repo program_info/known_bugs.md；ghidra 0x347BB-0x347D4 fd2_chapter_event_handler_14__ch6_dialog；ghidra 0x3452F fd2_chapter_event_handler_09__ch3_reinforcement；data FDTXT.DAT[6]+0x40E-0x4BD | 改成連結 | 原寫 dialog_only，沒有說明內容；第 1 頁由單位 0x08 說話，成因寫在正本 |
| 事件 0x15、0x16 只在小隊長活著時執行 | ghidra 0x347E3-0x34818 fd2_chapter_event_handler_15__ch6_dialog；ghidra 0x34823-0x3483F fd2_chapter_event_handler_16__ch6_reinforcement；ghidra 0x3455B-0x34561 fd2_check_char_is_dead | 修改 | 原只寫 char_conditional |
| 群組 1 從 (11,23) 附近的空格出場，是我方開場的一帶 | data FDFIELD.DAT[17]+0x98-0xE5；data FDFIELD.DAT[17]+0xF2-0x121；ghidra 0x10CB7-0x10D4C fd2_init_runtime_char_for_battle | 修改 | 原文沒有寫 |
| 觸發的機制 | repo program_info/field.md | 改成連結 | 原在這一節解釋各欄位 |

## L145-154 9:3b24b97ab913

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 事件 0x17 的八個步驟、參數與回合數的條件 | ghidra 0x3484E-0x348F7 fd2_chapter_event_handler_17__ch6_captain_defeat；ghidra 0x35C18；src src/field/chevt1.c:994-1013 fd2_chapter_event_handler_17__ch6_captain_defeat | 修改 | 原文沒有這個事件 |
| 過場 0x19、0x1A 讓單位 0x21 往上、往下各走 5 格 | ghidra 0x6283C-0x62843；ghidra 0x62BDB-0x62BE4 | 修改 | 原文沒有寫 |
| 第 5 頁是小隊長要史恩通報邊境守衛隊 | data FDTXT.DAT[6]+0x670-0x721 | 修改 | 原文沒有寫 |

## L158-394 222:368f637db054

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_06.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_06.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章中最小級的開場函式，純戰鬥準備 | ghidra 0x3314B-0x33164 fd2_chapter_06_init；ghidra 0x3346B fd2_chapter_13_init | 刪除 | 原在「特殊機制」；第 13 章的更短，而且大小寫錯，對玩家也沒有意義 |
| 回合音樂的兩張表 | repo program_info/audio.md | 刪除 | 原在「Function 位址」；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式與它的位址 | repo program_info/field.md | 刪除 | 原在「Function 位址」與「Post-action handler」；正本是 field.md |
| 開場沒有角色加入，也沒有過場事件 | ghidra 0x33155-0x33164 fd2_chapter_06_init | 刪除 | 原在「char_id 初始化序列」與「Cutscene events」兩節；內容併入開場與結尾的步驟 |
| 這一筆的大小是 1171 bytes，與開頭各欄位的說明 | data FDFIELD.DAT[16]；repo resource_info/fdfield.md | 刪除 | 原在「FDFIELD event script」；格式的正本是 fdfield.md |
| 對話一節的導言：第 0 頁由開場、第 6 頁由結尾引用 | ghidra 0x232E1 fd2_chapter_06_end | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；本章 chapter_id = 5"
file = "FDTXT.DAT"
entry = 6
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
