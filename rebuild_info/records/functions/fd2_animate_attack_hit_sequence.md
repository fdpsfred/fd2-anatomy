# fd2_animate_attack_hit_sequence

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，經共用尾段 0x1317D 以無運算元 RET 返回、呼叫者 0x1E92D 以 ADD ESP,8 清除）：攻擊者在 `runtime_char` 陣列中的索引，傳給 fd2_find_equipped_item_by_kind（裝備類別 0）與 fd2_get_inventory_slot_item_id 取得已裝備武器的道具 ID，再經 `item_effect` +0 `type` 選出攻擊動畫腳本。依據：0001e9a3, 0001e9a7, 0001e9b0, 0001e9b4, 0001e9c5, 0001e9c9
- 第 2 個堆疊參數（入口 ESP +8）：防禦者在 `runtime_char` 陣列中的索引，以它的 `pos_x`／`pos_y` 相對視窗原點換算命中精靈的畫面位置，並以第 3 個參數傳給 fd2_paint_char_sprite_at_world_with_mode。依據：0001e99d, 0001e9da-0001e9ff, 0001ea4e
- 沒有回傳值：返回時 EAX 是迴圈最後留下的值，呼叫者在 0x1E92D 之後不讀 EAX。依據：0001eaad

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，保存暫存器與 `SUB ESP,0xC` 後以 cdecl 呼叫 callee、`ADD ESP` 清除，SETZ/MOVZX 的條件組合與跳到共用結尾 0x1317D 都是 Watcom 從 C 產生的寫法。依據：0001e98c, 0001e991, 0001e99a, 0001ea28-0001ea41, 0001eaad

## 時序敏感
- 是：每一步呼叫 delay(0x50) 並在 VGA 畫面上畫、還原命中精靈，步數由腳本決定，執行內容就是攻擊命中動畫的畫格與音效銜接，動畫長度主要由延遲決定，但每步的繪製與音效呼叫也在可觀察的時序內。依據：0001ea81, 0001ea8b, 0001ea8d, 0001eaa0, 0001eaa9

## 計算類函式
- 否：只把格座標換成像素位置並依腳本播放精靈與音效，不計算遊戲數值。依據：0001e9e5-0001ea0c

## 痕跡候選
- fd2_find_equipped_item_by_kind 回傳 −1（沒有裝備武器）時沒有檢查，直接以 −1 當格索引傳給 fd2_get_inventory_slot_item_id。這條路徑走不到：主動攻擊者的實體攻擊計分先歸 0，沒有裝備武器就不計分，而執行攻擊要求分數達到門檻；反擊者要先通過 fd2_check_can_counter_attack，它在沒有裝備武器時不回傳 1。依據：0001e9a7, 0001e9af, 0001e9b4, 0001427e, 00014288, 0001f14d
- 第 0 步以模式 2 呼叫 fd2_paint_char_sprite_at_world_with_mode 時推入的第 5 個參數 0xFD，依 callee 紀錄最終沒有被讀取。依據：0001ea47, 0001ea59
- 命中精靈的欄像素位置加 4、列像素位置沒有加偏移；戰場視窗在畫面上的左上角是第 4 列第 4 欄，所以精靈比防禦者所在格的上緣高 4 列。依據：0001e9f8, 0001ea09, 0001ea54, 0001ea76
- 兩個閃爍條件都把兩個比較結果算成 0／1 再以 TEST 相 AND，沒有短路。依據：0001ea28-0001ea41, 0001eada-0001eaf6

## 只以位址傳出的堆疊實體
- 無：函式中沒有把堆疊位址複製到其他暫存器的指令，框架 −0x14、−0x18、−0x1C 的三個區域變數都以值讀出或推入。依據：0001e9d6, 0001e9fb, 0001ea0c, 0001ea69, 0001ea6d
