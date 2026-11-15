# fd2_chapter_17_end

判斷者：agent

## 參數
- 無：不讀任何入口 ESP 以上的堆疊參數槽，ECX、EDI、ESI 在使用前由 0x23B6E～0x23B85 設定，EAX 由 fd2_check_party_has_char_id 回傳後才被讀；推給 callee 的都是立即數、自己框架內的陣列位址、經 JZ 確認為 0 的 EAX 與全域 [0x53A79]，結尾 INC 章節編號後 RET，沒有設定回傳值的用途。依據：00023b6e-00023b9d, 00023bf8, 00023bf9, 00023cc9-00023cd4

## 手寫組語函式
- 否：入口是 `PUSH 0x58` 加 `CALL __CHK` 的編譯器序言、PUSH ESI／EDI 與 `SUB ESP,0x20`，兩段 `MOV ECX,4` 加 `REP MOVSD` 是 Watcom 對 16 byte 區域陣列初始化的展開，兩條路徑以 PUSH 不同過場編號後共用 0x23C5F 的 CALL 是編譯器的尾段合併，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與 `ADD ESP,0x20`、POP、RET 尾段。依據：00023b5f, 00023b64, 00023b69-00023b6b, 00023b7c, 00023b8a, 00023be6, 00023be8, 00023c5d, 00023c5f, 00023ccf-00023cd4

## 時序敏感
- 否：章節結束的一次性流程，本體沒有迴圈、等待或硬體存取；畫面平移、過場動畫與逐字輸出的節奏由 fd2_pan_cursor_and_window、fd2_cutscene_event_trigger、fd2_display_dialog_scene 與 fd2_setup_chars_and_camera_for_intro 負責。依據：00023bd4, 00023c04, 00023c3f, 00023c5f, 00023c86

## 計算類函式
- 否：只複製場景座標表、保存角色資料、依蜜蒂（角色編號 0x12）是否在隊中選擇對話與過場、招募角色編號 0x10 並把章節編號加 1，本身不計算遊戲數值。依據：00023b8c, 00023b93, 00023b9d, 00023cc1, 00023cc9

## 痕跡候選
- 沒有直接呼叫者：只經 0x51DE9 章節結束處理表的第 0x10 格（0x51E29）由間接呼叫進入（0x1541F、0x1D479、0x25E23、0x25E3A、0x25F10、0x260F5）。依據：00023b5f
- 兩個 16 byte 場景表在分支前無條件複製到框架，但只有蜜蒂不在隊中的路徑（0x23BEA 起）把它們的位址傳出；蜜蒂在隊中的路徑（0x23B9F 起）不讀這些副本。依據：00023b7c, 00023b8a, 00023b9d, 00023b9f, 00023bfa, 00023bff
- fd2_setup_chars_and_camera_for_intro 的第 3 個參數（面向）與第 4 個參數（範圍起點）都以 PUSH EAX 推入，值是 fd2_check_party_has_char_id 回傳並經 0x23B9D JZ 確認的 0，不是立即數；面向 0 小於 4，依 callee 紀錄是所有角色共用的面向值。依據：00023b9b, 00023b9d, 00023bf8, 00023bf9

## 只以位址傳出的堆疊實體
- 框架 −0x18 起 16 byte：每角色 X 座標 byte 陣列（0x521A3 表的副本，0x23B73 LEA EDI 為複製目的），以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023b73, 00023bff, 00023c03, 00023c04
- 框架 −0x28 起 16 byte：每角色 Y 座標 byte 陣列（0x521B3 表的副本，0x23B83 MOV EDI,ESP 為複製目的），以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023b83, 00023bfa, 00023bfe, 00023c04
