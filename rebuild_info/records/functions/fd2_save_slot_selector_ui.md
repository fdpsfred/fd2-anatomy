# fd2_save_slot_selector_ui

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫）：解密後的 FD2.SAV 檔緩衝區，存在 EDI，只原樣轉交 fd2_render_save_slot_grid 當第 3 個參數。依據：0003055e, 000305f0, 000306bd, 000306f9
- 第 2 個堆疊參數（入口 ESP +8）：讀鍵方式旗標，存在 EBP；0 時本函式直接以 int386 呼叫 INT 16h AH=10h 讀鍵並把 0xE0／0x52 改成 Enter、0x53 改成 Esc，非 0 時呼叫 fd2_wait_for_input_dialog_with_blink(0)（不畫動畫游標）。依據：00030562, 0003063e, 00030640, 00030642, 00030644, 0003064e
- 回傳值 EAX：選取結果 ESI，1 表示以 Enter／空白鍵確定（選定的 slot 留在 0x53C57 `data_fd2_ui_menu_cursor_idx`），−1 表示以 Esc 取消；迴圈在 ESI 非 0 時以 JMP 跳到 fd2_load_chapter_shop_item_ids 的共用尾段 0x2D3F8（MOV EAX,ESI／POP 四個暫存器／RET）返回。依據：00030711, 0003071d, 00030722, 00030724, 0003072a, 0002d3f8

## 手寫組語函式
- 否：入口是 `PUSH 0x20` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；結尾跳進另一函式相同的 POP 序列是編譯器的尾段合併。依據：00030550, 00030555, 0003072a

## 時序敏感
- 否：本身只做一次性的緩衝區配置與複製、6 次呼叫 fd2_slide_panel_down_step 的滑入迴圈，以及等待按鍵的選單迴圈；動畫每格的繪製與等待都在 callee 內，本函式自己的指令數不影響畫格時序。依據：00030617-0003063c, 0003063e-00030724

## 計算類函式
- 否：只有游標索引 ±1 與滑動面板列位置 n×0xD+0x70 的計算，不計算遊戲數值。依據：0003062a, 0003062d, 000306c3, 000306ff

## 痕跡候選
- 以 malloc 配置的三個 0xFA00 byte 緩衝區（存到 0x53C5B、0x53C5F、0x53C63）在本函式內沒有釋放，返回時仍留在全域指標中。依據：00030575, 00030587, 00030599, 0003072a
- 結尾沒有自己的收尾指令，以 JMP 進入 fd2_load_chapter_shop_item_ids 本體內的 0x2D3F8 共用尾段。依據：0003072a, 0002d3f8
- 非 0 讀鍵方式時以參數 0 呼叫 fd2_wait_for_input_dialog_with_blink，該 callee 的游標動畫分支在這個呼叫點不會執行。依據：00030642, 00030644
- 游標上下移後 fd2_render_save_slot_grid 直接畫到 VGA 0xA0000，不更新合成緩衝區 `data_fd2_ui_slide_composed_target_buf_ptr`。依據：000306be, 000306fa, 000306cf

## 只以位址傳出的堆疊實體
- 無：沒有把框架內位址傳給任何 callee（int386 的 REGS 是全域 0x53A8D）。依據：00030655, 0003065a
