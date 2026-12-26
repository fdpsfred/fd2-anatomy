# resource_info/fdmus.md

判斷者：agent
commit：647bd3fbc

## L3-3 1:105bad23626e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲的全部背景音樂 | run 以 Ghidra 列出 AIL_init_sequence（0x3AAA5）的全部引用，只有 0x25A24 一處；ghidra 0x259EB-0x25A24 fd2_set_bgm_track_with_fade | 保留 | |
| 80,367 bytes、20 筆，外層是 LLLLLL | data FDMUS.DAT+0x0-0x59；run 自寫腳本解檔頭：21 個位移，最後一個等於檔案大小 | 保留 | |
| 15 筆 XMIDI、5 筆 3-byte | run 自寫腳本逐筆拆解：15 筆是 FORM XDIR 開頭的 XMIDI，5 筆是 3 bytes；data FDMUS.DAT[1]；data FDMUS.DAT[0] | 保留 | |
| 筆號就是曲號，沒有對照表 | ghidra 0x259EB-0x259FA fd2_set_bgm_track_with_fade；src src/audio/audio.c:58-62 fd2_set_bgm_track_with_fade | 保留 | |

## L9-9 1:d15ca737f23b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五筆的內容都是 20 0D 0A | data FDMUS.DAT[0]；data FDMUS.DAT[2]；data FDMUS.DAT[5]；data FDMUS.DAT[7]；data FDMUS.DAT[9] | 保留 | |

## L13-22 9:7df0788ac543

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 一筆是一個完整的 XMIDI 檔，只有一首曲子，15 筆結構相同 | run 自寫腳本逐筆拆 15 筆的全部區塊：排列相同，CAT 內只有一個 FORM XMID，每筆恰好用完 | 修改 | 原文只寫到 XDIR，其餘是「further IFF chunks」 |
| 區塊是 4-byte 名稱加 4-byte big-endian 大小，大小不含這 8 bytes | run 同一腳本，15 筆都依此恰好拆完；ghidra 0x4220E-0x4224A AIL_internal_xmidi_find_chunk | 保留 | |
| FORM XDIR、CAT XMID、FORM XMID、TIMB 的位移與大小 | data FDMUS.DAT[1]+0x0-0x35；data FDMUS.DAT[19]+0x0-0x35；run 同一腳本，15 筆相同 | 修改 | 補充完整的結構圖；原圖把 XDIR 寫成在 +0x08 的區塊，它是 FORM 的類型 |
| INFO 內容 01 00，推論是曲數 1，AIL 不讀它 | data FDMUS.DAT[1]+0xc-0x15；infer CAT 內實際只有一首曲子，與 1 相符；ghidra 0x421E2-0x42257 AIL_internal_xmidi_find_chunk | 修改 | 補充；類型不是 XMID 的 FORM 整塊跳過，所以 INFO 沒有被讀 |
| TIMB 是個數加每個音色 2 bytes，先音色編號、後音色庫編號 | ghidra 0x4428A-0x442BA AIL_internal_init_sequence_inner；ghidra 0x443F7-0x4440D AIL_internal_init_sequence_inner；run 同一腳本：15 筆的 TIMB 大小都等於 2 加個數乘 2 | 修改 | 補充 |
| EVNT 緊接在 TIMB 之後 | data FDMUS.DAT[1]+0x48；run 同一腳本，15 筆相同，而且都到這一筆的結尾 | 修改 | 補充 |

## L24-24 1:255df1c69ba3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x421D0 跳過 XDIR 找到曲子，0x44080 取出 TIMB 與 EVNT | ghidra 0x421D0-0x422E9 AIL_internal_xmidi_find_chunk；ghidra 0x440A6-0x44174 AIL_internal_init_sequence_inner | 修改 | 補充程式怎麼讀這些區塊 |
| 也找 RBRN，15 首都沒有 | ghidra 0x44141-0x44159 AIL_internal_init_sequence_inner；run 同一腳本，15 筆都沒有 RBRN | 修改 | 補充 |
| 事件的編碼見 rules.md | repo tools/media_convert/rules.md:71-96 | 保留 | |

