# fd2_blit_indexed_sprite

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002935b-00029365 | src/anim/anicine.c:724-727 | 行為相同 | 入口 `PUSH 0x20`、`CALL __CHK` 是編譯器的堆疊探測，之後只保存 EBX。cdecl、五個堆疊參數在入口 +4～+0x14，本函式不清除參數、`RET` 不帶位元組數（`watcom_abi.md`）；src/ 的原型是五個 32 位元參數、void 回傳，重建版探測量與保存的暫存器相同。函式定義在 src/anim/anicine.c（原版位址前後的 fd2_play_char_intro_slide_in_anim 0x29164 與 fd2_execute_combat_hit_cinematic 0x2939D 也在這個檔）：與 fd2_blit_indexed_sprite_rle 放在同一個檔時，編譯器把兩者相同的結尾合併，每次呼叫多執行一條原版沒有的 `JMP`；現在兩邊都是 22 條指令，只有讀 draw_x、draw_y 與推入的先後不同 |
| 00029366-00029378 | src/anim/anicine.c:729-730 | 行為相同 | EAX＝第 2 個參數（frame_idx）`SHL 2` 加第 1 個參數（sheet_ptr），以 `[EAX+0x8]` 讀 `anim_sheet.frame_offsets[frame_idx]`（int32，不檢查範圍），加回 sheet_ptr 得畫格資料塊位址，複製到 EAX。src/ 的 `((const anim_sheet *)sheet_ptr)->frame_offsets[frame_idx]`（位移 8、元素 4 byte）加上 `sheet_ptr`，32 位元加法，低 32 位元與號性無關；沒有寫入、沒有呼叫 |
| 0002937a-0002937d | src/anim/anicine.c:731 | 行為相同 | `MOVZX` 零擴展讀 `anim_frame.draw_x`（+0，uint16）進 EDX、`anim_frame.draw_y`（+2，uint16）進 EBX；src/ 把 uint16 欄位傳給 `int32` 參數，同樣零擴展，值域 0～0xFFFF 不受號性影響 |
| 00029381-00029398 | src/anim/anicine.c:731-732 | 行為相同 | 由右到左推入第 5、4、3 個參數（palette_op、dst_stride、dst_buf，三次 `PUSH [ESP+0x18]` 原值轉交）、draw_y、draw_x，再推入畫格資料塊位址加 9（`sizeof(anim_frame)`，RLE 圖像位址），呼叫 fd2_rle_blit_sprite（0x4E63D，cdecl 六個參數），`ADD ESP,0x18` 清除；src/ 的引數順序與值相同，`(uint32)frame + sizeof(anim_frame)` 是 32 位元加 9 |
| 0002939b-0002939c | src/anim/anicine.c:733 | 行為相同 | 還原 EBX 後 `RET`，不設定 EAX；src/ 是 void 函式，沒有回傳值，也沒有全域寫入或其他副作用 |
