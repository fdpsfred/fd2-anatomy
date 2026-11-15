# fd2_chapter_03_end

判斷者：agent

## 參數
- 無：不讀任何堆疊參數槽，EAX 在 0x23135 測試前由 fd2_check_char_is_dead 的回傳值設定，ESI、EDI 先保存後才覆寫，EDX、EBX、ECX 沒有使用。依據：000230fc-00023126, 0002312d, 00023135

## 手寫組語函式
- 否：入口是 `PUSH 0x50` 加 `CALL __CHK` 的編譯器序言，三段 MOVSD／MOVSW／MOVSB 是 7 byte 初始化陣列的編譯器複製，其餘是 cdecl 呼叫與 `ADD ESP` 清除，兩條路徑都 JMP 到 fd2_chapter_05_end 本體中 0x2328A 的共用尾段（INC 章節索引、`ADD ESP,0x18`、POP EDI、POP ESI、RET），屬 Watcom 的尾段合併。依據：000230f2, 000230f7, 0002310a-00023125, 00023160, 000231b7, 0002328a-00023295

## 時序敏感
- 否：本身沒有迴圈、等待或硬體存取，畫面切換與逐字輸出的節奏由 fd2_setup_chars_and_camera_for_intro 與 fd2_display_dialog_scene 負責。依據：0002317e, 00023158, 000231a5

## 計算類函式
- 否：保存角色資料、依 `runtime_char` 索引 6 是否陣亡分支顯示對話，存活時擺放場景並招募角色編號 2，最後章節索引加 1，不計算遊戲數值；招募時的數值計算在 fd2_init_runtime_char_from_base_growth。依據：00023126, 0002312d, 00023137, 000231af, 0002328a

## 痕跡候選
- 沒有直接呼叫者：只經章節結束處理表 0x51DF1 格由間接呼叫進入（0x1541F、0x1D479、0x25E23、0x25E3A、0x25F10、0x260F5）。依據：000230f2
- 三張場景表在分支前一律複製到框架，陣亡路徑（0x23139 起）不使用這三份複本。依據：0002310a-00023125, 00023137, 00023139-00023160

## 只以位址傳出的堆疊實體
- 框架 −0x10 起 7 byte 每角色 X 座標表複本（由 0x520BA 複製，0x23101 `LEA EDI,[ESP+0x10]` 取位址當複製目的）：0x23179 `LEA EAX,[ESP+0x38]` 再取位址，以第 1 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：00023101, 0002310a, 00023179, 0002317e
- 框架 −0x18 起 7 byte 每角色 Y 座標表複本（由 0x520C1 複製，0x2310E `LEA EDI,[ESP+0x8]` 取位址當複製目的）：0x23174 `LEA EAX,[ESP+0x2c]` 再取位址，以第 2 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：0002310e, 00023117, 00023174, 0002317e
- 框架 −0x20 起 7 byte 每角色面向表複本（由 0x520C8 複製，0x2311B `MOV EDI,ESP` 取位址當複製目的）：0x2316F `LEA EAX,[ESP+0x20]` 再取位址，以第 3 個參數傳給 fd2_setup_chars_and_camera_for_intro。依據：0002311b, 00023122, 0002316f, 0002317e
