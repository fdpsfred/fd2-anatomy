# fd2_blit_indexed_sprite_rle

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00016886-00016890 | src/gfx/blitspr.c:221-223 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK`（0x36CD7）是編譯器的堆疊探測，`__CHK` 以 `RET 4` 取走探測量；`PUSH EBX` 保存 EBX。cdecl、四個 uint32 堆疊參數在入口 +4～+0x10，由呼叫者清除（`watcom_abi.md`）；重建版探測量與保存的暫存器相同，沒有區域變數；整個函式 16 條指令與重建版逐條相同（`fndiff.py` differing 0） |
| 00016891-00016899 | src/gfx/blitspr.c:227 | 行為相同 | EDX＝第 3 個參數 sheet（`[ESP+0x10]`，入口 +0xC）、EAX＝第 4 個參數 sprite_idx（`[ESP+0x14]`，入口 +0x10），`ADD EDX,[EDX+EAX*4+0x6]` 讀精靈表 +6 起第 sprite_idx 個 32 位元位移並加回起點，不檢查索引範圍。src/ 的 `sheet += *(int32 *)(sheet + 6 + sprite_idx * 4)` 是 32 位元加法，號性不影響結果；加回參數本身才編出這一條 `ADD`，存進另一個區域變數會多兩條。參數是 cdecl 堆疊上的複本，改寫它不影響呼叫者 |
| 0001689d-000168b1 | src/gfx/blitspr.c:228 | 行為相同 | 由右到左推入 `-1`（RLE_PALETTE_OP_PASSTHROUGH，原色複製模式）、第 2 個參數 dst_pitch、第 1 個參數 dst（兩者都以 `[ESP+0x10]` 讀，因每次推入 ESP 下移 4）、目的 y 0、目的 x 0、EDX（精靈的 RLE 圖像位址），呼叫 fd2_rle_blit_sprite（0x4E63D，cdecl 六個參數），`ADD ESP,0x18` 清除。src/ 的引數順序與值相同；fd2_rle_blit_sprite 沒有回傳值，本函式也不設定 EAX |
| 000168b4-000168b5 | src/gfx/blitspr.c:229 | 行為相同 | `POP EBX` 還原後 `RET`（不帶位元組數，cdecl）；沒有回傳值，與 src/ 的 void 相同 |
