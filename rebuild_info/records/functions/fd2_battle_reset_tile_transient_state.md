# fd2_battle_reset_tile_transient_state

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，經 `MOV EBP,ESP` 後以 [EBP+0x8] 讀取，cdecl、呼叫者清除）：tile map 起點位址，+0 byte、+2 byte 是寬度與高度的低 byte，+4 起每格 4 byte；所有呼叫者都推入 `data_fd2_battle_tile_map_ptr`。依據：0004dbfd, 0004dc02, 0004dc07, 0004dc09, 0004dc10

## 手寫組語函式
- 是：沒有 `__CHK` 堆疊探測，以 `PUSH EBP`／`MOV EBP,ESP` 建框架卻沒有區域變數，保存了函式內從未使用的 ESI、EBX，以 `LOOP` 指令跑迴圈（編譯器從 C 產不出），`MOV EBP,ESP`、`XOR EAX,EAX`、`MOV ECX,EAX` 都是 reg,r/m 的編碼（8B EC、33 C0、8B C8，編譯器用 89、31），0xFF 在迴圈外一次載入 AL。依據：0004dbfc, 0004dbfd, 0004dc00, 0004dc01, 0004dc0c, 0004dc13, 0004dc2d

## 時序敏感
- 否：在載入戰場、角色初始化、AI 評分與選單流程中被呼叫，每次把整張地圖逐格重設一遍，沒有等待、沒有硬體存取，也不是每個畫格執行的繪圖或解碼迴圈。依據：0004dc15-0004dc2d

## 計算類函式
- 否：只把每格 +3 byte 設為 0xFF、+2 byte 與 +1 byte 以遮罩清除暫時標記，不計算遊戲數值。依據：0004dc13-0004dc27

## 痕跡候選
- 無。依據：0004dbfc

## 只以位址傳出的堆疊實體
- 無：`MOV EBP,ESP` 只用來以 [EBP+0x8] 讀參數，EBP 沒有傳給任何 callee，函式內也沒有 CALL。依據：0004dbfd, 0004dc02
