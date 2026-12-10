# fd2_init_runtime_char_for_battle

判斷者：agent

## 輸入

- 第 1 個參數（出場紀錄索引）：0～39。函式以它取出場位置表的一筆（0x10C85-0x10C9F）與出場紀錄的一筆（0x10D6C-0x10D95），不檢查範圍。這 40 筆在每次執行前以 `patch` 整筆改寫（見下），快照原有的出場紀錄不用：戰場起點的出場紀錄只有該章實際的單位，角色編號與等級的組合太少。
- 第 2 個參數（FDICON.B24 的 FILE*）：測試提供的緩衝區 `buf1`。函式只把它原樣傳給 fd2_load_portrait_to_cache（0x10ECE-0x10ED6），自己不解參考；callee 在這份規格中被換成直接返回（見「不能模擬的 callee」），所以沒有任何指令把它當 FILE 讀。這塊緩衝區另外借來放出場位置表（見下一項）。
- 出場位置表（`data_fd2_chapter_char_spawn_pos_table`，0x10C8A 讀出）：戰場起點時這個全域是 0，表在單位放置完之後已經釋放（fd2_load_chapter_portraits_and_dump_tmp 的 free）。每次執行前把全域改成 `buf1` 的位址 0x01100000（兩邊相同的線性位址），並在 `buf1` +2 起每筆 6 byte 寫入 40 筆位置：x 的低 byte 是希望座標、高 byte 0xA5，y 的低 byte 是希望座標、高 byte 0x5A，+4 的 word 是 0xFFFF。函式只讀兩個低 byte（0x10C94、0x10C9B 的 `MOVZX byte`），高 byte 與 +4 取非零值是為了看出只讀低 byte。希望座標取地圖的四角與邊、中段、已有單位的區域，以及地圖以外的 (40,2)、(2,40)、(60,60)、(100,100)（最近的格在邊或角上，距離相同的格很多，用來看「後掃到的格勝出」，0x10D24-0x10D28 的 `JG`）。
- `data_fd2_chapter_init_phase_flag`（0x10CB7）：固定改成 0，走掃描空格的分支（0x10CC6-0x10D4C）。不為 0 的分支（0x10D4E-0x10D5A）只把希望座標複製成出場座標，由整局差分進入這個區塊的案例負責（第 2 章的援軍）。
- 不取的情形：旗標為 0 而沒有任何格通過判斷時，出場座標讀的是沒有寫過的堆疊（0x10EBD、0x10EC7），兩邊的堆疊內容本來就不同。40 筆希望座標離地圖內任何一格都不超過 0xFF，而且兩張快照都有空格，所以每次執行都至少有一格通過。
- 出場紀錄（`data_fd2_tile_event_data_table_ptr` 所指區塊 +0x83 起每筆 0x1A byte）：
  - 第 0～19 筆的角色編號在 0x00～0x1F（角色表與成長表的分支，0x10E28-0x10EB9），含表的第一筆與最後一筆；0x20～0x43 不取：fd2_get_char_base_entry 的表只有 32 筆，索引會指到表外的相鄰資料。等級依序是 1、2、3、5、8、10、15、20、30、40、50、60、99、100、127、128、200、255、0、1：HP、MP 乘的是等級 − 1（0x10E46-0x10E4B），等級 0 時是 −1；AP、DP、DX 乘等級（0x10E8B、0x10E9C、0x10EB2），等級大時乘積超過 16 位元，看得出只留低 16 位元（0x10E93、0x10EA3、0x10EB9）。
  - 第 20～39 筆的角色編號在 0x44～0x87（敵方資料表的分支，0x10DA4-0x10E20），含表的第一筆 0x44、最後一筆 0x87、職業是 0x1B、0x1C 的 0x79、0x85、0x86、0x87；等級取同一組值的另一種排列。HP 是 word 乘等級（0x10DB4-0x10DBF），其餘是 byte 乘等級。
  - 隊伍依序是 0、1、2 循環：+0x3C 的 EX 在隊伍 2 時是 0、其餘是 0xFF（0x10FCE-0x10FDD）。
  - 道具欄：`item_ids[0]` 每 4 筆有一筆是 0xFF（0x10F0F 的 `JZ` 成立：`item_ids[1]` 移到第 0 格、第 1 格標成空格而不寫道具編號），其餘是表內的道具；`item_ids[1]` 一律是表內的道具（它在兩個分支都放進已裝備的格，fd2_recalculate_combat_stats 會以它查道具表，0xFF 會指到表外）；`item_ids[2..7]` 混合表內的道具與 0xFF（0x10F63 的 `JZ` 兩種結果），第 5 筆六格全是 0xFF、第 26 筆六格都有道具。已裝備的格所用的道具含武器與防具，`ap`、`dp`、`ht`、`ev` 各有非零值。
  - 其餘欄位（`ai_tile_event`、法術位元圖 4 byte、`ai_class`、`ai_param1`、`ai_param2`、`drop` 3 byte）每筆各不相同，看得出各自複製到哪個位移（0x10F7F-0x10FCB）；函式不讀的 +0x03、+0x14、+0x15、+0x19 也填了各不相同的值，寫進角色紀錄就是錯誤。
