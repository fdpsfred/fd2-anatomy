# fd2_title_attract_and_main_menu

判斷者：agent

## 參數
- 沒有傳入參數：入口後先寫框架區域變數，不讀任何呼叫者設定的暫存器或入口 ESP 以上的堆疊位置；唯一呼叫者 fd2_main_menu_dispatcher 在 0x25EC8 直接呼叫，不推入參數。依據：0001f894-0001f8bb, 00025ec8
- 回傳值 EAX：選單確定時選取的項目索引（0 到選項數 −1），由 EBP 在 0x1FF72 搬入 EAX 後跳到 0x13994 的共用尾段返回；選項數為 1、2 或 3，取決於 FD2.SAV 的檢查碼與 +0x30C5 的章節編號。依據：0001fe84-0001feac, 0001ff72, 0001ff74, 0001fdec, 0001fdfc

## 手寫組語函式
- 否：入口是 `PUSH 0x88` 加 `CALL __CHK` 的編譯器序言，保存四個暫存器後 `SUB ESP,0x5C`，以 JMP 進入與 fd2_cutscene_event_trigger 共用的尾段 0x13994 返回；唯一的字串指令是編譯器內嵌 memcpy 的 REP MOVSD。依據：0001f894-0001f8a2, 0001f8c8-0001f8d4, 0001ff74

## 時序敏感
- 否：本體只循序呼叫載入、繪圖、淡入淡出與動畫函式；捲動迴圈每列以 fd2_delay_ms(0x1E) 依時間等待，每列的畫面複製由 fd2_blit_rectangle 進行，本體每列只有幾個比較，指令數不影響可觀察時序；選單迴圈由 INT 16h 等待按鍵。依據：0001fa95-0001fabb, 0001fc3a-0001fc40, 0001fe48-0001fe5b

## 計算類函式
- 否：只依固定列號與表格觸發畫面效果、依存檔檢查碼決定選項數，並以上下鍵在選項間移動，不計算遊戲數值。依據：0001fbb7-0001fbbf, 0001fdec, 0001fe6f-0001feac

## 痕跡候選
- 存檔緩衝區 malloc(0x59CB) 的回傳值沒有檢查是否為 0，就傳給 fread、fd2_save_crypt_buffer 與 fd2_save_compute_checksum。依據：0001fd9d, 0001fda2, 0001fdb9, 0001fdd0, 0001fde4
- 捲動面板緩衝區 malloc(0x396C0) 的回傳值沒有檢查是否為 0，就傳給 memset 與 fd2_rle_blit_sprite。依據：0001f9fc, 0001fa01, 0001fa12, 0001fa49
- 0x5204E 的觸發列號表最後一項 0x3E8 大於捲動起始列 0x217，與列號比較永遠不相等，只當表尾哨兵。依據：0001f8cf, 0001fa85, 0001fbbc
- 在 0x1FA80 重新配置 0xA0 byte 給 `data_fd2_battle_runtime_char_array_ptr`，本函式之後沒有讀寫這個區塊。依據：0001fa73, 0001fa80
- 列號 0x19、0x14A、0xD2 的過場插入以調色盤資源編號 0 呼叫 fd2_load_and_fade_in_cinematic_image，callee 會載入 FDOTHER.DAT 第 0 項當調色盤。依據：0001fae2, 0001fb51, 0001fb74, 0001fae8

## 只以位址傳出的堆疊實體
- 無：唯一把堆疊位址複製到其他暫存器的指令是 0x1F8CD `MOV EDI,ESP`，它是內嵌 memcpy（REP MOVSD）的目的地，把 0x5204E 的 15 個 int32 複製到框架 −0x6C 起 0x3C byte 的觸發列號陣列，這個陣列之後只以 [ESP+索引×4] 直接讀取，沒有以位址傳給任何 callee；int386 收到的 REGS 位址是全域 0x53A8D。依據：0001f8cd, 0001f8d4, 0001fbbc, 0001fe4f, 0001fe54
