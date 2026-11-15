# fd2_animate_spell_projectile_paths

判斷者：agent

## 參數
- 沒有傳入參數：入口後不讀入口 ESP +k 的堆疊位置，效果內容取自 0x53EC4 的佇列長度與 0x53C6C、0x53D34、0x53DFC 三個佇列；fd2_apply_status_effect_with_anim 在 0x22AEF 以 JNZ 從入口跳入。沒有回傳值的用途，結尾 JMP 到共用尾段 fd2_noop_stub_1452。依據：0001df78, 0001e012, 0001e01d, 0001e060, 00022aef, 0001df7f, 0001e0d6

## 手寫組語函式
- 否：入口是 `PUSH 0x4C` 加 `CALL __CHK` 的編譯器序言，保存四個暫存器並 `SUB ESP,0x20`；REP MOVSD／MOVSB 是編譯器內嵌的 25 byte memcpy，有號取餘用編譯器的 SAR 31 寫法，結尾跳到共用尾段。依據：0001df58-0001df66, 0001df69-0001df77, 0001e092, 0001e0d6

## 時序敏感
- 是：0x16 個畫格逐格以 memmove 還原 0x25680 byte 工作區、畫每個佇列效果、把視窗複製到 VGA 並等待 2 毫秒，每格的執行時間加在等待之上，決定傷害數字上升動畫的長度。依據：0001dfe5-0001e0b8, 0001dfae-0001dfe1

## 計算類函式
- 否：只依佇列與 y 位移表計算每個效果的繪製位置，不計算遊戲數值。依據：0001e01d-0001e0a7

## 痕跡候選
- 無。依據：0001df58

## 只以位址傳出的堆疊實體
- 無：框架 −0x30 起 25 byte 的 y 位移表複本只在本函式內讀取（0x1E09A），0x1DF6E `MOV EDI,ESP` 只當 REP MOVSD 的目的指標，沒有傳給任何 callee。依據：0001df6e, 0001df75, 0001df77, 0001e09a
