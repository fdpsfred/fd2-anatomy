# 存檔與讀檔

遊戲只有一個存檔檔案 `FD2.SAV`，裡面分成一份戰場存檔與 4 個 slot。本檔說明存讀檔的入口、流程與 slot 選擇畫面。檔案的 byte 佈局、加擾方式與 checksum 的算法見 [resource_info/save_format.md](../resource_info/save_format.md)。

- 戰場存檔記錄戰鬥進行中的狀態，在戰場選單存讀，標題選單的 CONTINUE 也讀它。
- slot 記錄兩場戰鬥之間的隊伍與進度，在城鎮酒店或沒有城鎮的章節開戰前存，由標題選單的 LOAD 或城鎮酒店讀回。

## 相關函式

| 位址 | 名稱 | 檔案 | 用途 |
| --- | --- | --- | --- |
| 0x19DF7 | `fd2_field_menu_status_save_load_quit_dispatch` | `src/ui_menu/menufld.c` | 戰場選單的「狀態／存檔／讀檔／離開」；戰場存檔由它寫入 |
| 0x10010 | `fd2_load_save_and_init_engine` | `src/life/main.c` | 讀取戰場存檔，重新載入那一章的資源並回到戰場 |
| 0x1F894 | `fd2_title_attract_and_main_menu` | `src/anim/aniend.c` | 標題畫面；檢查 `FD2.SAV`，決定標題選單有幾個選項 |
| 0x25EBB | `fd2_main_menu_dispatcher` | `src/life/main.c` | 執行標題選單選中的項目；LOAD 的讀取寫在這裡 |
| 0x30012 | `fd2_save_current_state_to_slot` | `src/save/save.c` | 把隊伍與進度存進選中的 slot |
| 0x301F4 | `fd2_load_state_from_selected_slot` | `src/save/save.c` | 城鎮酒店的讀檔 |
| 0x30550 | `fd2_save_slot_selector_ui` | `src/save/save.c` | slot 選擇畫面，由上面三個存讀 slot 的函式共用 |
| 0x30437 | `fd2_render_save_slot_grid` | `src/gfx/rndmenu.c` | 畫出 slot 選擇畫面的 4 列文字 |
| 0x4DBB9 | `fd2_save_compute_checksum` | `src/save/save.c` | 計算 checksum |
| 0x4DBD8 | `fd2_save_crypt_buffer` | `src/save/save.c` | 加擾與還原，兩個方向是同一個函式 |
| 0x11506 | `fd2_save_runtime_char_to_template` | `src/save/save.c` | 章節結束時把戰場上的角色狀態寫回隊伍名單，不讀寫檔案 |

## 標題選單

`fd2_title_attract_and_main_menu` 只讀取 `FD2.SAV`，不寫入。選項的數量依檔案內容決定（0x1FD81–0x1FE1B）：

| `FD2.SAV` 的狀況 | 顯示的選項 |
| --- | --- |
| 檔案不存在，或 checksum 不符 | START |
| checksum 正確，沒有戰場存檔 | START、LOAD |
| checksum 正確，有戰場存檔 | START、LOAD、CONTINUE |

有沒有戰場存檔，看的是戰場存檔的 `chapter_id`（`+0x30C5`），`0xFF` 代表沒有。

選定之後由 `fd2_main_menu_dispatcher` 執行：

- START：章節設成第 1 章、隊伍人數設成 0，執行第 1 章的開場。
- LOAD：開啟 slot 選擇畫面。選到有存檔的 slot 就還原隊伍與進度，再進入 `fd2_chapter_transition_menu`（0x2CAD7），也就是那一章開戰前的城鎮或存檔詢問。按 Esc 則回到標題畫面。
- CONTINUE：以 `fd2_load_save_and_init_engine` 讀取戰場存檔，直接回到戰場。

