# fd2_render_combat_combatant_panels

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 0x155FB 以 0x15600 `ADD ESP,0xC` 清除）：指向 4 個 int32 的區塊，+0/+4 是第一個面板錨點的 x/y、+8/+0xC 是第二個面板錨點的 x/y（以工作區戰場視窗左上角為原點），+8 為 −1 時不畫第二個面板；原樣或加 8 以第 4 個參數傳給 fd2_render_combatant_hp_bar_proportional。唯一呼叫者以 0x155FA 推入 EDI。依據：0001e61c, 0001e64f, 0001e656, 0001e6a7, 0001e6c4, 0001e6cc, 0001e6d3, 0001e6f8, 0001e6fb, 000155fa, 00015600
- 第 2 個堆疊參數（入口 ESP +8）：第二個面板所顯示角色的 `runtime_char` 陣列索引，只在參數 1 +8 不為 −1 時以第 3 個參數傳給 fd2_render_combatant_hp_bar_proportional；唯一呼叫者以 0x155F9 推入 EBX。依據：0001e6fc, 0001e710, 000155f9
- 第 3 個堆疊參數（入口 ESP +0xC）：第一個面板所顯示角色的 `runtime_char` 陣列索引，以第 3 個參數傳給 fd2_render_combatant_hp_bar_proportional；唯一呼叫者以 0x155F3 推入 [0x53C4B]。依據：0001e6a8, 0001e6bc, 000155f3
- 沒有回傳值：結束時 JMP 到 fd2_composite_battle_frame 的共用尾段，EAX 是 fd2_blit_rectangle 返回後留下的值；呼叫者 0x15600 之後到 0x1560E 呼叫前不讀 EAX。依據：0001e734, 00011d36, 00011d3e, 00011d3f, 00015600-0001560e

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，保存 EBX 後做 cdecl 呼叫並以 `ADD ESP` 清除；結尾推入與 fd2_composite_battle_frame 相同的參數後 JMP 0x11D2C 共用其尾段（推入 0x140、0xA0504，呼叫 fd2_blit_rectangle，POP EBX、RET），屬 Watcom 的跨函式共用尾段。依據：0001e611, 0001e616, 0001e61b, 0001e645, 0001e677, 0001e718-0001e734, 00011d2c-00011d3f

## 時序敏感
- 否：本體沒有迴圈、沒有直接存取硬體，每次呼叫只依序呼叫一次圖塊合成、角色合成、至多兩次面板底框、一次 HP 條段與至多兩次比例 HP 條，再複製到畫面；唯一呼叫者只在反擊時呼叫一次，畫格耗時取決於 callee 的迴圈。依據：0001e611-0001e734, 000155fb

## 計算類函式
- 否：只把錨點座標加減固定的面板幾何位移後傳給繪圖函式，HP 比例由 fd2_render_combatant_hp_bar_proportional 計算，本函式不計算遊戲數值。依據：0001e64f-0001e69e, 0001e6bc, 0001e710

## 痕跡候選
- 兩次呼叫 fd2_alloc_and_blit_indexed_sprite_chunk 回傳的 malloc 備份緩衝區位址都沒有被讀取：0x1E672 之後 0x1E681 覆寫 EAX，0x1E6F0 之後 0x1E705 覆寫 EAX，本函式也沒有呼叫 free。依據：0001e672, 0001e681, 0001e6f0, 0001e705
- 第一個面板先在 0x1E69F 以填滿段數 0x37 畫 HP 條，0x1E6BC 的 fd2_render_combatant_hp_bar_proportional 在 hp_current 不為 0 時於同一位置（工作區 0x8088 原點的 y+2 列、x+3 欄）依實際 HP 重畫；第二個面板沒有對應的預畫呼叫。依據：0001e67a, 0001e69f, 0001e6b6, 0001e6bc, 0001e6c4-0001e710

## 只以位址傳出的堆疊實體
- 無：函式沒有配置區域框架，也沒有把堆疊位址複製到其他暫存器的指令；傳給 fd2_render_combatant_hp_bar_proportional 的指標是參數 1 收到的區塊位址（EBX）或它 +8，不是本函式的堆疊實體。依據：0001e61b, 0001e61c, 0001e6a7, 0001e6f8, 0001e6fb
