# fd2_load_chapter_shop_item_ids

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫，呼叫者 0x2E4EE 以 `ADD ESP,0x4` 清除）：輸出緩衝區的指標，依 `data_fd2_chapter_intro_menu_cursor_state` 選出的清單把道具編號逐 byte 寫入，最多 0xC 或 8 byte；回傳值 EAX 是寫入的筆數（遇到 0xFF 或達上限為止）。依據：0002d3d5, 0002d3db, 0002d3f8

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，接著存放 EBX/ESI/EDI/EBP 並以一般的比較、迴圈與 POP/RET 收尾；結尾 0x2D3F8 起的 `MOV EAX,ESI`／POP／RET 被 fd2_party_roster_class_select_loop、fd2_save_slot_selector_ui、fd2_revive_member_select_loop、fd2_promote_member_select_loop 以 JMP 共用，是編譯器合併相同尾段的產物。依據：0002d392-0002d39f, 0002d3f8-0002d3fe

## 時序敏感
- 否：只依全域狀態從記憶體複製最多 12 byte 到緩衝區，沒有等待、計時或硬體存取。依據：0002d3a0-0002d3fe

## 計算類函式
- 否：只選清單位移並複製道具編號，不計算遊戲數值。依據：0002d3a5-0002d3f6

## 痕跡候選
- 無。依據：0002d392

## 只以位址傳出的堆疊實體
- 無。依據：0002d392
