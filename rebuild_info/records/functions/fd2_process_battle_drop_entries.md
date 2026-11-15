# fd2_process_battle_drop_entries

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者以 ADD ESP,0xC 清除）：掉落接收者在 `runtime_char` 陣列中的索引，乘 0x50 選出接收者紀錄（讀 +0x06 `team`、+0x07 `portrait_id`），並傳給 fd2_add_item_to_inventory、fd2_inventory_selection_modal_dispatch、fd2_get_inventory_slot_item_id、fd2_remove_inventory_slot_at 與種類 2 呼叫的章節事件處理函式。依據：0001aa2e, 0001aa3d-0001aa4d, 0001aae5, 0001aaf8, 0001ab07, 0001ab11, 0001ac19, 0001accb
- 第 2 個堆疊參數（入口 ESP +8）：掉落紀錄筆數；為 0 時直接返回，否則當迴圈上限（JGE 有號比較）。依據：0001aa32, 0001aa37, 0001ac52, 0001ac56
- 第 3 個堆疊參數（入口 ESP +0xC）：掉落紀錄陣列的起點位址，每筆 3 byte：+0 種類 byte（0 道具、1 金錢、2 章節事件、3 章節對話）、+1 uint16 值；呼叫者傳自己框架內的區塊（例如 fd2_execute_ai_physical_attack 在 0x15648 以 `MOV EAX,ESP` 傳出由 fd2_collect_pending_death_drops 填好的區塊，章節事件處理函式傳複製到框架的單筆紀錄）。依據：0001ac61-0001ac68, 0001ac6c, 0001ac70, 0001562c-00015652, 00034f8d-00034f96
- 沒有回傳值：所有離開路徑都 JMP 到共用尾段 0x22BBE（ADD ESP,4、POP EBP／EDI／ESI／EBX、RET），EAX 是最後一次 callee 呼叫或比較前載入的值，本函式沒有設定結果；呼叫者如 0x15657 呼叫後只清堆疊。依據：0001aa37, 0001ab9c, 0001ac56, 0001ac82, 00022bbe-00022bc5, 00015657

## 手寫組語函式
- 否：入口是 `PUSH 0x3C` 加 `CALL __CHK` 的編譯器序言，其餘是 cdecl 呼叫與 ADD ESP 清除、乘 0x50 與乘 3 的移位分解、經函式指標表的間接呼叫；離開時 JMP 到 0x22BBE 借用其他函式相同暫存器保存順序的收尾，是編譯器的尾段合併。依據：0001aa1d, 0001aa22, 0001aa3d-0001aa44, 0001ac61-0001ac66, 0001ac1a, 00022bbe

## 時序敏感
- 否：迴圈每次處理一筆掉落紀錄並顯示對話、等待按鍵或延遲，等待時間由 fd2_delay_ms 與 fd2_wait_for_input_dialog_with_blink 決定，本體沒有直接存取硬體，指令數不影響可觀察時序。依據：0001ac52-0001ac75, 0001aa6f, 0001ab60, 0001ac0a, 0001ace9

## 計算類函式
- 否：依紀錄種類分派到道具放入背包、金錢加總、呼叫章節事件與顯示對話，唯一的運算是把金錢額加到 `data_fd2_shared_party_total_gold` 與道具名稱頁的 +0xB5 換算，不計算遊戲數值公式。依據：0001abf8, 0001abfd, 0001ac88

## 痕跡候選
- 背包已滿而選擇丟棄、且在背包中確認要丟棄的道具後，fd2_get_inventory_slot_item_id 的回傳值沒有被使用（0x1AAFE 清堆疊後 EAX 就被下一個呼叫覆寫），fd2_add_item_to_inventory 的回傳值也沒有檢查。依據：0001aaf9, 0001aafe, 0001ab08, 0001ab12, 0001ab17
- 種類不是 0～3 的紀錄不做任何事就跳到迴圈遞增；種類 0 與 1 遇到接收者不是玩家隊伍時整個函式返回，剩下的紀錄都不處理。依據：0001ac26, 0001ac29, 0001ab9c, 0001ac82

## 只以位址傳出的堆疊實體
- 無：函式不把自己的堆疊位址複製到其他暫存器，唯一的區域（框架 −0x14 的 dword）只暫存 fd2_text_dialog_typewriter_loop 的回傳值；推給 callee 的都是值。依據：0001aa2b, 0001aabf, 0001aac7
