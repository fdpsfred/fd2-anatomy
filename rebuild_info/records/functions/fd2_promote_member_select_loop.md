# fd2_promote_member_select_loop

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，呼叫者以 `ADD ESP,0xC` 清除）：轉職候選角色的人數，存在 EDI，寫進 0x5413F `data_fd2_ui_menu_list_item_count`、當 fd2_render_promote_candidates_grid 的第 1 個參數，並以人數−1 當下移游標的上限。依據：000311ea, 0003126d, 000312a5, 0003131f, 0003132f, 0003146a
- 第 2 個堆疊參數（入口 ESP +8）：候選角色 `runtime_char` 索引 byte 陣列的位址（呼叫者框架 +0x20 的陣列），存在 EBP，寫進 0x54143 `data_fd2_ui_menu_candidate_array_ptr`，並當 fd2_render_promote_candidates_grid 的第 4 個參數。依據：000311ee, 00031267, 00031298, 00031313, 0003145d
- 第 3 個堆疊參數（入口 ESP +0xC）：與第 2 個參數平行的轉職後形態（`form_id`）byte 陣列的位址（呼叫者框架 +0 的陣列；呼叫者在 0x31495 讀出選中項、0x3157A 寫進 `runtime_char` +0x07），只原樣當 fd2_render_promote_candidates_grid 的第 5 個參數。依據：00031294, 0003130f, 0003145a, 00031495, 0003157a
- 回傳值 EAX：選取結果 ESI，1 表示以 Enter／空白鍵確定（選定的候選索引留在 0x53C57 `data_fd2_ui_menu_cursor_idx`），−1 表示以 Esc 取消；ESI 非 0 時以 JMP 跳到 fd2_load_chapter_shop_item_ids 本體內的共用尾段 0x2D3F8（MOV EAX,ESI／POP 四個暫存器／RET）返回。依據：00031367, 00031373, 00031378, 0003137a, 00031380, 0002d3f8

## 手寫組語函式
- 否：入口是 `PUSH 0x28` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；結尾跳進另一函式相同的 POP 序列是編譯器的尾段合併。依據：000311dc, 000311e1, 00031380

## 時序敏感
- 否：本身只做一次性的緩衝區配置與複製、6 次呼叫 fd2_slide_panel_down_step 的滑入迴圈，以及每次等待按鍵後處理游標的選單迴圈；動畫的繪製與等待都在 callee 內，本函式自己的指令數不影響畫格時序。依據：000312ae-000312d3, 000312d5-0003137a

## 計算類函式
- 否：只有游標與捲動位移 ±1、可見列判斷與滑動面板列位置 n×0xD+0x70 的計算，不計算遊戲數值。依據：000312c1, 000312c4, 000312f1, 00031304, 0003133a, 00031345, 00031350

## 痕跡候選
- 以 malloc 配置的三個 0xFA00 byte 緩衝區（存到 0x53C5B、0x53C5F、0x53C63）在本函式內沒有釋放，返回時仍留在全域指標中。依據：00031201, 00031213, 00031225, 00031380
- 結尾沒有自己的收尾指令，以 JMP 進入 fd2_load_chapter_shop_item_ids 本體內的 0x2D3F8 共用尾段。依據：00031380, 0002d3f8
- 游標上下移後 fd2_render_promote_candidates_grid 直接畫到 VGA 0xA0000，不更新合成緩衝區 `data_fd2_ui_slide_composed_target_buf_ptr`。依據：0003131a, 00031320

## 只以位址傳出的堆疊實體
- 無：沒有把自己框架內的位址傳給任何 callee，傳給 fd2_render_promote_candidates_grid 的兩個陣列位址是呼叫者的參數。依據：00031294, 00031298
