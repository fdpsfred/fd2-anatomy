# fd2_walk_step_left

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，`-3s` 堆疊呼叫，呼叫者 fd2_walk_path_animation_loop 以 `ADD ESP,0x4` 清除）：走動單位在 `runtime_char` 陣列中的索引，乘 0x50 加 0x53A45 的基底指標得單位紀錄，並每畫格原樣傳給 fd2_tick_walk_step_footstep_sfx；沒有回傳值，尾段呼叫 fd2_check_tile_event_post_action 後返回。依據：00013024, 00013089, 000134c7, 000134cd, 00013175

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，框架以 `SUB ESP,0xc` 配置，呼叫以 cdecl 推入參數後 `ADD ESP` 清除，0x1314F 起的尾段由 fd2_walk_step_down、fd2_walk_step_up、fd2_walk_step_right 以 JMP 共用，0x1317D 起的框架釋放與暫存器還原也被其他函式跳入共用，都是編譯器產生的寫法。依據：0001300d, 00013012, 0001301b, 00013120, 0001314f, 00013167, 0001317d-00013184

## 時序敏感
- 是：本體是行走一步的 6 畫格動畫迴圈，每畫格呼叫時序敏感的 fd2_composite_battle_tile_map、fd2_composite_all_chars_overlay、fd2_blit_rectangle 後以 fd2_wait_one_bios_tick 等一個 tick；畫格內的指令數決定每畫格能否在一個 tick 內完成，直接影響行走動畫的長度。依據：000130e1, 000130f3, 0001311b, 00013123, 0001312c

## 計算類函式
- 否：只更新單位座標、朝向、行走相位與視窗捲動相關全域並呼叫繪圖函式，不計算遊戲數值。依據：0001303a-0001307c, 00013137-0001315d

## 痕跡候選
- 無。依據：0001300d-00013184

## 只以位址傳出的堆疊實體
- 無：沒有把堆疊位址複製到暫存器的指令，傳給 callee 的都是值。依據：00013089, 000130c0-000130e0, 00013167-0001316f
