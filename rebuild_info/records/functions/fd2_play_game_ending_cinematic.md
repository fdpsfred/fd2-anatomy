# fd2_play_game_ending_cinematic

判斷者：agent

## 參數
- 沒有參數：入口序言後保存 EBX、ESI、EDI、EBP 並配置 0x54 byte 框架，所有堆疊存取都落在入口 −0x64～−0x14 的框架內，沒有讀取入口 ESP 以上的槽，EAX、EDX、ECX 都在使用前先被覆寫；沒有回傳值，返回前 EAX 只剩最後一次 free 留下的值。依據：0002bcef-0002bcf3, 0002bcf6, 0002bd16, 0002bd44, 0002c38b, 0002c393-0002c39a

## 手寫組語函式
- 否：入口是 `PUSH 0x80` 加 `CALL __CHK` 的編譯器序言，其餘是一般的 cdecl 呼叫與 ADD ESP 清除、IDIV 前的 SAR 31 符號擴展，以及編譯器為區域陣列初值產生的 REP MOVSD。依據：0002bce5, 0002bcea, 0002bd24, 0002bfda, 0002c105

## 時序敏感
- 否：每個動畫迴圈的畫格都以 fd2_delay_ms 或 fd2_wait_n_bios_ticks 等待固定時間，本體每畫格只做幾個 PUSH 與位移加減，畫面複製與精靈繪製都在 memmove、fd2_blit_rectangle、fd2_blit_indexed_sprite 等 callee 內。依據：0002be2a, 0002beb2, 0002bef8, 0002bf62, 0002c136, 0002c2ce, 0002c2f1

## 計算類函式
- 否：只有畫格計數的 % 4、精靈位移的加減 2、減亮量遞增與肖像編號 0x4C 的分界判斷，不計算遊戲數值。依據：0002bfd1-0002bfdf, 0002c009-0002c01c, 0002c160-0002c16c, 0002c274, 0002c323

## 痕跡候選
- 0x2BD58 配置、存在框架 −0x1C 的 64000 byte 標題畫面備份緩衝區在本函式中沒有被 free。依據：0002bd58, 0002bd62, 0002c173, 0002c345, 0002c38b
- 0x2BD7F 載入的 FDOTHER.DAT 0x36 圖集（EDI、EBP）沒有被 free，EBP 在 0x2C24B 被 `data_fd2_vga_palette_data_ptr` 的舊值覆寫。依據：0002bd7f, 0002bd84, 0002bd89, 0002c24b
- 兩個呼叫者 fd2_chapter_27_end 與 fd2_chapter_30_end；三處以 `data_fd2_chapter_current_chapter_id` == 0x1A 選擇對話分支，其餘流程兩者相同。依據：0002be44, 0002bf1c, 0002c080

## 只以位址傳出的堆疊實體
- 無：框架內的三張 0x14 byte 表複本（−0x3C、−0x50、−0x64）只作為 REP MOVSD 的目的位址在本函式內取得（0x2BD1B `LEA EDI,[ESP+0x28]`、0x2BD2B `LEA EDI,[ESP+0x14]`、0x2BD3B `MOV EDI,ESP`），之後以 EBX 索引直接讀，沒有把位址傳給 callee；傳出的緩衝區都是 malloc 或 fd2_load_dat_resource 配置的堆積指標。依據：0002bd1b, 0002bd2b, 0002bd3b, 0002c268, 0002c29c