- 其他讀到的遊戲資料用快照的值：`data_fd2_battle_runtime_char_count`（新角色的索引，0x10C69；CH02 是 21、CH26 是 57，都小於陣列容量 0x60）、已建立的單位的座標、旗標與隊伍（fd2_paint_threat_overlay_for_team 標記所在格）、tile map 與地圖寬高（0x10CCB、0x10CDC、0x10CE4-0x10CF7）、角色表、成長表、敵方資料表、道具表。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH26 的戰場起點。CH02 是小地圖（27×21）、21 個單位；CH26 是大地圖（31×47）、57 個單位。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x10C79 讀出當陣列基底，新角色的 0x50 byte 寫在它所指的區塊）、`data_fd2_tile_event_data_table_ptr`（0x10D71 讀出，出場紀錄所在的區塊）、`data_fd2_battle_tile_map_ptr`（0x10CF2、0x10D5E 讀出；格旗標的標記與清除寫在它所指的區塊）。三個全域本身是指標欄位（兩邊的堆積位址不同），它們所指的區塊中沒有指標欄位。
- 回傳值：沒有（0x1100B 之後落入共用結尾，EAX 是 fd2_recalculate_combat_stats 留下的值，呼叫者不讀），不比。結果是新角色的整筆紀錄與 `data_fd2_battle_runtime_char_count` 的遞增（0x1100B），由遊戲資料寫入的比對涵蓋。角色紀錄 +0x28～+0x30 函式不寫（`reserved_28`），+0x0D 在 `item_ids[0]` 是 0xFF 時不寫，這些 byte 不在寫入紀錄中。

## 不能模擬的 callee

fd2_load_portrait_to_cache（0x11019）一進入就對 FDICON.B24 呼叫 fseek 與 fread（0x1103B、0x1105E），fseek 一定走到 lseek 的 `INT 0x21`（0x3CC1E）；模擬器不執行軟體中斷，會以 fault 結束。所以每次執行前把兩邊這個函式的入口改寫成 `XOR EAX,EAX`／`RET`（3 byte，`patch fd2_load_portrait_to_cache+0=33c0c3`；原版與重建版的入口都是 5 byte 的 `PUSH imm32`，改寫不會蓋到別的函式）：它回傳 0，被測函式把 AL 寫進 `sprite_slot`（0x10EE2），所以 `sprite_slot` 在這份規格中一律是 0。這個 callee 自己的行為（快取命中與載入）不在這份規格的範圍，由它自己的單位與整局差分負責；被測函式對它只有「推入角色編號與第 2 個參數、把回傳值的低 byte 寫進 +2」這件事（0x10ECE-0x10EE2），推入的兩個值在堆疊上，不屬於比對的資料，引數的順序與來源由靜態 review 對照紀錄確認。

每章 40 次執行。

