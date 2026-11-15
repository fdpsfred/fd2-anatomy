# fd2_chapter_26_end

判斷者：agent

## 參數
- 無：不讀任何入口 ESP 以上的堆疊參數槽，ECX、ESI、EDI、EDX、EAX、EBX 在使用前都先被覆寫；推給 callee 的都是立即數、自己框架內的陣列位址、全域 [0x53A79] 與由 [0x53AD5] 陣列算出的頁編號，結尾 JMP 進 0x15487 的共用尾段前沒有設定回傳值的用途。依據：00024e80-0002504d

## 手寫組語函式
- 否：入口是 `PUSH 0x6C` 加 `CALL __CHK` 的編譯器序言、PUSH EBX／ESI／EDI 與 `SUB ESP,0x30`，三段 `MOV ECX,4` 加 REP MOVSD 是 Watcom 對 16 byte 區域陣列初始化的展開，掃描迴圈是一般的索引乘 0x50 定址，其餘是 cdecl 呼叫與 `ADD ESP` 清除，結尾 JMP 進 fd2_execute_ai_offensive_spell 本體 0x15487 的 `ADD ESP,0x30`、POP EDI／ESI／EBX、RET 共用尾段（框架大小與保存的暫存器相同），屬 Watcom 的尾段合併。依據：00024e80, 00024e85, 00024e8a-00024e8d, 00024e9e, 00024eae, 00024ebc, 00024ed0-00024ede, 0002504d, 00015487

## 時序敏感
- 否：章節結束的一次性流程，本體唯一的迴圈只掃描角色槽並改寫座標，沒有等待或硬體存取；逐字輸出、場景擺放與過場動畫的節奏由 fd2_display_dialog_scene、fd2_setup_chars_and_camera_for_intro 與 fd2_cutscene_event_trigger 負責。依據：00024ec5-00024ef0, 00024f11, 00024f43, 00024f57, 00024f7e, 00024f92, 00024fc4, 00024fd8, 00024fff, 00025013, 0002503a

## 計算類函式
- 否：只複製場景座標表、把 `portrait_id` 0x1F 的角色移到定點、擺放角色、顯示五段對話（其中兩段的頁編號是旗標加常數）與四個過場事件、保存角色資料並把 [0x53C03] 的章節編號加 1，本身不計算遊戲數值。依據：00024e9e-00024ebc, 00024ee9, 00024eec, 00024f11, 00024f39, 00024fba, 00025042, 00025047

## 痕跡候選
- 沒有直接呼叫者：只經 0x51E4D 的章節結束處理表項目由間接呼叫進入（0x1541F、0x1D479、0x25E23、0x25E3A、0x25F10、0x260F5）。依據：00024e80
- fd2_setup_chars_and_camera_for_intro 的第 7、8、9 個參數（額外角色的 X、Y、面向）推入 0，但第 6 個參數是 0，callee 0x23430 JZ 略過額外角色，這三個值不被讀取。依據：00024ef6, 00024ef8, 00024efa, 00024efc, 00023430
- 掃描迴圈找到 `portrait_id` 0x1F 的角色後仍繼續掃到 `data_fd2_battle_party_member_count`，不提前結束；迴圈結束條件是有號的 JGE。依據：00024ecc, 00024ef0

## 只以位址傳出的堆疊實體
- 框架 −0x1C 起 16 byte：每角色 X 座標 byte 陣列（0x522D6 表的副本），以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00024e95, 00024f0c, 00024f10, 00024f11
- 框架 −0x2C 起 16 byte：每角色 Y 座標 byte 陣列（0x522E6 表的副本），以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00024ea5, 00024f07, 00024f0b, 00024f11
- 框架 −0x3C 起 16 byte：每角色面向 byte 陣列（0x522F6 表的副本，0x24EB5 MOV EDI,ESP 為複製目的），以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00024eb5, 00024f02, 00024f06, 00024f11
