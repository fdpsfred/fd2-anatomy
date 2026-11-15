# fd2_chapter_05_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽或暫存器輸入，ESI、EDI 在使用前都先以 PUSH 保存再覆寫；由章節結束處理指標表的 0x51DF9 槽間接呼叫。沒有回傳值的用途：EAX 是 fd2_save_runtime_char_to_template 留下的值。依據：00023203-0002320c, 00023285, 00023295

## 手寫組語函式
- 否：入口是 `PUSH 0x50` 加 `CALL __CHK` 的編譯器序言，區域陣列以編譯器產生的 MOVSD／MOVSW／MOVSB 從常數表初始化，全部是 cdecl 呼叫與 `ADD ESP` 清除；0x2327D 起的尾段由 fd2_chapter_08_end（0x235B7）、0x2328A 起的尾段由 fd2_chapter_03_end（0x23160、0x231B7）以 JMP 共用，屬 Watcom 的尾段合併。依據：000231f9, 000231fe, 00023211-0002322c, 00023251, 0002327d, 0002328a

## 時序敏感
- 否：本體只複製三張 7 byte 表、依序呼叫擺放角色、顯示對話、加入角色與保存名冊的函式，再把章節編號加 1；淡出、等待與逐字輸出的時間都由 callee 決定，本函式自己的指令數不影響可觀察時序。依據：0002324c, 00023273, 0002327d, 00023285, 0002328a

## 計算類函式
- 否：只以固定參數呼叫 callee 並把 `data_fd2_chapter_current_chapter_id` 加 1，本身不計算遊戲數值；角色數值的計算在 fd2_init_runtime_char_from_base_growth。依據：0002322d-0002328a

## 痕跡候選
- 無。依據：000231f9

## 只以位址傳出的堆疊實體
- 框架 −0x10 起 7 byte 的每角色 X 座標 byte 陣列（0x23208 `LEA EDI,[ESP+0x10]` 為複製目的，從 0x520CF 複製）：位址由 0x23247 `LEA EAX,[ESP+0x38]` 算出，以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023208, 00023211, 00023247, 0002324b, 0002324c
- 框架 −0x18 起 7 byte 的每角色 Y 座標 byte 陣列（0x23215 `LEA EDI,[ESP+0x8]` 為複製目的，從 0x520D6 複製）：位址由 0x23242 `LEA EAX,[ESP+0x2C]` 算出，以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023215, 0002321e, 00023242, 00023246, 0002324c
- 框架 −0x20 起 7 byte 的每角色面向 byte 陣列（0x23222 `MOV EDI,ESP` 為複製目的，此時 ESP 為入口 −0x20，從 0x520DD 複製）：位址由 0x2323D `LEA EAX,[ESP+0x20]` 算出，以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023222, 00023229, 0002323d, 00023241, 0002324c
