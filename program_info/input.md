# 鍵盤輸入與等待 (input)

`src/input/input.c` 負責等待按鍵、讀取按鍵，以及以 BIOS 的 tick 計數控制停頓的長度。

等待按鍵時畫面還要繼續動，所以遊戲分兩步讀鍵：先反覆比較 BIOS 鍵盤緩衝區的頭尾指標，看有沒有按鍵，
沒有就更新畫面；有了按鍵才以 INT 16h（AH=10h）把它讀出來。

## BIOS 資料區

程式以線性位址直接存取 BIOS 資料區：

| 線性位址 | 內容 | 用途 |
|---|---|---|
| 0x41A | 鍵盤緩衝區的頭指標 | 與尾指標不同，就表示有按鍵還沒讀 |
| 0x41C | 鍵盤緩衝區的尾指標 | 寫成與頭指標相同，就丟掉所有還沒讀的按鍵 |
| 0x46C | tick 計數，每秒約增加 18.2 次，午夜歸零 | 遊戲只讀低 16 位元 |

## 基本函式

| 位址 | 名稱 | 用途 |
|---|---|---|
| 0x10620 | `fd2_check_keyboard_buffer_nonempty` | 有還沒讀的按鍵時回傳 1，否則回傳 0；不會把按鍵讀走 |
| 0x4E031 | `fd2_clear_keyboard_buffer` | 丟掉所有還沒讀的按鍵 |
| 0x4DFC0 | `fd2_read_bios_midnight_tick` | 讀 tick 計數；只有調色盤循環動畫 `fd2_update_palette_cycle_anim` 使用 |
| 0x13460 | `fd2_wait_one_bios_tick` | 等到 tick 與這個函式上次結束時不同 |
| 0x17AA9 | `fd2_wait_n_bios_ticks` | 從呼叫時起等 n 個 tick |
| 0x1E5C0 | `fd2_wait_ticks_or_keypress_with_palette` | 等到有按鍵或經過指定的 tick 數，期間調色盤循環動畫照常進行，結束時清空鍵盤緩衝區 |

`fd2_clear_keyboard_buffer` 讓先前按下的鍵不會影響後面的等待。例如游標自動移到指定位置時
（`fd2_pan_cursor_to_tile_animated`），每移一格就清一次；城鎮選單淡入之後、第一次等按鍵之前也清一次。

## 等待按鍵的函式

| 位址 | 名稱 | 使用的畫面 | 等待期間 |
|---|---|---|---|
| 0x11AA8 | `fd2_wait_for_input_with_idle` | 戰場主迴圈 | tick 改變時重畫戰場 |
| 0x12DAC | `fd2_wait_for_input_v2` | 選擇目標格 | tick 改變時重畫戰場 |
| 0x18B84 | `fd2_wait_input_with_status_panel_repaint` | 剛顯示移動範圍時 | tick 改變時重畫戰場與該單位的小型狀態面板 |
| 0x17898 | `fd2_wait_input_with_dialog_repaint` | 戰場的十字選單 | 不看 tick，每一圈都重畫戰場與選單；選中的圖示每 4 個 tick 換一張圖 |
| 0x16C57 | `fd2_wait_for_input_dialog_with_blink` | 對話、狀態畫面、法術選單等 | 每 2 個 tick 推進頭像眨眼與提示箭頭，見 [`dialog.md`](dialog.md) |
| 0x2D85F | `fd2_wait_input_with_town_menu_blink` | 城鎮的設施選單、商店與隊員名單 | 每 2 個 tick 推進選單面板的動畫與頭像眨眼 |
| 0x32004 | `fd2_wait_input_with_recruitment_repaint` | 選擇出戰隊員 | tick 改變時重畫整個畫面 |

- 前五個函式每一圈還會呼叫 `fd2_update_palette_cycle_anim`，後兩個不會。
- 0x18B84 等到按鍵就返回，不把它讀走。玩家按的鍵由接下來的 `fd2_wait_for_action_target_input` 讀到，所以不必按兩次。
  面板畫在游標的另一側：游標在畫面第 0～6 欄時畫在右半邊，否則畫在左邊。
- 0x11AA8 把上次重畫的 tick 存在全域變數，下次呼叫接著用；0x12DAC 與 0x18B84 只放在暫存器，不跨呼叫保留。
- 重畫完才記下 tick，所以重畫期間經過的 tick 不會補畫。0x32004 相反，先記下 tick 再重畫。

