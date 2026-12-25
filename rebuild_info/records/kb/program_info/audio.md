# program_info/audio.md

判斷者：agent
commit：b52ca13b3

## L3-4 2:cb017a01b9f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 音樂與音效函式在 audio.c，兩張回合音樂表在 audtab.c | src src/audio/audio.c:34-91 fd2_set_bgm_track_with_fade；src src/table/audtab.c:19-23 data_fd2_audio_per_chapter_player_turn_bgm_track | 修改 | 原「驗證對象」只寫 audio.c，兩張表其實定義在 table/audtab.c |
| 底層是 Miles 音效程式庫，清單見 rebuild_info/ail/ | repo rebuild_info/ail/_index.md；ghidra 0x3ADD4 AIL_set_sequence_volume | 保留 | |

## L6-13 8:efd34c86e340

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x25977 換背景音樂或淡出 | ghidra 0x25977-0x25A95 fd2_set_bgm_track_with_fade | 保留 | |
| 0x25A96、0x25B45 播放音效，各用一個播放槽 | ghidra 0x25AC7 fd2_play_sfx_with_handle；ghidra 0x25B76 fd2_play_sfx_sample_from_bank | 保留 | |
| 0x1D4CB 載入法術音效庫 | ghidra 0x1D4CB-0x1D4F5 fd2_load_spell_sfx_bank | 保留 | |
| 0x1D4F6 停止第 1 個播放槽並釋放音效庫 | ghidra 0x1D4F6-0x1D518 fd2_stop_and_free_spell_sfx_bank | 保留 | |
| 0x2BC9A 載入姿勢動畫的音效庫 | ghidra 0x2BC9A-0x2BCE4 fd2_load_figani_sfx_bank | 保留 | |

## L17-20 4:89e8fc753a2e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依 MDI.INI 安裝音樂驅動程式、取得一個 handle | ghidra 0x25C06-0x25C26 main；ghidra 0x43EF0-0x43F37 AIL_internal_install_MDI_INI_inner；run 讀 0x515B0 的字串是 MDI.INI | 修改 | 補充；原文沒有寫驅動程式怎麼載入 |
| 依 DIG.INI 安裝數位音效驅動程式、取得兩個 handle | ghidra 0x25C2B-0x25C5E main；ghidra 0x41070-0x410B7 AIL_internal_install_DIG_INI_inner；run 讀 0x513D0 的字串是 DIG.INI | 修改 | 補充；同上 |
| 兩個旗標只在安裝成功時設成 1，失敗時照常進行 | ghidra 0x25C12-0x25C16, 0x25C37-0x25C3B main；src src/life/main.c:62-81 main | 保留 | |
| 0x1F 共用音效庫啟動時載入，一直留著 | ghidra 0x25C63-0x25C78 main；src src/life/main.c:85-88 main | 修改 | 補充；原文只說音效庫來自 FDOTHER.DAT |

## L22-23 2:97f6044c3fd1

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選項選單切換兩個設定 | ghidra 0x17364-0x1736E, 0x173C6-0x173DB fd2_game_options_menu_loop；src src/ui_menu/menucfg.c:69-89 fd2_game_options_menu_loop | 保留 | |
| 兩個設定的初值是 1 | ghidra 0x51E61 data_fd2_audio_bgm_enabled_flag；ghidra 0x51E62 data_fd2_audio_sfx_enabled_flag | 修改 | 補充；讀出的 byte 是 01 01 |

## L27-30 3:889eba9dd9d6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| track_id 就是 FDMUS.DAT 的筆號，沒有對照表 | ghidra 0x259EB-0x259FA fd2_set_bgm_track_with_fade | 保留 | |
| −1 是淡出 | ghidra 0x2599C-0x259B9 fd2_set_bgm_track_with_fade | 保留 | |
| loop_count 原樣傳入，0 一直循環，1 只播一次 | ghidra 0x25A82-0x25A8C fd2_set_bgm_track_with_fade；ghidra 0x44610-0x4461F AIL_internal_set_sequence_loop_count_inner；ghidra 0x430F9-0x43156 | 修改 | 原來只寫「依 AIL 慣例 0 = 無限循環」；改以計時器的程式確認，並補上 1 的意義 |

