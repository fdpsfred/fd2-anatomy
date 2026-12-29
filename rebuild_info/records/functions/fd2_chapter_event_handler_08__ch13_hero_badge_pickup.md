# fd2_chapter_event_handler_08__ch13_hero_badge_pickup

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：行動單位在戰場陣列（`data_fd2_battle_runtime_char_array_ptr`）的角色槽索引；等於 0（第 0 個角色槽）才執行本體，之後原樣當角色索引傳給 fd2_count_occupied_inventory_slots 與 fd2_add_item_to_inventory 的第 1 個參數。依據：00034dd7, 00034ddc, 00034dde, 00034dfe

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，三次 cdecl 呼叫分別以 `ADD ESP,0x4`、`ADD ESP,0x8`、`ADD ESP,0x24` 清除，呼叫後重新從全域讀指標，是編譯器產生的寫法。依據：00034dcd, 00034dd2, 00034de7, 00034e07, 00034e2e, 00034e31

## 時序敏感
- 否：只在三個條件都成立時各呼叫一次背包計數、加入道具與對話顯示，逐字輸出的節奏由 fd2_display_dialog_scene 決定，本函式沒有迴圈也不存取硬體。依據：00034dd7-00034e3a

## 計算類函式
- 否：沒有任何運算，只檢查角色索引、背包是否已滿與一次性旗標，給第 0 個角色槽的單位道具 0x59、以固定參數顯示對話段落 0xB 並設定旗標。依據：00034dd7-00034e36

## 痕跡候選
- 無。依據：00034dcd

## 只以位址傳出的堆疊實體
- 無。依據：00034dcd-00034e3a
