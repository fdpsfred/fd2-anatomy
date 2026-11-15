# fd2_cast_status_inflict_spell

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、呼叫者清除；結尾經 0x22BBE 的 `ADD ESP,0x4`、POP 四個暫存器與不帶位元組數的 RET 返回）：施法者的 `runtime_char` 索引，只原樣轉傳給 fd2_animate_spell_impact_per_target 與 fd2_animate_status_effect_overlay_flicker 的第 1 個參數，而兩者都不讀它。依據：00022d38, 00022d3c, 00022d50, 00022d54, 00022bbe, 00022bc5
- 第 2 個堆疊參數（入口 ESP +8）：法術編號（呼叫者傳 0x16、0x1A、0x1B），只轉傳給兩個動畫函式當第 2 個參數。依據：00022d34, 00022d3c, 00022d4c, 00022d54
- 第 3 個堆疊參數（入口 ESP +0xC）：目標數，轉傳給兩個動畫函式當第 3 個參數，並當逐目標迴圈的有號上限。依據：00022d30, 00022d48, 00022d77, 00022d7b
- 第 4 個堆疊參數（入口 ESP +0x10）：目標的 `runtime_char` 索引 byte 陣列位址，轉傳給兩個動畫函式當第 4 個參數，迴圈中每項乘 0x50 取目標紀錄。依據：00022d2c, 00022d44, 00022d81, 00022d87, 00022e16
- 第 5 個堆疊參數（入口 ESP +0x14）：要附加的狀態在 `runtime_char` 內的 byte 位移（呼叫者傳 0x25、0x26、0x27），目標紀錄加上它得到被讀取判斷與寫入計時的狀態 byte。依據：00022d9f, 00022da3, 00022da5, 00022e01
- 沒有回傳值的用途：收尾呼叫 fd2_composite_battle_frame(0)，data_fd2_battle_spell_aoe_count_and_fx_queue_idx 不為 0 時 JMP 到 fd2_cast_speed_boost_spell 本體的 0x22A7B 呼叫 fd2_animate_spell_projectile_paths，兩條路都到 0x22BBE 的共用框架釋放段返回，不設定 EAX。依據：00022e25-00022e3c, 00022a7b, 00022a80, 00022bbe-00022bc5

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 Watcom 的 SHL／ADD 乘 0x50、SAR 31 加 IDIV 的取餘寫法。依據：00022d1b, 00022d20, 00022d8a-00022d91, 00022dc6, 00022dc9

## 時序敏感
- 否：本體的逐目標迴圈只讀寫 `runtime_char` 欄位、呼叫直線的亂數函式與只入列不繪製的 fd2_show_damage_number／fd2_show_miss_indicator，沒有等待或硬體存取；畫格節奏由另外認定的 fd2_animate_spell_impact_per_target、fd2_animate_status_effect_overlay_flicker、fd2_animate_spell_projectile_paths 決定。依據：00022d74-00022e20, 00022d3c, 00022d54, 00022a7b

## 計算類函式
- 是：對每個目標依狀態 byte 為 0、職業不是 0x19／0x1A、亂數 %100 小於 50 三個條件決定是否附加，成功時以基礎傷害 10 呼叫 fd2_apply_damage_and_award_xp、以亂數 %4 +2 設定 2～5 回合計時，並把目標等級×8 累加到 data_fd2_battle_pending_xp_credit；輸入包含狀態 byte、職業、等級、亂數種子與目標陣列，空間大，需要函式級模擬差分確認兩次亂數抽取的次序與有號取餘。依據：00022da5-00022dce, 00022dd0-00022dd6, 00022ded-00022e01, 00022e04-00022e0b

## 痕跡候選
- 第 1 個參數只轉傳給兩個不讀它的動畫函式，本函式自己不使用。依據：00022d38, 00022d50
- 第 2 個參數（法術編號）也只轉傳給兩個動畫函式，不參與附加判斷。依據：00022d34, 00022d4c
- 已帶該狀態或職業為 0x19／0x1A 的目標不抽亂數，直接顯示未命中圖示，不扣血也不累加經驗值。依據：00022dab, 00022db3, 00022db8, 00022e16-00022e20
- 基礎傷害固定為 10，依 fd2_apply_damage_and_award_xp 的公式實際傷害恆為 9。依據：00022dd0
- 結尾以 JZ／JMP 進入 fd2_composite_battle_frame_zero 與 fd2_cast_speed_boost_spell 的本體共用收尾段，不是自己的 RET。依據：00022e36, 00022e3c

## 只以位址傳出的堆疊實體
- 無：框架 −0x14 的迴圈索引只以 [ESP] 直接存取，沒有把堆疊位址複製到暫存器的指令；傳給 callee 的都是值與呼叫者傳入的陣列位址。依據：00022d5c, 00022d71, 00022d74, 00022e1a
