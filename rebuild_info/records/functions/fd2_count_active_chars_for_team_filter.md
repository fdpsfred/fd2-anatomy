# fd2_count_active_chars_for_team_filter

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫）：隊伍編號，只用來與每個 `runtime_char` 元素的 +0x06 `team` 比較；回傳值 EAX 是隊伍相符、+0x07 不是 0x79、+0x1F 不是 0x0A、而且 fd2_check_char_is_dead 回 0（`flags` 位元 0 未設）的元素個數。依據：0001b5fe, 0001b627, 0001b62f, 0001b638, 0001b63e, 0001b646, 0001b64a, 0001b64d

## 手寫組語函式
- 否：入口是 `PUSH 0x14` 加 `CALL __CHK` 的編譯器序言，其餘是編譯器產生的索引乘 0x50、byte 欄位比較、cdecl 呼叫與 `ADD ESP` 清除。依據：0001b5f1, 0001b5f6, 0001b611-0001b621, 0001b643

## 時序敏感
- 否：只走訪名冊計數，迴圈次數由 0x53BEB 的成員數決定，沒有直接存取硬體也沒有等待。依據：0001b609-0001b64b

## 計算類函式
- 否：只依四個條件計數元素，不計算遊戲數值。依據：0001b623-0001b64a

## 痕跡候選
- 回傳尾段 0x1B64D（`MOV EAX,ESI` 與三個 POP、RET）被 fd2_collect_dead_char_drops 的 0x1B671 與 fd2_collect_pending_death_drops 的 0x1B6D5 以 JGE 跳入共用。依據：0001b64d-0001b652

## 只以位址傳出的堆疊實體
- 無。依據：0001b5f1
