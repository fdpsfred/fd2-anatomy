# fd2_recompute_runtime_char_total_stats

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，堆疊呼叫、呼叫者清除）：`data_fd2_shared_menu_party_roster_buffer_ptr` 名冊緩衝區的筆索引，乘 0x50 後加到緩衝區指標得到要重算的紀錄（`runtime_char` 版面），不檢查範圍。依據：0001146a, 0001146e-0001147e

## 手寫組語函式
- 否：入口是 `PUSH 0x24` 加 `CALL __CHK` 的編譯器序言，接著 PUSH EBX、ESI、EDI 與 `SUB ESP,0x10`，迴圈以 CMP、JGE 與 INC 寫成，呼叫 fd2_get_item_effect_entry 是一般的堆疊呼叫加 ADD ESP 清除。依據：0001145a-00011467, 0001149b-000114a3, 000114b6-000114bc

## 時序敏感
- 否：由 fd2_init_runtime_char_from_base_growth 與 fd2_save_runtime_char_to_template 在初始化與存檔時呼叫，只跑 8 格背包的迴圈，沒有硬體存取。依據：000114a0, 000114b7

## 計算類函式
- 是：從紀錄的 +0x37、+0x39、+0x3E 基值加上 8 格中已裝備（旗標 0x40）道具的 `ap`、`dp`、`ht`、`ev`，以 int 累加後截成 16 bit 寫入 +0x48、+0x4A、+0x4C、+0x4E；輸入含任意基值、裝備旗標與道具編號，空間大。依據：00011480-00011498, 000114ad, 000114bf-000114da, 000114e0-000114f7, 000114fb

## 痕跡候選
- 無。依據：0001145a

## 只以位址傳出的堆疊實體
- 無：框架 −0x1C 起 0x10 byte 的四個 int 合計只以 [ESP+n] 直接讀寫，沒有把堆疊位址複製到其他暫存器或傳給任何函式。依據：00011467, 00011484-00011498, 000114e0-000114f7