除了 0x18B84，其他函式都以 INT 16h 讀出按鍵，換掉幾個掃描碼（見下一節）後回傳掃描碼。

下列畫面不使用上表的函式，自己以 INT 16h 讀鍵：

| 函式 | 讀鍵的位址 | 畫面 | 說明 |
|---|---|---|---|
| `fd2_title_attract_and_main_menu` | 0x1FE5B | 標題選單 | 直接呼叫 INT 16h 等待，期間畫面不動 |
| `fd2_save_slot_selector_ui` | 0x30661 | 存檔欄位選單 | 沒有頭像時直接呼叫 INT 16h 等待；有頭像時改用 0x16C57 |
| `fd2_chapter_transition_menu` | 0x2CE25 | 城鎮選單 | 每 4 個 tick 推進一次動畫 |
| `fd2_dialog_yes_no_prompt_loop` | 0x19D74 | 是／否確認框 | 見 [`dialog.md`](dialog.md) |
| `fd2_open_tactical_overview_zoom` | 0x202FA | 戰術俯瞰圖 | 按任何鍵都返回，讀出的值不使用 |

隊伍狀態總覽 `fd2_open_party_status_overview_screen` 也自己等按鍵（0x1B2EE），但不以 INT 16h 讀出，
而是直接清空鍵盤緩衝區（0x1B389）。

## 掃描碼

INT 16h 把掃描碼放在 AH、字元放在 AL。數字鍵盤的數字（5 除外）與「.」和編輯鍵、方向鍵共用掃描碼，遊戲分不出兩者。

| 掃描碼 | 按鍵 | 換成 |
|---|---|---|
| 0x01 | Esc | |
| 0x1C | Enter | |
| 0x22 | G | |
| 0x2C | Z | |
| 0x39 | 空白鍵 | 只有 `fd2_wait_input_with_recruitment_repaint` 換成 Enter；它比較的是字元 0x20 |
| 0x3B、0x3C | F1、F2 | |
| 0x47 | Home、數字鍵盤 7 | |
| 0x48 | ↑、數字鍵盤 8 | |
| 0x49 | PgUp、數字鍵盤 9 | |
| 0x4B | ←、數字鍵盤 4 | |
| 0x4C | 數字鍵盤 5 | |
| 0x4D | →、數字鍵盤 6 | |
| 0x50 | ↓、數字鍵盤 2 | |
| 0x52 | Insert、數字鍵盤 0 | 0x1C（Enter） |
| 0x53 | Delete、數字鍵盤「.」 | 0x01（Esc） |
| 0xE0 | 數字鍵盤的 Enter 與「/」 | 0x1C（Enter） |

- 「換成」一欄，除了 0x18B84 以外的等待函式都照做，存檔欄位選單與是／否確認框也一樣。標題選單與城鎮選單只把 Insert 與數字鍵盤的
  Enter 當成 Enter；這兩個畫面沒有取消的動作，所以不理會 Delete 與 Esc。
