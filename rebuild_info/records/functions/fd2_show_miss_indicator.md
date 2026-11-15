# fd2_show_miss_indicator

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除，函式以不帶參數的 RET 返回）：目標角色的 runtime_char 索引；整個 dword 乘 0x50 取位置做視窗裁切，低 byte 寫進目標角色索引佇列。依據：0001e1ea, 0001e1f6-0001e20a, 0001e24e, 0001e291

## 手寫組語函式
- 否：入口是 `PUSH 0xC` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX 與 `SUB ESP,0x4`；4 byte 表以一次 dword 搬移複製，迴圈與條件都是一般的編譯器輸出，結尾 `ADD ESP,0x4`／`POP EBX`／`RET` 在本體內。依據：0001e1dc-0001e1e7, 0001e1ee, 0001e1f3, 0001e28d-0001e291

## 時序敏感
- 否：只把固定的 4 個精靈編號、X 偏移與目標索引寫進浮動圖示佇列，固定 4 圈、沒有呼叫、畫面輸出、等待或硬體存取；動畫由 fd2_animate_spell_projectile_paths 另外播放。依據：0001e245-0001e286

## 計算類函式
- 否：不計算遊戲數值，只依目標位置做視窗裁切後把固定內容入列。依據：0001e20f-0001e286

## 痕跡候選
- 視窗裁切 X 方向以 JLE 排除原點X−1、JGE 排除原點X＋視窗寬，Y 方向以 JL 放行原點Y−1、以 JG 放行原點Y＋視窗高，兩方向的邊界不對稱（與 fd2_show_damage_number 相同）。依據：0001e217, 0001e22a, 0001e234, 0001e243
- 寫入 0x53C6C／0x53D34／0x53DFC 三個佇列前不檢查佇列長度 0x53EC4 的上限。依據：0001e24e, 0001e258, 0001e27a, 0001e286
- 0x1E1EE 以 dword 讀 0x5204A～0x5204D，Ghidra 中 0x52045 的 byte[8] 資料項目涵蓋前 3 byte，第 4 byte 0x5204D 另有名稱含 unreachable 的標籤 data_orphan_5204d_v_byte_1b_final_unreachable_unknown，但本函式會讀到它。依據：0001e1ee

## 只以位址傳出的堆疊實體
- 無：框架 −8 起 4 byte 的精靈編號複本只以 [ESP] 與 [ESP+EDX] 直接存取，位址沒有傳出。依據：0001e1f3, 0001e255
