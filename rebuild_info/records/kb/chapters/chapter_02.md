# chapters/chapter_02.md

判斷者：agent
commit：bb18ecae1

## L3-4 2:c174d40a9c0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抵達羅德鎮，鎮上幾乎沒有人，強盜團預告要洗劫，留下的村民是回來拿財物的 | data FDTXT.DAT[2] | 修改 | 原寫「第一座城鎮」「預告要洗劫全鎮的強盜團」，沒有寫鎮民已經逃走；依第 0～2 頁對白改寫 |
| 希莉亞躲在屋裡看，知道誰能醫治失憶症，條件是帶她走 | data FDTXT.DAT[2]；ghidra 0x230D9 fd2_chapter_02_end | 修改 | 原寫「主動要求同行」，補上第 8、9 頁對白的理由 |

## L8-10 3:42f20f7ae06e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 希莉亞在結尾第 10 頁對話之後加入，沒有條件 | ghidra 0x230CF, 0x230D7-0x230D9 fd2_chapter_02_end；src src/field/chend1.c:110-112 fd2_chapter_02_end | 修改 | 原寫「End handler 末段」「章末 cutscene 後」；改成具體時機並附位址 |

## L14-15 2:0f21a3827ea2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 出場紀錄在第 4 筆，共 40 筆 | data FDFIELD.DAT[4]+0x02；ghidra 0x10BCC-0x10BEA fd2_place_spawn_group_and_dump_tmp | 修改 | 原寫「共 23 個會生成的 spawn 記錄」；改寫紀錄總數，會出場的在表中 |
| 紀錄 23～39 是群組 0xFF 的盜賊，沒有函式放這個群組 | data FDFIELD.DAT[4]+0x2D9-0x492；src src/field/chinit.c:235,245 fd2_chapter_02_init；src src/field/chend1.c:89 fd2_chapter_02_end；src src/field/chevt1.c:408 fd2_chapter_event_handler_06__ch2_reinforcement | 修改 | 原寫「race_id 0xFF 保留記錄」；+0x15 是出場群組，內容是一般的盜賊 |
| 填滿名單空位的紀錄 | repo cut_content/_index.md | 改成連結 | 理由的正本在排除清單 C023 |
| 沒有群組 0 | data FDFIELD.DAT[4]+0x83-0x492；src src/rsrc/rsrc.c:452 | 修改 | 原文沒有寫，補上；40 筆的群組只有 1、2、3、4 與 0xFF |

## L17-18 2:dcab974e1036

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 類別 0 攻擊並靠近對方，類別 4 只走向指定的格子 | src src/battle/btl_ai.c:717-725；ghidra 0x13BDC-0x13C14；repo program_info/battle.md | 改成連結 | 原表寫 default_attacker，沒有說明；其餘類別在 battle.md |
| 單位的能力值 | repo assets/enemies.md | 改成連結 | 原文沒有連結 |

## L20-38 14:99a1838d2a0d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 群組 2 是紀錄 6～15，10 名 2 級盜賊，AI 類別 0 | data FDFIELD.DAT[4]+0x11F-0x222 | 修改 | 原表的單位寫 enemy_data 28，改成單位編號 0x60，補上群組、紀錄與出場時機；等級與數量不變 |
| 群組 3 是紀錄 16～21，6 名 3 級盜賊，AI 類別 0 | data FDFIELD.DAT[4]+0x223-0x2BE | 修改 | 同上 |
| 群組 1 是紀錄 0～5，男女村民各 3 名，3 級，AI 類別 4 | data FDFIELD.DAT[4]+0x83-0x11E；repo assets/proper_nouns.md:121-122 | 修改 | 原表男女對調：0x85 是女村民、0x86 是男村民 |
| 群組 4 是紀錄 22，我方的希莉亞，3 級 | data FDFIELD.DAT[4]+0x2BF-0x2D8 | 修改 | 原表沒有列出 |
| 群組 1、2 由開場函式放，各在第 2、3 頁之前 | ghidra 0x32DDC, 0x32E24, 0x32E50, 0x32E87 fd2_chapter_02_init | 修改 | 原文只在流程中寫，補進表格 |
| 群組 3 由第 3 回合友軍行動前的事件放 | ghidra 0x3444C fd2_chapter_event_handler_06__ch2_reinforcement；data FDFIELD.DAT[4]+0x03-0x05 | 修改 | 同上 |
| 群組 4 由結尾函式放，在第 8 頁之前 | ghidra 0x22FDE, 0x23019 fd2_chapter_02_end | 修改 | 同上 |

