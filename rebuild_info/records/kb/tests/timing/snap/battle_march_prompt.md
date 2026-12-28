# tests/timing/snap/battle_march_prompt.md

判斷者：agent
commit：8918a0ed0

## L3-3 1:e6195923c996

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前 9 個鍵與 `battle_field_menu.md` 相同，打開戰場的指令選單 | repo tests/timing/snap/battle_field_menu.md；run 以 `state_snap.load` 解析兩份規格，前 9 個鍵與延遲全部相同 | 修改 | 只改用詞：原寫「接 `battle_field_menu.md` 的按鍵」，改成說明共用哪幾個鍵並加連結 |
| `Left` 選左邊的「行軍」（值 1），`Enter` 確認 | ghidra 0x17829-0x17833, 0x17866-0x1787E fd2_settings_menu_input_step；ghidra 0x16FF4-0x16FFB fd2_field_command_menu_loop；src src/include/ui_menu.h:46 | 修改 | 原來稱這個選項為「出擊」；遊戲的詢問用的詞是「行軍」 |
| 先關閉選單，再開出戰場上編號 0 的單位的頭像 | ghidra 0x16FB7-0x16FD0, 0x17001-0x17010 fd2_field_command_menu_loop；ghidra 0x1956B fd2_dialog_open_speaker_portrait；src src/ui_menu/menu.c:63-65 fd2_field_command_menu_loop | 修改 | 原寫「說話者頭像」，沒說是誰；程式取單位陣列第 0 筆 +7 的頭像編號 |
| 顯示「決定要行軍嗎？」，然後呼叫確認框函式等是或否 | ghidra 0x17013-0x17047 fd2_field_command_menu_loop；data FDTXT.DAT[0]+0x10CC；src src/ui_menu/menu.c:66-72 fd2_field_command_menu_loop；ghidra 0x19953 fd2_dialog_yes_no_prompt_loop；src src/dialog/dialog.c:884 fd2_dialog_yes_no_prompt_loop | 修改 | 原寫「出擊」提示文字；0x1702A 推入的頁編號 0x1A1 在 FDTXT.DAT 第 0 筆是「決定要行軍嗎？」。標題一併改 |

## L5-5 1:713e50b0fdd3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 進入時抽一次亂數，之後每次眨完眼再抽一次 | ghidra 0x1997C-0x1998D, 0x19B91-0x19BF4, 0x19BFB-0x19C46 fd2_dialog_yes_no_prompt_loop；ghidra 0x4E893 fd2_advance_rng_state | 修改 | 原寫「每 2 tick 的倒數歸零再抽」；倒數歸零的那一步只畫閉眼，下一步睜眼時才抽 |
| 種子一直改變，檢查點不會判定為穩定，所以標成 `unsettled` | repo tools/wgd/decode.py；repo tools/state_snap/state_snap.py；run 讀原版與重建版這份規格的快照紀錄，檢查點狀態都是 unsettled | 保留 | |
| 檢查點在排程的結尾，取的是最後一張快照 | repo tools/wgd/keyinj.py；repo tools/wgd/decode.py；run 以 `keyinj.parse` 解析規格的排程，共 11 個鍵，檢查點是 8 與 11 | 修改 | 原寫「取下一個鍵送出前的最後一張快照」；第 11 個鍵之後沒有下一個鍵 |
| 兩邊的亂數種子可能不同 | run 讀兩邊的快照：原版的種子是 45449，重建版是 3306（重建版的快照取自較早的建置） | 保留 | |
| 計數只比兩邊指紋相同的呼叫 | repo tools/state_snap/spec.md | 改成連結 | 原來在這裡重述；正本是補拍規格的「選檢查點」 |

## L7-12 4:d651e750eb30

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式都在呼叫鏈上：確認框開著，而且是從指令選單開的 | run 以 `frames.py` 還原兩邊快照的呼叫鏈：`fd2_game_main_loop`、`fd2_field_command_menu_loop`、`fd2_dialog_yes_no_prompt_loop` 依序呼叫，原版的返回位址是 0x118C6、0x1704C；ghidra 0x17047 fd2_field_command_menu_loop | 保留 | |
| 游標是 0；兩個選單共用這個全域，選「行軍」時是 1，確認框一進入就設成 0 | ghidra 0x53C57 data_fd2_ui_menu_cursor_idx；ghidra 0x17871 fd2_settings_menu_input_step；ghidra 0x19972 fd2_dialog_yes_no_prompt_loop；src src/include/ui_menu.h:81；run 兩邊快照中的值都是 0 | 保留 | |
| 0 表示確認框已經開始執行，選在「是」 | ghidra 0x19D7C-0x19DF2 fd2_dialog_yes_no_prompt_loop | 修改 | 原寫「0 表示確認框還沒收到任何鍵」；按 `Left` 也把它設成 0，其他無效的鍵不改它，所以 0 不能證明沒有收到鍵 |
| 分不出是哪一個確認框：「結束回合」與系統選單也會呼叫同一個函式，由按鍵決定 | ghidra 0x1720E fd2_field_command_menu_loop；ghidra 0x16FED fd2_field_command_menu_loop；ghidra 0x19F58, 0x1A1E8, 0x1A299 fd2_field_menu_status_save_load_quit_dispatch | 修改 | 原寫只有「出擊」與「結束回合」兩個分支；系統選單由指令選單呼叫，它的存檔、讀檔、離開確認框開著時，兩個函式也都在呼叫鏈上 |

## L14-24 11:561dbb3d0ddf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 存檔與三行按鍵排程 | repo tests/saves/battle/ch02.sav；repo tools/wgd/macro.py；run 以 `keyinj.parse` 比較，前 8 個鍵與 `macro.LOAD` 相同，第 9 個鍵與 `battle_field_menu.md` 相同，最後是 `Left`、`Enter` | 保留 | |
| `at 11 unsettled`：11 是排程結尾，是檢查點 | repo tools/wgd/keyinj.py；repo tools/state_snap/state_snap.py | 保留 | |
| 兩行 `stack` 與一行 `expect` 和正文的狀態檢查相同，寬度 4 byte | ghidra 0x19972 fd2_dialog_yes_no_prompt_loop；run 以 `state_snap.verify` 檢查兩邊拍好的快照（各用拍攝時的 EXE），都通過 | 保留 | |
