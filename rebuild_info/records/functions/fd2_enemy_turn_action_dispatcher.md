# fd2_enemy_turn_action_dispatcher

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，經 0x1317D 共用尾段以不帶位元組數的 RET 返回）：行動角色在 `runtime_char` 陣列中的索引，載入 ESI 後乘 0x50 取角色紀錄（`flags`、+0x34 AI 行為類別、+0x35／+0x36 AI 參數、+0x3D 格事件編號、座標），並當全部 AI callee、fd2_pan_cursor_to_char、fd2_ai_pass_turn_with_heal、fd2_add_item_to_inventory、fd2_mark_char_as_dead 與 fd2_mark_char_acted_this_turn 的角色索引參數。依據：00013ab0, 00013ab8-00013ac8, 00013af4, 00013ba4, 00013c0e, 00013cf7, 00013d8c, 00013e7f
- 第 2 個堆疊參數（入口 ESP +8）：行動方的隊伍選擇旗標，載入 EDI，本函式不判斷它的值，只原樣當評分、移動、執行 callee 的第 2 個參數與 fd2_ai_walk_to_target_tile 的第 4 個參數。依據：00013ab4, 00013af3, 00013bad, 00013bf4, 00013e07, 00013e37

## 手寫組語函式
- 否：入口是 `PUSH 0x30` 加 `CALL __CHK` 的編譯器序言，接著保存 EBX／ESI／EDI／EBP 與 `SUB ESP,0xC`，主體是一連串 CMP 分派與 cdecl 呼叫，結尾跳到編譯器共用的 0x1317D 尾段（ADD ESP,0xC、四次 POP、RET）。依據：00013a9f-00013aad, 00013b26, 00013e97

## 時序敏感
- 否：每個 AI 角色每回合只執行一次，本身只做分派與比較，沒有迴圈、沒有直接存取硬體；動畫與走動的時間由 callee 決定。依據：00013a9f-00013e97

## 計算類函式
- 否：依 AI 行為類別選擇要呼叫的評分、移動、攻擊函式，唯一的數值運算是索引乘 0x50 與格事件編號乘 3，不計算遊戲數值。依據：00013ab8-00013ac8, 00013cc5-00013ccc

## 痕跡候選
- AI 行為類別 6 與 12～15 沒有對應分支：0x13E05 不等於 0xB 時直接跳到收尾段，不攻擊、不移動也不休息。依據：00013e02, 00013e05
- 類別 2 在攻擊沒有行動時以 fd2_ai_score_physical_attack 的 EAX 決定是否休息，而該函式紀錄中兩條結束路徑都回傳 0，所以這條路徑必定呼叫 fd2_ai_pass_turn_with_heal，評分結果沒有被使用。依據：00013b5f, 00013b64, 00013b1e, 00013c06, 00013c0e
- 類別 8 跳到 0x1317D 直接返回，跳過 fd2_check_tile_event_post_action、fd2_mark_char_acted_this_turn、fd2_clear_all_chars_facing 與 fd2_composite_battle_frame 的收尾。依據：00013d97, 00013d9a
- 類別 5 站上寶物格時，種類 ≥2（`DROP_EVENT`、`DROP_DIALOG`）的撿取項目只把格事件標成已取走，不執行事件、不顯示對話，也不寫進掉落紀錄，該項目就此失去作用；推論是 AI 只設計成撿道具與金錢。依據：00013cdd, 00013ce0, 00013d00, 00013d05
- 類別 5 撿到寶物後以 `MOV byte [EBX+0x34],7` 寫整個 byte，`ai_class` 的高 4 bit（`AI_FLAG_PREFER_PHYSICAL`、`AI_FLAG_HEAL_ITEM_PRIORITY`）一併清掉，而章節事件改類別時以 0xF0 保留它們（0x341CB）。依據：00013d20, 000341cb

## 只以位址傳出的堆疊實體
- 框架 −0x14 起 2 byte 的格座標輸出區塊（+0 x、+1 y，所在的 dword 槽 −0x14～−0x11）：類別 5 在 0x13C53 `LEA EAX,[ESP+0x8]`（ESP 為入口 −0x1C）取得位址，以第 2 個參數傳給 fd2_find_tile_with_attribute_match 接收找到的寶物格座標，之後在 0x13C6B／0x13C71 推給 fd2_ai_walk_to_target_tile，並在 0x13CA1／0x13CB2 與角色到達後的座標比較。依據：00013c53, 00013c57, 00013c59, 00013c6b, 00013c71, 00013ca1, 00013cb2