## L42-47 6:ec2dc1134936

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四件寶物的位置與內容 | data FDFIELD.DAT[3]；data FDFIELD.DAT[4]+0x53-0x5E；run 自寫腳本逐格讀地圖的事件編號與圖磚屬性，只有這四格有寶箱或埋藏的位元 | 修改 | 原寫六件道具加一個空寶箱，沒有位置；光之杖、光之斧與空寶箱沒有地圖格子。「草藥」改成正名「藥草」 |
| (21,17) 是埋藏，其餘是寶箱 | data FDSHAP.DAT[3]；data FDFIELD.DAT[3] | 修改 | 原文沒有區分；圖磚屬性 0x40 是埋藏、0x20 是寶箱 |

## L49-50 2:523e8ee00c38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 12～15 項沒有格子指到 | data FDFIELD.DAT[4]+0x77-0x82；data FDFIELD.DAT[3]；repo cut_content/items.md | 改成連結 | 原文把它們寫成走上去就能拿的寶物與劇情事件觸發點 |

## L52-60 7:98e23ef47478

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄 14、16 掉藥草，紀錄 17 掉 1000 元 | data FDFIELD.DAT[4]+0x205-0x207；data FDFIELD.DAT[4]+0x239-0x23B；data FDFIELD.DAT[4]+0x253-0x255 | 修改 | 原文只列品項，補上是哪個單位；「草藥」改成「藥草」 |
| 村民的掉落欄是陣亡台詞 | data FDFIELD.DAT[4]+0x99-0x9B；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原文沒有寫，補上 |

## L64-68 4:1a092e1f0925

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 章出戰前的城鎮用第 0 筆 | ghidra 0x4E4B9-0x4E4D0 fd2_get_chapter_town_metadata_entry；ghidra 0x6238D data_fd2_chapter_town_metadata_table | 修改 | 原用第 1 筆，那是第 3 章的城鎮 |
| 三家商店的品項 | ghidra 0x62390-0x623AB data_fd2_chapter_town_metadata_table；src src/table/chtab3.c:53 data_fd2_chapter_town_metadata_table；repo assets/proper_nouns.md | 修改 | 原列的是第 3 章的品項 |
| 神秘商店在酒店按 Shift+F1 | ghidra 0x6238E-0x6238F data_fd2_chapter_town_metadata_table；ghidra 0x2CEDE-0x2CEF7 fd2_chapter_transition_menu | 修改 | 原寫 Ctrl+F2，那是第 3 章的熱鍵；補上游標的位置 |

## L72-84 13:b13fbbc89217

