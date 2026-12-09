# fd2_blit_money_digit_sprite

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d620-0002d625 | src/gfx/blitspr.c:321-323 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 3 個參數（`watcom_abi.md`），沒有回傳值 |
| 0002d62a-0002d632 | src/gfx/blitspr.c:321-325 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後，入口 +4 的 dst_buf 進 EDI、入口 +8 的 dst_stride 進 EBP；只讀參數，沒有記憶體寫入 |
| 0002d636-0002d647 | src/gfx/blitspr.c:328-331 | 行為相同 | 讀 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（0x54147）得圖集起點，加上圖集 +0xE 的 dword（位移表第 2 項，`*(int32 *)(... + 0xE)` 同為 32 位元讀取），再加 4（`sizeof(image_header)`），到這裡是 src/ 的第一個敘述；入口 +0xC 的 sprite_idx 乘 6（`IMUL` 取低 32 位元，與 src/ 的 uint32 乘 `MONEY_DIGIT_WIDTH` 結果相同）後加上去，是第二個敘述 `src_row += …`，相加的順序與原版相同；全部是 32 位元加法，號性不影響結果 |
| 0002d649-0002d64b | src/gfx/blitspr.c:332 | 行為相同 | `row = 0`（ESI 清 0）後直接跳到迴圈條件；條件對常數 9 恆先成立，迴圈固定 9 次 |
| 0002d64d-0002d656 | src/gfx/blitspr.c:333 | 行為相同 | 依序推入 6（`MONEY_DIGIT_WIDTH`）、src_row（EBX）、dst_buf（EDI）後呼叫 memmove（0x373C4），`ADD ESP,0xC` 由呼叫者清除堆疊，參數順序與 `memmove(dst, src, n)` 相同；回傳值不用 |
| 0002d659-0002d65b | src/gfx/blitspr.c:334-335 | 行為相同 | dst_buf 加 dst_stride（EBP），src_row 加 6（`MONEY_DIGIT_WIDTH`）；32 位元加法 |
| 0002d65e-0002d662 | src/gfx/blitspr.c:332 | 行為相同 | `row++` 後與 9（`MONEY_DIGIT_HEIGHT`）比較，`JL` 是有號比較；src/ 寫 `(int32)row < (int)MONEY_DIGIT_HEIGHT`，同為有號比較，共 9 次 |
| 0002d664-0002d668 | src/gfx/blitspr.c:337 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
