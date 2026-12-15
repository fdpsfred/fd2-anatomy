# fd2_run_equip_member_menu

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002f883-0002f88d | src/ui_menu/shop.c:614-618 | 行為相同 | 編譯器序言 `PUSH 0x14`、`CALL __CHK`（0x36CD7）的堆疊探測由建置選項產生；`PUSH EBX` 保存被呼叫者保存的暫存器，EBX 之後先放選擇結果、再放保存的肖像位移；函式沒有參數、沒有區域堆疊空間，src/ 的兩個區域變數都在 EBX；沒有回傳值（void），離開時 EAX 的內容沒有用途 |
| 0002f88e-0002f898 | src/ui_menu/shop.c:619-622 | 行為相同 | 迴圈頂端（0x2F8E8 `JMP 0x2F88E` 回到這裡，對應 `for (;;)`）以 32 位元讀 0x53BFB `data_fd2_shared_menu_party_member_count`、寫 0x5413F `data_fd2_ui_menu_list_item_count`；`CALL 0x2E6B8` fd2_party_roster_single_select_loop，沒有參數 |
| 0002f89d-0002f8a7 | src/ui_menu/shop.c:622-626 | 行為相同 | `MOV EBX,EAX` 以完整 32 位元保存結果碼（`int /* enum menu_select_result */`），`CALL 0x2D31B` fd2_close_intro_dialog_with_slide_out 不論結果都先呼叫；之後 `CMP EBX,-0x1`（`MENU_SELECT_CANCELLED`）相等時 `JZ 0x2F881` 進入 fd2_run_sell_item_menu 的共用尾段 `POP EBX`／`RET`，即 src/ 的 `return`；其他結果（`MENU_SELECT_CONFIRMED`）繼續 |
| 0002f8a9-0002f8bd | src/ui_menu/shop.c:628-630 | 行為相同 | Esc 檢查之後才以 32 位元讀 0x53C67 `data_fd2_dialog_active_portrait_blit_offset` 放進 EBX（`saved_blit_offset`）；`PUSH [0x53C57]` `data_fd2_ui_menu_cursor_idx`、`CALL 0x1BFFE` fd2_equip_unequip_inventory_menu（cdecl，`ADD ESP,4`）；返回後把 EBX 寫回 0x53C67。該 callee 經 fd2_render_status_screen_static_layout 寫這個全域（0x17EFA），保存與還原的順序與原版相同 |
| 0002f8c3-0002f8e8 | src/ui_menu/shop.c:632-637 | 行為相同 | 以 32 位元讀 0x5412B `data_fd2_ui_town_menu_cursor` 當索引，`MOVZX` 讀 byte [EAX+0x52659] `data_fd2_chapter_intro_menu_speaker_portrait_id_table` 的元素（uint8 零擴展，索引不做邊界檢查，與 src/ 相同）；fd2_load_dat_resource（0x111BA，cdecl，`ADD ESP,0xC`）參數由右往左推入：資源編號、0x53A85 `data_fd2_portrait_sprite_buf_ptr` 的舊值、0x51A70 `data_fd2_string_resource_filename_dato_dat`；回傳的 EAX 寫回 0x53A85；`JMP 0x2F88E` 回到迴圈頂端；參數轉型只改變型別，不產生指令 |
