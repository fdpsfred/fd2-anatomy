# fd2_chapter_18_end

判斷者：agent

## 參數
- 無：本體不讀入口 ESP 以上的堆疊參數槽，EAX、EDX、EBX、ECX 的入口值都沒有被讀取（ECX 在 0x23CE4 先被覆寫）；推給 callee 的都是立即數、自己框架內的陣列位址與全域 [0x53A79]，0x23E38 RET 前沒有設定回傳值的用途。依據：00023cd5-00023ce4, 00023d5a, 00023e2d-00023e38

## 手寫組語函式
- 否：入口是 `PUSH 0x74` 加 `CALL __CHK` 的編譯器序言、PUSH ESI／EDI 與 `SUB ESP,0x3C`，三段 REP MOVSD（ECX=4）加 MOVSB 是 Watcom 對 17 byte 區域陣列初始化的展開，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除，結尾 `ADD ESP,0x3C`、POP EDI、POP ESI、RET 自己返回。依據：00023cd5, 00023cda, 00023cdf-00023ce1, 00023cf2, 00023cf4, 00023d03, 00023d05, 00023d12, 00023d14, 00023e33-00023e38

## 時序敏感
- 否：章節結束的一次性流程，本體沒有迴圈、等待或硬體存取；場景擺放、逐字對話與過場動畫的節奏由 fd2_setup_chars_and_camera_for_intro、fd2_display_dialog_scene 與 fd2_cutscene_event_trigger 負責。依據：00023d39, 00023d60, 00023d74, 00023e11

## 計算類函式
- 否：只複製三個 17 byte 場景表、先保存角色資料再擺放場景、顯示第 7～0xA 段對話與過場事件 0x38／0x39／0x3A、招募角色編號 0x15 與 7，並把 [0x53C03] 章節編號加 1，本身不計算遊戲數值；初始數值的計算在 fd2_init_runtime_char_from_base_growth 內。依據：00023cf2-00023d14, 00023d15, 00023d39, 00023e1b, 00023e25, 00023e2d

## 痕跡候選
- 沒有直接呼叫者：只經 0x51DE9 章節結束處理表的 0x51E2D 格由間接呼叫進入（0x1541F、0x1D479、0x25E23、0x25E3A、0x25F10、0x260F5）。依據：00023cd5
- `SUB ESP,0x3C` 配置 60 byte，三個陣列只用 51 byte，框架 −0x33～−0x31、−0x1F～−0x1D、−0x0B～−0x09 沒有讀寫。依據：00023ce1, 00023ce9, 00023cfa, 00023d0b

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 17 byte：每角色 X 座標 byte 陣列（0x521C3 表的副本），以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023ce9, 00023d34, 00023d38, 00023d39
- 框架 −0x30 起 17 byte：每角色 Y 座標 byte 陣列（0x521D4 表的副本），以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023cfa, 00023d2f, 00023d33, 00023d39
- 框架 −0x44 起 17 byte：每角色面向 byte 陣列（0x521E5 表的副本，0x23D0B MOV EDI,ESP 為複製目的），以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023d0b, 00023d2a, 00023d2e, 00023d39
