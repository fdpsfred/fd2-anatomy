# fd2_process_xp_and_level_up_for_char

判斷者：agent

## 輸入

- 第 1 個參數（單位索引，0x1E2A8-0x1E2BC 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`；也原樣傳給 fd2_grant_spell_to_char 與 fd2_recalculate_combat_stats，0x1E396、0x1E3DE）：0～11。單位 0～4 用快照的值，單位 5～11 每次執行前以 `patch` 改寫成各個邊界（見下）。
- 單位資料：函式讀 `flags`（0x1E2D6）、`form_id`（0x1E2C2、0x1E2F8、0x1E328）、`level`（0x1E2BE、0x1E37A、0x1E3EA）、`exp`（0x1E309），寫 `level`（0x1E440 的 `INC`）與 `exp`（0x1E517，剩餘經驗值的低 8 位元）；成長由 fd2_roll_stat_gain_and_show_message 加到 `base_ap`、`base_dp`、`base_dx`、`hp_max`、`mp_max`（0x1E45F～0x1E4C7），法術由 fd2_grant_spell_to_char 寫進法術位元表，能力由 fd2_recalculate_combat_stats 重算，這三個 callee 照常執行。
  - 單位 0～4：CH02 是 LV 2～5 的玩家（每次升 2～3 級，經過低等級的法術學習配對）；CH20 是 LV 21～32 的玩家（單位 2 是 LV 30、`exp` 0，單位 3 是 蓋亞 LV 76）；CH29 的單位 3 是 蓋亞 LV 99（0x1E2EA 的進入檢查直接返回），其餘是 LV 40（0x1E2EF 直接返回）。
  - 單位 5：渥德（`form_id` 0x1F）LV 98、`exp` 0：升到 99 時以 0x1E403 的比較歸零剩餘經驗值並結束迴圈。
  - 單位 6：蓋亞（0x1E）LV 29：升到 30 時 0x1E403 不成立，經 0x1E406 跳到 0x1E4F6 以等級 0x1E 歸零。
  - 單位 7：`form_id` 0、LV 40：0x1E2EF 的進入檢查返回，不寫任何東西。
  - 單位 8：渥德 LV 99：0x1E2EA 的進入檢查返回。
  - 單位 9：`flags` 0x01（陣亡）：0x1E2D6 的 `TEST` 成立而返回。
  - 單位 10：蓋亞 LV 40：蓋亞的上限是 99，所以不在 0x1E2EF 返回，照常升級（LV 40 以上沒有歸零的等級）。
  - 單位 11：`form_id` 5、LV 34、`exp` 0xFF：LV 30 以上連升數級，中途不歸零。
- 全域：`data_fd2_battle_pending_xp_credit` 每次執行前寫成 250（0xFA）：玩家行動的經驗值在 fd2_game_main_loop 一路被限制在 `EXP_GAIN_PER_ACTION_MAX`（99）以內；這裡取 250 讓每個通過進入檢查的單位連升 2～5 級（`exp` 0xFF 時 505），檢查迴圈的多次執行與中途歸零。0x1E414 的有號比較、0x1E3EE 的減法與 0x1E513 的低 8 位元寫回都在這個範圍內被走到。待給經驗值為 0 的分支（0x1E2D0）規格寫不出第二個值，由靜態 review 負責。
- 亂數：每次執行前把種子設成 0～3；每升一級五次成長各抽 0～1 次（範圍為 0 時不抽，見 fd2_roll_stat_gain_and_show_message 的規格），讓成長量與「成長量為 0 時不顯示」影響的行號各不相同。
- 起始快照：CH02、CH20 與 CH29 的戰場起點。
- 替身（都是畫面、輸入與等待的過場，不寫受測函式與照常執行的 callee 讀寫的任何遊戲資料）：
  - fd2_clear_keyboard_buffer（0x1E323、0x1E41F，以及 fd2_roll_stat_gain_and_show_message 內 0x1E56D）：手寫組語，經 BIOS 清鍵盤緩衝區；
  - fd2_dialog_open_speaker_portrait（0x1E32D）：載入並畫出說話者肖像；
  - fd2_display_dialog_scene（0x1E357、0x1E3D4、0x1E449，以及 0x1E5A3）：逐字畫出訊息並等待；它讀 `data_fd2_dialog_last_action_value_param`、`data_fd2_dialog_last_action_text_id_param`，這兩個全域由受測函式寫入（0x1E31E、0x1E38F）、仍以遊戲資料的寫入比對；
  - fd2_paint_portrait_to_dialog_area（0x1E361）：把肖像畫格畫到對話框；
  - fd2_scroll_portrait_dialog_text_up_one_line（fd2_roll_stat_gain_and_show_message 內 0x1E568）：上移對話文字；
  - fd2_wait_ticks_or_keypress_with_palette（0x1E506）：等 BIOS tick 或按鍵；
  - fd2_close_battle_dialog_with_slide_out（0x1E50E）：對話框滑出的畫面動畫。
  替身的呼叫順序兩邊要相同，所以升級次數、每次成長是否顯示與學會法術的次數都被比對。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1E2B6 讀出當陣列基底，callee 也以它取單位）；`data_fd2_all_game_text_ptr`（0x1E351、0x1E3CE、0x1E443 推入當 fd2_display_dialog_scene 的第 1 個參數，指向載入的 FDTXT.DAT entry 0，兩邊的堆積位址不同，以記號比對）。
- 沒有回傳值（呼叫者不讀 EAX）。

每章 12 × 4 = 48 次執行。

```emu
function fd2_process_xp_and_level_up_for_char
returns void
snapshots 2,20,29
arg 0-11
seed 0-3
patch data_fd2_battle_pending_xp_credit+0=fa000000      # 250 EXP pending
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
owner data_fd2_all_game_text_ptr
pointer data_fd2_all_game_text_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x197=1f  # unit 5: Ward, level 98, exp 0
patch *data_fd2_battle_runtime_char_array_ptr+0x1b1=62
patch *data_fd2_battle_runtime_char_array_ptr+0x1cc=00
patch *data_fd2_battle_runtime_char_array_ptr+0x1e7=1e  # unit 6: Gaia, level 29, exp 0
patch *data_fd2_battle_runtime_char_array_ptr+0x201=1d
patch *data_fd2_battle_runtime_char_array_ptr+0x21c=00
patch *data_fd2_battle_runtime_char_array_ptr+0x237=00  # unit 7: form 0, level 40 (gate)
patch *data_fd2_battle_runtime_char_array_ptr+0x251=28
patch *data_fd2_battle_runtime_char_array_ptr+0x287=1f  # unit 8: Ward, level 99 (gate)
patch *data_fd2_battle_runtime_char_array_ptr+0x2a1=63
patch *data_fd2_battle_runtime_char_array_ptr+0x2d5=01  # unit 9: dead
patch *data_fd2_battle_runtime_char_array_ptr+0x327=1e  # unit 10: Gaia, level 40, exp 0
patch *data_fd2_battle_runtime_char_array_ptr+0x341=28
patch *data_fd2_battle_runtime_char_array_ptr+0x35c=00
patch *data_fd2_battle_runtime_char_array_ptr+0x377=05  # unit 11: form 5, level 34, exp 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0x391=22
patch *data_fd2_battle_runtime_char_array_ptr+0x3ac=ff
stub fd2_clear_keyboard_buffer
stub fd2_dialog_open_speaker_portrait
stub fd2_display_dialog_scene
stub fd2_paint_portrait_to_dialog_area
stub fd2_scroll_portrait_dialog_text_up_one_line
stub fd2_wait_ticks_or_keypress_with_palette
stub fd2_close_battle_dialog_with_slide_out
```
