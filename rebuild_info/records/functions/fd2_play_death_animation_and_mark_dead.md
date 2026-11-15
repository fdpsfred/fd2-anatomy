# fd2_play_death_animation_and_mark_dead

判斷者：agent

## 參數
- 無：函式不讀入口 ESP 以上的堆疊槽（所有 [ESP+n] 存取都落在 `SUB ESP,0x7C` 配置的框架 −0x8C～−0x14 內），進入時的 EBX、ESI、EDI、EBP 先推入保存再重新賦值，ECX、EDX 先寫後讀，EAX 在 0x1DD57 呼叫 malloc 前沒有被讀取；返回前 EAX 是 fd2_composite_battle_frame 留下的值，呼叫者（例如 0x1544C）返回後立即以 LEA 覆寫 EAX，沒有回傳值。依據：0001db6f-0001db78, 0001db89, 0001db9b, 0001dd57, 0001deae, 0001deb6-0001debd, 0001544c

## 手寫組語函式
- 否：入口是 `PUSH 0xa8` 加 `CALL __CHK` 的編譯器序言，保存 EBX／ESI／EDI／EBP 後 `SUB ESP,0x7C` 配置框架，乘 0x50 與 0x2AC0 以 SHL／ADD／SUB 分解、有號取餘用 SAR 31 加 IDIV，呼叫以 cdecl 推入參數後 `ADD ESP` 清除，都是編譯器產生的寫法。依據：0001db65, 0001db6a, 0001db6f-0001db73, 0001dc0b-0001dc21, 0001dd12, 0001dd15, 0001dc9b, 0001deb6

## 時序敏感
- 是：本體是 13 個閃爍畫格加 12 個死亡精靈畫格的動畫迴圈，每畫格重新合成圖塊地圖、走訪全部隊伍成員呼叫 fd2_paint_char_sprite_at_world_pos（或對每個收集到的角色呼叫 fd2_blit_sprite_with_decoded_pixels，第二段另以 memmove 還原 0x25680 byte 的工作區），把 312×192 視窗複製到 VGA，最後呼叫 fd2_wait_n_bios_ticks(1)；該函式從入口的 tick 起等到 tick 前進 1，每個畫格的長度是繪製時間取整到 tick 邊界，本體與 callee 的繪製指令數超過一個 tick 時動畫就變長。依據：0001dca9-0001dd23, 0001dc6b-0001dca8, 0001ddb6-0001de12, 0001de23-0001de9e, 00017abf, 00017adb

## 計算類函式
- 否：只收集 HP 為 0 的角色的繪製位址、改寫面向與旗標並呼叫繪圖、音效與記憶體函式，不計算遊戲數值；HP 本身不在這裡改變。依據：0001db7d-0001dc2d, 0001dd09-0001dd17, 0001dc61, 0001dd4c, 0001dd52-0001ddaa

## 痕跡候選
- 無。依據：0001db65

## 只以位址傳出的堆疊實體
- 無：函式沒有把堆疊位址複製到暫存器的指令；框架 −0x8C 起 30 項 uint32 陣列（死亡精靈繪製位址）以 [ESP+EBP*4] 寫入、以 [ESP+ESI*4+0x8] 讀出元素值推入當 fd2_blit_sprite_with_decoded_pixels 的第 1 個參數，框架 −0x14 的暫存緩衝區位址以值讀寫，傳給 callee 的都是值。依據：0001dc29, 0001ddc9, 0001de36, 0001dd61, 0001de8a, 0001dea0
