# fd2_animate_spell_overlay_blink

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫、三個呼叫者都推入 4 個參數後以 `ADD ESP,0x10` 清除）：本體與跳進的共用尾段都沒有讀取；呼叫者推入的是施法者索引（src/ 的 caster_idx）。依據：00020f9b, 00020fa0, 00021263, 00021268, 000212f5, 000212fa, 0001cd17-0001cee8, 0001c4bc-0001c4cb
- 第 2 個堆疊參數（入口 ESP +8）：框架 −0x38 色帶起點表複本的 byte 索引，選出的色號以第 4 個參數傳給 fd2_tile_blit_24x24_with_tint_offset 當 8 色色帶起點；呼叫者傳入法術編號（src/ 的 spell_id）。依據：0001cd28, 0001cde9, 0001cdee, 0001cdf9
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色索引清單的項數，當內層目標計數的有號比較上限。依據：0001ce02, 0001ce06
- 第 4 個堆疊參數（入口 ESP +0x10）：目標角色索引清單（每項 1 byte，runtime_char 陣列索引）的位址。依據：0001ce0c, 0001ce10
- EAX、EDX、ECX 在讀取前先被寫入（0x1CD2C 寫 ECX、0x1CD41 malloc 回傳寫 EAX、0x1CDC8／0x1CE10 寫 EDX 前已經過多次 CALL），所以沒有暫存器參數；函式不設定回傳值，結束時 EAX 是 free 留下的值。依據：0001cd2c, 0001cd41, 0001cd49, 0001c4bc

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，之後保存 EBX/ESI/EDI/EBP、SUB ESP 配置框架；30 byte 表的 REP MOVSD 加 MOVSW 是編譯器把初值複製進區域陣列的寫法，迴圈以 `JMP` 到底部條件並以 cdecl 呼叫後 `ADD ESP` 清除。依據：0001cd17, 0001cd1c, 0001cd21-0001cd25, 0001cd2c-0001cd3a, 0001cd63, 0001cdbe

## 時序敏感
- 是：10 個畫格的動畫迴圈，每畫格以 memmove 搬移 0x25680 byte 還原工作區、對每個在視窗內的目標以 fd2_tile_blit_24x24_with_tint_offset 重畫上色圖像、把 312×192 視窗複製到 VGA，最後呼叫 fd2_wait_n_bios_ticks(1)；每個畫格的長度是繪製時間取整到 tick 邊界，繪製指令數超過一個 tick 時動畫就變長。依據：0001cd65-0001cd9f, 0001cda5-0001cdb4, 0001cdf9, 0001ce02

## 計算類函式
- 否：只以畫格計數算出色帶旋轉量、以角色座標算出繪製位址並呼叫還原、繪圖、複製與等待函式，不計算遊戲數值。依據：0001cdd3-0001cde6, 0001ce64-0001ce9d

## 痕跡候選
- 第 1 個堆疊參數（入口 ESP +4）由三個呼叫者推入，本體與共用尾段沒有任何指令讀取它。依據：0001cd17-0001cee8, 0001c4bc-0001c4cb
- 框架 −0x38 起 0x20 byte 的區域陣列只由 30 byte 的表複製填入，+0x1E、+0x1F 兩 byte 沒有寫入也沒有讀取。依據：0001cd25, 0001cd38, 0001cd3a
- 色帶起點表只有 30 項（法術 0x00～0x1D），讀取前不檢查法術編號；遊戲傳得到的編號只有 0、1、2、3、8（法術處理函式經 0x2121A 傳入，使用效果 0x14、0x18 的四種道具 0x0B、0x38、0x3C、0x4F 的參數是 2、0、2、3），其餘 25 項讀不到，也不會超出表尾。另一個施法函式 `fd2_execute_offensive_targeted_spell_variant_b`（0x212F5）沒有呼叫者。依據：0001cd28, 0001cde9, 00020f5f-00020f9b, 0002121a, 00021263, 000212f5
- 函式不以自己的結尾返回：0x1CEE8 以 JMP 跳進 fd2_animate_status_effect_overlay_flicker 的 0x1C4BC（CALL free、ADD ESP,0x4、ADD ESP,0x28、POP 四個暫存器、RET），兩者框架配置相同。依據：0001cee4, 0001cee8, 0001c4bc, 0001c4c4-0001c4cb

## 只以位址傳出的堆疊實體
- 無：0x1CD31 `MOV EDI,ESP` 複製的堆疊位址只當 REP MOVSD／MOVSW 的目的地，把表複製進框架 −0x38 的區域陣列，之後以 [ESP+EBP+0x4] 直接索引；傳給 callee 的都是參數值、框架中存放的指標值、全域與暫存器。依據：0001cd31, 0001cd38, 0001cd3a, 0001cde9, 0001cdf4, 0001cee4