## L32-41 9:a8424da10840

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與上一次要求的曲號相同時不做事 | ghidra 0x25982-0x2598D fd2_set_bgm_track_with_fade | 保留 | |
| 沒有驅動程式時也會記下曲號 | ghidra 0x25993-0x25997, 0x259BA-0x259C3 fd2_set_bgm_track_with_fade | 修改 | 補充；原寫成「目前這首」的快取，其實是上一次要求的曲號 |
| −1 以 4 秒把音量降到 0，樂曲不停止也不釋放 | ghidra 0x259A3-0x259B9 fd2_set_bgm_track_with_fade；ghidra 0x44690-0x4470F AIL_internal_set_sequence_volume_inner；ghidra 0x43516-0x43572 | 修改 | 原寫「4 秒 fade-out 然後停」；函式只設定音量，計時器把音量降到 0 之後也沒有停止樂曲 |
| 淡出後變數是 0xFF，再要求原來那一首會從頭播 | ghidra 0x25982-0x25997 fd2_set_bgm_track_with_fade；ghidra 0x51A11 data_fd2_audio_bgm_last_set_track_id | 修改 | 補充 |
| 沒有音樂驅動程式時返回 | ghidra 0x259BA-0x259C3 fd2_set_bgm_track_with_fade | 保留 | |
| 停止、載入、鎖定、初始化、開始的順序 | ghidra 0x259C9-0x25A32 fd2_set_bgm_track_with_fade；ghidra 0x111CB-0x111D0 fd2_load_dat_resource | 保留 | |

## L43-47 5:6c5d4ec98497

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 關閉音樂時音量 0，樂曲照樣播放 | ghidra 0x25A2C-0x25A41, 0x25A70-0x25A7A fd2_set_bgm_track_with_fade | 保留 | |
| 0x10 是轉職、0x11 是復活，立刻最大音量 | ghidra 0x25A43-0x25A4F, 0x25A6C-0x25A7A fd2_set_bgm_track_with_fade；src src/ui_menu/promote.c:556-558,966-968 | 修改 | 原來只寫「特殊 cue」，沒有寫是什麼樂曲 |
| 其他曲號從 0 用 2 秒淡入 | ghidra 0x25A51-0x25A7A fd2_set_bgm_track_with_fade | 保留 | |

## L49-49 1:eeb06eb4bba5

commit：ea8993bc5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 選項選單開關音樂時，用 1 秒把音量升到最大或降到 0 | ghidra 0x17364-0x1739A fd2_game_options_menu_loop | 修改 | 補充；原文沒有寫 |

## L53-55 3:28a8496705f9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩張表各 30 byte，以 chapter_id 為索引 | ghidra 0x51E63 data_fd2_audio_per_chapter_player_turn_bgm_track；ghidra 0x51E81 data_fd2_audio_per_chapter_enemy_turn_bgm_track；ghidra 0x1A502-0x1A50E fd2_run_full_turn_cycle | 保留 | |
| 各章的值與曲目用途 | repo resource_info/fdmus.md | 改成連結 | 原來只說明表的格式；值與用途的正本是 fdmus.md，加上連結 |

## L57-61 4:dda69e8a671c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 友軍先行動，期間不換曲 | ghidra 0x1A4C5-0x1A51D fd2_run_full_turn_cycle；src src/battle/btl_turn.c:693-711 fd2_run_full_turn_cycle | 修改 | 補充；原文沒有寫友軍的回合用什麼音樂 |
| 曲號不同才淡出，顯示敵方回合字樣後播放敵方曲 | ghidra 0x1A502-0x1A53B, 0x1A573-0x1A582 fd2_run_full_turn_cycle | 保留 | |
| 敵方行動後以同樣方式換回玩家曲 | ghidra 0x1A5A6-0x1A5E8, 0x1A609-0x1A618 fd2_run_full_turn_cycle | 保留 | |

