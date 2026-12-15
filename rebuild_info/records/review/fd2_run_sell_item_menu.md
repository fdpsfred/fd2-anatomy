# fd2_run_sell_item_menu

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002f642-0002f64f | src/ui_menu/shop.c:464-481 | 行為相同 | 編譯器序言 `PUSH 0x54`、`CALL __CHK`（0x36CD7）的堆疊探測，由建置選項產生，重建版的探測量同為 0x54；`PUSH EBX`、`PUSH ESI`、`PUSH EDI` 保存被呼叫者保存的暫存器，`SUB ESP,0x20` 配置框架：入口 −0x2C 起 12 byte 是確認文字頁表的副本（`sell_for_pages`），−0x20 起 12 byte 是「沒有可賣的道具」文字頁表的副本（`nothing_to_sell_pages`），−0x14 起 8 byte 是可賣道具 ID 陣列（`char_inventory`）。暫存器分工：EDI 是賣方索引 `seller`，ESI 在掃描背包時是賣方紀錄指標 `seller_char`、之後是選中的格 `slot_idx`，EBX 是道具數 `inv_count` 與各 callee 的結果，EDX 是格游標 `slot_iter`。無參數、無回傳值（`void`）。整個函式與原版逐條相同（`fndiff.py` 0 處不同） |
| 0002f652-0002f667 | src/ui_menu/shop.c:483-486 | 行為相同 | `MOV EDI,ESP`、`MOV ESI,0x5272a`、三個 `MOVSD` 把 data_fd2_dialog_shop_sell_for_dialog_text_id_table（0x5272A，12 byte）複製到 −0x2C；`LEA EDI,[ESP+0xc]`、`MOV ESI,0x52736`、三個 `MOVSD` 把 data_fd2_dialog_shop_sell_nothing_to_sell_text_id_table（0x52736，12 byte）複製到 −0x20。src/ 以 12 byte 的區域結構整個指定，編成相同的指令；之後只讀副本。只在入口複製一次，迴圈內不重複 |
| 0002f668-0002f668 | src/ui_menu/shop.c:488 | 行為相同 | `JMP 0x2F70A` 進入外層無窮迴圈的開頭（設名單長度並選賣方）；迴圈本體在版面上排在背包掃描之後 |
| 0002f66d-0002f671 | src/ui_menu/shop.c:500 | 行為相同 | `INC EDX` 是 `slot_iter++`，`CMP EDX,0x8`、`JGE 0x2F68A` 是有號的 `slot_iter < INVENTORY_SLOT_COUNT`（`slot_iter` 是 `int`，常數轉成 `int`）；第一次由 0x2F747 跳到比較，不經遞增。固定掃 8 格 |
| 0002f673-0002f67e | src/ui_menu/shop.c:506-510 | 行為相同 | `LEA EAX,[EDX+EDX]`、`ADD EAX,ESI`、`ADD EAX,0xa` 算出 格×2 + 賣方紀錄 + 0xA，即 `inventory[slot_iter]`（`inventory_slot` 2 byte、`offsetof(runtime_char, inventory)` 0x0A）的位址；`TEST byte ptr [EAX],0x80` 測 `flags` 的 `SLOT_EMPTY`，`JNZ 0x2F66D` 空格就換下一格（`continue`） |
| 0002f680-0002f688 | src/ui_menu/shop.c:511-512 | 行為相同 | `MOV AL,[EAX+1]` 讀該格 `item_id`（+1），`MOV [ESP+EBX+0x18],AL` 寫進 −0x14 + `inv_count` 的 byte（`char_inventory[inv_count]`），`INC EBX` 是 `inv_count++`，`JMP 0x2F66D` 回到遞增；最多寫 8 項，不超出陣列 |
| 0002f68a-0002f68c | src/ui_menu/shop.c:515 | 行為相同 | `TEST EBX,EBX`、`JNZ 0x2F74C`：有可賣道具就去開道具選單，`inv_count == 0` 才落到「沒有可賣的道具」 |
| 0002f692-0002f6a8 | src/ui_menu/shop.c:516-517 | 行為相同 | `MOV EAX,EDI`、`SHL 2`、`ADD EAX,EDI`、`SHL 4` 把賣方索引乘 0x50，`MOV EDX,[0x53A45]` 重讀 data_fd2_battle_runtime_char_array_ptr，`MOVZX EAX,byte [EDX+EAX+7]` 讀 `form_id`，`INC EAX` 加 1，`MOV [0x53AD9],EAX` 以 32 位元寫 data_fd2_dialog_last_action_text_id_param（賣方名稱頁）。src/ 在這裡直接以全域索引，與原版一樣重讀指標而不用 `seller_char` |
| 0002f6ad-0002f6bf | src/ui_menu/shop.c:518-520 | 行為相同 | `MOV EAX,[0x5412B]` 讀 data_fd2_ui_town_menu_cursor（`int32`），`MOVZX EAX,byte [EAX+0x52659]` 讀 data_fd2_chapter_intro_menu_speaker_portrait_id_table 的 `uint8` 項並零擴展，`PUSH EAX`、`CALL 0x1956B` fd2_dialog_open_speaker_portrait（參數 `uint32`），`ADD ESP,4` 由呼叫者清除 |
| 0002f6c2-0002f6ef | src/ui_menu/shop.c:521-524 | 行為相同 | 由右到左推入 1（眨眼旗標）、`DIALOG_LINE_HEIGHT` 0x13、`DIALOG_TEXT_BG_COLOR` 0x4A、`DIALOG_TEXT_SHADOW_COLOR` 0x4C、`DIALOG_TEXT_FILL_COLOR` 0xCD、`SCREEN_PITCH` 0x140、`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 12, 119)` 0xA94CC；`MOVSX EAX,word [ESP+EAX*2+0x28]`（7 個 PUSH 後是 −0x20 + 游標×2）以有號擴展讀 `nothing_to_sell_pages.page[data_fd2_ui_town_menu_cursor]`（`int16` 轉成 `uint32` 參數同樣是有號擴展），`PUSH [0x53A7D]` data_fd2_all_game_text_ptr，`CALL 0x15F84` fd2_display_dialog_scene，`ADD ESP,0x24` 清 9 個參數；回傳值不用 |
| 0002f6f2-0002f6f8 | src/ui_menu/shop.c:525 | 行為相同 | `PUSH EBX`、`CALL 0x16559` fd2_paint_portrait_to_dialog_area：這條路徑上 EBX（`inv_count`）必為 0，編譯器以暫存器代替立即數，參數值與 src/ 的 0 相同 |
| 0002f6fb-0002f702 | src/ui_menu/shop.c:526 | 行為相同 | `PUSH 1`、`CALL 0x16C57` fd2_wait_for_input_dialog_with_blink（畫動畫游標），回傳的掃描碼不用 |
| 0002f705-0002f705 | src/ui_menu/shop.c:527,538,562 | 行為相同 | `CALL 0x2D31B` fd2_close_intro_dialog_with_slide_out：「沒有可賣的道具」說完、道具選單按 Esc（0x2F789）、確認取消或選「不賣」（0x2F839、0x2F846）三條路徑共用這一個呼叫，之後落到迴圈開頭；src/ 三處各寫一次 `fd2_close_intro_dialog_with_slide_out(); continue;`，每條路徑都只呼叫一次 |
| 0002f70a-0002f70f | src/ui_menu/shop.c:489-490 | 行為相同 | `MOV EAX,[0x53BFB]`、`MOV [0x5413F],EAX`：data_fd2_ui_menu_list_item_count = data_fd2_shared_menu_party_member_count（都是 `int32`），名單列出全隊 |
| 0002f714-0002f719 | src/ui_menu/shop.c:491 | 行為相同 | `CALL 0x2E6B8` fd2_party_roster_single_select_loop，`MOV EBX,EAX` 以完整 32 位元保留結果（`int select_result`） |
| 0002f71b-0002f71b | src/ui_menu/shop.c:492 | 行為相同 | `CALL 0x2D31B` fd2_close_intro_dialog_with_slide_out，在比較結果之前關閉名單，取消與選定兩條路徑都會呼叫 |
| 0002f720-0002f723 | src/ui_menu/shop.c:493-494 | 行為相同 | `CMP EBX,-1`、`JZ 0x2F87C`：`MENU_SELECT_CANCELLED`（−1）時離開函式 |
| 0002f729-0002f747 | src/ui_menu/shop.c:496-500 | 行為相同 | `MOV EDI,[0x53C57]` 讀 data_fd2_ui_menu_cursor_idx 當賣方 `seller`；`MOV EDX,EDI`、`MOV EAX,EDI`、`SHL 2`、`ADD EAX,EDI`、`SHL 4`、`MOV ESI,[0x53A45]`、`ADD ESI,EAX` 算出 `seller_char`（陣列指標 + 索引×0x50，`&data_fd2_battle_runtime_char_array_ptr[seller]`）；`XOR EBX,EBX` 是 `inv_count = 0`；`XOR EDX,EDI`（此時 EDX 等於 EDI）結果為 0，即 `slot_iter = 0`；`JMP 0x2F66E` 到迴圈比較。賣方索引不做範圍檢查 |
| 0002f74c-0002f756 | src/ui_menu/shop.c:531-532 | 行為相同 | `MOV [0x53C57],0`、`MOV [0x5412F],0`：游標與捲動位移歸零 |
| 0002f760-0002f76d | src/ui_menu/shop.c:533 | 行為相同 | `PUSH 1`（賣出模式）、`LEA EAX,[ESP+0x1C]`（PUSH 後 −0x14，`char_inventory`）、`PUSH EAX`、`PUSH EBX`（`inv_count`），`CALL 0x2E0BD` fd2_open_shop_dialog_panel，`ADD ESP,0xC` |
| 0002f770-0002f770 | src/ui_menu/shop.c:534 | 行為相同 | `MOV [0x5413F],EBX`：data_fd2_ui_menu_list_item_count = `inv_count`，在開面板之後、輸入迴圈之前，與 src/ 的順序相同 |
| 0002f776-0002f783 | src/ui_menu/shop.c:535-536 | 行為相同 | 同樣推入 1、`char_inventory` 的位址、`inv_count`，`CALL 0x2DF6B` fd2_shop_menu_input_loop，`ADD ESP,0xC`；結果留在 EAX（`int menu_result`） |
| 0002f786-0002f789 | src/ui_menu/shop.c:537-539 | 行為相同 | `CMP EAX,-1`、`JZ 0x2F705`：`MENU_SELECT_CANCELLED` 時關閉面板後回到選賣方 |
| 0002f78f-0002f78f | src/ui_menu/shop.c:541 | 行為相同 | `MOV ESI,[0x53C57]`：在關閉面板之前把選中的清單索引存進 `slot_idx` |
| 0002f795-0002f795 | src/ui_menu/shop.c:542 | 行為相同 | `CALL 0x2D31B` fd2_close_intro_dialog_with_slide_out 關閉道具面板 |
| 0002f79a-0002f7a6 | src/ui_menu/shop.c:544-545 | 行為相同 | `PUSH [0x53C57]`（關閉面板後重讀游標，src/ 也重讀全域而不用 `slot_idx`）、`PUSH EDI`（`seller`），`CALL 0x1B722` fd2_get_inventory_slot_item_id（原型 `(uint32, int)`、回傳 `int`），`ADD ESP,8`；回傳的道具 ID 以完整 32 位元留在 EAX（`int item_id`，不截成 byte）。清單索引直接當背包格索引使用 |
| 0002f7a9-0002f7af | src/ui_menu/shop.c:546 | 行為相同 | `LEA EDX,[EAX+0xB5]`、`MOV [0x53AD9],EDX`：data_fd2_dialog_last_action_text_id_param = `item_id + GAME_TEXT_ITEM_NAME_BASE`（道具名稱頁） |
| 0002f7b5-0002f7bb | src/ui_menu/shop.c:547 | 行為相同 | `PUSH EAX`、`CALL 0x4E56C` fd2_get_item_effect_entry（參數 `int`），`ADD ESP,4`；回傳的表項指標在 EAX |
| 0002f7be-0002f7d6 | src/ui_menu/shop.c:548-549 | 行為相同 | `MOVZX EDX,word [EAX+0x13]` 零擴展讀 `price`（`uint16`，+0x13），`MOV EAX,EDX`、`SHL EAX,2`、`SUB EAX,EDX` 得 price×3；`MOV EDX,EAX`、`SAR EDX,0x1F`、`SHL EDX,2`、`SBB EAX,EDX`、`SAR EAX,2` 是有號 `int` 除以 4（向零截斷）；`MOV [0x53AE1],EAX` 寫 data_fd2_dialog_last_action_value_param（`int32`）。src/ 的 `price * 3 / 4` 中 `uint16` 提升成 `int`，同為有號除法；price×3 最大 0x2FFFD，恆非負，結果是 floor(price×3/4) |
| 0002f7db-0002f7ed | src/ui_menu/shop.c:551-553 | 行為相同 | 同 0x2F6AD：以 data_fd2_ui_town_menu_cursor 讀說話者肖像編號，呼叫 fd2_dialog_open_speaker_portrait |
| 0002f7f0-0002f81d | src/ui_menu/shop.c:554-557 | 行為相同 | 同 0x2F6C2 的 7 個常數參數；`MOVSX EAX,word [ESP+EAX*2+0x1C]`（7 個 PUSH 後是 −0x2C + 游標×2）讀 `sell_for_pages.page[data_fd2_ui_town_menu_cursor]` 並有號擴展，推入 data_fd2_all_game_text_ptr，`CALL 0x15F84` fd2_display_dialog_scene，`ADD ESP,0x24` |
| 0002f820-0002f827 | src/ui_menu/shop.c:558 | 行為相同 | `PUSH 0`、`CALL 0x16559` fd2_paint_portrait_to_dialog_area，`ADD ESP,4` |
| 0002f82a-0002f82f | src/ui_menu/shop.c:559 | 行為相同 | `CALL 0x19953` fd2_dialog_yes_no_prompt_loop，`MOV EBX,EAX` 以 32 位元保留結果（`int confirm_choice`），跨下一個呼叫 |
| 0002f831-0002f831 | src/ui_menu/shop.c:560 | 行為相同 | `CALL 0x197E5` fd2_animate_dialog_page_advance_collapse，在判斷結果之前收合確認框 |
| 0002f836-0002f846 | src/ui_menu/shop.c:561-563 | 行為相同 | `CMP EBX,-1`、`JZ 0x2F705`（`DIALOG_PROMPT_CANCELLED`）；否則 `CMP dword [0x53C57],1`、`JZ 0x2F705`（游標是 `DIALOG_CHOICE_NO`）。`\|\|` 的短路與原版相同：取消時不讀游標。兩者都關閉對話框後回到選賣方 |
| 0002f84c-0002f851 | src/ui_menu/shop.c:566-567 | 行為相同 | `CALL 0x2D31B` fd2_close_intro_dialog_with_slide_out，`CALL 0x2F4C6` fd2_animate_shop_transaction_feedback |
| 0002f856-0002f861 | src/ui_menu/shop.c:568 | 行為相同 | `PUSH [0x53AE1]`、`CALL 0x2D3FF` fd2_animate_money_increment（參數 `uint32`，`int32` 的賣價原樣傳入），`ADD ESP,4`：金錢加上賣價 |
| 0002f864-0002f86b | src/ui_menu/shop.c:569 | 行為相同 | `PUSH ESI`（`slot_idx`）、`PUSH EDI`（`seller`），`CALL 0x1B8E7` fd2_remove_inventory_slot_at，`ADD ESP,8` |
| 0002f86e-0002f874 | src/ui_menu/shop.c:570 | 行為相同 | `PUSH EDI`、`CALL 0x1B750` fd2_recalculate_combat_stats（賣方），`ADD ESP,4` |
| 0002f877-0002f877 | src/ui_menu/shop.c:571 | 行為相同 | `JMP 0x2F70A` 回到外層迴圈開頭 |
| 0002f87c-0002f882 | src/ui_menu/shop.c:494,572 | 行為相同 | `ADD ESP,0x20`、`POP EDI`、`POP ESI`、`POP EBX`、`RET` 不帶清除量（cdecl）；唯一的離開路徑是選賣方時取消。0x2F881 起的 `POP EBX`、`RET` 也被 fd2_run_equip_member_menu 跳進共用，不影響本函式 |
