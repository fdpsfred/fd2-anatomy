# fd2_blit_rectangle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00011eb0-00011eb5 | src/gfx/blitspr.c:55-57 | 行為相同 | 編譯器序言 `PUSH 0x20`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，src/ 沒有對應的敘述；函式以 cdecl 從堆疊取 6 個參數（`watcom_abi.md`），沒有回傳值 |
| 00011eba-00011ec6 | src/gfx/blitspr.c:55-56 | 行為相同 | 保存 EBX、ESI、EDI、EBP 後，入口 +4 的 dst 進 ESI、入口 +8 的 dst_pitch 進 EBP、入口 +0xC 的 src 進 EDI；只讀參數，沒有記憶體寫入 |
| 00011eca-00011ecc | src/gfx/blitspr.c:58-60 | 行為相同 | `row = 0`（EBX 清 0）後直接跳到迴圈條件，row_count ≤ 0 時迴圈 0 次 |
| 00011ece-00011ed9 | src/gfx/blitspr.c:61 | 行為相同 | 依序推入入口 +0x14 的 row_bytes、src（EDI）、dst（ESI）後呼叫 memmove（0x373C4），`ADD ESP,0xC` 由呼叫者清除堆疊，參數順序與 `memmove(dst, src, n)` 相同；回傳值不用 |
| 00011edc-00011ede | src/gfx/blitspr.c:62-63 | 行為相同 | dst 加上 dst_pitch（EBP），src 加上入口 +0x10 的 src_pitch；32 位元加法，號性不影響結果 |
| 00011ee2-00011ee7 | src/gfx/blitspr.c:60 | 行為相同 | `row++` 後與入口 +0x18 的 row_count 比較，`JL` 是有號比較；src/ 的 row 與 row_count 都是 int32，比較為有號，row_count 為負時與 0 一樣不複製 |
| 00011ee9-00011eed | src/gfx/blitspr.c:64-65 | 行為相同 | 還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl），沒有回傳值 |