## L63-63 1:a98732a8774b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個曲號相同時音樂不中斷 | ghidra 0x1A515-0x1A517, 0x1A5BF-0x1A5C1 fd2_run_full_turn_cycle；ghidra 0x25989-0x2598D fd2_set_bgm_track_with_fade | 修改 | 補充；原文沒有寫相同時的結果 |

## L65-65 1:b98b1fc0f415

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 城鎮選單的 G 鍵依序換曲 | repo resource_info/fdmus.md；ghidra 0x2CE4D-0x2CE6D fd2_chapter_transition_menu；src src/field/chtrans.c:463-468 fd2_chapter_transition_menu | 改成連結 | 原文沒有提到；完整說明在 fdmus.md，這裡只留一句 |

## L69-74 5:691353b25d60

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式只差在播放槽 | ghidra 0x25A96-0x25B44 fd2_play_sfx_with_handle；ghidra 0x25B45-0x25BF3 fd2_play_sfx_sample_from_bank | 保留 | |
| 播放次數 0 是一直循環 | ghidra 0x41390-0x4139F AIL_internal_set_sample_loop_count_inner；ghidra 0x494A9-0x494BB | 修改 | 原寫「一次性」播放器；次數由參數決定 |
| 沒有驅動程式或關閉音效時直接返回，不停止播放中的音效 | ghidra 0x25AA4-0x25AB8 fd2_play_sfx_with_handle；ghidra 0x25B53-0x25B67 fd2_play_sfx_sample_from_bank | 保留 | |
| 0x540FF 不是 0 時不播，只有結局製作人員名單的對戰會設定它 | ghidra 0x25ABE-0x25AC5 fd2_play_sfx_with_handle；ghidra 0x2C2A0 fd2_play_game_ending_cinematic；ghidra 0x28EE8-0x28EF1 fd2_play_full_combat_cinematic；run 以 Ghidra 列出 0x540FF 的全部引用，寫入只有這兩處，後者只在它已經不是 0 時執行 | 修改 | 原寫「scripted cinematic／tutorial 期間靜音」；沒有教學會設定它，只有結局的對戰演出 |

## L76-77 2:4ed62fdc1a62

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先停止自己的播放槽，−1 到此為止 | ghidra 0x25AC7-0x25ADA fd2_play_sfx_with_handle；ghidra 0x25B76-0x25B89 fd2_play_sfx_sample_from_bank | 保留 | |
| 取出取樣開始播放，索引不檢查範圍 | ghidra 0x25ADC-0x25B38 fd2_play_sfx_with_handle | 保留 | |
| 音效庫的格式見 fdother.md | repo resource_info/fdother.md | 改成連結 | 原來在這裡寫 +6、+10 的位移算法；格式的正本已有相同內容 |