- 戰場主迴圈 `fd2_game_main_loop`（0x117E7）中各鍵的動作見 [`ui_menu.md`](ui_menu.md)。G 鍵在戰場沒有作用（0x119B5），
  在城鎮選單則是換樂曲，見 [`fdmus.md`](../resource_info/fdmus.md#曲目與用途)。
- 城鎮選單另外比對各章的隱藏熱鍵，它的掃描碼存在該章的城鎮資料中，見
  [`chapter_town_metadata.md`](../assets/tables/chapter_town_metadata.md)。

## 選擇目標格 `fd2_wait_for_action_target_input` @ 0x115B6

玩家移動游標選一格，按下確認時回傳 1，按 Esc 時回傳 −1。結果就是游標所在的格子，呼叫者自己讀游標座標。

| 按鍵 | 動作 |
|---|---|
| 方向鍵 | 游標移一格，並播放游標音效 |
| Enter、空白鍵 | 這一格符合條件就確認，否則沒有反應 |
| Z、數字鍵盤 5 | 有候選單位時，游標移到下一個候選，最後一個之後回到第一個 |
| Esc | 取消 |

第二、三個參數是候選單位的數量與編號。有候選時，一開始游標就移到第一個候選。
候選的 `form_id` 是 0x79（沼澤怪物）時游標不移過去。

能不能確認由第一個參數決定：

| 值 | 可以確認的格子 | 用在 |
|---|---|---|
| 0～3 | 在標出的範圍內，而且以這一格為中心的效果範圍內至少有一個指定陣營的單位：0 敵軍、1 敵軍以外、2 友軍、3 玩家 | 攻擊、法術、使用與交付道具 |
| 4 | 在標出的範圍內 | 移動，以及以施法者為中心的法術 |
| 5 | 沒有，只能取消 | 以施法者為中心、但範圍內沒有敵軍的法術 |
| 6 | 傳送的目的地：沒有其他活著的單位，而且被傳送的單位走得進這種地形 | 傳送的法術與道具 |

值是 6 時沒有候選，第二個參數改為被傳送單位的編號，也不檢查標出的範圍。走不走得進地形的查法見
[`pathfind.md`](pathfind.md#用哪一列移動花費)。

## 以 tick 計時

一個 tick 約 55 毫秒。`fd2_wait_n_bios_ticks` 在全程式有 96 處呼叫，超過一半等 1 個 tick，用在逐格動畫；寫死的值最長是 0x50（約 4.4 秒），
在結局動畫。`fd2_wait_one_bios_tick` 只有四個走路動畫（`fd2_walk_step_down`、`fd2_walk_step_left`、`fd2_walk_step_up`、
`fd2_walk_step_right`）使用：它與上次結束時比較，所以畫一個畫格已經超過一個 tick 時就不再等。

`fd2_wait_ticks_or_keypress_with_palette` 用在會自動關閉的訊息：中毒扣血與異常狀態解除最多顯示 10 個 tick，
獲得經驗值最多 11 個 tick，按任何鍵可以提早結束。

這些函式把 tick 的低 16 位元當成有號數。它約每小時有一次從 0x7FFF 變成 0x8000，也就是由正轉負；午夜則從 0x00AF 歸零。
遇到計數變小時：

| 函式 | 結果 |
|---|---|
| `fd2_wait_n_bios_ticks` | 差值是負數就加 0x10000。由正轉負時算出的 tick 數正確；跨過午夜時算出的值很大，等待提早結束 |
| `fd2_wait_ticks_or_keypress_with_palette` | 等待提早結束 |
| `fd2_wait_input_with_town_menu_blink`、`fd2_wait_input_with_dialog_repaint` | 立刻推進一步，之後照常 |
| `fd2_wait_for_input_dialog_with_blink` | 沒有處理，眨眼與箭頭會停住，見 [`dialog.md`](dialog.md) |
| 只比較 tick 是否改變的函式 | 沒有影響 |

這張表是依 asm 的比較與加減得出的推論，未能以 runtime 確認。

## 全域變數

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53A8D | `data_fd2_input_int16_regs` | 遊戲呼叫 INT 10h（切換顯示模式）與 INT 16h 時共用的暫存器內容 |
| 0x53A8D | `data_fd2_input_last_key_pressed` | 上一項的 AL：讀鍵後是按鍵的字元 |
| 0x53A8E | `data_fd2_input_key_input_mode` | 同上的 AH：呼叫 INT 16h 前寫入功能號 0x10，讀鍵後是掃描碼，換碼也直接改這裡 |
| 0x539F0 | `data_fd2_input_idle_current_bios_tick_word` | `fd2_wait_for_input_with_idle` 每一圈讀到的 tick；只寫入，遊戲沒有讀取它 |
| 0x539F2 | `data_fd2_input_idle_last_rendered_tick_word` | `fd2_wait_for_input_with_idle` 上次重畫後的 tick |
| 0x53A0C | `data_fd2_engine_wait_one_bios_tick_last_seen` | `fd2_wait_one_bios_tick` 上次結束時的 tick |
| 0x53A2C | `data_fd2_engine_wait_n_bios_ticks_last_seen` | `fd2_wait_n_bios_ticks` 開始等待時的 tick |
| 0x54127 | `data_fd2_ui_recruitment_screen_repaint_tick_latch` | `fd2_wait_input_with_recruitment_repaint` 上次重畫時的 tick |

十字選單閃動用的兩個變數（0x53C13、0x53C17）與是／否確認框共用，見 [`dialog.md`](dialog.md#全域變數)。
