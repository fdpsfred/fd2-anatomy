# 新遊戲路徑上名單每筆的 +0～+4

- 範圍：整局差分（`tools/wgd/`）從標題 START 開始新遊戲的案例 `ch01_new_game` 的全部檢查點。
- 對象：`ROSTER` 區塊（`data_fd2_shared_menu_party_roster_buffer_ptr`，0x53BF7 指向的 0xA00 byte 名單）每 0x50 byte 一筆的 +0x00～+0x04，也就是 runtime_char 版面的 `pos_x`、`pos_y`、`sprite_state[3]`；條件是案例名稱。
- 理由：
  - 名單由 `main` 以 `malloc(0xA00)` 配置、不初始化（0x25D54～0x25D61）。新遊戲時 `fd2_main_menu_dispatcher` 把隊伍人數設為 0（0x25EFA），第 1 章的 init 逐一呼叫 `fd2_init_runtime_char_from_base_growth`（0x112A5）建立隊員：它寫入的第一個 byte 是 0x11337 的 `[ESI+0x5]`，整個函式沒有寫 +0～+4，留給呼叫端。
  - 原版引用名單指標的 28 處中，新遊戲路徑上執行到的（以區塊涵蓋名單 `tests/wgd/blocks/ch01_new_game.txt` 中入口區塊被執行過的函式對照）除了 `fd2_init_runtime_char_from_base_growth`，只有下列五個，它們也都不寫這一段：`fd2_recompute_runtime_char_total_stats`（0x1145A）只寫 +0x48 起的屬性；`fd2_find_char_by_id_or_template`（0x12C60）只讀 +0x08，並可能把對話說話者指標指向名單筆；`fd2_load_chapter_battle_data` 在 0x10A77～0x10A7B 把整筆 0x50 byte 複製進 runtime_char，隨即在 0x10A8A～0x10AA9 改寫 runtime_char 那邊的 +0～+4（+0、+1 取自出生位置表，+2 取自 0x11019 的回傳值，+3、+4 寫 0），所以名單的這 5 byte 不會流進戰場狀態；`main` 只在 0x25D61 寫指標；`fd2_main_menu_dispatcher` 對名單的引用（0x26050）在讀檔分支，新遊戲分支不碰名單。
  - 說話者指向名單筆時不會讀 +0、+1：`fd2_find_char_by_id_or_template` 只在戰場上沒有同 id 的單位時才改找名單，這時回傳 −1，對話腳本的呼叫端因此把 `fd2_play_dialog_open_animation`（0x165AC）的第三個參數設為 0；這個函式在 0x165B9 遇到 0 就跳到 0x166A1，位置參數只在不為 0 的分支（0x165CE、0x165D2）傳給 `fd2_pan_cursor_to_tile_animated`。
  - 所以這 5 byte 在新遊戲路徑上是 `main` 配置時的堆積殘值。實測原版、重建版與涵蓋率版的 4 名隊員這段在三個檢查點（按 START 前、抵達戰場、戰場靜置後）完全沒變，只有第 0 筆不同（+0～+2 依序是原版 `dc f9 19`、重建版 `cc 09 20`、涵蓋率版 `cc 99 19`，原版對重建版差在 +0～+2，原版對涵蓋率版差在 +0、+1），反映各自不同的堆積配置；runtime_char 那邊的對應 byte 三邊相同。
  - 從戰場存檔或城鎮欄位出發的案例，名單整塊來自存檔內容，兩邊相同，不在這項例外的範圍。這段殘值要到章末 `fd2_save_runtime_char_to_template` 把 runtime_char 整筆 0x50 byte 寫回名單時才被覆寫，而 `ch01_new_game` 停在 CH01 戰場的第一次等待，沒有走到章末，所以條件用案例名稱而不是遊戲狀態：CH01 戰場上的回合、人數等狀態與從戰場存檔出發時無法區分。這項例外只對停在章末之前的排程成立；這個案例的排程若延長到章末之後，要先改寫這份紀錄，否則章末寫回名單後這段的差異會被遮掉。
- 判斷者：agent

## 整局差分

| 欄位 | 條件 |
| --- | --- |
| ROSTER[0x50:0x00-0x04] | `CASE=ch01_new_game` |
