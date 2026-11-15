# fd2_chapter_16_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽（框架內的存取都在 SUB ESP,0x28 配置的區域內），EAX、EDX 在使用前都先被覆寫；沒有回傳值的用途，結尾 INC `data_fd2_chapter_current_chapter_id` 後 POP 三個暫存器返回，EAX 是最後一次呼叫留下的值。依據：00023a14-00023a17, 00023a24, 00023a3d, 00023a52, 00023b52-00023b5e

## 手寫組語函式
- 否：入口是 `PUSH 0x64` 加 `CALL __CHK` 的編譯器序言，區域陣列以 REP MOVSD 初始化，其餘是一般的 cdecl 呼叫與 `ADD ESP` 清除。依據：00023a0a, 00023a0f, 00023a2d, 00023a3b, 00023a63

## 時序敏感
- 否：本身只有 8 次的角色死亡檢查迴圈與條件分支，沒有等待迴圈、沒有直接存取硬體埠；畫面輸出與過場演出都交給 callee。依據：00023a66-00023a84, 00023adc, 00023af0

## 計算類函式
- 否：只計數死亡角色並與固定門檻比較來決定劇情分支，不計算遊戲數值。依據：00023a80, 00023a8b, 00023a9a, 00023ab6

## 痕跡候選
- 無。依據：00023a0a

## 只以位址傳出的堆疊實體
- 框架 −0x24 起 16 byte 的每角色 X 座標陣列（`data_fd2_chapter_ch16_end_scene_char_pos_x_table` 的副本，0x23A24 `LEA EDI,[ESP+0x10]` 當複製目的）：位址以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro（0x23A59 `LEA EAX,[ESP+0x38]`）。依據：00023a24, 00023a2d, 00023a59, 00023a5d, 00023a5e
- 框架 −0x34 起 16 byte 的每角色 Y 座標陣列（`data_fd2_chapter_ch16_end_scene_char_pos_y_table` 的副本，0x23A34 `MOV EDI,ESP` 當複製目的）：位址以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro（0x23A54 `LEA EAX,[ESP+0x24]`）。依據：00023a34, 00023a3b, 00023a54, 00023a58, 00023a5e
