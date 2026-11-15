# fd2_chapter_12_end

判斷者：agent

## 參數
- 無：本體與跳入的共用尾段（0x239B1 起）都不讀入口 ESP 以上的堆疊參數槽，EAX、EDX、EBX、ECX 的入口值都沒有被讀取；推給 callee 的都是立即數、自己框架內的陣列位址與全域 [0x53A79]，尾段 RET 前沒有設定回傳值的用途。依據：000237d5-0002389a, 000239b1-000239bc

## 手寫組語函式
- 否：入口是 `PUSH 0x68` 加 `CALL __CHK` 的編譯器序言、PUSH ESI／EDI 與 `SUB ESP,0x30`，三段 MOVSD×3、MOVSW 是 Watcom 對 14 byte 區域陣列初始化的展開，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除；結尾 JMP 0x239B1 共用 fd2_chapter_14_end 框架相同（同為 PUSH ESI／EDI、`SUB ESP,0x30`）的 INC、`ADD ESP,0x30`、POP、RET 尾段，是 Watcom 的尾段合併。依據：000237d5, 000237da, 000237df-000237e1, 000237ed-0002380a, 000238e6-000238e8, 0002389a, 000239b1-000239bc

## 時序敏感
- 否：章節結束的一次性流程，本體沒有迴圈、等待或硬體存取；場景擺放、逐字對話與過場動畫的節奏由 fd2_setup_chars_and_camera_for_intro、fd2_display_dialog_scene 與 fd2_cutscene_event_trigger 負責。依據：0002382b, 00023852, 0002385c, 00023883

## 計算類函式
- 否：只複製三個 14 byte 場景表、擺放場景、顯示第 3、4 段對話與過場事件 0x2D、保存角色資料、招募角色編號 0x11，並由共用尾段把 [0x53C03] 章節編號加 1，本身不計算遊戲數值。依據：000237ed-0002380a, 0002382b, 0002388b, 00023892, 000239b1

## 痕跡候選
- 沒有直接呼叫者：只經 0x51DE9 章節結束處理表的 0x51E15 格由間接呼叫進入（0x1541F、0x1D479、0x25E23、0x25E3A、0x25F10、0x260F5）。依據：000237d5
- 本體沒有自己的返回：0x2389A JMP 進 fd2_chapter_14_end 本體內的 0x239B1，由那裡的 INC [0x53C03]、`ADD ESP,0x30`、POP EDI、POP ESI、RET 完成。依據：0002389a, 000239b1, 000239b7, 000239bc
- `SUB ESP,0x30` 配置 48 byte，三個陣列只用 42 byte，框架 −0x2A～−0x29、−0x1A～−0x19、−0x0A～−0x09 沒有讀寫。依據：000237e1, 000237e4, 000237f2, 00023800

## 只以位址傳出的堆疊實體
- 框架 −0x18 起 14 byte：每角色 X 座標 byte 陣列（0x52129 表的副本），以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：000237e4, 00023826, 0002382a, 0002382b
- 框架 −0x28 起 14 byte：每角色 Y 座標 byte 陣列（0x52137 表的副本），以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：000237f2, 00023821, 00023825, 0002382b
- 框架 −0x38 起 14 byte：每角色面向 byte 陣列（0x52145 表的副本，0x23800 MOV EDI,ESP 為複製目的），以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023800, 0002381c, 00023820, 0002382b
