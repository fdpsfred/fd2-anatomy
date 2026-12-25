# 雜項工具

`src/util/` 收容不屬於任何大系統的支援函式。本檔說明其中兩個檔案：`misc.c` 是一組彼此無關的工具（除錯輸出、
隊伍名單的查詢與重排、固定延遲），`noop.c` 只有一條返回指令。同一個資料夾的 `pathfnd.c` 見
[pathfind.md](pathfind.md)。

| 函式 | 位址 | 檔案 | 用途 |
|---|---|---|---|
| `fd2_debug_print_ans_and_length` | 0x16F0B | `misc.c` | 除錯輸出，沒有呼叫者 |
| `fd2_any_char_has_item` | 0x24B14 | `misc.c` | 戰場前 16 格的角色是否有人持有某道具 |
| `fd2_find_template_char_by_id` | 0x24BDE | `misc.c` | 隊伍名單中有沒有某角色 |
| `fd2_check_party_has_char_id` | 0x33499 | `misc.c` | 同上，內容相同的另一份 |
| `fd2_require_char_id_in_active_party` | 0x31DBE | `misc.c` | 必帶角色是否被選中，沒有就顯示提示對話 |
| `fd2_count_selected_chars` | 0x320CE | `misc.c` | 編成畫面已選的人數 |
| `fd2_reorder_party_by_selection` | 0x320FC | `misc.c` | 把選中的隊員集中到隊伍名單前段 |
| `fd2_pin_required_char_to_party_slot1` | 0x321C8 | `misc.c` | 把必帶角色移到隊伍名單第 1 格 |
| `fd2_delay_400ms` | 0x353CC | `misc.c` | 固定等待 400 毫秒 |
| `fd2_noop_ret_pad` | 0x4E915 | `noop.c` | 只有一條 `RET`，沒有呼叫者 |

## 除錯輸出

`fd2_debug_print_ans_and_length(value)` 把整數轉成十進位文字，以 `printf` 印出 ` Ans = <文字>,   Length = <字數>`，
再以 `getch` 等一個按鍵。原版沒有任何呼叫者，遊戲中不會執行。

## 隊伍名單與戰場陣列

這些工具用到兩個陣列，每筆都是 0x50 bytes 的 `runtime_char`（欄位見 [overview.md](overview.md)），
以 `char_id`（+0x08）辨認角色：

- **隊伍名單**：指標 `data_fd2_shared_menu_party_roster_buffer_ptr` @ 0x53BF7，容量 32 筆，人數是
  `data_fd2_shared_menu_party_member_count` @ 0x53BFB。第 0 格固定是主角索爾，兩個重排函式都不動這一格。
- **戰場陣列**：指標 `data_fd2_battle_runtime_char_array_ptr` @ 0x53A45。戰鬥中指向戰場上所有單位；開啟出戰編成
  畫面時，`fd2_chapter_transition_menu` 與 `fd2_enter_town_facility` 暫時讓它指向隊伍名單，畫面結束後設成 0。
  所以下面在編成畫面使用的函式，即使讀的是戰場陣列的指標，看到的也是隊伍名單。

### 查詢道具

`fd2_any_char_has_item(item_id)` 對戰場陣列第 0～15 格逐一呼叫 `fd2_find_inventory_slot_with_item`，有人持有就回傳
1，都沒有則回傳 −1。只有 `fd2_chapter_23_end`、`fd2_chapter_27_init` 與 `fd2_chapter_27_end` 呼叫它，查的都是
天空之鑰（道具 0x64），用來選擇劇情分支。這兩章的我方出戰欄位正好是 16 格；鑰匙在沒有出戰的隊員身上時，
會當成沒有鑰匙。

### 查詢角色

`fd2_find_template_char_by_id(char_id)` 與 `fd2_check_party_has_char_id(char_id)` 的指令序列相同：掃描隊伍名單，
找到 `char_id` 相符的回傳 1，否則回傳 0，沒有副作用。沒有出戰的隊員也算在內。

- 前者只有 `fd2_chapter_23_end` 呼叫，問蜜蒂（0x12）在不在隊伍中。
- 後者問凱麗（0x0C）的是 `fd2_chapter_15_init` 與 `fd2_chapter_15_end`，用來選對話；其餘都是問蜜蒂：
  `fd2_chapter_17_init` 決定要不要讓她以隊伍以外的我方單位登場，`fd2_chapter_17_end` 選擇結尾劇情，
  `fd2_chapter_17_post_action` 決定要不要把她陣亡算成戰敗，`fd2_render_party_status_overview_content` 選擇第 17 章
  顯示的失敗條件，`fd2_run_recruitment_or_branch_screen` 決定第 17 章要不要檢查她有沒有出戰。

## 出戰編成畫面的工具

下面四個函式都為出戰編成畫面 `fd2_run_recruitment_or_branch_screen` 服務，畫面的操作流程見
[town_menu.md](town_menu.md)。畫面以一個 byte 陣列記錄選取狀態，第 i 個 byte 對應隊伍名單第 i + 1 格，不是 0
就表示選中；主角一定出戰，不列在畫面上。

