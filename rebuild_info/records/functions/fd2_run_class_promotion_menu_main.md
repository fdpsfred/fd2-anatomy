# fd2_run_class_promotion_menu_main

判斷者：agent

## 參數
- 無：函式不讀入口 ESP 以上的堆疊槽，進入時保存 EBX、ESI、EDI、EBP 後都先重新賦值（ESI 在 0x313A3 取候選數、EDI 在 0x31490 取角色索引、EBX 在 0x314ED 取是／否結果、EBP 在 0x315A6 取 FILE*），EAX、ECX、EDX 進入後沒有被讀取；回傳值沒有設定，0x315FA 起 ADD ESP,0x44、POP 四個暫存器、RET 返回。依據：0003138f-00031393, 00031396, 000313a3, 00031490, 000314ed, 000315a6, 000315fa-00031601

## 手寫組語函式
- 否：入口是 `PUSH 0x7c` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 SHL／ADD 組成的 ×0x50 索引。依據：00031385, 0003138a, 0003149d-000314a4

## 時序敏感
- 否：只依序呼叫對話框、選單、動畫與音樂函式，本身沒有逐畫格執行的迴圈，也不直接存取硬體；唯一的迴圈是重新載入隊伍肖像的檔案讀取。依據：00031385-00031601

## 計算類函式
- 否：不計算遊戲數值；只依選中候選的轉職後形態決定要消耗的道具，再把以該形態查轉職結果表得到的職業編號與轉職後形態寫回角色紀錄（+0x20 `job_id`、+0x07 `form_id`），數值變化交給 fd2_execute_class_promotion_with_dialog。依據：0003150f-0003153d, 00031569-0003157a, 000315e8

## 痕跡候選
- 無。依據：00031385

## 只以位址傳出的堆疊實體
- 框架 −0x54 起 0x20 byte 的轉職後形態陣列（byte，`form_id` 的值）：0x31396 `MOV EAX,ESP`（此時 ESP 為入口 −0x54）後以第 2 個參數傳給 fd2_build_promotion_candidates_with_targets 填寫；0x3145A `MOV EAX,ESP` 後以第 3 個參數傳給 fd2_promote_member_select_loop；本函式在 0x31495 以游標讀回選中的一項。依據：00031393, 00031396, 00031398, 0003139e, 0003145a, 0003145c, 00031463, 00031495
- 框架 −0x34 起 0x20 byte 的候選角色索引陣列（byte）：0x31399 `LEA EAX,[ESP+0x24]`（PUSH 後 ESP 為入口 −0x58）以第 1 個參數傳給 fd2_build_promotion_candidates_with_targets 填寫；0x3145D 同樣的 LEA 以第 2 個參數傳給 fd2_promote_member_select_loop；本函式在 0x31490 以游標讀回選中的一項。依據：00031399, 0003139d, 0003139e, 0003145d, 00031461, 00031463, 00031490
