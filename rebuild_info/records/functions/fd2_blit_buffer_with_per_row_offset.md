# fd2_blit_buffer_with_per_row_offset

判斷者：agent

## 參數
- 第 1 個堆疊參數（入口 ESP +4，cdecl 堆疊呼叫，以 RET 返回，唯一的呼叫者以 ADD ESP,0xc 清除）：來源緩衝區的起點位址，開頭 4 byte 標頭本函式不讀，+4 起是列距 0x140 的像素列；呼叫者傳入 `data_fd2_graphics_static_bg_buffer_ptr`。依據：0004eb91, 0004eb96, 0004eb99, 0004ebbc, 0004ebd8, 00011f70, 00011f7b
- 第 2 個堆疊參數（入口 ESP +8）：目的緩衝區的起點位址，以列距 0x140 寫入 0xC0 列、每列 0x138 byte；呼叫者傳入 `data_fd2_graphics_animated_bg_buffer_ptr`。依據：0004eb9c, 0004ebb9, 0004ebcd, 00011f6a
- 第 3 個堆疊參數（入口 ESP +0xC）：第 0 列使用的 `data_fd2_graphics_shimmer_offset_table_16b` 起始索引，之後每列加 1、到 16 歸 0；呼叫者傳入 `data_fd2_graphics_bg_animation_frame_idx`（0～15）。依據：0004eb9f, 0004ebae, 0004ebc2-0004ebca, 00011f64
- 沒有回傳值：EAX 在 0x4EBA8 被覆寫成表位址，呼叫者在 0x11F7E 直接以 MOV EAX,0x46c 覆寫，不使用 EAX。依據：0004eba8, 00011f7e

## 手寫組語函式
- 是：沒有 `PUSH n`／`CALL __CHK` 的堆疊探測開頭；0x4EB91 的 MOV EBP,ESP 只用來讀三個參數，之後把 BP 改當 16 bit 列計數器（MOV BP,0xc0／DEC BP），以 16 bit 的 DX 做索引循環，並在迴圈內以 PUSH ESI／POP ESI 保存列基底，這些都不是編譯器從 C 產生的寫法。依據：0004eb90, 0004eb91, 0004eba4, 0004ebb1, 0004ebbb, 0004ebc2, 0004ebd0

## 時序敏感
- 是：本體是 0xC0 列、每列 REP MOVSD 0x4E 個 dword 的繪圖迴圈；呼叫者在動畫背景章節每個 BIOS tick 變化時呼叫一次，產生背景的波動畫面，改寫成不同的指令序列會改變每次繪製所需時間。依據：0004ebae-0004ebd2, 00011f54-00011f76

## 計算類函式
- 否：只把像素列依位移表的水平位移原樣從來源複製到目的區，沒有計算任何遊戲數值。依據：0004ebae-0004ebd2

## 痕跡候選
- 無。依據：0004eb90-0004ebd8

## 只以位址傳出的堆疊實體
- 無：沒有任何 CALL；0x4EB91 的 MOV EBP,ESP 只用來讀三個堆疊參數，0x4EBA4 以 MOV BP,0xc0 覆寫 BP 後，0x4EBD0 的 DEC BP 遞減的是列計數而不是堆疊位址。依據：0004eb91, 0004eba4, 0004ebd0
