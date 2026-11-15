# fd2_run_give_item_menu

判斷者：agent

## 參數
- 無：本體沒有讀取任何入口 ESP +k 的堆疊位置，也不使用呼叫者傳入的暫存器值（EBX、ESI、EDI 在入口推入保存後才寫入使用）；沒有回傳值，離開時 EAX 是最後一次 fd2_close_intro_dialog_with_slide_out 留下的值，經 0x2FF9E 的共用尾段（ADD ESP,8／POP EDI、ESI、EBX／RET，不帶位元組數）返回。依據：0002f8f4-0002f8f7, 0002f9fd, 0002fa05

## 手寫組語函式
- 否：入口是 `PUSH 0x3C` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；以 JZ 跳到另一函式內相同的收尾是編譯器的尾段共用。依據：0002f8ea-0002f8ef, 0002f979, 0002fa05

## 時序敏感
- 否：只在選單之間串接對話框、名單選擇與道具清單選擇，並在背包間搬移一個道具；迴圈以按鍵輸入推進，每次輸入間只執行少量指令，沒有直接存取硬體。依據：0002f8fa-0002fb9a

## 計算類函式
- 否：只收集背包道具 ID、比較格數並呼叫移除與加入道具，不計算遊戲數值；重算能力值交給 fd2_recalculate_combat_stats。依據：0002f8ff-0002f919, 0002faf7, 0002fb6c-0002fb92

## 痕跡候選
- 道具選單的游標（壓縮後清單的位置）在 0x2FA71 原樣當成背包格索引傳給 fd2_get_inventory_slot_item_id 與 fd2_remove_inventory_slot_at，只有在背包格沒有空隙時兩者才相同。依據：0002fa71, 0002fb6c-0002fb7a
- 受贈者沒有與給予者比較：選同一人時背包未滿就照常移除再加入。依據：0002fad4-0002fafa, 0002fb6c-0002fb89

## 只以位址傳出的堆疊實體
- 框架 −0x14 起 8 byte（`SUB ESP,0x8` 配置的整個區域）的 uint8[8] 可給道具 ID 清單，存放給予者非空背包格的道具 ID：位址以第 2 個參數傳給 fd2_open_shop_dialog_panel（0x2FA44 `LEA EAX,[ESP+0x4]`，此時 ESP 為入口 −0x18），也以第 2 個參數傳給 fd2_shop_menu_input_loop（0x2FA5A `LEA EAX,[ESP+0x4]`）；兩者的第 1 個參數都是道具數 EBX。依據：0002f8f7, 0002f915, 0002fa44, 0002fa4a, 0002fa5a, 0002fa60
