# fd2_render_terrain_info_hud_panel

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，本函式不清除參數，經共用尾段以不帶位元組數的 RET 返回）：目的緩衝區中繪製原點的線性位址；面板左上角 = 參數 1 + 參數 2 × 0x9D + `data_fd2_ui_terrain_hud_panel_offset`。依據：0001ad04, 0001ad64-0001ad6c, 00013184
- 第 2 個堆疊參數（入口 ESP +8）：目的緩衝區的列距（byte），乘以各元件的列號算出位移，並原樣作為 fd2_rle_blit_sprite 第 5 個參數、fd2_tile_blit_24x24_passthrough 第 3 個參數、fd2_render_signed_modifier_with_icon 與 fd2_render_number_white_when_full 第 2 個參數。依據：0001ad08, 0001ad7f, 0001adb5, 0001add8, 0001adf8, 0001ae74, 0001ae9a
- 沒有回傳值：每個返回路徑都跳到 fd2_walk_step_left 的共用尾段 0x1317D（ADD ESP,0xC、POP EBP、POP EDI、POP ESI、POP EBX、RET），EAX 只剩旗標、callee 回傳值或 callee 留下的值，沒有設定結果。依據：0001ad15, 0001ad24, 0001ae12, 0001ae31, 0001ae47, 0001aeac, 0001317d-00013184

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，保存 EBX、ESI、EDI、EBP 後 SUB ESP,0xC 配置框架，其餘是一般 cdecl 呼叫加 ADD ESP 清除；跳進共用尾段是編譯器的尾段合併。依據：0001acf3, 0001acf8, 0001acfd-0001ad01, 0001ad8b, 0001aeac

## 時序敏感
- 否：本體沒有迴圈、沒有直接存取硬體，每次呼叫只依序呼叫一次底圖、地形圖示、兩個修正值、角色 sprite 與 HP 的繪製函式；畫格耗時取決於這些 callee 的解碼迴圈，本函式自身約百條指令。依據：0001ad0c-0001aeac

## 計算類函式
- 否：只依游標位置選擇面板位置、查表取得要顯示的地形修正值與角色 HP 並繪製，不計算遊戲數值。依據：0001ad2a-0001ad5a, 0001add1, 0001adf1, 0001ae8e, 0001ae92

## 痕跡候選
- fd2_read_tile_attribute_at_pos 寫入框架區塊的 8 byte 中，本函式只讀 +0 word（圖塊編號）與 +5 byte（地形類別），+2 word 的格事件編號與 +4、+6、+7 byte 寫了沒人讀。依據：0001ad9d, 0001ada5, 0001adcc, 0001adec
- 本體沒有使用 EBX，PUSH EBX 只配合共用尾段的 POP EBX。依據：0001acfd, 00013183

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 8 byte（SUB ESP,0xC 配置的區域中前 8 byte）的格資訊輸出區塊：位址由 0x1AD8E `MOV EAX,ESP`（此時 ESP 為入口 −0x1C）取得，以第 3 個參數傳給 fd2_read_tile_attribute_at_pos，呼叫後讀回 +0 word 與 +5 byte。依據：0001ad01, 0001ad8b, 0001ad8e, 0001ad90, 0001ad9d, 0001ada5, 0001adcc, 0001adec