## L79-84 5:c87498214680

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一槽的新音效切斷前一個，兩槽互不影響 | ghidra 0x25AC7 fd2_play_sfx_with_handle；ghidra 0x25B76 fd2_play_sfx_sample_from_bank；ghidra 0x25C43-0x25C5E main | 保留 | |
| 用第 2 個播放槽的法術 | ghidra 0x2695B fd2_tick_cast_anim_skyfire；ghidra 0x26D16 fd2_tick_cast_anim_thunderbolt；ghidra 0x271EE fd2_tick_cast_anim_thunderclap；ghidra 0x273C1 fd2_tick_cast_anim_divine_thunder；ghidra 0x275A1 fd2_tick_cast_anim_holy_bolt；ghidra 0x276C4 fd2_tick_cast_anim_death_curse；ghidra 0x282A0-0x282BD, 0x28352-0x28366 fd2_execute_summon_spell_cast | 修改 | 補充；原文只說兩個槽不會互相截斷，沒有寫哪些地方用第 2 個 |
| 取得寶物 | ghidra 0x191A9 fd2_handle_tile_event_interaction；ghidra 0x13D13 fd2_enemy_turn_action_dispatcher | 修改 | 補充；同上 |
| 選擇出戰隊員的畫面 | ghidra 0x31A4C fd2_run_recruitment_or_branch_screen；src src/ui_menu/promote.c:711-714 fd2_run_recruitment_or_branch_screen | 修改 | 補充；同上 |
| 標題選單的動畫播完時 | ghidra 0x1FD24 fd2_title_attract_and_main_menu；src src/anim/aniend.c:241-242 fd2_title_attract_and_main_menu | 修改 | 補充；同上 |
| 只有這些地方 | run 以 Ghidra 列出 0x25B45 的全部引用，共 11 處，都已列在上面各列 | 修改 | 補充；同上 |

## L88-94 7:88769a8987cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用音效庫的內容與索引名稱 | src src/include/audio.h:58-72 common_sfx；run 逐處看 src/ 中使用共用音效庫的呼叫 | 修改 | 補充 |
| 法術音效庫是第 0x50 筆，放在 0x53B13 | ghidra 0x1D4DF-0x1D4F0 fd2_load_spell_sfx_bank | 保留 | |
| 載入時不釋放舊的；章節過場的光柱載入兩次都不釋放，每次漏掉兩份 | ghidra 0x1D4D5-0x1D4E1 fd2_load_spell_sfx_bank；ghidra 0x2462D, 0x2474A fd2_cast_screen_wide_spell_with_fade；run 以 Ghidra 列出 0x24618 的 8 處呼叫，都在章節的開場或結束函式；run 未修改的原版走完第 27 章開場（播三次），記憶體裡留著 6 份音效庫 | 修改 | 補充；原寫載入與釋放成對，但這個函式載入兩次都沒有釋放 |
| 第 25 章的地震借用同一個變數，放第 0x58 筆 | ghidra 0x33979-0x33994, 0x33AA9 fd2_chapter_25_init | 修改 | 補充 |
| sfx_bank_id 0 表示沒有音效庫，對照見 fdother.md | repo resource_info/fdother.md；ghidra 0x2BCB9-0x2BCDD fd2_load_figani_sfx_bank | 改成連結 | 原寫「查一張 6-byte 索引表」；對照的正本是 fdother.md |

## L96-96 1:b9e7106d60de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 其他演出的音效庫清單 | repo resource_info/fdother.md | 改成連結 | 原文沒有提到還有其他音效庫；清單在 fdother.md |

## L100-102 3:092265f90046

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| .MDI 是音樂、.DIG 是數位音效的驅動程式 | run 讀 25 個檔的開頭，.MDI 都是 AIL3MDI，.DIG 都是 AIL3DIG；ghidra 0x43EF0 AIL_internal_install_MDI_INI_inner；ghidra 0x41070 AIL_internal_install_DIG_INI_inner | 保留 | |
| 設定程式、INI 檔與音色庫的說明 | repo resource_info/overview.md | 改成連結 | 原寫 SETSOUND.EXE「會產生 .MDI / .DIG driver 設定」，並把 SAMPLE.BNK 與另外兩個音色庫並列；它寫的是 MDI.INI 與 DIG.INI，SAMPLE.BNK 找不到讀取它的程式，正本已寫對 |