LOAD 先把 slot 的內容複製進遊戲狀態，才檢查它是不是空的（0x2602C–0x260A9）。所以選了空的 slot、再按 Esc 回標題選 START 時，新遊戲會沿用空 slot 裡的四個選項設定：金錢、章節與隊伍人數會重設，音樂、音效、遊戲速度與地形資訊的設定不會。空 slot 的內容是 `0xFF` 時，遊戲速度與地形資訊的選項以 XOR 1 切換（0x173A5、0x173BA），值不會變回 0，因此無法切回一般速度，也關不掉地形資訊。這是依 asm 得出的結果，未能以 runtime 確認。

## 戰場存檔

### 寫入

戰場選單開啟時，只要場上有一個活著的單位在這回合行動過，「存檔」就不能選（0x19E79–0x19EAC）。

玩家回答「要記錄戰況嗎？」選「是」之後，程式讀入並還原舊檔，把目前的狀態寫進戰場存檔那一段，算好 checksum、加擾，再寫回整個檔案，最後顯示「戰況已被記錄了！」（0x19F7A–0x1A155）。

### 讀取

戰場選單的「讀檔」只要 `FD2.SAV` 開得起來就能選（0x19E25–0x19E71）。它與標題選單的 CONTINUE 呼叫同一個 `fd2_load_save_and_init_engine`，流程是：

1. 讀檔並還原，比對 checksum。不符時只顯示損壞的訊息，按鍵後仍然繼續載入。
2. 取回隊伍名單、章節與章節戰場設定，依章節重新載入背景、對話、地圖與地形。地圖不在存檔裡。
3. 取回戰場上的單位與章節事件狀態，依單位的 `form_id` 重建地圖小圖快取，並寫一份到 `FD2.TMP`。
4. 取回回合數、視窗與游標位置、隊伍人數、金錢與四個選項設定。
5. 播放這一章我方回合的音樂，淡入畫面並顯示回合數。

讀取時不檢查 `chapter_id` 是不是 `0xFF`（0x10143）。標題選單會先擋下這種檔案，戰場選單則不會：如果 `FD2.SAV` 是存 slot 時新建的，而且從來沒有存過戰場，在戰場上選「讀檔」就會把填滿 `0xFF` 的內容當成戰場存檔載入。後果未能以 runtime 確認。原版 bug 的說明集中在 [known_bugs.md](known_bugs.md)。

## Slot 存檔

### 寫入

`fd2_save_current_state_to_slot` 有兩個呼叫者：

- 城鎮酒店的「存檔」：`fd2_run_town_tavern_menu`（0x2FC85）。
- 沒有城鎮的章節，在開戰前詢問「要記錄戰況嗎？」選「是」時：`fd2_chapter_transition_menu`。沒有城鎮的是第 23、24、25、28、29、30 章（`data_fd2_chapter_no_town_flag_table`，0x526B9）。

函式先讀入並還原舊檔，再開啟 slot 選擇畫面。每選一個 slot，就寫入隊伍名單、章節、隊伍人數、金錢與四個選項設定，然後把整個檔案寫回磁碟。寫完會再開啟選擇畫面，可以接著存別的 slot，按 Esc 才離開。有城鎮的章節每次寫完會顯示「記錄儲存完畢！」，沒有城鎮的章節不顯示（0x3017C）。

### 讀取

標題選單的 LOAD 與城鎮酒店的「讀檔」都會還原同樣的欄位，但對選中的 slot 處理不同：

| 選中的 slot | 標題選單（0x25EBB） | 城鎮酒店（0x301F4） |
| --- | --- | --- |
| 空的 | 重新選擇 | 重新選擇 |
| 存檔的章節沒有城鎮 | 讀取 | 顯示「本章不能由商店內讀取！」，重新選擇 |
| 存檔的章節有城鎮 | 讀取 | 讀取，顯示「記錄讀取完畢！」 |

城鎮酒店讀取後留在原來的畫面，所以自己依新的隊伍重建地圖小圖快取，並換成那一章的城鎮資料（0x3034C–0x303C4）。標題選單接著執行的 `fd2_chapter_transition_menu` 本來就會做這兩件事。

