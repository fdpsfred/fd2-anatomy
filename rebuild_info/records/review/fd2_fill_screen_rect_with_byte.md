# fd2_fill_screen_rect_with_byte

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001f6ef-0001f6f4 | src/gfx/blitspr.c:275-277 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 4 個參數（`watcom_abi.md`），沒有回傳值 |
| 0001f6f9-0001f705 | src/gfx/blitspr.c:275-276 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後，入口 +0xC 的 color 進 EDI、入口 +0x10 的 size 進 EBP、入口 +8 的 y 進 EBX；只讀參數，沒有記憶體寫入 |
| 0001f709-0001f719 | src/gfx/blitspr.c:281 | 行為相同 | y×5（`SHL 2` 加原值）再 `SHL 6` 得 y×320（`SCREEN_PITCH`），`LEA` 加 0xA0000（`SCREEN_BASE`），再加入口 +4 的 x；`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, x, y)` 展開為 `SCREEN_BASE + y * SCREEN_PITCH + x`，全部是 32 位元無號乘加，取低 32 位元，結果相同 |
| 0001f71d-0001f71f | src/gfx/blitspr.c:282 | 行為相同 | `row = 0`（ESI 清 0）後直接跳到迴圈條件 |
| 0001f721-0001f729 | src/gfx/blitspr.c:283 | 行為相同 | 依序推入 size − 1（EAX，迴圈條件處的 `LEA EAX,[EBP-1]` 留下的值）、color（EDI）、row_ptr（EBX）後呼叫 memset（0x375C0），`ADD ESP,0xC` 由呼叫者清除堆疊，參數順序與 `memset(dst, c, n)` 相同；回傳值不用 |
| 0001f72c-0001f732 | src/gfx/blitspr.c:282,284 | 行為相同 | row_ptr 加 0x140（`SCREEN_PITCH`），`row++`；32 位元加法 |
| 0001f733-0001f738 | src/gfx/blitspr.c:282 | 行為相同 | `LEA EAX,[EBP-1]` 算 size − 1，`CMP ESI,EAX`／`JL` 是有號比較；src/ 寫 `(int32)row < (int32)(size - 1)`，同為有號比較。size 為 0、1 或大於 0x80000000 時上限 ≤ 0，迴圈 0 次；否則 size − 1 次 |
| 0001f73a-0001f73e | src/gfx/blitspr.c:286 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
