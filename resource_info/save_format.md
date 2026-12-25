# FD2.SAV 存檔格式

存檔大小固定 22987 bytes（`0x59CB`，常數 `SAVE_FILE_SIZE`）。每次讀寫都是整個檔案一次讀入或寫出。
檔案內容在磁碟上是加擾過的，要先還原（見「加擾與 checksum」）才能照本檔的位移讀欄位。

檔案分兩個獨立區段，寫入時機與讀回的地方不同：

| 區段 | 內容 | 寫入 | 讀回 |
| --- | --- | --- | --- |
| 戰場存檔，`0x0000..0x312A` | 戰鬥進行中的完整狀態，只有一份 | 戰場選單的存檔：`fd2_field_menu_status_save_load_quit_dispatch @ 0x19DF7` | `fd2_load_save_and_init_engine @ 0x10010`，由標題選單的第 3 個選項或戰場選單的讀檔呼叫 |
| 4 個 slot，`0x312B` 起 | 兩場戰鬥之間的隊伍與進度 | `fd2_save_current_state_to_slot @ 0x30012`，由城鎮酒店的存檔，或沒有城鎮的章節在戰前詢問是否存檔時呼叫 | 標題選單的第 2 個選項：`fd2_main_menu_dispatcher @ 0x25EBB`；城鎮酒店的讀檔：`fd2_load_state_from_selected_slot @ 0x301F4` |

寫入其中一段時，會先讀入並還原舊檔，只覆寫自己的那一段，另一段照舊保留。還沒有 `FD2.SAV` 時：

- 存 slot：整個緩衝區先填 `0xFF`，所以其他 slot 與戰場存檔都是「沒有存檔」。
- 存戰場：只把 4 個 slot 的章節 byte 設成 `0xFF`，其他沒有寫到的位置是配置緩衝區時殘留在記憶體裡的內容。

## 整體 layout

```
offset     size      內容
+0x0000    0x312B    戰場存檔（save_battle_state，下表）
+0x312B    0xA28     slot 0（save_slot_record，2600 bytes）
+0x3B53    0xA28     slot 1
+0x457B    0xA28     slot 2
+0x4FA3    0xA28     slot 3
+0x59C7    u32       checksum（檔案的最後 4 bytes，與 slot 3 的尾端重疊）
+0x59CB    檔案結尾
```

`0x312B + 4 × 0xA28 = 0x59CB`，4 個 slot 剛好排到檔案結尾，checksum（常數 `SAVE_FILE_CHECKSUM_OFFSET`）
沒有自己的空間，而是落在 slot 3 尾端未使用的區域，也就是 slot 內的 `+0xA24..+0xA27`。

這些 struct 與常數都定義在 `src/include/save.h`。

## 戰場存檔（0x0000 .. 0x312A）

struct 是 `save_battle_state`；`+0x30C3` 起的單一數值是其中的 `scalars`（`save_battle_scalars`）。

```
offset     size      欄位與對應的 global
+0x0000    0x8A3     battle_setup               data_fd2_chapter_battle_setup_ptr 指向的章節戰場設定
+0x08A3    0xA00     roster                     data_fd2_shared_menu_party_roster_buffer_ptr 指向的隊伍名單
                                                （32 筆 runtime_char，每筆 0x50）
+0x12A3    0x1E00    battle_chars               data_fd2_battle_runtime_char_array_ptr 指向的戰場角色陣列
                                                （96 筆 runtime_char 的空間）
+0x30A3    0x20      chapter_event_state        data_fd2_chapter_event_state_ptr 指向的章節事件狀態
+0x30C3    u8        turn_counter               data_fd2_battle_turn_counter
+0x30C4    u8        runtime_char_count         data_fd2_battle_runtime_char_count
+0x30C5    u8        chapter_id                 data_fd2_chapter_current_chapter_id
+0x30C6    u8        view_window_origin_x       data_fd2_battle_view_window_origin_x
+0x30C7    u8        view_window_origin_y       data_fd2_battle_view_window_origin_y
+0x30C8    u8        cursor_world_x             data_fd2_battle_cursor_world_x
+0x30C9    u8        cursor_world_y             data_fd2_battle_cursor_world_y
+0x30CA    u8        cursor_screen_x            data_fd2_battle_cursor_screen_x
+0x30CB    u8        cursor_screen_y            data_fd2_battle_cursor_screen_y
+0x30CC    u8        party_member_count         data_fd2_shared_menu_party_member_count
+0x30CD    i32       party_gold                 data_fd2_shared_party_total_gold
+0x30D1    u8        game_speed_flag            data_fd2_ui_game_speed_flag
+0x30D2    u8        terrain_hud_user_enabled   data_fd2_ui_terrain_hud_user_enabled
+0x30D3    u8        bgm_enabled_flag           data_fd2_audio_bgm_enabled_flag
+0x30D4    u8        sfx_enabled_flag           data_fd2_audio_sfx_enabled_flag
+0x30D5    0x56      reserved_30d5              未使用（86 bytes），沒有程式單獨讀寫
```

