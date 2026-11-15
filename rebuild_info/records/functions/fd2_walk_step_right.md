# fd2_walk_step_right

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫，呼叫者 fd2_walk_path_animation_loop 以 `ADD ESP,0x4` 清除）：走動單位在 `runtime_char` 陣列中的索引，乘 0x50 加 0x53A45 的基底指標得單位紀錄，並每畫格原樣傳給 fd2_tick_walk_step_footstep_sfx；沒有回傳值，經 0x1314F 與 0x13167 的共用尾段呼叫 fd2_check_tile_event_post_action 後返回。依據：0001332c, 000133d2, 000134dc, 000134dd, 0001345b

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，框架以 `SUB ESP,0xc` 配置，呼叫以 cdecl 推入參數後 `ADD ESP` 清除，尾段以 JMP 與 fd2_walk_step_left 共用，都是編譯器產生的寫法。依據：00013315, 0001331a, 00013323, 000133c1, 0001345b

## 時序敏感
- 是：本體是行走一步的 6 畫格動畫迴圈，每畫格呼叫時序敏感的 fd2_composite_battle_tile_map、fd2_composite_all_chars_overlay、fd2_blit_rectangle 後以 fd2_wait_one_bios_tick 等一個 tick；畫格內的指令數決定每畫格能否在一個 tick 內完成，直接影響行走動畫的長度。依據：00013394, 000133bc, 000133c4, 000133cc, 00013422

## 計算類函式
- 否：只更新單位座標、朝向、行走相位與視窗捲動相關全域並呼叫繪圖函式，不計算遊戲數值。依據：00013342-0001338b, 00013441-00013455

## 痕跡候選
- 無。依據：00013315-0001345b

## 只以位址傳出的堆疊實體
- 無：沒有把堆疊位址複製到暫存器的指令，傳給 callee 的都是值。依據：000133d2, 00013402-00013421, 0001342f-0001343d
