# fd2_run_recruitment_or_branch_screen

判斷者：agent

## 參數
- 沒有傳入參數：入口後只保存 EBX、ESI、EDI、EBP 並先重新賦值（EBP 0x318BE、EDI 0x318C3、ESI 0x318C5、EBX 0x319D4），所有堆疊讀取都落在 `SUB ESP,0x2C` 配置的框架內（−0x3C～−0x14），不讀入口 ESP 以上的槽。依據：000318b7-000318c5, 000319d4
- 回傳值 EAX：EDI 的值，只會是 0 或 1；人數選滿（EDI＝1）、章節要求的必要角色都在名單中、確認對話沒有取消而且選中「是」（`data_fd2_ui_menu_cursor_idx` 為 0）時回傳 1，Esc 取消、必要角色缺席、對話取消或選「否」時在 0x31DB2 清為 0；兩個呼叫者都以 TEST EAX 判斷是否重來。依據：00031cd4, 00031cd7, 00031da4, 00031da9, 00031db0, 00031db2, 00031db4, 0002ccd6, 0002d16b

## 手寫組語函式
- 否：入口是 `PUSH 0x64` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫、`ADD ESP` 清除與暫存器保存的結尾。依據：000318ad, 000318b2, 00031db6-00031dbd

## 時序敏感
- 否：滑入、滑出與選單迴圈的每個畫格都由 fd2_render_status_screen_slide_frame、fd2_wait_input_with_recruitment_repaint 與 fd2_render_recruitment_select_screen 完成，本函式在迴圈內只做計數、按鍵比較、游標加減與呼叫參數準備，畫面複製交給 CRT 的 memmove，本身不直接存取硬體。依據：000319db-00031a17, 00031a1e-00031b38, 00031b42-00031b7e

## 計算類函式
- 否：不計算遊戲數值；只處理游標移動、選取旗標切換與人數比較，依章節索引選出必要角色後把檢查與排序交給 fd2_require_char_id_in_active_party、fd2_reorder_party_by_selection 與 fd2_pin_required_char_to_party_slot1。依據：00031a54, 00031a68, 00031a74, 00031c40-00031d34

## 痕跡候選
- 第 3 次 malloc 的面板緩衝區指標同時存進框架 −0x1C 與 −0x14；−0x1C 只在 0x31953～0x319C8 的面板準備與初次繪製讀取，之後選單迴圈與 free 都改讀 −0x14。依據：00031913, 0003191a, 000319c8, 00031a25, 00031bb4
- 框架為選取狀態陣列保留 0x20 byte（−0x3C～−0x1D），memset 只清前 0x1E byte，後 2 byte 沒有被讀寫。依據：000318bb, 000318c7, 000318cf
- memset 只清選取狀態陣列的前 0x1E 格，但游標可達 `data_fd2_shared_menu_party_member_count` − 2，名冊滿 `ROSTER_CHAR_CAPACITY`（0x20）人時第 0x1E 格會被 0x31A54 切換、被 fd2_count_selected_chars 與 fd2_reorder_party_by_selection 讀取，而它沒有被清除，初值是框架中殘留的內容。依據：000318c7, 00031a54, 00031a99, 00031a9f
- 本體 0x31DB9 起的 POP EBP／EDI／ESI／EBX／RET 也是 fd2_render_recruitment_select_screen 0x31F86 的 JGE 目標，該函式以這段共用尾段返回。依據：00031db9, 00031f86

## 只以位址傳出的堆疊實體
- 框架 −0x3C 起 0x20 byte 區域（前 0x1E byte 使用）的選取狀態 byte 陣列，第 i 個 byte 是格位 i（名單第 i+1 格成員）的選取旗標：位址以第 1 個參數傳給 memset（0x318CA `LEA EAX,[ESP+0x8]`）、以第 3 個參數傳給 fd2_render_recruitment_select_screen（0x319C2、0x31B0C `LEA EAX,[ESP+0x4]`）、以第 3 個參數傳給 fd2_wait_input_with_recruitment_repaint（0x31A1F `LEA EAX,[ESP+0x4]`）、以第 1 個參數傳給 fd2_count_selected_chars（0x31A5D `MOV EAX,ESP`）與 fd2_reorder_party_by_selection（0x31A71 `MOV EAX,ESP`）；本函式另外只在 0x31A54 以 XOR 直接切換游標格位的 byte。依據：000318ca, 000318cf, 000319c2, 000319cc, 00031a1f, 00031a29, 00031a54, 00031a5d, 00031a60, 00031a71, 00031a74, 00031b0c, 00031b16
