# fd2_load_chapter_background_layers

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00010652-0001065f | src/rsrc/rsrc.c:103-109 | 行為相同 | 入口 `PUSH 0x2C`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有堆疊上的區域變數。沒有參數，cdecl |
| 00010660-0001066a | src/rsrc/rsrc.c:111-113 | 行為相同 | EDI = 0x1CE（`PARALLAX_BG_WIDTH_CH18_CH28`）、ESI = 0xE2（`PARALLAX_BG_HEIGHT_CH18`）、BL = 0x10（`FDOTHER_CH18_BG_TOP`）：三個區域變數的初值，BL 是 8 位元變數，src/ 宣告成 uint8 |
| 0001066c-00010683 | src/rsrc/rsrc.c:115-118 | 行為相同 | `CMP dword [0x53AFF],0`、`JE`：`data_fd2_graphics_static_bg_buffer_ptr` 不是 0 時以它呼叫 free（0x37416），之後不論哪條路徑都寫入 0 |
| 0001068d-000106a4 | src/rsrc/rsrc.c:120-123 | 行為相同 | 0x53B03 `data_fd2_graphics_animated_bg_buffer_ptr` 同樣的處理：不是 0 時 free，之後寫入 0 |
| 000106ae-000106cb | src/rsrc/rsrc.c:125-130 | 行為相同 | 0x53C03 `data_fd2_chapter_current_chapter_id` 依序與 9（`CH10`）、0x18（`CH25`）、0x19（`CH26`）比較，任一相等就 `PUSH 0xF`（`FDOTHER_CH10_BG`）後 `JMP 0x1085E`，與 0x1085C 的 `PUSH 0x37` 共用之後的載入與配置（0x1085E-0x10883）。src/ 兩個分支各寫一次同樣的兩個敘述，重建版同樣合併成一份 |
| 000106d0-000106f2 | src/rsrc/rsrc.c:132-135 | 行為相同 | 章號依序與 0x11（`CH18`）、0x15（`CH22`）、0x16（`CH23`）、0x1B（`CH28`）比較，都不相等時 `JNE 0x107D4` |
| 000106f8-00010734 | src/rsrc/rsrc.c:137-148 | 行為相同 | 0x15：EDI = 0x198、ESI = 0x114、BL = 0x23；0x16：EDI = 0x198、ESI = 0x100、BL = 0x28；0x1B：ESI = 0xF4、BL = 0x2E（寬度不變）；0x11 三個值都維持初值。對應 `PARALLAX_BG_WIDTH_CH22_CH23`、`PARALLAX_BG_HEIGHT_CH22`／`_CH23`／`_CH28`、`FDOTHER_CH22_BG_TOP`／`_CH23_BG_TOP`／`_CH28_BG_TOP` |
| 00010736-00010744 | src/rsrc/rsrc.c:150-151 | 行為相同 | `IMUL EAX,ESI`（EAX = EDI）：寬 × 高當 malloc（0x36D16）的大小，結果寫入 0x53AFF；不檢查是否為 0。乘法取低 32 位元，號性不影響結果 |
| 00010749-00010760 | src/rsrc/rsrc.c:153-156 | 行為相同 | `MOVZX EBP,BL`：資源編號零延伸成 32 位元（src/ 的 `half_idx = top_idx`）；推入 EBP、0x53B03 的值（此時是 0）、0x51A4D `data_fd2_string_resource_filename_fdother_dat`，呼叫 fd2_load_dat_resource（0x111BA，cdecl 三個參數），結果寫入 0x53B03 |
| 00010765-00010778 | src/rsrc/rsrc.c:157-158 | 行為相同 | 由右到左推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、EDI（寬度當目的列距）、0x53AFF 的值、0、0、EAX（剛載入的上半張），呼叫 fd2_rle_blit_sprite（0x4E63D，六個堆疊參數），`ADD ESP,0x18` |
| 0001077b-00010792 | src/rsrc/rsrc.c:160-163 | 行為相同 | `INC EBP`：資源編號加 1；推入 EBP、0x53B03 的值（上半張，由 callee 釋放）、檔名，呼叫 fd2_load_dat_resource，結果放 EBX 並寫入 0x53B03 |
| 00010797-000107b4 | src/rsrc/rsrc.c:164-165 | 行為相同 | 推入 −1、EDI、0x53AFF 的值、ESI 的一半、0、EBX，呼叫 fd2_rle_blit_sprite：下半張畫在第「高度 / 2」列。一半的算法是 `MOV EDX,ESI`、`SAR EDX,0x1F`、`SUB EAX,EDX`、`SAR EAX,1`：有號除以 2、向 0 捨入，src/ 的 `bg_height` 是 int，`bg_height / 2` 相同（四個高度都是正數） |
| 000107b7-000107d3 | src/rsrc/rsrc.c:167-169 | 行為相同 | 以 0x53B03 的值呼叫 free，寫入 0；`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`：這個分支自己的返回，src/ 的 `return` |
| 000107d4-000107ea | src/rsrc/rsrc.c:170-171 | 行為相同 | 章號與 0x17（`CH24`）比較，不相等時 `JNE 0x1084A`；相等時 `PUSH 0xEA00` 呼叫 malloc，結果寫入 0x53AFF。0xEA00 = 0x138 × 0xC0，src/ 的 `BATTLE_VIEW_PITCH * BATTLE_VIEW_HEIGHT` |
| 000107ef-00010804 | src/rsrc/rsrc.c:173-175 | 行為相同 | 推入 0x2A（`FDOTHER_CH24_BG`）、0x53B03 的值、檔名，呼叫 fd2_load_dat_resource，結果寫入 0x53B03 |
| 00010809-00010820 | src/rsrc/rsrc.c:176-177 | 行為相同 | 推入 −1、0x138（`BATTLE_VIEW_PITCH`）、0x53AFF 的值、0、0、EAX，呼叫 fd2_rle_blit_sprite |
| 00010823-00010849 | src/rsrc/rsrc.c:179-182 | 行為相同 | 以 0x53B03 的值呼叫 free，寫入 0；`PUSH 0`（`STATIC_BG_SCROLL_RUN`）呼叫 fd2_scroll_static_bg_down_by_rows（0x24D22，cdecl 一個參數），當場把剛解碼的背景往下捲一次，列數是 0x51A10 現在的值；四條 `POP` 與 `RET` |
| 0001084a-0001085c | src/rsrc/rsrc.c:183-187 | 行為相同 | 章號與 0x1C（`CH29`）、0x1D（`CH30`）比較：都不相等時 `JNE 0x10888` 直接到結尾，什麼都不載入，兩個緩衝區指標維持 0；相等時 `PUSH 0x37`（`FDOTHER_CH29_BG`） |
| 0001085e-00010883 | src/rsrc/rsrc.c:128-131、185-188 | 行為相同 | 兩個分支共用：推入 0x53AFF 的值（此時是 0）與檔名（資源編號已在堆疊上），呼叫 fd2_load_dat_resource，結果寫入 0x53AFF；`PUSH 0xFA00`（`SCREEN_SIZE`）呼叫 malloc，結果寫入 0x53B03，不檢查是否為 0 |
| 00010888-0001088c | src/rsrc/rsrc.c:189-190 | 行為相同 | `POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不清除參數。重建版與原版 155 條指令逐條相同 |
