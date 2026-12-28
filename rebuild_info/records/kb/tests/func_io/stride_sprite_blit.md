# tests/func_io/stride_sprite_blit.md

判斷者：agent
commit：3c7436b1b

## L3-3 1:5f16e8bfb799

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個函式的位址、所在檔案，設定函式的三個參數 | ghidra 0x4E9E4-0x4E9FE fd2_blit_sprite_with_stride_setup；ghidra 0x4E9FF-0x4EA29 fd2_blit_sprite_with_stride_loop；src src/gfx/blitspr.c:2861-2866 fd2_blit_sprite_with_stride_setup | 修改 | 補上位址與參數 |
| 列距的低 16 位元存進 `data_fd2_graphics_glyph_blit_state.pitch`，再呼叫繪製迴圈 | ghidra 0x4E9EE-0x4E9F7 fd2_blit_sprite_with_stride_setup；src src/include/gfx.h:523-524 | 保留 | |
| 圖是標頭加寬 × 高 byte 原始像素，值為 0 的像素不寫 | ghidra 0x4E9FF-0x4EA06, 0x4EA18-0x4EA20 fd2_blit_sprite_with_stride_loop | 保留 | |

## L5-9 4:1a9f005beb6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖取自 CH02 待命快照的對話框精靈表，內容是 FDOTHER.DAT 第 2 項，共 78 張 | data FDOTHER.DAT[2]；ghidra 0x25C99-0x25CAC main；run 自寫腳本比對原版快照：指標指向的 0x9330 bytes 與第 2 項整筆相同，位移表有 78 項 | 修改 | 補上張數；原寫「輸入與計數規格相同」，兩份規格的圖相同，但目的與列距的案例不完全相同，刪掉這句 |
| 每三張一組，前兩張輪流顯示成閃爍，第三張是停用時的圖 | ghidra 0x17502-0x1751C fd2_open_cross_menu_with_slide；ghidra 0x19D0A-0x19D2C fd2_dialog_yes_no_prompt_loop；src src/ui_menu/menucfg.c:431-434 fd2_repaint_cross_menu_icons；ghidra 0x178D7-0x178E6 fd2_wait_input_with_dialog_repaint | 修改 | 新增：說明案例的圖在遊戲中是什麼 |
| 第 0、1、2 張寬 24、高 20，各有 4 個像素為 0，是行動選單「攻擊」的三張圖，遊戲都會畫 | data FDOTHER.DAT[2]；ghidra 0x51ED5；ghidra 0x18DE5, 0x18E38 fd2_player_inline_action_menu_dispatch | 修改 | 補上尺寸與用途；沒有武器或沒有敵人在射程內時停用，會畫第 2 張 |
| 第 48、49 張寬 24、高 16，沒有 0 的像素，是是否確認框的「YES」 | data FDOTHER.DAT[2]；ghidra 0x51EE5, 0x51EED；ghidra 0x19D0A-0x19D2C fd2_dialog_yes_no_prompt_loop；run 自寫腳本把第 48、49 張畫成圖檔，圖上是「YES」 | 修改 | 補上尺寸與用途 |
| 第 11、47、50、77 張全部為 0 | data FDOTHER.DAT[2]；run 自寫腳本數 78 張圖的 0：全部為 0 的是第 11、38、47、50、53、56、59、62、65、68、71、74、77 張 | 修改 | 原本只列第 11、47、77 張，漏了案例也用到的第 50 張 |
| 全部為 0 的這幾張遊戲不會選到 | ghidra 0x18A72, 0x18DE5, 0x18E38, 0x18E83, 0x18EA0, 0x18EC8, 0x19E71, 0x19EA4, 0x1BC58；ghidra 0x51E9F, 0x51EAF, 0x51ED5, 0x51EF5, 0x51F05, 0x53EF2-0x53F41；ghidra 0x53A89 data_fd2_menu_dialog_box_sprite_sheet_ptr；ghidra 0x198A5, 0x19A98, 0x19D0A-0x19D2C | 修改 | 原寫所有案例的圖「都是遊戲真正畫的圖」。五個選單的停用旗標只會寫到第 0、1、2 組與第 9、13、14 組的選項；第 3、15、25 組的選項不會停用，是否確認框（第 16、17 組）只取前兩張，所以第 11、47、77、50 張都選不到 |

