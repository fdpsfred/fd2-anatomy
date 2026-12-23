# fd2_render_chapter_intro_dialog_panels

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002d9fe-0002da0c | src/gfx/rndmenu.c:52-60 | 行為相同 | `PUSH 0x20`／`CALL` 0x36CD7 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP，沒有堆疊上的區域變數。`MOV EBP,[ESP+0x18]` 是第 2 個參數 `mode`（入口 +8），第 1 個參數 `corner_offs_ptr`（入口 +4）用到時才從堆疊讀；cdecl，沒有回傳值。重建版整個函式 177 條指令與原版逐條相同，各段的暫存器與跳躍不再逐一說明 |
| 0002da10-0002da28 | src/gfx/rndmenu.c:62-67 | 行為相同 | `TEST byte [0x54133],1` 測 `data_fd2_chapter_intro_dialog_anim_frame_idx` 的最低位元，奇數時 `INC dword [0x54153]`（`data_fd2_chapter_intro_dialog_subframe_anim_counter`）；接著不論有沒有遞增都與 4 做相等比較，等於時寫 0 |
| 0002da32-0002da38 | src/gfx/rndmenu.c:69-75 | 行為相同 | `MOV EDI,[0x54153]`／`CMP EDI,3` 之後沒有條件跳躍，旗標被 0x2DA42 的 `SAR` 覆蓋，EDI 在 0x2DA4D 或 0x2DBE8 重新載入。它是「計數為 3 時改為 1」的結果沒有被用到、指派被編譯器刪除後留下的比較：src/ 在這裡寫出同一個 `if`，重建版留下相同的兩條指令，沒有任何副作用 |
| 0002da3b-0002da47 | src/gfx/rndmenu.c:76-77 | 行為相同 | `MOV EAX,[0x54133]` 後以 `SAR EDX,0x1F`／`SUB`／`SAR EAX,1` 做有號除以 2；全域是 int32，src/ 的 `/ 2` 是有號除法 |
| 0002da49-0002da4b | src/gfx/rndmenu.c:83 | 行為相同 | `TEST EBP,EBP`／`JNZ 0x2DA88`：`mode == MENU_PANEL_CORNER_CURSOR`（0），相等比較，號性無關 |
| 0002da4d-0002da60 | src/gfx/rndmenu.c:84-90 | 行為相同 | EDI = `[0x53C57]`（`data_fd2_ui_menu_cursor_idx`）× 2 + 3（`MENU_SCREEN_SPRITE_CORNER_FIRST`），加到畫格 ÷ 2 上；`MOV EDX,[0x54147]`／`ADD EDX,[EDX+EAX*4+6]`：`data_fd2_ui_menu_screen_sprite_atlas_buf_ptr` 加上位移表那一項（32 位元） |
| 0002da64-0002da83 | src/gfx/rndmenu.c:91-94 | 行為相同 | 推入 0x140（`SCREEN_PITCH`）與精靈位址；重新讀 [0x53C57] × 4 加上 [ESP+0x1C]（兩次 PUSH 後即入口 +4 的 `corner_offs_ptr`），0xAD430（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 240, 169)`）加上那一項 int32 位移後推入；呼叫 0x4E9E4 fd2_blit_sprite_with_stride_setup（cdecl 三個參數）。`JMP 0x2DB30` 共用清除參數與返回的結尾 |
| 0002da88-0002da90 | src/gfx/rndmenu.c:95 | 行為相同 | `CMP EBP,1`／`JZ`、`CMP EBP,3`／`JNZ 0x2DB48`：`MENU_PANEL_SCROLL_ARROWS` 或 `MENU_PANEL_ROSTER_GRID` 進入同一段；相等比較 |
| 0002da96-0002daab | src/gfx/rndmenu.c:96-98 | 行為相同 | `mode` 為 3 時推入 0xA0000（`SCREEN_BASE`）與 [0x53C57]，呼叫 0x2EA90 fd2_render_party_roster_grid(游標, 目的畫面)，cdecl，`ADD ESP,8` |
| 0002daae-0002dad8 | src/gfx/rndmenu.c:100-104 | 行為相同 | `CMP dword [0x5412F],0`／`JZ 0x2DADA`：`data_fd2_ui_menu_scroll_offset` 不是 0 時，畫格重新讀出做有號除以 2，加 0xB（`MENU_SCREEN_SPRITE_SCROLL_UP`），從圖集位移表取精靈，推入 0x140 與精靈位址 |
| 0002dada-0002dae7 | src/gfx/rndmenu.c:105-108 | 行為相同 | 捲動位移為 0 時取圖集 +0x4A 那一項（6 + `MENU_SCREEN_SPRITE_SCROLL_NONE` 0x11 × 4），同樣推入 0x140 與精靈位址 |
| 0002dae8-0002daf2 | src/gfx/rndmenu.c:104,108 | 行為相同 | 兩條路徑共用：推入 0xA972A（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 120)`），呼叫 0x4E8AF fd2_dialog_sprite_blit_normal（cdecl 三個參數）；src/ 兩個分支各寫一次呼叫，由編譯器合併 |
| 0002daf5-0002db03 | src/gfx/rndmenu.c:110-111 | 行為相同 | 捲動位移 + 6（`MENU_GRID_VISIBLE_CELLS`）與 [0x5413F]（`data_fd2_ui_menu_list_item_count`）比較，`JGE 0x2DB38` 是有號：src/ 兩個全域都是 int32，`<` 成立時才畫動畫箭頭，相等時不畫 |
| 0002db05-0002db37 | src/gfx/rndmenu.c:112-115,168 | 行為相同 | 畫格有號除以 2 加 0xD（`MENU_SCREEN_SPRITE_SCROLL_DOWN`）取精靈，目的是 0xAE36A（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 298, 181)`），呼叫 0x4E8AF；`ADD ESP,0xC`、POP 四個暫存器、`RET`。0x2DB30 也是角落模式的結尾 |
| 0002db38-0002db46 | src/gfx/rndmenu.c:116-120 | 行為相同 | 沒有更多項目時取圖集 +0x4A 的精靈，推入後 `JMP 0x2DB26` 共用同一個呼叫與返回 |
| 0002db48-0002db4b | src/gfx/rndmenu.c:121 | 行為相同 | `CMP EBP,2`／`JNZ 0x2DC50`：`MENU_PANEL_PORTRAIT_ROW`；其他值直接返回，什麼都不畫 |
| 0002db51-0002db6d | src/gfx/rndmenu.c:122-126 | 行為相同 | 捲動位移不是 0 時，EAX 仍是 0x2DA47 的畫格 ÷ 2（中間沒有呼叫），加 0xB 取上方箭頭的精靈。src/ 重寫一次同一個除法，由編譯器沿用先前的值 |
| 0002db6f-0002db7c | src/gfx/rndmenu.c:127-131 | 行為相同 | 捲動位移為 0 時取圖集 +0x4A 的精靈 |
| 0002db7d-0002db87 | src/gfx/rndmenu.c:126,130 | 行為相同 | 共用的呼叫：目的 0xA972A，0x4E8AF fd2_dialog_sprite_blit_normal，`ADD ESP,0xC` |
| 0002db8a-0002db98 | src/gfx/rndmenu.c:132-133 | 行為相同 | 捲動位移 + 3（`MENU_PORTRAIT_ROW_VISIBLE_CELLS`）與項目數比較，`JGE 0x2DBBD` 是有號，與 src/ 的 int32 比較相同 |
| 0002db9a-0002dbbb | src/gfx/rndmenu.c:134-137 | 行為相同 | 呼叫之後畫格重新讀出，有號除以 2 加 0xD 取下方箭頭的精靈 |
| 0002dbbd-0002dbca | src/gfx/rndmenu.c:138-142 | 行為相同 | 沒有更多項目時取圖集 +0x4A 的精靈 |
| 0002dbcb-0002dbd5 | src/gfx/rndmenu.c:137,141 | 行為相同 | 共用的呼叫：目的 0xAE36A，0x4E8AF fd2_dialog_sprite_blit_normal，`ADD ESP,0xC` |
| 0002dbd8-0002dbe3 | src/gfx/rndmenu.c:144-147 | 行為相同 | EBP = 項目數，`CMP EBP,3`／`JLE` 有號比較，大於 3 時改為 3；src/ 的 `portrait_count` 是 int |
| 0002dbe8-0002dbf3 | src/gfx/rndmenu.c:148-151 | 行為相同 | EDI = 肖像動畫計數，等於 3 時改為 1（畫格依序 0、1、2、1） |
| 0002dbf8-0002dbfa | src/gfx/rndmenu.c:152 | 行為相同 | `XOR ESI,ESI` 令 `i = 0`，`JMP 0x2DC4C` 先測試條件，項目數為 0 或負值時本體一次都不執行 |
| 0002dbfc-0002dc25 | src/gfx/rndmenu.c:153-160 | 行為相同 | `MOVZX EDX,byte [[0x54143] + 捲動位移 + i]`：`data_fd2_ui_menu_candidate_array_ptr` 的 byte 以無號擴展（肖像快取槽編號）；×3 再 `SHL 4` 是 × 0x30（`PORTRAIT_CACHE_SLOT_FRAME_COUNT` × 4），加上 [0x53A61]（`data_fd2_portrait_sprite_cache`）與畫格 × 4 讀出 32 位元位移，再加快取起點 |
| 0002dc27-0002dc48 | src/gfx/rndmenu.c:161-165 | 行為相同 | 推入 0x140；`IMUL EAX,ESI,0x1A`（`MENU_LIST_ROW_HEIGHT`）加 0x75 是畫面列，×5 再 `SHL 6` 是 × 0x140，加 0xA000E（`PIXEL_ADDR(SCREEN_BASE, SCREEN_PITCH, 14, 0)`）是目的位址；呼叫 0x4DF4C fd2_tile_blit_24x24_with_dialog_bg_fill(來源, 目的, 列距)，cdecl，`ADD ESP,0xC` |
| 0002dc4b-0002dc4e | src/gfx/rndmenu.c:152 | 行為相同 | `INC ESI`、`CMP ESI,EBP`／`JL` 有號比較，與 src/ 的 int 相同 |
| 0002dc50-0002dc54 | src/gfx/rndmenu.c:167-168 | 行為相同 | POP 四個暫存器、`RET`；沒有回傳值 |
