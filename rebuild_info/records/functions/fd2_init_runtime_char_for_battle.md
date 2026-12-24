# fd2_init_runtime_char_for_battle

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、唯一呼叫者 fd2_place_spawn_group_and_dump_tmp 以 `ADD ESP,0x8` 清除）：角色出場紀錄索引，乘 6 取 `data_fd2_chapter_char_spawn_pos_table` 的希望出場座標，乘 0x1A 加 0x83 取 `data_fd2_chapter_battle_setup_ptr` 區塊中的出場紀錄；呼叫者傳入 +0x15 byte 與自己參數相同的紀錄索引。依據：00010be4-00010bf3, 00010c85, 00010d6c, 00010d79
- 第 2 個堆疊參數（入口 ESP +8）：已開啟的肖像資源檔（FDICON.B24）FILE*，只以第 2 個參數傳給 fd2_load_map_sprites_to_cache。依據：00010bec, 00010ece, 00010ed6
- 沒有回傳值：結尾 INC `data_fd2_battle_runtime_char_count` 後落入 fd2_noop_stub_1011 的共用結尾，EAX 是 fd2_recalculate_combat_stats 留下的值，呼叫者在 0x10BF3 之後不使用 EAX。依據：00011003, 0001100b, 00011011, 00010bf3

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI／EBP 與 `SUB ESP,0x34` 框架，其餘是一般 cdecl 呼叫、框架變數與欄位複製，結尾落入與 fd2_ai_walk_to_target_tile 共用的 `ADD ESP,0x34`／POP／RET 尾段。依據：00010c50-00010c5e, 00010ca3-00010cb4, 0001100b, 00011011

## 時序敏感
- 否：只在戰場初始化（含回合事件援軍）時對每個符合的出場紀錄呼叫一次，掃描地圖一次並填一筆 runtime_char，沒有硬體存取，不在每個畫格執行。依據：00010bcc-00010bf6, 00010cc6-00010d4c

## 計算類函式
- 是：從角色編號與等級計算初始 HP、MP、AP、DP、DX：編號小於 0x44 時 HP/MP = base 值 + growth 最小成長 ×（等級 −1）、AP/DP/DX = base 值 + growth 最小成長 × 等級，0x44 起則以 enemy_data 各欄 × 等級，結果截成 16 bit；另以曼哈頓距離在空格中選出場位置（距離相等時後掃到的格勝出）；編號、等級與地圖狀態的輸入空間大，要以函式級模擬差分確認。依據：00010cc6-00010d4c, 00010d99, 00010db4-00010e20, 00010e42-00010eb9, 00010fe1-00010ff9

## 痕跡候選
- 出場位置表每筆 6 byte 只讀 +2、+4 兩個 byte。依據：00010c91, 00010c94, 00010c9b
- 本函式不讀出場紀錄的 +0x03、+0x14、+0x15、+0x19（+0x15 由呼叫者讀來篩選）。依據：00010d79-00010fcb, 00010be4
- 出場紀錄 +0x05 是 0xFF 的分支把背包第 1 格旗標寫成 0x80，但不寫 +0x0D 道具編號，那個 byte 保留原值。依據：00010f27-00010f35
- `data_fd2_chapter_spawn_exact_position_flag` 為 0 而且地圖上沒有任何未標 0x40 且距離 ≤ 0xFF 的格時，框架 −0x24、−0x1C 的出場座標沒有被寫入就在 0x10EBD、0x10EC7 讀出。依據：00010cc0, 00010d24-00010d48, 00010ebd, 00010ec7
- 最小距離的初值 0xFF 在旗標判斷之前就寫進框架 −0x14，`data_fd2_chapter_spawn_exact_position_flag` 不為 0 時這個值寫了沒有人讀。依據：00010c61, 00010cc0, 00010d4e
- 每個通過判斷的格，距離都算兩次：比較用一次、存入最小距離時再呼叫 abs 兩次重算。依據：00010d04-00010d20, 00010d2a-00010d40
- 角色紀錄 +0x09 寫 0，沒有任何函式讀它（`runtime_char.reserved_09`）。依據：00010f02

## 只以位址傳出的堆疊實體
- 無：框架 −0x44 起 0x34 byte 的區域變數只以 [ESP+n] 直接讀寫，沒有把堆疊位址複製到其他暫存器或傳給任何函式。依據：00010c5e, 00010ece, 00010ed2
