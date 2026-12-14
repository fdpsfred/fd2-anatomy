# fd2_open_shop_dialog_panel

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002e0bd-0002e0c7 | src/ui_menu/shop.c:170-174 | 行為相同 | 編譯器序言 `PUSH 0x1c`、`CALL __CHK`（0x36CD7）的堆疊探測，src/ 沒有對應的敘述；`PUSH EBX` 保存畫格計數用的暫存器。cdecl 從堆疊取 3 個參數，`RET` 不帶位元組數，沒有回傳值；區域變數 panel_sprite 只活在 EAX、frame 在 EBX，沒有堆疊框架 |
| 0002e0c8-0002e0d5 | src/ui_menu/shop.c:176 | 行為相同 | 推入 0xFA00（`SCREEN_SIZE`）呼叫 malloc（0x36D16），`ADD ESP,4` 清除，EAX 存入 `data_fd2_ui_slide_anim_accumulator_buf_ptr`（0x53C5B）；不檢查 NULL |
| 0002e0da-0002e0e7 | src/ui_menu/shop.c:177 | 行為相同 | 同上，存入 `data_fd2_ui_slide_bg_snapshot_buf_ptr`（0x53C5F） |
| 0002e0ec-0002e0f9 | src/ui_menu/shop.c:178 | 行為相同 | 同上，存入 `data_fd2_ui_slide_composed_target_buf_ptr`（0x53C63） |
| 0002e0fe-0002e113 | src/ui_menu/shop.c:180-181 | 行為相同 | 依序推入 0xFA00（`SCREEN_SIZE`）、0xA0000（`SCREEN_BASE`）、背景快照指標，呼叫 memmove（0x373C4），`ADD ESP,0xC`：把目前畫面複製到背景快照 |
| 0002e116-0002e12c | src/ui_menu/shop.c:182-183 | 行為相同 | 推入 0xFA00、背景快照指標（來源）、合成緩衝區指標（目的），呼叫 memmove，`ADD ESP,0xC` |
| 0002e12f-0002e134 | src/ui_menu/shop.c:189-190 | 行為相同 | 讀 `data_fd2_ui_menu_screen_sprite_atlas_buf_ptr`（0x54147）到 EAX，再加上圖集 +0x46 的 dword（位移表第 0x10 項），32 位元加法，得面板底圖精靈資料的位址；src/ 存進區域變數 panel_sprite，讓計算排在推入列距之前，與原版的順序相同 |
| 0002e137-0002e14d | src/ui_menu/shop.c:191-193 | 行為相同 | 推入 0x140（`SCREEN_PITCH`）、EAX（panel_sprite），再讀合成緩衝區指標加 0x8C05（`PIXEL_ADDR(0, SCREEN_PITCH, WIDE_PANEL_MARGIN, 0x70)`）推入，呼叫 fd2_dialog_sprite_blit_normal（0x4E8AF），`ADD ESP,0xC`：cdecl 堆疊呼叫，參數順序是目的、精靈、列距，與原型相同 |
| 0002e150-0002e16f | src/ui_menu/shop.c:197-199 | 行為相同 | `MOVZX EAX,byte [ESP+0x10]` 取入口 +0xC 的 sell_mode_flag 低 8 位元零擴展（src/ 的 `(uint8)` 轉型），推入；再推入合成緩衝區指標、`data_fd2_ui_menu_cursor_idx`（0x53C57）、入口 +8 的 item_id_array、入口 +4 的 item_count（兩個 `[ESP+0x18]` 隨推入前移），呼叫 fd2_render_shop_item_grid（0x2DC55），`ADD ESP,0x14` 清除 5 個參數 |
| 0002e172-0002e177 | src/ui_menu/shop.c:201 | 行為相同 | frame（EBX）= 5，跳到迴圈條件 |
| 0002e179-0002e191 | src/ui_menu/shop.c:202-205 | 行為相同 | 推入合成緩衝區指標、`data_fd2_ui_slide_anim_accumulator_buf_ptr`，`IMUL EAX,EBX,0xd`、`ADD EAX,0x70`（`DIALOG_SLIDE_ROWS_PER_FRAME`、`DIALOG_FRAME_BOTTOM_ROW`）推入，呼叫 fd2_slide_panel_down_step（0x1974C），`ADD ESP,0xC`；面板頂列依序 0xB1、0xA4、0x97、0x8A、0x7D、0x70 |
| 0002e194-0002e197 | src/ui_menu/shop.c:201 | 行為相同 | `DEC EBX`、`TEST EBX,EBX`、`JGE`：有號比較，src/ 的 frame 是 int、條件 `frame >= 0`；本體固定執行 6 次（5 到 0），不會是 0 次 |
| 0002e199-0002e19a | src/ui_menu/shop.c:207 | 行為相同 | 還原 EBX 後 `RET`；EAX 只剩最後一次 fd2_slide_panel_down_step 的值，函式是 void |