- **`fd2_count_selected_chars(sel_state)`** 數前「人數 − 1」個 byte 中不是 0 的個數。畫面用它顯示還要選幾人，
  並在達到規定人數時結束選擇。
- **`fd2_reorder_party_by_selection(selected)`** 在選滿時重排隊伍名單：先把整份名單複製到暫存區，再掃描兩次，
  第一次依序放入選中的隊員，第二次依序放入其餘隊員，從第 1 格開始接續排列。兩組各自保持原本的先後順序。
- **`fd2_require_char_id_in_active_party(max_chars, req_char_id)`** 檢查第 1～`max_chars` 格有沒有必帶角色。這時
  名單剛重排過，這個範圍正好是選中的隊員。有就回傳 1；沒有就以系統對話的頭像（0x4B）顯示「本章某某必須出場！」的
  提示（FDTXT.DAT 共用文字第 0x291 頁），等玩家按鍵後收起對話，回傳 0。角色名稱是嵌入的文字頁，頁碼
  `req_char_id + 1` 寫在 `data_fd2_dialog_last_action_text_id_param`。等待期間 `data_fd2_battle_tile_map_ptr` 設成 1
  （表示沒有地圖、只顯示對話），之後設成 0；開啟編成畫面前地圖已經釋放，這個指標本來就是 0。
- **`fd2_pin_required_char_to_party_slot1(char_id)`** 把必帶角色移到第 1 格，其餘隊員依原順序從第 2 格排起，
  再依新順序從 `FDICON.B24`（格式見 [fdicon.md](../resource_info/fdicon.md)）重新載入地圖小圖快取。
  找不到這個角色時，第 1 格會變成主角的複本，最後一名隊員會被擠出人數範圍；呼叫者已先確認角色被選中，
  所以不會發生。

我方依隊伍名單的順序放進戰場陣列，所以移到第 1 格的角色在戰場上也是第 1 格，部分章節的勝敗判定就以格號
指定這些角色（見 [field.md](field.md)）。編成畫面依章節移動的角色如下；第 26 章先後移動兩人，後移的亞齊梅吉在
第 1 格，悠妮退到第 2 格。

| 章 | 移到第 1 格的角色 |
|---|---|
| 18、20、27～30 | 悠妮（0x09） |
| 21 | 約拿（0x15） |
| 22、23 | 希爾法（0x18） |
| 26 | 悠妮（0x09），再移亞齊梅吉（0x1D） |

第 17 章（蜜蒂在隊伍中時）與第 19 章（凱拉斯，0x10）只檢查必帶角色有沒有被選中，不移動位置。戰前有城鎮的章節，
隊伍（含主角）沒有超過 16 人時不開編成畫面，也就不檢查、不移動；第 28 章起戰前都沒有城鎮，一律會開。

## 延遲

毫秒延遲用的是 Watcom CRT 的 `delay`（0x375B2，只有一條跳到 0x3DCCD `__delay` 的 `JMP`），不是遊戲函式；
遊戲各系統都直接呼叫它，`src/` 使用 `<i86.h>` 的宣告。`__delay` 以重複呼叫 DOS 的取時間功能（INT 21h，AH = 2Ch）
消耗時間，次數由毫秒數乘上 0x541B0 的每秒次數算出。

`fd2_delay_400ms` 就是 `delay(400)`。原版沒有指令以 `CALL` 呼叫它，這段程式是幾個函式共用的結尾：

- `fd2_cinematic_place_spawn_group_with_white_flash` 以 `JMP` 跳到開頭（`src/` 寫成呼叫 `fd2_delay_400ms`）。
- `fd2_chapter_event_handler_36__ch24_cinematic` 執行到最後直接接續進來；`fd2_chapter_event_handler_39__ch26_cinematic`
  先跳進前者的最後一次鏡頭移動，再一起接續進來。
- `fd2_chapter_event_handler_1b__ch8_cinematic` 與 `fd2_chapter_event_handler_1f__ch9_reinforcement` 先推入自己的
  毫秒數（100 與 200），再跳到 0x353D1 的 `CALL`，只共用後半段。

後面這四個函式在 `src/` 都直接寫成 `delay`。

## 單獨的 RET

`fd2_noop_ret_pad` 整個本體是 0x4E915 的一條 `RET`，沒有任何呼叫、跳躍或位址引用指向它。它夾在兩個手寫組語函式
之間：前面是 `fd2_dialog_sprite_blit_mirrored` @ 0x4E8E1 結尾的 `RET`（0x4E914），後面是
`fd2_decode_dialog_pixel_byte` @ 0x4E916 的開頭。從 0x4DB84 到程式碼結尾也沒有任何函式帶編譯器的堆疊探測
（`__CHK`），所以它屬於同一個手寫組語模組，不是編譯器產生的函式。