```emu
function fd2_init_runtime_char_for_battle
returns void
snapshots 2,26
arg 0-39
arg buf
owner data_fd2_battle_runtime_char_array_ptr
owner data_fd2_tile_event_data_table_ptr
owner data_fd2_battle_tile_map_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
pointer data_fd2_tile_event_data_table_ptr+0
pointer data_fd2_battle_tile_map_ptr+0
patch fd2_load_portrait_to_cache+0=33c0c3                    # XOR EAX,EAX / RET: the callee reads FDICON.B24 through INT 21h
patch data_fd2_chapter_char_spawn_pos_table+0=00001001       # -> buf1 (0x01100000)
patch data_fd2_chapter_init_phase_flag+0=00                  # scan for the nearest free tile
patch *data_fd2_tile_event_data_table_ptr+0x83=0000a0e00100207bff4fb9ff011134577a406080d070013412c0   # record 0: char_id 0x00, level 1, team 0
patch buf1+0x2=00a5005affff   # position 0: (0, 0)
patch *data_fd2_tile_event_data_table_ptr+0x9d=0101a1df02ff4affd65eff60142245688b416181cf71063515c1   # record 1: char_id 0x01, level 2, team 1, item_ids[0] empty
patch buf1+0x8=01a5005affff   # position 1: (1, 0)
patch *data_fd2_tile_event_data_table_ptr+0xb7=0202a2de031457863eff1000ff3356799c426282ce720b3618c2   # record 2: char_id 0x02, level 3, team 2
patch buf1+0xe=00a5015affff   # position 2: (0, 1)
patch *data_fd2_tile_event_data_table_ptr+0xd1=0005a3dd05207bb3ffb930ff4a44678aad436383cd7310371bc3   # record 3: char_id 0x05, level 5, team 0
patch buf1+0x14=03a5035affff   # position 3: (3, 3)
patch *data_fd2_tile_event_data_table_ptr+0xeb=0108a4dc084a7fff5ebaff145755789bbe446484cc7415381ec4   # record 4: char_id 0x08, level 8, team 1
patch buf1+0x1a=05a5095affff   # position 4: (5, 9)
patch *data_fd2_tile_event_data_table_ptr+0x105=020aa5db0aff86ffffffffffff6689accf456585cb751a3921c5   # record 5: char_id 0x0A, level 10, team 2, item_ids[0] empty
patch buf1+0x20=0aa5045affff   # position 5: (10, 4)
patch *data_fd2_tile_event_data_table_ptr+0x11f=000da6da0f7bb34fff3001ff7f779abde0466686ca761f3a24c6   # record 6: char_id 0x0D, level 15, team 0
patch buf1+0x26=0ca50c5affff   # position 6: (12, 12)
patch *data_fd2_tile_event_data_table_ptr+0x139=0110a7d9147fd6ffba60ff578688abcef1476787c977243b27c7   # record 7: char_id 0x10, level 20, team 1
patch buf1+0x2c=17a5175affff   # position 7: (23, 23)
patch *data_fd2_tile_event_data_table_ptr+0x153=0213a8d81e863e5810ff207bff99bcdf02486888c878293c2ac8   # record 8: char_id 0x13, level 30, team 2
patch buf1+0x32=18a5115affff   # position 8: (24, 17)
patch *data_fd2_tile_event_data_table_ptr+0x16d=0016a9d728ff4fb9ff014affd6aacdf013496989c7792e3d2dc9   # record 9: char_id 0x16, level 40, team 0, item_ids[0] empty
patch buf1+0x38=28a5025affff   # position 9: (40, 2)
patch *data_fd2_tile_event_data_table_ptr+0x187=0119aad632d65eff6014ff863ebbde01244a6a8ac67a333e30ca   # record 10: char_id 0x19, level 50, team 1
patch buf1+0x3e=02a5285affff   # position 10: (2, 40)
patch *data_fd2_tile_event_data_table_ptr+0x1a1=021cabd53c3e581000ff7bb3ffccef12354b6b8bc57b383f33cb   # record 11: char_id 0x1C, level 60, team 2
patch buf1+0x44=3ca53c5affff   # position 11: (60, 60)
patch *data_fd2_tile_event_data_table_ptr+0x1bb=001eacd4634fb930ff4a7fff5edd0023464c6c8cc47c3d4036cc   # record 12: char_id 0x1E, level 99, team 0
patch buf1+0x4a=64a5645affff   # position 12: (100, 100)
patch *data_fd2_tile_event_data_table_ptr+0x1d5=011fadd364ffbaff1457ff3e58ee1134574d6d8dc37d424139cd   # record 13: char_id 0x1F, level 100, team 1, item_ids[0] empty
patch buf1+0x50=07a5075affff   # position 13: (7, 7)
patch *data_fd2_tile_event_data_table_ptr+0x1ef=0203aed27f58100020ffb34fffff2245684e6e8ec27e47423cce   # record 14: char_id 0x03, level 127, team 2
patch buf1+0x56=08a5075affff   # position 14: (8, 7)
patch *data_fd2_tile_event_data_table_ptr+0x209=0007afd180b93001ff7fd6ffba103356794f6f8fc17f4c433fcf   # record 15: char_id 0x07, level 128, team 0
patch buf1+0x5c=07a5085affff   # position 15: (7, 8)
patch *data_fd2_tile_event_data_table_ptr+0x223=010bb0d0c8ba60ff5786ff58102144678a507090c080514442d0   # record 16: char_id 0x0B, level 200, team 1
patch buf1+0x62=0fa5015affff   # position 16: (15, 1)
patch *data_fd2_tile_event_data_table_ptr+0x23d=020fb1cfffff00207bff4fb9ff3255789b517191bf81564545d1   # record 17: char_id 0x0F, level 255, team 2, item_ids[0] empty
patch buf1+0x68=01a50f5affff   # position 17: (1, 15)
patch *data_fd2_tile_event_data_table_ptr+0x257=0014b2ce0030014affd65eff60436689ac527292be825b4648d2   # record 18: char_id 0x14, level 0, team 0
patch buf1+0x6e=14a50a5affff   # position 18: (20, 10)
patch *data_fd2_tile_event_data_table_ptr+0x271=011bb3cd016014ff863eff100054779abd537393bd8360474bd3   # record 19: char_id 0x1B, level 1, team 1
patch buf1+0x74=0ba5135affff   # position 19: (11, 19)
patch *data_fd2_tile_event_data_table_ptr+0x28b=0244b4cc0500207bb3ffb930ff6588abce547494bc8465484ed4   # record 20: char_id 0x44, level 5, team 2
patch buf1+0x7a=04a5045affff   # position 20: (4, 4)
patch *data_fd2_tile_event_data_table_ptr+0x2a5=0045b5cb32ff4a7fff5ebaff147699bcdf557595bb856a4951d5   # record 21: char_id 0x45, level 50, team 0, item_ids[0] empty
patch buf1+0x80=06a5025affff   # position 21: (6, 2)
patch *data_fd2_tile_event_data_table_ptr+0x2bf=0146b6caff1457ff3e58ff002087aacdf0567696ba866f4a54d6   # record 22: char_id 0x46, level 255, team 1
patch buf1+0x86=02a5065affff   # position 22: (2, 6)
patch *data_fd2_tile_event_data_table_ptr+0x2d9=024bb7c908207bb34fff3001ff98bbde01577797b987744b57d7   # record 23: char_id 0x4B, level 8, team 2
patch buf1+0x8c=09a5095affff   # position 23: (9, 9)
patch *data_fd2_tile_event_data_table_ptr+0x2f3=004cb8c83c4a7fd6ffba60ff57a9ccef12587898b888794c5ad8   # record 24: char_id 0x4C, level 60, team 0
patch buf1+0x92=0da5055affff   # position 24: (13, 5)
patch *data_fd2_tile_event_data_table_ptr+0x30d=014db9c700ff86ff5810ff207bbadd0023597999b7897e4d5dd9   # record 25: char_id 0x4D, level 0, team 1, item_ids[0] empty
patch buf1+0x98=05a50d5affff   # position 25: (5, 13)
patch *data_fd2_tile_event_data_table_ptr+0x327=0250bac60a7bb3017b3eba017bcbee11345a7a9ab68a834e60da   # record 26: char_id 0x50, level 10, team 2
patch buf1+0x9e=10a5105affff   # position 26: (16, 16)
patch *data_fd2_tile_event_data_table_ptr+0x341=0055bbc5637fd65eff6014ff86dcff22455b7b9bb58b884f63db   # record 27: char_id 0x55, level 99, team 0
patch buf1+0xa4=12a5035affff   # position 27: (18, 3)
patch *data_fd2_tile_event_data_table_ptr+0x35b=015abcc401863eff1000ff7bb3ed1033565c7c9cb48c8d5066dc   # record 28: char_id 0x5A, level 1, team 1
patch buf1+0xaa=03a5125affff   # position 28: (3, 18)
patch *data_fd2_tile_event_data_table_ptr+0x375=0260bdc30fff4fb930ff4a7ffffe2144675d7d9db38d925169dd   # record 29: char_id 0x60, level 15, team 2, item_ids[0] empty
patch buf1+0xb0=15a5155affff   # position 29: (21, 21)
patch *data_fd2_tile_event_data_table_ptr+0x38f=0066bec264d65ebaff1457ff3e0f3255785e7e9eb28e97526cde   # record 30: char_id 0x66, level 100, team 0
patch buf1+0xb6=1ea5005affff   # position 30: (30, 0)
patch *data_fd2_tile_event_data_table_ptr+0x3a9=016cbfc1013e58ff0020ffb34f204366895f7f9fb18f9c536fdf   # record 31: char_id 0x6C, level 1, team 1
patch buf1+0xbc=00a51e5affff   # position 31: (0, 30)
patch *data_fd2_tile_event_data_table_ptr+0x3c3=0270c0c0144fb93001ff7fd6ff3154779a6080a0b090a15472e0   # record 32: char_id 0x70, level 20, team 2
patch buf1+0xc2=32a5195affff   # position 32: (50, 25)
patch *data_fd2_tile_event_data_table_ptr+0x3dd=0079c1bf7fffba60ff5786ff58426588ab6181a1af91a65575e1   # record 33: char_id 0x79, level 127, team 0, item_ids[0] empty
patch buf1+0xc8=19a5325affff   # position 33: (25, 50)
patch *data_fd2_tile_event_data_table_ptr+0x3f7=017fc2be025810ff207bff4fb9537699bc6282a2ae92ab5678e2   # record 34: char_id 0x7F, level 2, team 1
patch buf1+0xce=0ea50e5affff   # position 34: (14, 14)
patch *data_fd2_tile_event_data_table_ptr+0x411=0280c3bd1eb930014affd65eff6487aacd6383a3ad93b0577be3   # record 35: char_id 0x80, level 30, team 2
patch buf1+0xd4=11a5085affff   # position 35: (17, 8)
patch *data_fd2_tile_event_data_table_ptr+0x42b=0084c4bc80ba6014ff863eff107598bbde6484a4ac94b5587ee4   # record 36: char_id 0x84, level 128, team 0
patch buf1+0xda=08a5115affff   # position 36: (8, 17)
patch *data_fd2_tile_event_data_table_ptr+0x445=0185c5bb03ff00ff7bb3ffb93086a9ccef6585a5ab95ba5981e5   # record 37: char_id 0x85, level 3, team 1, item_ids[0] empty
patch buf1+0xe0=13a5135affff   # position 37: (19, 19)
patch *data_fd2_tile_event_data_table_ptr+0x45f=0286c6ba2830014a7fff5ebaff97badd006686a6aa96bf5a84e6   # record 38: char_id 0x86, level 40, team 2
patch buf1+0xe6=16a5065affff   # position 38: (22, 6)
patch *data_fd2_tile_event_data_table_ptr+0x479=0087c7b9c8601457ff3e58ff00a8cbee116787a7a997c45b87e7   # record 39: char_id 0x87, level 200, team 0
patch buf1+0xec=06a5165affff   # position 39: (6, 22)
```
