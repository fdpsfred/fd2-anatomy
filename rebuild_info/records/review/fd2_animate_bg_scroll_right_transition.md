# fd2_animate_bg_scroll_right_transition

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00029c90-00029c9d | src/anim/anispell.c:142-147 | 行為相同 | `PUSH 0x28`、`CALL __CHK`（0x36CD7）是建置選項產生的堆疊探測；保存 EBX、ESI、EDI，沒有配置堆疊區域。cdecl、五個 uint32 堆疊參數（入口 +4～+0x14，`watcom_abi.md`），沒有回傳值；入口 +0x10 的 `workspace` 讀進 EDI 後全程不變。整個函式的 106 條指令與重建版逐條相同 |
| 00029ca1-00029ca6 | src/anim/anispell.c:151 | 行為相同 | `frame_iter`（ESI）= 9，跳到條件判斷 |
| 00029ca8-00029cce | src/anim/anispell.c:152-154 | 行為相同 | 由右而左推入 -1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x280（`COMPOSITE_AREA_PITCH`）、EDI（`workspace`）、0x32、0；圖層索引是 `frame_iter` 對 3（`CINEMATIC_BG_LAYER_COUNT`）的有號取餘數（`SAR EDX,0x1f`、`IDIV`，計數非負，餘數 0～2），推入 [0x5410B + 索引×4]（`data_fd2_battle_special_cinematic_bg_layers`）；`CALL 0x4E63D`（fd2_rle_blit_sprite），`ADD ESP,0x18` |
| 00029cd1-00029cf7 | src/anim/anispell.c:155-156 | 行為相同 | fd2_blit_rectangle（0x11EB0）參數 0xA0000（`SCREEN_BASE`）、0x140（`SCREEN_PITCH`）、`frame_iter`×0x20（SHL 5）+ `workspace`、0x280、0x140（`SCREEN_WIDTH`）、0xC8（`SCREEN_HEIGHT`），`ADD ESP,0x18`；src/ 的 32 就是 0x20 |
| 00029cfa-00029cfd | src/anim/anispell.c:151 | 行為相同 | `DEC ESI`，`TEST ESI,ESI`／`JGE` 是有號的 `>= 0`；計數 9～0，本體固定 10 次，畫格之間沒有等待 |
| 00029cff-00029d0c | src/anim/anispell.c:160 | 行為相同 | memset（0x375C0）：`workspace`、0、0x1F400（`COMPOSITE_AREA_SIZE`） |
| 00029d0f-00029d1f | src/anim/anispell.c:161 | 行為相同 | memset：入口 +0xC 的 `backdrop`、0、0xFA00（`SCREEN_SIZE`） |
| 00029d22-00029d3a | src/anim/anispell.c:162 | 行為相同 | fd2_rle_blit_sprite 參數 `background`（入口 +0x14）、0、0x32、`backdrop`、0x140、-1，`ADD ESP,0x18` |
| 00029d3d-00029d4a | src/anim/anispell.c:163 | 行為相同 | fd2_render_mini_char_status_panel_by_team（0x2A289）參數 `backdrop`、`char_idx`（入口 +4），`ADD ESP,0x8`：在背景上畫單位的小狀態面板 |
| 00029d4d-00029d6b | src/anim/anispell.c:164-165 | 行為相同 | fd2_blit_rectangle 參數 `workspace`、0x280、`backdrop`、0x140、0x140、0xC8：把背景與面板複製到工作區左半邊 |
| 00029d6e-00029d81 | src/anim/anispell.c:166-167 | 行為相同 | fd2_blit_indexed_sprite（0x2935B）參數 `char_sheet`（入口 +8）、0、`workspace`、0x280、-1，`ADD ESP,0x14`：姿勢 0 以原色畫在左半邊 |
| 00029d84-00029d89 | src/anim/anispell.c:171 | 行為相同 | `frame_iter` = 9，跳到條件判斷 |
| 00029d8b-00029db8 | src/anim/anispell.c:172-174 | 行為相同 | 同第一段，目的改為 `workspace` + 0x140（LEA，`SCREEN_WIDTH`，右半邊），索引是 (`frame_iter` + 2) 對 3 的有號取餘數（被除數 11～2） |
| 00029dbb-00029de1 | src/anim/anispell.c:175-176 | 行為相同 | 與 0x29CD1-0x29CF7 相同的視窗複製，來源 `workspace` + `frame_iter`×0x20 |
| 00029de4-00029de7 | src/anim/anispell.c:171 | 行為相同 | `DEC ESI`、有號 `>= 0`，本體固定 10 次 |
| 00029de9-00029dec | src/anim/anispell.c:178 | 行為相同 | 還原 EDI、ESI、EBX，`RET` 不帶位元組數（cdecl） |