兩者都不比對 checksum。

## Slot 選擇畫面

`fd2_save_slot_selector_ui` 從畫面下方滑入一個面板，列出 4 個 slot。每列是編號、章數與章節副標；空的 slot（`chapter_id` 是 `0xFF`）顯示「無儲存記錄」。游標所在的那一列用另一種文字顏色。

- 上、下鍵移動游標，到頂端與底端就停住，不會繞回另一端。
- Enter 或 Space 確定，Esc 取消。數字鍵盤的 Enter 與 Insert 等於 Enter，Delete 等於 Esc。
- 選中的 slot 編號（0 到 3）留在 `data_fd2_ui_menu_cursor_idx`（0x53C57）；函式確定時回傳 1，取消時回傳 -1。
- 呼叫者開啟時從第一個 slot 開始；同一次存讀檔中重新開啟時，停在上次選的 slot。

第二個參數決定讀鍵的方式：0 由函式自己以 INT 16h 讀鍵，用於標題選單與沒有城鎮的章節；非 0 時透過 `fd2_wait_for_input_dialog_with_blink`（0x16C57）讀鍵，用於城鎮酒店，等待時說話者的肖像會繼續眨眼。

函式結束時不收起面板，由呼叫者以 `fd2_close_intro_dialog_with_slide_out`（0x2D31B）滑出面板並釋放緩衝區。移動游標時只重畫螢幕，沒有更新滑出用的面板影像，所以換過 slot 之後，面板滑出時反白會跳回剛開啟時的那一列（0x306BD–0x30705）。

## 章節結束時寫回隊伍名單

`fd2_save_runtime_char_to_template` 把戰場上每個單位的整筆資料，複製到隊伍名單中 `char_id` 相同的那一筆，slot 存的就是這份名單。第 1 到 29 章的結束函式都會執行它；第 27 章只有劇情接到第 28 章時才執行。

複製之後會整理名單中的那一筆：

- 清除六種狀態的剩餘回合數，旗標只保留「陣亡」。
- 沒有陣亡的角色 HP 補滿；MP 不論是否陣亡都補滿。
- 重新計算屬性總值。

索爾陣亡時例外，名單中他的資料維持不變（0x11561–0x11570）。

## 開啟 FD2.SAV 的位置

程式中有 9 處以 `fopen` 開啟 `FD2.SAV`，分屬 6 個函式：

| `fopen` 呼叫 | 函式 | 模式 | 用途 |
| --- | --- | --- | --- |
| 0x1006F | `fd2_load_save_and_init_engine` | `rb` | 讀取戰場存檔 |
| 0x19E2F | `fd2_field_menu_status_save_load_quit_dispatch` | `rb` | 檢查檔案在不在，決定「讀檔」能不能選 |
| 0x19F95 | `fd2_field_menu_status_save_load_quit_dispatch` | `rb` | 寫入戰場存檔前讀入舊檔 |
| 0x1A0EA | `fd2_field_menu_status_save_load_quit_dispatch` | `wb` | 寫入戰場存檔 |
| 0x1FD8B | `fd2_title_attract_and_main_menu` | `rb` | 決定標題選單的選項 |
| 0x25FC1 | `fd2_main_menu_dispatcher` | `rb` | 標題選單的 LOAD |
| 0x3003B | `fd2_save_current_state_to_slot` | `rb` | 寫入 slot 前讀入舊檔 |
| 0x30123 | `fd2_save_current_state_to_slot` | `wb` | 寫入 slot |
| 0x3021C | `fd2_load_state_from_selected_slot` | `rb` | 城鎮酒店的讀檔 |

兩處 `wb` 都不檢查檔案是否開啟成功，接著就寫檔並照常往下執行（0x1A0EA–0x1A128、0x30123–0x30161）。

`FD2.TMP` 不是存檔，而是地圖小圖快取的暫存檔，寫入與讀回的時機見 [resource_info/fd2_tmp.md](../resource_info/fd2_tmp.md)。
