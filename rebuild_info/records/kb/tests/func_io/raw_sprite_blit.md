# tests/func_io/raw_sprite_blit.md

判斷者：agent
commit：3c7436b1b

## L3-3 1:a793bdda8ec5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案與位址；把標頭加寬 × 高 byte 原始像素的圖逐列複製，值為 0 也照寫，每列寫入範圍之外保留原有內容 | ghidra 0x4E9BB-0x4E9E3 fd2_blit_sprite_raw_with_header；src src/gfx/blitspr.c:1597-1619 fd2_blit_sprite_raw_with_header | 修改 | 補上原版位址；「每列之間的 byte」改成「每列寫入範圍之外的 byte」 |
| 輸入的圖與計數規格相同，取自 CH02 待命快照的介面精靈表 | repo tests/timing/raw_sprite_blit.md；run 自寫腳本對照兩份規格區塊：十張圖的位移相同 | 修改 | 原寫「輸入相同」；只有圖相同，320 寬的目的在計數規格是空緩衝區。檔名改成連結 |
| 介面精靈表是 FDOTHER.DAT 第 5 項 | ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；ghidra 0x25CE5-0x25CFA main；data FDOTHER.DAT[5]；run 自寫腳本比對原版 CH02 待命快照：指標指向的內容與這一筆逐 byte 相同 | 保留 | |
| 都是遊戲經 fd2_blit_sheet_sprite_at_offset 真正畫的圖 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x16910, 0x1698B, 0x16AD0, 0x16B25 fd2_assemble_dialog_frame_layered；ghidra 0x16CEB fd2_wait_for_input_dialog_with_blink；ghidra 0x1E763 fd2_render_combat_hp_bar_segments；ghidra 0x18269, 0x182A3 fd2_render_full_char_stat_panel；ghidra 0x18536, 0x185D6 fd2_render_inventory_item_grid | 保留 | 依序是第 1、5、0xA、0xD、0x12、0x17、0x35、0x37、0x3B、0x40 張 |

## L5-5 1:cf5cce693cd9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 的長度正好是 4 + 寬 × 高，各張圖的編號、寬高與長度 | data FDOTHER.DAT[5]；run 自寫腳本由規格的位移算出編號（位移 = 6 + 編號 × 4）並讀標頭：十張的寬高與長度都和正文相同 | 保留 | |
| 函式只讀它，範圍不超過標頭加像素 | ghidra 0x4E9C8, 0x4E9CD, 0x4E9D5-0x4E9DF fd2_blit_sprite_raw_with_header | 保留 | |

## L6-6 1:e425d7e1201a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式只寫目的，底從快照複製，寫入範圍之外以原有內容比對 | repo tools/func_io/func_io.py:340-356；ghidra 0x4E9BF, 0x4E9D4-0x4E9DB fd2_blit_sprite_raw_with_header | 修改 | 原寫「目的區是輸入」；函式不讀目的區 |
| 列距 0x1C8 的案例最高 16 列，複製戰場視窗左上角起的 0x2400 bytes，是真實的戰場畫面 | src src/include/gfx.h:47-53；ghidra 0x53A49 data_fd2_graphics_work_area_ptr；run 自寫腳本讀原版 CH02 待命快照：這 0x2400 bytes 有 66 種值，五個案例寫到的最後位置都在長度之內 | 保留 | |
| 列距 0x140 的案例最高 24 列，複製工作區開頭起的 0x1E00 bytes，這一段在視窗上方，幾乎全是 0 | src src/include/gfx.h:47-53；run 自寫腳本讀原版 CH02 待命快照：0x1E00 bytes 中 9 個不是 0，五個案例寫到的最後位置都在長度之內 | 修改 | 原寫兩種案例複製的都是真實的戰場畫面；戰場視窗從 +0x8088 才開始，工作區開頭這一段幾乎全是 0 |
| 這些圖沒有值為 0 的像素，寫到底為 0 的地方看得出來 | data FDOTHER.DAT[5]；run 自寫腳本數十張圖中值為 0 的像素：都是 0 個 | 修改 | 新增；說明底幾乎全是 0 時比對仍然有效的理由 |

## L8-8 1:497576ddca20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有一條路徑，每列一次 REP MOVSB，寬高決定次數與範圍 | ghidra 0x4E9D4-0x4E9DF fd2_blit_sprite_raw_with_header | 保留 | |
| 案例的寬與高各有哪些 | data FDOTHER.DAT[5]；run 自寫腳本讀十張圖的標頭 | 修改 | 原寫涵蓋呼叫者傳的每一種寬高；漏了 20 × 8 與 6 × 8，改成只列案例有的寬高 |

## L10-13 3:f60152f0d145

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有放進案例的寬高：法術清單的 MP 標籤 20 × 8、價格前的金幣 6 × 8 | ghidra 0x1CF52-0x1CF72 fd2_draw_spell_selection_list；ghidra 0x2DE89-0x2DEAF fd2_render_shop_item_grid；ghidra 0x30B1F-0x30B4A fd2_render_revive_members_grid；ghidra 0x54147 data_fd2_ui_menu_screen_sprite_atlas_buf_ptr；data FDOTHER.DAT[5]；data FDOTHER.DAT[12]；run 自寫腳本逐一列出 45 個呼叫點取的圖與寬高：只有這兩種不在案例中，FDOTHER.DAT 第 0xC、0xD、0xE、0x1D、0x3F 筆的第 0xF 張都是 6 × 8 | 修改 | 新增；原文說每一種寬高都涵蓋 |
| 遊戲畫的圖都沒有值為 0 的像素，案例看不出 0 也照寫，依據是兩邊的程式都不檢查像素的值 | data FDOTHER.DAT[5]；ghidra 0x4E9D8 fd2_blit_sprite_raw_with_header；src src/gfx/blitspr.c:1610-1615 fd2_blit_sprite_raw_with_header；run 自寫腳本數 45 個呼叫點取的每張圖中值為 0 的像素：都是 0 個 | 修改 | 新增；說明真實資料沒走到的情形 |

## L15-15 1:d0fb44b73d47

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體，沒有回傳值，returns void | ghidra 0x4E9BE, 0x4E9E1-0x4E9E3 fd2_blit_sprite_raw_with_header；src src/include/gfx.h:701-702 | 修改 | 原寫 C 版留在 EAX 的值不同；改成說明原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |
| 不寫任何遊戲全域 | ghidra 0x4E9BB-0x4E9E3 fd2_blit_sprite_raw_with_header | 保留 | |

## L17-60 44:3cd096991a21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、回傳值不比、十個案例；參數順序是目的、圖、列距 | ghidra 0x4E9BF-0x4E9C5 fd2_blit_sprite_raw_with_header；repo tools/func_io/spec.md；run 自寫腳本解析規格區塊：十個案例的名稱、圖的編號、長度與列距和正文相符 | 保留 | |
