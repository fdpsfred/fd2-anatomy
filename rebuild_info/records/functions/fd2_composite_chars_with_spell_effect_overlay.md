# fd2_composite_chars_with_spell_effect_overlay

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，經 0x1317D 的共用尾段以不帶位元組數的 RET 返回，呼叫者以 `ADD ESP,0x10` 清除）：目的工作區緩衝區的起點（列距 0x1C8）；加 0x8088 後交給 fd2_composite_battle_tile_map 合成戰場圖塊，再加 0x75D8 與格位移得每個角色的繪製位址；呼叫者 0x1CADD 傳 [0x53A49]、0x1CB04 傳 malloc(0x25680) 的回傳值。依據：0001cbc2, 0001cbc6, 0001cbcb, 0001cc9e, 0001cca2, 0001cccf, 0001cadd, 0001cae8, 0001cb04, 0001cb0a, 0001317d, 00013184
- 第 2 個堆疊參數（入口 ESP +8）：目標角色索引清單的項數，內層掃描索引的有號比較上限；呼叫者轉傳自己的第 3 個參數。依據：0001cba5, 0001cbec, 0001cbee, 0001cad9, 0001cb00
- 第 3 個堆疊參數（入口 ESP +0xC）：目標角色索引清單的位址，每項 1 byte，是 runtime_char 陣列中的索引；角色索引出現在清單中時改畫法術效果精靈；呼叫者轉傳自己的第 4 個參數。依據：0001cba9, 0001cbf0, 0001cbf4, 0001cad5, 0001cafc
- 第 4 個堆疊參數（入口 ESP +0x10）：法術效果精靈在 `data_fd2_resource_portrait_sheet_ptr` 精靈表 +6 位移表中的項次；呼叫者傳 0x4A 與 0x4B 兩種。依據：0001cbda, 0001cbde, 0001cad3, 0001cafa
- 沒有回傳值：ESI 達到 `data_fd2_battle_party_member_count` 時以 JGE 跳到 0x1317D 的共用尾段返回，EAX 是殘值，呼叫者 0x1CAE8、0x1CB0A 清堆疊後不讀 EAX。依據：0001cc1d, 0001cc23, 0001317d, 0001cae8, 0001caeb, 0001cb0a, 0001cb0d

## 手寫組語函式
- 否：入口是 `PUSH 0x38` 加 `CALL __CHK` 的編譯器序言，保存 EBX/ESI/EDI/EBP 後 `SUB ESP,0xC` 配置三個框架槽，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；結束時以 JGE 跳到 0x1317D 與 fd2_walk_step_left 共用的編譯器尾段（ADD ESP,0xC、POP、RET）。依據：0001cb94, 0001cb99, 0001cb9e-0001cba2, 0001cc19, 0001cc23, 0001317d

## 時序敏感
- 否：只在 fd2_animate_spell_full_screen_flash 開頭被呼叫兩次，分別把兩種畫面預先合成到兩個緩衝區；之後閃爍的 8 個畫格只以 fd2_blit_rectangle 複製這兩個緩衝區並以 fd2_delay_ms(0x5A) 等待，本函式不在逐畫格重畫的路徑上。依據：0001cae3, 0001cb05, 0001cb11-0001cb7d

## 計算類函式
- 否：只做視窗剔除、繪製位址與 sprite 索引的計算並呼叫繪圖函式，不計算遊戲數值。依據：0001cc1d-0001cd12

## 痕跡候選
- 無。依據：0001cb94

## 只以位址傳出的堆疊實體
- 無：框架 −0x1C（法術效果精靈位址）、−0x18（角色繪製位址）、−0x14（暫存）三個槽都以值讀寫，傳給 callee 的是以 PUSH [ESP+n] 推入的值，沒有把堆疊位址複製到其他暫存器。依據：0001cbe4, 0001cc0c, 0001cc10, 0001ccd4, 0001cd08
