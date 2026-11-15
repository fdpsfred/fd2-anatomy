# fd2_animate_combat_speech_bubbles

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、以無運算元 RET 返回由呼叫者清除）：攻擊方的 `runtime_char` 陣列索引，以第 1 個參數傳給 fd2_check_can_counter_attack，防守方能反擊時以第 2 個參數傳給 fd2_compute_combat_bubble_screen_pos 算座標對第 2、3 項。依據：0001eb28, 0001eb2c, 0001eb39, 0001eb42, 0001ec29
- 第 2 個堆疊參數（入口 ESP +8）：防守方的 `runtime_char` 陣列索引，以第 2 個參數傳給 fd2_compute_combat_bubble_screen_pos 算座標對第 0、1 項，並以第 2 個參數傳給 fd2_check_can_counter_attack。依據：0001eb13, 0001eb1c, 0001eb24, 0001eb2c
- 回傳值 EAX：固定是 `data_fd2_battle_combat_speech_bubble_pos_pairs` 的位址 0x53A30；呼叫者以它與它 +8 取兩組 {x, y}。依據：0001ec20

## 手寫組語函式
- 否：入口是 `PUSH 0x2C` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX、ESI、EDI、EBP，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與計數迴圈。依據：0001eb05, 0001eb0a, 0001eb0f-0001eb12, 0001ec25-0001ec29

## 時序敏感
- 是：10 個畫格的迴圈每格在 VGA 畫面上畫一或兩個氣泡精靈、呼叫 fd2_delay_ms(0x19)，前 9 格再還原畫面並釋放備份，動畫長度由延遲與每格的繪製、還原呼叫共同決定。依據：0001eb5b, 0001eb84, 0001ebb4, 0001ebc0, 0001ebd8, 0001ebf8

## 計算類函式
- 否：只呼叫座標計算與反擊判斷函式，再依畫格游標決定精靈索引並繪製，本身不計算遊戲數值。依據：0001eb1c, 0001eb2c, 0001eb42, 0001eb64

## 痕跡候選
- 無。依據：0001eb05

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域變數，也沒有把堆疊位址複製到其他暫存器；傳給 fd2_compute_combat_bubble_screen_pos 的是全域 0x53A30、0x53A38。依據：0001eb05-0001ec29
