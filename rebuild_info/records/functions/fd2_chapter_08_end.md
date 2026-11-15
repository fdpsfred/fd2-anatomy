# fd2_chapter_08_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽或暫存器輸入，ESI、EDI 在使用前都先以 PUSH 保存再覆寫；由章節結束處理指標表的 0x51E05 槽間接呼叫。沒有回傳值的用途：0x235B7 JMP 進 fd2_chapter_05_end 的共用尾段 0x2327D，EAX 是 fd2_save_runtime_char_to_template 留下的值。依據：000234c5, 000234c6, 000234ca, 000234ce, 000235b7, 0002327d, 00023285, 00023295

## 手寫組語函式
- 否：入口是 `PUSH 0x50` 加 `CALL __CHK` 的編譯器序言，區域陣列以編譯器產生的 MOVSD／MOVSW 從常數表初始化，全部是 cdecl 呼叫與 `ADD ESP` 清除；結尾推入角色編號後 JMP 進 fd2_chapter_05_end 的 0x2327D 尾段（呼叫 fd2_init_runtime_char_from_base_growth、保存名冊、章節編號加 1、`ADD ESP,0x18`、POP EDI、POP ESI、RET），框架大小與保存的暫存器相同，屬 Watcom 的尾段合併。依據：000234bb, 000234c0, 000234c5-000234c7, 000234d3-000234e0, 000235b5, 000235b7, 00023290-00023295

## 時序敏感
- 否：本體只複製兩張 10 byte 表、依序呼叫擺放角色、兩段對話、兩個過場事件、色盤全黑與清畫面，再經共用尾段加入角色並把章節編號加 1；淡出、等待、逐字輸出與過場畫格的時間都由 callee 決定，本函式自己的指令數不影響可觀察時序。依據：000234fe, 00023525, 00023539, 00023560, 0002357e, 00023599, 000235ad, 000235b7

## 計算類函式
- 否：只以固定參數呼叫 callee、設定兩個全域，並在共用尾段把 `data_fd2_chapter_current_chapter_id` 加 1，本身不計算遊戲數值；角色數值的計算在 fd2_init_runtime_char_from_base_growth。依據：000234e2-000235b7, 0002328a

## 痕跡候選
- 無。依據：000234bb

## 只以位址傳出的堆疊實體
- 框架 −0x14 起 10 byte 的每角色 X 座標 byte 陣列（0x234CA `LEA EDI,[ESP+0xC]` 為複製目的，從 0x520FF 複製）：位址由 0x234F9 `LEA EAX,[ESP+0x34]` 算出，以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：000234ca, 000234d3, 000234f9, 000234fd, 000234fe
- 框架 −0x20 起 10 byte 的每角色 Y 座標 byte 陣列（0x234D7 `MOV EDI,ESP` 為複製目的，此時 ESP 為入口 −0x20，從 0x52109 複製）：位址由 0x234F4 `LEA EAX,[ESP+0x24]` 算出，以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：000234d7, 000234de, 000234f4, 000234f8, 000234fe
