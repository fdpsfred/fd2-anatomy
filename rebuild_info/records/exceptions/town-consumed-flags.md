# 城鎮階段的事件已觸發旗標區塊

- 範圍：整局差分（`tools/wgd/`）的全部案例，城鎮地點選單與出戰編成畫面上的檢查點，也就是 runtime_char 指標為 0（城鎮）或指向隊伍 roster 緩衝區（編成）時；城鎮選單巨集走過商店、酒店、教會的服務之後回到地點選單的檢查點也在內。
- 對象：`CONSUMED` 區塊，也就是 `data_fd2_chapter_event_state_ptr`（0x53AD5）指向的 0x20 byte 堆積區塊；條件是 runtime_char 區塊的可用長度（`RUNCHAR_ALLOC`）為 0 或 0xA00。
- 理由：
  - 這塊由 `main` 在 0x25D33～0x25D3D 以 `malloc(0x20)` 配置並寫進指標，沒有初始化。指標的寫入只有這一處，其餘引用全是讀指標。整塊寫入區塊內容的只有兩處：`fd2_init_battle_state_for_chapter` 的 `memset(ptr, 0, 0x20)`（0x20607～0x20611）與讀戰場存檔的 `fd2_load_save_and_init_engine` 的 `memmove(ptr, 存檔, 0x20)`（0x10319～0x10328）；其餘的寫入是逐 byte 設旗標，都在下一點列出的戰場與事件函式裡。
  - 經指標存取這塊的其他函式都是戰場與事件函式：`fd2_handle_tile_event_interaction`、`fd2_tick_tile_event_animations`、`fd2_enemy_turn_action_dispatcher`、戰場的系統選單存檔（`fd2_field_menu_status_save_load_quit_dispatch`）、各章的 `_end`／`_post_action` 與事件處理函式。城鎮選單、城鎮的服務（買、賣、裝備、贈送、狀態、酒店存檔、復活、轉職）、編成畫面、章節開場與標題都沒有引用它：23 個城鎮選單巨集案例（`tests/wgd/cases.tsv` 的 `chNN_town_menu`）的涵蓋名單聯集共 137 個遊戲函式，原版引用 0x53AD5 的 61 處所屬的函式中，只有 `main`（0x25D3D 寫指標）在這 137 個裡。酒店存檔（`fd2_save_current_state_to_slot`）也不讀它，所以城鎮存檔不帶這塊。
  - 每次進入戰場，區塊在被讀之前就整塊寫過（新章節走 `fd2_init_battle_state_for_chapter`，讀戰場存檔走 `fd2_load_save_and_init_engine`），所以城鎮與編成階段的內容不影響之後的任何行為；打完一場戰鬥再回到城鎮時區塊裡留著那場戰鬥的旗標，同樣在下一次進戰場時先被整塊覆寫，也不算遊戲狀態。從城鎮存檔出發時它是堆積殘值：29 個城鎮到戰場案例（`tests/wgd/cases.tsv` 的 `chNN_town`）的 38 個地點選單與編成畫面檢查點上，兩邊的這個區塊都不同，不同的位置都是堆積空閒串列的指標，其餘 byte 相同：指向 DGROUP 內串列頭的原版 0x0019B7CC 對重建版 0x0019EB2C，指向堆積內的 0x00209014 對 0x00206014、0x0020D55C 對 0x0020A55C（兩種指標為什麼不同，見 `title-attract-runtime-char.md`）；同一批案例的戰場檢查點上兩邊全部相同。23 個城鎮選單巨集案例的每個檢查點都在地點選單上（runtime_char 可用長度 0），原版對重建版、原版對涵蓋率版共 920 個檢查點，每一個檢查點上這個區塊兩邊都不同，其他欄位全部相同。
  - 條件的依據：城鎮地點選單上 runtime_char 指標是 0（`fd2_chapter_transition_menu` 在 0x2CB1B 寫 0）；編成畫面期間指標暫時指向隊伍 roster 緩衝區（戰鬥章 0x2CCCC～0x2CCDB，劇情章在 `fd2_enter_town_facility` 內），那塊由 `main` 唯一一次 `malloc(0xA00)` 配置，可用長度 0xA00。戰場上指標指向 0x1E00 的戰場陣列，不符合條件。
- 判斷者：agent

## 整局差分

| 欄位 | 條件 |
| --- | --- |
| CONSUMED | `RUNCHAR_ALLOC=0` |
| CONSUMED | `RUNCHAR_ALLOC=0xA00` |
