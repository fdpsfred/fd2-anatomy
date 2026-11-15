# fd2_kill_runtime_chars_from_index_to_end

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫，呼叫者以 PUSH 推入後 `ADD ESP,4` 清除）：起始角色索引，從它起到 `data_fd2_battle_party_member_count` − 1 的每個 `runtime_char` 的 `hp_current` 清為 0；以有號比較，起始索引不小於成員數時不清任何角色。沒有回傳值：返回前 EAX 是 fd2_play_death_animation_and_mark_dead 留下的值。依據：00035bc5, 00035be3, 00035be9, 00035ba7, 00035bae, 00035beb

## 手寫組語函式
- 否：入口是 `PUSH 0x8` 加 `CALL __CHK` 的編譯器序言，保存 EBX 後以 SHL／ADD 分解乘 0x50，迴圈條件放在迴圈尾（JMP 到比較），都是編譯器產生的寫法。依據：00035bba, 00035bbf, 00035bc4, 00035bc9, 00035bcd-00035bd2, 00035be3

## 時序敏感
- 否：本體只跑一次清 HP 的迴圈（最多隊伍成員數次），不是每畫格執行的程式；死亡動畫的畫格與等待都在 fd2_play_death_animation_and_mark_dead 內，以 BIOS tick 邊界對齊。依據：00035bcb-00035be9, 00035beb

## 計算類函式
- 否：只把一段角色的 HP 寫成 0 並呼叫死亡動畫，不計算遊戲數值。依據：00035bdb, 00035beb

## 痕跡候選
- 無。依據：00035bba

## 只以位址傳出的堆疊實體
- 無：函式沒有把堆疊位址複製到暫存器的指令，也沒有區域框架。依據：00035bc4-00035bf1
