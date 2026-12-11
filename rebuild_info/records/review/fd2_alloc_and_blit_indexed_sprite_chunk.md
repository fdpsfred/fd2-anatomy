# fd2_alloc_and_blit_indexed_sprite_chunk

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015f0e-00015f1c | src/gfx/blitspr.c:138-146 | 行為相同 | 入口 `PUSH 0x30`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x4` 配置寬度的區域槽。cdecl、六個堆疊參數在入口 +4～+0x18，呼叫者以 `ADD ESP,0x18` 清除（`watcom_abi.md`）；重建版探測量、保存的暫存器與槽相同 |
| 00015f1f-00015f27 | src/gfx/blitspr.c:148-152 | 行為相同 | ESI＝第 1 個參數（精靈集位址）、EDI＝第 6 個參數（精靈索引），`ADD ESI,[ESI+EDI*4+6]` 讀精靈集 +6 起第 sprite_idx 個 int32 位移加回，ESI 成為精靈的 image_header。src/ 把參數本身加上 `*(int32 *)(sheet_base + sprite_idx * 4 + sizeof(tile_sheet_header))`（6），32 位元加法，指令相同 |
| 00015f2b-00015f31 | src/gfx/blitspr.c:153-154 | 行為相同 | `MOVSX EBX,word [ESI]` 有號擴展寬度並存進框架槽，`MOVSX EBX,word [ESI+2]` 有號擴展高度留在 EBX；src/ 的 `(int16)` 轉型讀 uint16 欄位再指定給 int32，同樣 `MOVSX` |
| 00015f35-00015f3e | src/gfx/blitspr.c:155 | 行為相同 | EBP＝第 5 個參數（列索引）`IMUL` 第 3 個參數（列距）再加第 4 個參數（欄位移），32 位元乘加，結果只取低 32 位元，號性無關；src/ 的 dst_off |
| 00015f42-00015f53 | src/gfx/blitspr.c:157 | 行為相同 | 寬度 `IMUL` 高度加 8（`sizeof(saved_screen_block_header)`）推入呼叫 malloc（0x36D16），回傳值存進 EDI 留到回傳、`ADD ESP,0x4`；src/ 的 `width * height + sizeof(...)`，有號乘積加無號常數，低 32 位元相同 |
| 00015f56-00015f6a | src/gfx/blitspr.c:158-159 | 行為相同 | 由右到左推入列距、dst_off（EBP）、第 2 個參數（目的基底）、高度、寬度（框架槽）、malloc 回傳值（EAX），呼叫 fd2_save_screen_block_to_buffer（0x4E96F，cdecl 六個參數），`ADD ESP,0x18`；src/ 的引數順序與值相同，重建版同樣直接推入 EAX |
| 00015f6d-00015f7c | src/gfx/blitspr.c:160-162 | 行為相同 | 推入列距、ESI（image_header 位址）後 `ADD EBP,[ESP+0x24]`（目的基底）推入，呼叫 fd2_blit_sprite_with_decoded_pixels（0x4E85B，cdecl 三個參數），`ADD ESP,0xc`。src/ 寫成 `dst + dst_off`，重建版同樣在兩次推入之後以 EBP 相加 |
| 00015f7f-00015f7f | src/gfx/blitspr.c:163 | 行為相同 | `JMP 0x15983` 進共用尾段 `MOV EAX,EDI`，再到 0x22BBE 的共用結尾還原暫存器返回，回傳 malloc 的緩衝區位址；重建版 `MOV EAX,EDI` 後跳進同檔另一個函式的相同結尾，回傳值相同 |
