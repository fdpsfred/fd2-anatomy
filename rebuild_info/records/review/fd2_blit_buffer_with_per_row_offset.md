# fd2_blit_buffer_with_per_row_offset

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0004eb90-0004eb95 | src/gfx/blitspr.c:2161-2167、2195-2200（組語版）、2125-2128（可攜 C 版） | 行為相同 | 原版是手寫組語：沒有 `__CHK` 堆疊探測，`PUSH EBP`／`MOV EBP,ESP` 只為讀三個 cdecl 堆疊參數，再保存 ESI、EDI、EBX；結尾 0x4EBD4-0x4EBD7 依反序還原，EAX（表位址）、ECX（0）、EDX（索引）留著改變後的值，沒有回傳值（唯一的呼叫者在 0x11F7E 覆寫 EAX）。組語版把整個本體寫成一個 aux 區段 `fd2_blit_buffer_with_per_row_offset_body`（`modify [eax ecx edx]`），由 `#pragma off (check_stack)` 的外層函式呼叫，外層沒有自己的序言；組語逐條比對 31 對全部相同。gfx.h 的宣告是 cdecl 加 `modify [eax ebx ecx edx]`，與其他由 C 呼叫的手寫組語函式相同。可攜 C 版是同一本體的可讀寫法，只在 `FD2_PORTABLE_C` 建置編譯。方向旗標不設定：複製向前，靠呼叫者保持 DF 清除 |
| 0004eb96-0004eb99 | src/gfx/blitspr.c:2168-2169（組語版）、2136（可攜 C 版） | 行為相同 | ESI = 第 1 個參數（入口 +4）加 `sizeof(image_header)`（4）：跳過 FDOTHER.DAT 背景資源的寬、高檔頭，本函式不讀它；32 位元加法，沒有號性問題 |
| 0004eb9c-0004eb9c | src/gfx/blitspr.c:2170（組語版）、2126（可攜 C 版的 `dst_buf`） | 行為相同 | EDI = 第 2 個參數（入口 +8），目的的第一個 dword；可攜 C 版直接以參數 `dst_buf`（`uint32 *`）前進 |
| 0004eb9f-0004eba2 | src/gfx/blitspr.c:2171-2172（組語版）、2132-2133、2137-2141（可攜 C 版） | 行為相同 | EDX = 第 3 個參數（入口 +0xC）整個 32 位元；`XOR EBX,EBX` 使之後只載入 BL 的表值零擴充。可攜 C 版把索引拆成不變的高半 `idx_high`（offset_idx 減去低 16 位元）與 16 位元的 `idx_low`，兩者相加就是每列的 EDX |
| 0004eba4-0004eba4 | src/gfx/blitspr.c:2173（組語版）、2142（可攜 C 版） | 行為相同 | 列數 `BATTLE_VIEW_HEIGHT`（0xC0）載入 16 位元的 BP；可攜 C 版的 `row_remain` 是 `uint16`，與 BP 同寬 |
| 0004eba8-0004ebb2 | src/gfx/blitspr.c:2174-2177（組語版）、2143-2145（可攜 C 版） | 行為相同 | `LEA EAX` 的 fixup 指向 `data_fd2_graphics_shimmer_offset_table_16b`（0x627C8）；每列以 EAX+EDX 讀一個 byte 進 BL（零擴充），`PUSH ESI` 保存列基底後 ESI 加上位移。可攜 C 版以 `idx_high + idx_low` 為 32 位元索引讀表（`const uint8` 零擴充），加到 `src_row_base` 得到本列的讀取起點；索引超出 16 項時兩版都讀表後面的資料（遊戲不傳，呼叫者在 0x11F91-0x11F9A 讓起始索引保持 0～15） |
| 0004ebb4-0004ebb9 | src/gfx/blitspr.c:2178-2179（組語版）、2146-2150（可攜 C 版） | 行為相同 | `REP MOVSD` 次數 `BATTLE_VIEW_WIDTH / 4`（0x4E），每列 0x138 byte 由前往後逐 dword 複製；ECX 不為 0，迴圈至少一次。可攜 C 版的 dword 迴圈同樣由前往後逐個讀寫，來源與目的重疊時讀到的也是已寫入的值，與 `REP MOVSD` 結果相同；結束時 `dst_buf` 已前進 0x4E 個 dword，與 EDI 相同 |
| 0004ebbb-0004ebbc | src/gfx/blitspr.c:2180-2181（組語版）、2151（可攜 C 版） | 行為相同 | `POP ESI` 取回列基底，加 `SCREEN_PITCH`（0x140）到下一列 |
| 0004ebc2-0004ebca | src/gfx/blitspr.c:2182-2185（組語版）、2152-2155（可攜 C 版） | 原本不同、已由行為修正 commit 修正 | 索引只在 16 位元的 DX 前進（`INC DX`），以 16 位元無號比較 `CMP DX,0x10`／`JB`，到 16 才 `XOR DX,DX` 只清低半，EDX 的高半一直保持入口值。原本 src/ 以 32 位元的索引比較並整個歸 0；行為修正 commit「src/gfx/blitspr.c: 行為修正——fd2_blit_buffer_with_per_row_offset 的位移表索引只以低 16 位元前進與歸零（0x4EBC2-0x4EBCA）」改成 `uint16` 的 `idx_low` 加 1、`idx_low >= sizeof(data_fd2_graphics_shimmer_offset_table_16b)`（16，無號比較）時歸 0，高半另存在 `idx_high`。低半為 0xFFFF 時加 1 繞回 0（INC DX 同樣），再與 16 比較而不歸 0，兩版一致 |
| 0004ebcd-0004ebcd | src/gfx/blitspr.c:2186（組語版）、2156（可攜 C 版） | 行為相同 | EDI 加 `SCREEN_PITCH - BATTLE_VIEW_WIDTH`（8 byte），目的每列最後 8 byte 不寫；可攜 C 版以 `uint32 *` 前進 `(SCREEN_PITCH - BATTLE_VIEW_WIDTH) / 4` 個 dword，同為 8 byte |
| 0004ebd0-0004ebd2 | src/gfx/blitspr.c:2187-2188（組語版）、2157-2158（可攜 C 版） | 行為相同 | 16 位元的 `DEC BP`／`JNZ` 在迴圈底測試，共 0xC0 列；可攜 C 版 `uint16` 的 `row_remain` 以 do-while 在底部遞減測試，次數相同 |
| 0004ebd4-0004ebd8 | src/gfx/blitspr.c:2189-2193、2200（組語版）、2159（可攜 C 版） | 行為相同 | 依反序還原 EBX、EDI、ESI、EBP 後 `RET`，呼叫者清堆疊（cdecl）；不寫任何遊戲全域、沒有 I/O |
