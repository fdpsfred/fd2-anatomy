# fd2_play_figani_char_intro_animation

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，唯一呼叫者 fd2_execute_ai_item_use 以 `ADD ESP,0x4` 清除，本函式以不帶位元組數的 RET 返回）：施放者單位的 `runtime_char` 陣列索引，×0x50 取角色紀錄讀 `pos_x`、`pos_y`、`form_id`，並原樣傳給 fd2_flash_char_hit_sprite（第 2 個參數）與 fd2_play_char_intro_slide_in_anim（第 1 個參數）。依據：00015194, 0001519a, 0002879f, 000287b5, 00028819, 0002881e, 000288a1, 000288ef, 00028a6b
- EDI（暫存器，非宣告參數）：畫格迴圈的索引在進入迴圈前沒有設定初值，0x288FB 直接跳到 0x28960 以入口時 EDI 的值與畫格數比較；入口 0x28790 只 PUSH EDI 保存，0x28960 之前沒有任何指令寫 EDI，所以迴圈從呼叫者留在 EDI 的值開始。依據：00028790, 000288fb, 0002895f, 00028960-00028965

## 手寫組語函式
- 否：入口是 `PUSH 0x54` 加 `CALL __CHK` 的編譯器序言，保存 EBX/ESI/EDI/EBP 後全是 cdecl 呼叫與 `ADD ESP` 清除；0x28A64 起的尾段（ADD ESP,0x24、POP EBP/EDI/ESI/EBX、RET）也被 fd2_play_final_chapter_30_ending 在 0x2C9E7 以 JMP 共用，是編譯器的尾段合併。依據：00028784, 00028789, 0002878e-00028792, 00028a64-00028a6b

## 時序敏感
- 是：畫格迴圈每畫格把 320×200 背景複製進工作區、畫精靈、把 320×200 推到 VGA 0xA0000 後才呼叫 fd2_wait_n_bios_ticks 等待畫格資料塊 +6 的 tick 數，等待從繪製完成後才開始計算，繪製所花的指令時間直接加進每個畫格的長度與 tick 邊界的相位。依據：000288fd-0002895f, 00028952, 00028957, 00028960-00028973

## 計算類函式
- 否：只有 `runtime_char` 索引 ×0x50、頭像編號 ×3（+1）的資源編號、圖塊組編號 ×2 與畫格迴圈，不計算遊戲數值。依據：000287a3-000287b3, 0002884c-00028855, 0002886d, 000289ee

## 痕跡候選
- 畫格迴圈的索引 EDI 沒有初值：唯一呼叫者 fd2_execute_ai_item_use 在 0x1511C 把 fd2_compute_aoe_targets／fd2_scan_chars_along_line_with_team_filter 回傳的目標數存進 EDI，到 0x15195 呼叫本函式前沒有再寫 EDI，因此迴圈從畫格索引＝目標數開始，目標數不小於畫格數時一個畫格都不畫；src/ 寫成 `frame_iter = 0`。依據：0001511c, 00015195, 000288fb, 00028960
- 0x1F400 byte 的 EBP 工作區只在 fd2_play_char_intro_slide_in_anim 以列距 0x280 使用整塊，畫格迴圈以列距 0x140、0xC8 列只使用前 0xFA00 byte。依據：000287f4, 000288e4, 00028910, 00028920, 00028930
- 每個緩衝區指標都在框架上存成兩份（malloc／fd2_load_dat_resource 返回後 ADD ESP 前一份、後一份），各份分別在不同地方讀出。依據：000287e9, 000287f0, 00028841, 00028848, 00028862, 00028869

## 只以位址傳出的堆疊實體
- 框架 −0x34 起 8 byte 的輸出區塊，0x28816 `MOV EAX,ESP`（此時 ESP 為入口 −0x34）取得位址，以第 3 個參數傳給 fd2_read_tile_attribute_at_pos 寫入施放者所在格的圖塊編號、格事件編號與圖塊屬性項複本；返回後只讀 +6 byte（框架 −0x2E）當 BG.DAT 背景編號。依據：00028816, 00028818, 00028822, 0002882a