- `battle_chars` 只寫入、讀回前 `runtime_char_count` 筆，其餘位置留著舊檔的內容。`runtime_char_count`
  是戰場角色陣列的筆數（我方、友軍、敵方合計），`party_member_count` 才是隊伍人數。
- `chapter_id` 是章號減 1。它是 `0xFF` 時代表沒有戰場存檔，標題選單不顯示讀戰場存檔的第 3 個選項。
- 地圖本身不在存檔裡，讀檔時依 `chapter_id` 從 `FDFIELD.DAT` 重新載入。

## Slot layout（每個 0xA28 bytes）

slot `n` 從檔案的 `0x312B + n × 0xA28` 開始，struct 是 `save_slot_record`。

```
offset     size      欄位與對應的 global
+0x000     0xA00     roster                     data_fd2_shared_menu_party_roster_buffer_ptr 指向的隊伍名單
                                                （32 筆 runtime_char，與戰場存檔的 roster 同一種內容）
+0xA00     u8        chapter_id                 data_fd2_chapter_current_chapter_id
+0xA01     u8        party_member_count         data_fd2_shared_menu_party_member_count
+0xA02     i32       party_gold                 data_fd2_shared_party_total_gold
+0xA06     u8        terrain_hud_user_enabled   data_fd2_ui_terrain_hud_user_enabled
+0xA07     u8        game_speed_flag            data_fd2_ui_game_speed_flag
+0xA08     u8        bgm_enabled_flag           data_fd2_audio_bgm_enabled_flag
+0xA09     u8        sfx_enabled_flag           data_fd2_audio_sfx_enabled_flag
+0xA0A     0x1E      reserved_a0a               未使用（30 bytes），沒有程式單獨讀寫
```

- `chapter_id` 是章號減 1；`0xFF`（`SAVE_SLOT_EMPTY`）代表空的 slot。
- `terrain_hud_user_enabled` 與 `game_speed_flag` 的先後順序和戰場存檔相反。
- slot 3 的 `reserved_a0a` 最後 4 bytes 就是整個檔案的 checksum，每次存檔都會改寫。

## 加擾與 checksum

整個檔案（`0x59CB` bytes，包含 checksum）都經過 `fd2_save_crypt_buffer @ 0x4DBD8` 加擾：用固定的 16-bit
初始狀態 `0xA5` 產生一串 byte，逐一與檔案內容 XOR。每處理一個 byte 之前先更新狀態：

```
state = ROL16(state + 0x9014, 3)
byte  = byte XOR (state 的低 8 bits)
```

因為只是與固定的數列 XOR，再做一次就會還原，加擾與還原是同一個函式。

checksum 是還原後的內容中 `0x0000..0x59C6` 每個 byte（無號）的 32-bit 總和，由
`fd2_save_compute_checksum @ 0x4DBB9` 計算。

- 寫入：填好內容 → 算 checksum 寫進 `+0x59C7` → 整檔加擾 → 寫檔。
- 讀入：讀檔 → 整檔還原 → 取用欄位。是否比對 checksum 依讀取的地方而不同：
  - 標題選單：不符時當成沒有存檔，只顯示新遊戲一個選項。
  - 讀戰場存檔：不符時顯示「戰況記錄被破壞了，放棄讀取！」，但按鍵後仍用同一份內容繼續載入。
  - 讀 slot：不比對。

程式中存讀檔的流程與開啟 `FD2.SAV` 的位置見 [`program_info/save.md`](../program_info/save.md)。
