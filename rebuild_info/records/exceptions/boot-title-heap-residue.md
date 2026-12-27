# 開機後第一次標題主選單的名單與事件已觸發旗標區塊

- 範圍：整局差分（`tools/wgd/`）的全部案例，開機後還沒有讀檔、也還沒有開始新遊戲時的標題主選單檢查點。
- 對象：`ROSTER` 區塊，也就是 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x53BF7）指向的 0xA00 byte 名單，以及 `CONSUMED` 區塊，也就是 `data_fd2_chapter_event_state_ptr`（0x53AD5）指向的 0x20 byte 事件已觸發旗標；條件是 runtime_char 指向標題 attract 的 0xA0 區塊（`RUNCHAR_ALLOC=0xA0`）、回合數（`data_fd2_battle_turn_counter`，0x53BEF）為 0、選單隊伍人數（`data_fd2_shared_menu_party_member_count`，0x53BFB）為 0。
- 理由：
  - 兩塊都由 `main` 以 `malloc` 配置、不初始化：名單在 0x25D54 `PUSH 0xA00`、0x25D59 `CALL malloc`、0x25D61 寫指標；事件已觸發旗標在 0x25D33～0x25D3D（`malloc(0x20)`）。兩個指標的寫入都只有 `main` 這一處。
  - 開機到標題主選單之間執行的是 `main` 與 `fd2_title_attract_and_main_menu`。原版引用 0x53BF7 的 28 處與引用 0x53AD5 的 61 處中，屬於這兩個函式的只有 `main` 的兩處指標寫入；`fd2_main_menu_dispatcher` 對名單的引用（0x26050）在標題選單返回後的讀檔分支。所以這時兩塊的內容都是堆積殘值。實測 `ch01_new_game` 的這個檢查點上，名單第 0 筆不同的 byte 原版對重建版是 +1、+2、+5，原版對涵蓋率版是 +1、+2、+5、+6，事件已觸發旗標區塊也有多個 byte 不同；不同的都是殘留的位址（堆積空閒串列與堆積內的指標），各執行檔的位址不同；名單不同的位置超出 +0～+4，所以整塊不比對。
  - 條件的依據：名單內容只在讀戰場存檔（`fd2_load_save_and_init_engine`）、讀城鎮欄位（`fd2_main_menu_dispatcher` 的讀檔分支、`fd2_load_state_from_selected_slot`）、新遊戲建立隊員（`fd2_init_runtime_char_from_base_growth`）與之後的戰場、城鎮流程中寫入。前兩者在 0x1041E、0x26070、0x3031F 寫入非 0 的隊伍人數，新遊戲每建立一名隊員就在 0x1144C 把人數加 1；回合數只由 `fd2_load_save_and_init_engine`（0x103DF）與 `fd2_init_battle_state_for_chapter`（0x2066E）寫入，並在 `fd2_run_full_turn_cycle`（0x1A5B9）遞增，進過戰場或讀過戰場存檔就不是 0。所以標題主選單上人數與回合數都是 0，表示還沒有任何流程寫過名單；事件已觸發旗標同理（它只在戰場與事件函式中寫入，見 `town-consumed-flags.md`）。戰敗後的標題主選單保留戰敗前的回合數，不符合條件。
  - 離開標題後，兩塊在被讀之前都會整塊或逐筆寫過：新遊戲由 `fd2_init_runtime_char_from_base_growth` 建立每名隊員、由 `fd2_init_battle_state_for_chapter` 清空事件已觸發旗標；讀檔以存檔內容整塊覆寫。新遊戲路徑上名單每筆沒有寫到的 +0～+4 另見 `new-game-roster-position-bytes.md`。
- 判斷者：agent

## 整局差分

| 欄位 | 條件 |
| --- | --- |
| ROSTER | `RUNCHAR_ALLOC=0xA0 data_fd2_battle_turn_counter=0 data_fd2_shared_menu_party_member_count=0` |
| CONSUMED | `RUNCHAR_ALLOC=0xA0 data_fd2_battle_turn_counter=0 data_fd2_shared_menu_party_member_count=0` |