commit：6f5b37f99

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 六名村民全部陣亡也算戰敗 | ghidra 0x206D0-0x206FB fd2_chapter_02_post_action；repo program_info/field.md | 改成連結 | 原文在四處重複寫判定的迴圈，只留一句 |
| 村民都活著時得到力量藥水，放進第一個有空格的我方單位 | ghidra 0x22F52-0x22F9F fd2_chapter_02_end；ghidra 0x1C235-0x1C264 fd2_give_item_to_first_player_char | 修改 | 補上由誰得到；效果 AP+9 的正本在 assets/items.md，不重列 |
| 道具欄全滿時藥水消失 | ghidra 0x1C261-0x1C268 fd2_give_item_to_first_player_char；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 村民開場的目的地是 (19,6) 兩名、(16,0) 一名、(15,0) 三名 | data FDFIELD.DAT[4]+0x83-0x11E；src src/battle/btl_ai.c:717-722 | 修改 | 原文沒有寫，補上 |
| 援軍從 (15,0) 進場，村民的目的地改成 (26,15) | data FDFIELD.DAT[5]；ghidra 0x34499-0x344BE fd2_chapter_event_handler_06__ch2_reinforcement | 修改 | 原文只寫生成第二波強盜，沒有寫改目的地 |
| 援軍出場之前打倒開場的 10 名盜賊就過關 | ghidra 0x205C9, 0x2067E-0x206AC；src src/battle/btl_turn.c:358-372 fd2_check_battle_end_condition | 修改 | 原文沒有寫；勝利只看已經放上戰場的敵人 |
| 這時希莉亞在結尾不會走動 | ghidra 0x22FF2, 0x2309B fd2_chapter_02_end；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；腳本固定移動單位 0x1B，援軍沒出場時她是 0x15 |
| 援軍可能與別的單位疊在同一格 | ghidra 0x34443-0x34454 fd2_chapter_event_handler_06__ch2_reinforcement；ghidra 0x10CB7-0x10CC0 fd2_init_runtime_char_for_battle；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫 |
| 哈諾不在隊伍中時，第 1、3、9 頁他的台詞顯示索爾的頭像 | data FDTXT.DAT[2]；ghidra 0x12C77 fd2_find_char_by_id_or_template；ghidra 0x1628C-0x16292 fd2_display_dialog_scene；repo program_info/known_bugs.md | 改成連結 | 原文沒有寫；這三頁以 char_id 1 指定說話者 |
| 例外：第 3 回合由最後一個能行動的單位打倒最後一名盜賊時，援軍仍出場，戰鬥繼續 | repo program_info/known_bugs.md；ghidra 0x1197B, 0x11985 fd2_game_main_loop；ghidra 0x135AF-0x135C5 fd2_check_all_player_acted_or_incapacitated；ghidra 0x1A4C7, 0x1A4D1, 0x1A4D9 fd2_run_full_turn_cycle；ghidra 0x1A94D fd2_tick_status_effects_and_show_messages；data FDFIELD.DAT[4]+0x03-0x05 | 改成連結 | 原文沒有寫，補上；援軍的事件在檢查結束碼之前執行，中毒結算後又判定一次勝負。依 asm，沒有實跑 |

## L90-95 5:a2316058d2dd

commit：7410ba7aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場函式的位址與大小 372 bytes | ghidra 0x32D18-0x32E8B fd2_chapter_02_init | 修改 | 原寫 402 bytes；Ghidra 的函式本體是 0x32D18～0x32E8B |
| 結尾函式的位址與大小 443 bytes | ghidra 0x22F37-0x230F1 fd2_chapter_02_end | 保留 | |
| 開場函式最後跳進第 7 章開場函式顯示第 3 頁，再跳進第 5 章開場函式移動游標 | ghidra 0x32E87 fd2_chapter_02_init；ghidra 0x33206-0x33214 fd2_chapter_07_init；ghidra 0x33140-0x3314A fd2_chapter_05_init | 修改 | 原文沒有寫，補上，說明大小為什麼不含這兩個呼叫 |

## L99-109 11:206e10f4151b