## L11-17 6:eef475af1af2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 複製 0x1E4 bytes，高 16 的圖是 0x184 bytes，多複製的是下一張圖的開頭；函式只讀 | data FDOTHER.DAT[2]；ghidra 0x4E9FF-0x4EA18 fd2_blit_sprite_with_stride_loop；run 自寫腳本：第 48、49 張各佔 0x184 bytes，最後一張 0x914C + 0x1E4 = 0x9330 正好是表的結尾 | 保留 | |
| 目的只寫不讀，複製快照而不清零，才分得出跳過與寫入 0 | ghidra 0x4EA19-0x4EA1F fd2_blit_sprite_with_stride_loop | 修改 | 原寫「目的區是輸入」；函式沒有讀目的，改成說明複製的真正理由 |
| `work_` 案例的列距是遊戲畫這張表的列距 0x1C8，目的是工作區視窗左上角起的 0x2400 bytes | src src/include/gfx.h:47-49；ghidra 0x1751E, 0x17766, 0x17A47, 0x198B4, 0x19AA7, 0x19CEF | 修改 | 新增：讀這張表的六處呼叫都傳 0x1C8 |
| `work_` 案例跳過的像素，目的原值都不是 0 | run 自寫腳本逐像素比對原版快照：第 0、1、2 張各跳過 4 個、第 11、47 張各跳過 480 個，目的原值沒有 0 | 修改 | 新增：跳過路徑分得出來的前提 |
| `screen_` 案例的列距 0x140 在遊戲中用於城鎮設施選單的選項與對話開啟、關閉動畫的精靈，不是這張表的圖 | ghidra 0x2D75F, 0x2D8D7, 0x2DA64；ghidra 0x16657 fd2_play_dialog_open_animation；ghidra 0x16C1A fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x15EF5-0x15EFF fd2_blit_indexed_sprite_with_alloc | 修改 | 新增：原寫圖都是遊戲真正畫的，沒有說這個組合不會在遊戲中出現 |
| 工作區開頭起的 0x1900 bytes 是視窗外的留白，幾乎都是 0；第 50、77 張涵蓋的 480 個目的像素只有 6 個不是 0 | src src/include/gfx.h:36-49；run 自寫腳本讀原版快照：0x1900 bytes 中 6391 個是 0，兩張圖的 480 個目的像素中 474 個是 0 | 修改 | 原寫目的複製的都是「真實的戰場畫面」；視窗從第 72 列、第 72 欄開始，這一段在它之前。據此寫明跳過路徑主要由 `work_` 案例檢查 |
| 列距 0x101C8 的案例畫第 0 張，實際的列距是 0x1C8 | ghidra 0x4E9EE-0x4E9F1 fd2_blit_sprite_with_stride_setup；ghidra 0x4EA0B-0x4EA0D fd2_blit_sprite_with_stride_loop | 保留 | |
| 遊戲的呼叫者只傳 0x1C8 與 0x140 | ghidra 0x1751E, 0x17766, 0x17A47, 0x198B4, 0x19AA7, 0x19CEF, 0x2D75F, 0x2D8D7, 0x2DA64, 0x16657, 0x16C1A | 修改 | 新增：0x101C8 不是遊戲中的值，寫明這個案例的目的 |

## L19-19 1:025e37f00e87

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表中沒有寬或高為 0 的圖，沒有案例 | data FDOTHER.DAT[2]；run 自寫腳本：74 張 24 × 20、4 張 24 × 16 | 修改 | 新增：寫出真實資料沒走到的情形 |

## L21-23 2:c214b7c1e5d4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 繪製迴圈以 EDI、ESI 收參數，由設定函式的案例涵蓋；像素落在緩衝區 1，列距讀自設定函式寫入的全域 | ghidra 0x4E9E8-0x4E9F7 fd2_blit_sprite_with_stride_setup；ghidra 0x4E9FF, 0x4EA0D, 0x4EA1D fd2_blit_sprite_with_stride_loop；src src/gfx/blitspr.c:1705-1732 fd2_blit_sprite_with_stride_loop | 保留 | 它唯一的呼叫者是設定函式（0x4E9F7） |
| 寫入的全域由工具依名稱比對 | repo tools/func_io/func_io.py:443-479,707-717 | 保留 | |
| 原版以 PUSHAD／POPAD 包住本體，EAX 維持呼叫前的值，沒有回傳值；宣告 `void` 就不比對 EAX | ghidra 0x4E9E7, 0x4E9FC fd2_blit_sprite_with_stride_setup；repo tools/func_io/func_io.py:633-637 | 修改 | 補上 EAX 維持呼叫前的值；C 版留在 EAX 的值「不同」改成「可能不同」 |

## L25-68 44:915a61d676de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：第 2 章待命快照、回傳值不比、10 個案例的圖、目的與列距 | repo tools/func_io/func_io.py:121-255；data FDOTHER.DAT[2]；src src/include/gfx.h:15,47,49；run 以工具的解析函式讀入並逐案例換算：位移欄都是 4 × 圖號，與案例名稱相同，`work_` 五個是 0x1C8、一個是 0x101C8，`screen_` 四個是 0x140，寫到的範圍都在複製的長度之內 | 保留 | |