## L28-51 23:8f31240123eb

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 播放、淡入淡出與播放次數的處理見 audio.md | repo program_info/audio.md | 改成連結 | 原有「BGM dispatch」一節，與 audio.md 重複；audio.md 已有引數、停止、淡入與特例的說明 |
| 大小、內容、兩欄章號 | compare 曲目；ghidra 0x51E63 data_fd2_audio_per_chapter_player_turn_bgm_track；ghidra 0x51E81 data_fd2_audio_per_chapter_enemy_turn_bgm_track | 保留 | |
| 0x04：結局逐一介紹隊員的畫面 | src src/anim/aniend.c:802 fd2_play_final_chapter_30_ending；ghidra 0x2C5CF fd2_play_final_chapter_30_ending | 修改 | 原表只寫回合音樂，漏了結局 |
| 0x0A：城鎮選單，以及從設施回到城鎮選單時 | src src/field/chtrans.c:415 fd2_chapter_transition_menu；ghidra 0x2CD34 fd2_chapter_transition_menu；ghidra 0x2D2F5-0x2D2F9 fd2_enter_town_facility | 修改 | 原寫「dynamic-only」，沒有說在哪裡播放 |
| 0x0B：教會、序章的城鎮場景、轉職或復活的樂曲之後 | ghidra 0x2D2A9-0x2D2BF fd2_enter_town_facility；src src/field/chinit.c:79 fd2_chapter_01_init；ghidra 0x3155D fd2_run_class_promotion_menu_main；ghidra 0x31006 fd2_run_revive_menu_main；src src/ui_menu/chintro.c:499-501 fd2_run_town_church_menu | 修改 | 原寫「dynamic-only」 |
| 0x0D：酒店 | ghidra 0x2D28C-0x2D2A2 fd2_enter_town_facility | 修改 | 原寫「dynamic-only」 |
| 0x0E：武器店、神秘商店 | ghidra 0x2D2CF-0x2D2EB fd2_enter_town_facility；src src/include/ui_menu.h:23-31 | 修改 | 原寫「dynamic-only」 |
| 0x0F：道具店 | ghidra 0x2D2CF-0x2D2EB fd2_enter_town_facility | 修改 | 原寫「dynamic-only」 |
| 0x10：轉職動畫 | src src/ui_menu/promote.c:556-558 fd2_run_class_promotion_menu_main；ghidra 0x31544 fd2_run_class_promotion_menu_main | 修改 | 原寫「具體用途 pending」 |
| 0x11：教會復活成功 | src src/ui_menu/promote.c:966-968 fd2_run_revive_menu_main；ghidra 0x30FF5 fd2_run_revive_menu_main | 修改 | 原寫「具體用途 pending」 |
| 0x12：標題畫面與主選單、結局的製作人員名單 | src src/life/main.c:140-141 main；ghidra 0x25DB5 main；src src/anim/aniend.c:631-684 fd2_play_game_ending_cinematic；ghidra 0x2C1F5 fd2_play_game_ending_cinematic | 修改 | 原表只寫主選單，漏了結局；附的位址 0x25BF4 是 main 的開頭，不是呼叫處 |
| 標「—」的曲子沒有其他用途 | run 以 Ghidra 列出 0x25977 的全部 32 處呼叫，逐處看傳入的曲號：固定的曲號都已列在表中，其餘來自兩張回合表或 G 鍵 | 保留 | |

## L53-53 1:b56a43f8fc85

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x10、0x11 與復活之後的 0x0B 只播一次，其餘循環 | src src/ui_menu/promote.c:556-558 fd2_run_class_promotion_menu_main；src src/ui_menu/promote.c:966-968 fd2_run_revive_menu_main；ghidra 0x42F20 AIL_internal_sequence_timer_isr；run 逐處看 0x25977 的 32 處呼叫的第 2 個引數 | 修改 | 補充；原文沒有寫哪些曲子只播一次 |

## L55-55 1:2f6b2f1f95ed

commit：84e714f53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮選單的 G 鍵依序播放 0x01～0x09 再到 0x00，沒有提示 | ghidra 0x2CE4D-0x2CE6D fd2_chapter_transition_menu；src src/field/chtrans.c:463-468 fd2_chapter_transition_menu | 修改 | 補充；原寫 3-byte 的筆「不可作 BGM 播放」，實際上這個鍵會去播放它們 |
| 沒有樂曲的筆：初始化失敗，沒有檢查結果，仍從已釋放的上一首緩衝區播放 | ghidra 0x440A6-0x440C9 AIL_internal_init_sequence_inner；ghidra 0x44440-0x44472 AIL_internal_start_sequence_inner；ghidra 0x25A24-0x25A32 fd2_set_bgm_track_with_fade；ghidra 0x111C7-0x111D0 fd2_load_dat_resource | 修改 | 補充；失敗時不改 +0x10 的 EVNT 位址，所以沿用上一首的 |
| 實際聽到的是上一首從頭重播，見 C044 | repo cut_content/code.md；run 原版從第 2 章的城鎮連按 G 鍵 11 次（步驟在 C044 的「實跑」）：曲號 2、5、7、9、0 時，事件區塊的內容與第 1、4、6、8、8 筆相同，從開頭重新播放並淡入 | 改成連結 | 改正：原寫「實際會播出什麼沒有測試過」，已經實跑確認 |