commit：7410ba7aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 載入戰場、視窗移到 (13,11) | ghidra 0x32D22-0x32D2B fd2_chapter_02_init | 保留 | |
| 過場 9 是隊員從東緣往西走，接著第 0 頁 | ghidra 0x32D35, 0x32D66 fd2_chapter_02_init；ghidra 0x62A3D-0x62A6D；data FDFIELD.DAT[5] | 修改 | 原文只列編號，補上腳本的動作 |
| 過場 0xA 是索爾走一步並四處張望，接著第 1 頁 | ghidra 0x32D87, 0x32DBB fd2_chapter_02_init；ghidra 0x62A6E-0x62A86 | 修改 | 同上 |
| 放群組 1，過場 0xB 是單位 5、6 往下走，單位 5 與索爾照面後，單位 5 與單位 0（索爾）跳一下，接著第 2 頁 | ghidra 0x32DDC, 0x32DFD, 0x32E24 fd2_chapter_02_init；ghidra 0x62A87-0x62AA9 | 修改 | 同上 |
| 視窗移到 (6,12)，以指定位置放群組 2，六名在 (9,20) | ghidra 0x32E3B-0x32E58 fd2_chapter_02_init；data FDFIELD.DAT[5]+0x26-0x49 | 修改 | 補上站的位置；旗標與順序不變 |
| 過場 0xC 是單位 0x0B～0x10 往北走並散開，接著第 3 頁 | ghidra 0x32E61, 0x32E85-0x32E87 fd2_chapter_02_init；ghidra 0x3320C fd2_chapter_07_init；ghidra 0x62AAA-0x62AD0 | 修改 | 補上腳本的動作 |
| 游標移到索爾，戰鬥開始 | src src/field/chinit.c:251 fd2_chapter_02_init；ghidra 0x33140-0x33142 fd2_chapter_05_init | 保留 | |

## L113-121 9:24e2ad9db74f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有沒有村民陣亡決定第 6 頁加藥水或第 7 頁 | ghidra 0x22F52-0x22FC8 fd2_chapter_02_end | 保留 | |
| 視窗移到 (14,2)，放群組 4 | ghidra 0x22FD0-0x22FDE fd2_chapter_02_end | 保留 | |
| 過場 0xE 讓希莉亞往下走兩格，接著第 8 頁 | ghidra 0x22FF2, 0x23019 fd2_chapter_02_end；ghidra 0x62AFE-0x62B02 | 修改 | 原文只列編號，補上腳本的動作 |
| 過場 0xF 讓單位 0～4 跳一下，接著第 9 頁 | ghidra 0x2303A, 0x23061 fd2_chapter_02_end；ghidra 0x62B03-0x62B0F | 修改 | 同上 |
| 視窗移到 (14,1)，過場 0x10 讓希莉亞走到 (15,0)，接著第 10 頁 | ghidra 0x23084, 0x2309B, 0x230CF fd2_chapter_02_end；ghidra 0x62B10-0x62B28；data FDFIELD.DAT[5]+0x86-0x8B | 修改 | 同上；她從 (22,4) 出場，兩段腳本的步數加起來到 (15,0) |
| 希莉亞加入名單，寫回成長，章節改成第 3 章 | ghidra 0x230D7-0x230E6 fd2_chapter_02_end | 修改 | 原寫 `current_chapter_id = 2`，改以章號說明 |

## L125-136 10:8cfc2925e57e

commit：7410ba7aa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 筆共 17 頁 | data FDTXT.DAT[2]+0x00-0x21 | 保留 | |
| 第 0～3 頁由開場函式依序顯示 | ghidra 0x32D66, 0x32DBB, 0x32E24, 0x32E87 fd2_chapter_02_init；ghidra 0x3320C fd2_chapter_07_init | 保留 | |
| 第 4 頁由事件 0x06 顯示 | ghidra 0x34491 fd2_chapter_event_handler_06__ch2_reinforcement | 修改 | 原寫「推測」，表中也缺這一列；程式在這裡直接指定第 4 頁 |
| 第 6、7 頁的條件 | ghidra 0x22F71, 0x22F92, 0x22FC8 fd2_chapter_02_end | 保留 | |
| 第 7 頁固定由單位 6 說話 | data FDTXT.DAT[2]；src src/dialog/dialog.c:233-250；repo rebuild_info/records/dialog_speakers/entry_02.tsv | 修改 | 原文沒有寫；說話者以單位編號指定，不看是否陣亡 |
| 第 8～10 頁依序顯示 | ghidra 0x23019, 0x23061, 0x230CF fd2_chapter_02_end | 保留 | |
| 第 11～16 頁是六名村民的陣亡台詞 | data FDFIELD.DAT[4]+0x83-0x11E；ghidra 0x1AC26-0x1AC49 fd2_process_battle_drop_entries | 修改 | 原文沒有寫這六頁由誰顯示；出場紀錄 0～5 的掉落種類是 3，參數 0x0B～0x10 |
| 第 5 頁沒有顯示 | data FDTXT.DAT[2]；repo cut_content/story.md | 改成連結 | 原文沒有寫；開場、結尾、事件與掉落都沒有指到這一頁 |