## L104-121 18:7646504ff5bf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 個檔都在遊戲目錄 | run 列出 fd2_game_files 的 .MDI 檔，與表中 16 個相同 | 保留 | |
| ADLIB、ADLIBG | data ADLIB.MDI+0xBA；data ADLIBG.MDI+0xBA；data AILDRVR.LST+0x341E | 保留 | |
| MPU401 是 General MIDI 音源、MT32MPU 是 MT-32 | data MPU401.MDI+0xBA；data MT32MPU.MDI+0xBA；data AILDRVR.LST+0x1C03 | 修改 | MPU401 原來只寫 Roland MPU-401；檔內寫的是經這個介面的 General MIDI |
| OPL3 是一般 OPL3 音效卡，也用於 ES688 | data OPL3.MDI+0xBA；data AILDRVR.LST+0x37EB；data AILDRVR.LST+0x393D | 修改 | 原寫「Sound Blaster Pro 2 / AWE32」；這兩種卡各有自己的驅動程式 |
| PAS 是舊版，PASPLUS 是 Plus 與 16 | data PAS.MDI+0xBA；data PASPLUS.MDI+0xBA | 修改 | 原來沒有寫舊版與 16 |
| PCSPKR、TANDY、ULTRA | data PCSPKR.MDI+0xBA；data TANDY.MDI+0xBA；run 讀 ULTRA.MDI 開頭的裝置名稱是 Gravis UltraSound MIDI Synth | 保留 | |
| SBAWE32、SNDSCAPE 是 General MIDI | data SBAWE32.MDI+0x760；data AILDRVR.LST+0x22CC；data AILDRVR.LST+0x1F91 | 保留 | |
| SBLASTER、SBPRO1（舊版）、SBPRO2（新版與 Sound Blaster 16） | data SBLASTER.MDI+0xBA；data AILDRVR.LST+0x2815；data AILDRVR.LST+0x2B14；data AILDRVR.LST+0x2D62 | 修改 | 原寫 Pro 1、Pro 2；1 與 2 是舊版與新版，而且 Sound Blaster 16 也用 SBPRO2 |
| NULL 沒有音樂，AILDRVR.LST 沒有列出 | run 讀 NULL.MDI 開頭的裝置名稱是 No music；run 在 AILDRVR.LST 搜尋 null.mdi，沒有找到 | 修改 | 補上清單沒有列出它 |

## L123-133 11:9bc56c1594d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 個檔都在遊戲目錄 | run 列出 fd2_game_files 的 .DIG 檔，與表中 9 個相同 | 保留 | |
| ADRV688 是 ESS ES688 | data ADRV688.DIG+0xBA；data AILDRVR.LST+0x1AAE | 修改 | 原寫 Covox/SoundMaster；檔內與清單都寫 ESS Technology ES688 |
| JAMMER 是 New Media WaveJammer | data AILDRVR.LST+0x1735 | 修改 | 原來只寫 Jammer |
| SB16 也支援 AWE32 | data AILDRVR.LST+0xE57；run 讀 SB16.DIG 開頭的裝置名稱是 Creative Labs Sound Blaster 16 or AWE32 | 修改 | 原來沒有寫 AWE32 |
| PROAUDIO 支援全系列 | data AILDRVR.LST+0x1341 | 修改 | 原來沒有寫範圍 |
| SBLASTER、SBPRO 含相容卡 | data AILDRVR.LST+0x993；data AILDRVR.LST+0xC56 | 保留 | |
| RAP10、SNDSCAPE、ULTRA | data RAP10.DIG+0xBA；data AILDRVR.LST+0x1923；data AILDRVR.LST+0x1584 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「驗證對象」一節 | repo program_info/audio.md | 刪除 | 原在開頭；函式改成一張表，其他變數寫在用到它的段落，不重複列 |
| 主選單 BGM 是 0x12 | repo resource_info/fdmus.md；ghidra 0x25DB1-0x25DB5 main | 刪除 | 原在 BGM 派遣器一節；內容正確，但曲目用途的正本 fdmus.md 已有 |
| 兩張表都在 .object2、const、沒有寫入者 | ghidra 0x51E63 data_fd2_audio_per_chapter_player_turn_bgm_track | 刪除 | 原在章節 BGM 表；是連結細節，對理解音樂沒有幫助 |