## L59-62 3:0b60b7692462

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每章 1 byte，以 chapter_id 為索引 | ghidra 0x1A502-0x1A50E fd2_run_full_turn_cycle；src src/table/audtab.c:19-23 data_fd2_audio_per_chapter_player_turn_bgm_track；src src/table/audtab.c:30-34 data_fd2_audio_per_chapter_enemy_turn_bgm_track | 保留 | |
| 玩家回合表：戰鬥開始、讀取戰場存檔後、每個新的玩家回合開始時播放 | src src/life/main.c:161-163 main；src src/life/main.c:243-245,316-319,335-337 fd2_main_menu_dispatcher；ghidra 0x10473-0x1047B fd2_load_save_and_init_engine；ghidra 0x1A609-0x1A618 fd2_run_full_turn_cycle | 修改 | 補充播放時機 |
| 友軍行動時不換曲 | ghidra 0x1A4C5-0x1A51D fd2_run_full_turn_cycle | 修改 | 補充 |
| 敵方回合表：敵方開始行動前播放 | ghidra 0x1A573-0x1A58F fd2_run_full_turn_cycle；src src/battle/btl_turn.c:722-726 fd2_run_full_turn_cycle | 修改 | 補充播放時機 |

## L64-95 32:4c959824d444

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 30 章的曲號 | compare 回合音樂 | 保留 | |

## L97-97 1:fea87088803f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 10、30 章兩個回合同一首，換回合時不中斷 | ghidra 0x51E6C；ghidra 0x51E80；ghidra 0x51E8A；ghidra 0x51E9E；ghidra 0x1A515-0x1A51D fd2_run_full_turn_cycle；ghidra 0x1A5BF-0x1A5C7 fd2_run_full_turn_cycle；ghidra 0x25982-0x2598D fd2_set_bgm_track_with_fade | 修改 | 補充；兩張表相同時不淡出，再次要求同一首時也不動作 |

## L101-102 2:36d54c1c4472

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 抽取工具可列出各筆、取出 XMIDI 檔 | run `python tools/decoders/fdmus_xmi_extractor.py --list` 列出 20 筆，改用 `--extract` 寫出 15 個 .xmi | 保留 | |
| media_convert 轉成標準 MIDI | run `python tools/media_convert/convert.py FDMUS.DAT 0x10` 寫出 .mid | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 3-byte 的筆是「編譯期填充／預留 slot」 | data FDMUS.DAT[0] | 刪除 | 原在格式一節與對照表；內容只有空格加換行，看不出來由，沒有證據 |
| 0x10、0x11 立即以全音量播放、其他曲子 2 秒淡入、停止時 4 秒淡出 | ghidra 0x2599C-0x25A7A fd2_set_bgm_track_with_fade；repo program_info/audio.md:26-50 | 刪除 | 原在「BGM dispatch」；內容正確，正本在 audio.md，本文件改成連結 |
| 兩張表共用 7 個不同的曲子 | ghidra 0x51E63-0x51E9E | 刪除 | 原在章節表之後；數字正確，但曲目表已看得出來 |

## 比對 曲目

```toml
kind = "table"
basis = "FDMUS.DAT 的每一筆；曲號就是筆號（fd2_set_bgm_track_with_fade 0x259EB）。章號是兩張回合表中值等於曲號的索引加 1"
heading = "曲目與用途"
indexes = "range(20)"

[columns]
"曲號" = 'f"0x{i:02X}"'
"大小" = 'len(dat("FDMUS.DAT", i))'
"內容" = '"樂曲" if dat("FDMUS.DAT", i)[:4] == b"FORM" else "無"'
"玩家回合" = '"、".join(str(n + 1) for n, t in enumerate(table("data_fd2_audio_per_chapter_player_turn_bgm_track")) if t == i) or "—"'
"敵方回合" = '"、".join(str(n + 1) for n, t in enumerate(table("data_fd2_audio_per_chapter_enemy_turn_bgm_track")) if t == i) or "—"'

[skip]
"其他用途" = "由判斷者逐曲核對播放的程式"
```

## 比對 回合音樂

```toml
kind = "table"
basis = "fd2_run_full_turn_cycle 以 chapter_id 讀兩張 byte 表（0x1A502-0x1A50E）；章號是索引加 1"
heading = "各章的回合音樂"
indexes = "range(30)"

[columns]
"章" = 'i + 1'
"玩家回合" = 'table("data_fd2_audio_per_chapter_player_turn_bgm_track")[i]'
"敵方回合" = 'table("data_fd2_audio_per_chapter_enemy_turn_bgm_track")[i]'
```
