# fd2_collect_pending_death_drops

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 式堆疊呼叫，回傳值在 EAX）：輸出緩衝區位址，函式對每個未帶死亡旗標、`runtime_char` +0x31 掉落種類不為 0xFF 且 `hp_current` 為 0 的角色，把 +0x31 起 3 byte 掉落紀錄依序複製到緩衝區（每筆 3 byte）；回傳收集的筆數（ESI，經共用尾段 0x1B64D `MOV EAX,ESI`）。依據：0001b6c4, 0001b70d-0001b717, 0001b64d

## 手寫組語函式
- 否：入口是 `PUSH 0x1c` 加 `CALL __CHK` 的編譯器序言，迴圈與 memmove 呼叫都是一般編譯器產物；結尾 JGE 到 fd2_count_active_chars_for_team_filter 的 0x1B64D 共用尾段（同樣 PUSH EBX/ESI/EDI、以 ESI 為回傳值），是編譯器的尾段合併。依據：0001b6b7-0001b6c3, 0001b6d5, 0001b64d-0001b652

## 時序敏感
- 否：只掃描角色陣列並複製記憶體，沒有直接存取硬體、等待或計時。依據：0001b6cf-0001b720

## 計算類函式
- 否：只依旗標、掉落種類與 HP 篩選並複製 3 byte 紀錄，不計算遊戲數值。依據：0001b6ed-0001b71f

## 痕跡候選
- 無。依據：0001b6b7

## 只以位址傳出的堆疊實體
- 無。依據：0001b6b7
