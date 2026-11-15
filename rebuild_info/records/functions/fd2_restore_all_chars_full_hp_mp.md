# fd2_restore_all_chars_full_hp_mp

判斷者：agent

## 參數
- 無參數：函式不讀任何暫存器輸入或堆疊參數，只讀 data_fd2_shared_menu_party_roster_buffer_ptr 與 data_fd2_shared_menu_party_member_count 兩個全域。依據：00025094, 000250a2, 000250c2

## 手寫組語函式
- 否：入口是 `PUSH 0x8` 加 `CALL __CHK` 的編譯器序言，迴圈是一般的編譯器產物（以 BL 當計數、MOVZX 後與全域比較）。依據：00025089, 0002508e, 000250bf-000250c8

## 時序敏感
- 否：只在章節結束的演出中被呼叫，對名單每筆角色做一次欄位寫入，沒有畫格迴圈或硬體存取。依據：00025098-000250c8

## 計算類函式
- 否：只把 flags 清 0、HP 與 MP 複製成最大值，不計算遊戲數值。依據：000250a9-000250b9

## 痕跡候選
- 迴圈計數是 byte（BL），以 MOVZX 擴成 32 bit 後與 data_fd2_shared_menu_party_member_count 做有號比較；名單筆數超過 0xFF 時計數會回繞。依據：000250bd, 000250bf, 000250c2, 000250c8

## 只以位址傳出的堆疊實體
- 無。依據：00025093