## L140-145 5:995def7c15c0

commit：e2bc24fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 觸發的機制 | repo program_info/field.md | 改成連結 | 原文自己說明欄位 |
| 只有一個回合事件，沒有踩格事件 | data FDFIELD.DAT[4]+0x03-0x52 | 保留 | |
| 沒有會觸發事件的寶物或掉落 | data FDFIELD.DAT[4]+0x53-0x492；data FDFIELD.DAT[3] | 修改 | 原把寶物表第 12 項寫成事件觸發點，但沒有格子指到它 |
| 事件 0x06 在第 3 回合友軍行動前觸發 | data FDFIELD.DAT[4]+0x03-0x05；ghidra 0x1A4C5-0x1A4C7 fd2_run_full_turn_cycle；ghidra 0x1A840-0x1A85A fd2_fire_chapter_turn_events_for_phase | 修改 | 原寫「第 3 回合結束」「end_of_player_turn」；phase 1 是友軍行動前 |
| 事件 0x06 做的事 | ghidra 0x3442D-0x344BE fd2_chapter_event_handler_06__ch2_reinforcement；ghidra 0x62AD1-0x62AFD；data FDFIELD.DAT[5]+0x62-0x85 | 修改 | 原寫「reinforcement_spawner」；補上視窗、過場、對話與改村民的目的地 |
| 第 4 頁說話的村民是單位 7、8，已經倒下也照樣說話 | repo program_info/known_bugs.md；ghidra 0x3442D-0x344BE fd2_chapter_event_handler_06__ch2_reinforcement；data FDTXT.DAT[2] | 改成連結 | 原文沒有寫，補上 |

## L149-467 286:146c5a9c0059

commit：58b5cdcc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對話全文與遊戲檔相同 | compare 對話 | 保留 | |
| 說話者 | repo rebuild_info/records/dialog_speakers/entry_02.tsv；repo rebuild_info/records/dialog_speakers/characters.tsv；run `python tools/decoders/fdtxt_dialog_decoder.py --check chapters/chapter_02.md`，相同 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 攻略本「最好幫亞雷斯買長戟」就是指隱藏獎勵 | ghidra 0x22F52-0x22F9F fd2_chapter_02_end | 刪除 | 原在「特殊機制」；程式只看村民是否陣亡，攻略本的建議不是遊戲的機制 |
| 回合音樂兩列 | repo program_info/audio.md | 刪除 | 原在「Function 位址」；正本是 audio.md 與 fdmus.md |
| 勝敗判定函式的位址與「Post-action handler」一節 | repo program_info/field.md | 刪除 | 與 field.md「各章的條件」重複 |
| 開場函式不加入新隊員 | ghidra 0x32D18-0x32E8B fd2_chapter_02_init | 刪除 | 原在「char_id 初始化序列」；內容正確，但「加入角色」與步驟已經看得出來 |
| 過場編號的清單與腳本指標表 | repo program_info/field.md | 刪除 | 原在「Cutscene events」；編號已寫進各步驟，指標表的正本是 field.md |
| 這一筆的大小、我方 5 格與 16 項回合事件的空項 | data FDFIELD.DAT[4]+0x00-0x32；repo resource_info/fdfield.md | 刪除 | 原在「FDFIELD event script」；數字正確，欄位數與紀錄數列在 fdfield.md「各地圖一覽」 |
| 對話一節的導言 | data FDTXT.DAT[2] | 刪除 | 與「對話頁的來源」重複 |

## 比對 對話

```toml
kind = "text"
basis = "fd2_load_chapter_battle_data 載入 FDTXT 第 chapter_id + 1 筆；第 2 章的 chapter_id 是 1"
file = "FDTXT.DAT"
entry = 2
heading = "對話"
block = 'Page (?P<page>\d+)(?: \(.*\))?'
```
