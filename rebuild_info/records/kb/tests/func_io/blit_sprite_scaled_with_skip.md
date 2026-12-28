# tests/func_io/blit_sprite_scaled_with_skip.md

判斷者：agent
commit：c1b6b0e0b

## L3-3 1:2e6793fbbdef

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式所在的檔案與位址；把標頭加原始像素的圖以最近鄰取樣縮放成 dst_width × dst_height | ghidra 0x4EAE6, 0x4EB0E-0x4EB16, 0x4EB35-0x4EB8B fd2_blit_sprite_scaled_with_skip；src src/gfx/blitspr.c:2047-2100 fd2_blit_sprite_scaled_with_skip；src src/include/gfx.h:577-580 | 修改 | 補上原版位址 |
| 取到的像素為 0 就不寫，其他值照寫 | ghidra 0x4EB6F-0x4EB75 fd2_blit_sprite_scaled_with_skip | 保留 | |
| 列距、目的寬高與標頭寬高先寫進全域，畫的時候讀回來 | ghidra 0x4EAF0-0x4EB25, 0x4EB2E, 0x4EB54, 0x4EB7E fd2_blit_sprite_scaled_with_skip；ghidra 0x627BA data_fd2_graphics_sprite_blit_scaler_loop_state；ghidra 0x627C4 data_fd2_graphics_sprite_blit_dst_width；ghidra 0x627C6 data_fd2_graphics_sprite_blit_dst_height；ghidra 0x627C0 data_fd2_graphics_sprite_blit_src_width；ghidra 0x627C2 data_fd2_graphics_sprite_blit_src_height | 修改 | 原寫五個參數都先寫進全域；圖與目的的位址只放在 ESI、EDI（0x4EAEA、0x4EAED），寫進全域的只有另外三個參數 |

## L5-5 1:b2b70eea3b8d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版沒有任何指令或資料參考入口 0x4EAE6 | ghidra 0x4EAE6 fd2_blit_sprite_scaled_with_skip；run 查 0x4EAE6 的參考沒有結果，自寫腳本掃原版 CH02 待命快照：整個 RAM 沒有等於入口執行期位址的 32 位元值，程式區沒有指向它的 CALL、JMP 或條件跳躍 | 保留 | |
| 沒有計數規格 | repo tests/timing/_index.md；run 列出 tests/timing/ 的檔案：沒有以這個函式為對象的規格 | 保留 | |
| 圖取自 CH02 待命快照中已載入的兩張精靈表 | run 自寫腳本比對原版 CH02 待命快照：兩個指標指向的內容與 FDOTHER.DAT 第 5、6 筆逐 byte 相同 | 保留 | |
| 縮放後的寬高自選，涵蓋放大、縮小、原尺寸、兩軸比例不同、不是整數倍 | repo tests/func_io/blit_sprite_scaled_with_skip.md；run 自寫腳本列出 15 個案例的來源與目的寬高：16×16 到 16×16、32×32、8×8，29×24 到 58×48、15×12、40×17，24×20 到 10×30、24×20，21×8 到 63×24，14×10 到 9×7，1×5 到 4×10，3×16 到 12×8，3×13 到 12×26、2×6、7×20 | 保留 | |

## L7-8 2:06a19230ac31

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 介面精靈表是 FDOTHER.DAT 第 5 項 | ghidra 0x25CE5-0x25CFA main；ghidra 0x53A81 data_fd2_ui_anim_sprite_sheet_ptr；data FDOTHER.DAT[5] | 保留 | |
| 取的圖是遊戲真正以原始像素畫的 | ghidra 0x1685C-0x16885 fd2_blit_sheet_sprite_at_offset；ghidra 0x16AB4, 0x16B25 fd2_assemble_dialog_frame_layered；ghidra 0x16CD0 fd2_wait_for_input_dialog_with_blink；ghidra 0x1E759 fd2_render_combat_hp_bar_segments；ghidra 0x18269, 0x18288-0x182A3 fd2_render_full_char_stat_panel；ghidra 0x18753, 0x18536, 0x185C8 fd2_render_inventory_item_grid | 保留 | 依序是第 0xA、0xD、0x12、0x17、0x35、0x37、0x3B、0x40 張 |
| 都是 raw_sprite_blit.md 用到的圖 | repo tests/func_io/raw_sprite_blit.md | 修改 | 原寫與那一份相同；那一份有十張，這裡用其中八張。檔名改成連結 |
| 這些圖沒有值為 0 的像素 | data FDOTHER.DAT[5]；run 自寫腳本數八張圖中值為 0 的像素：都是 0 個 | 保留 | |
| 第 6 項的第 0x7D 張是 3 × 13，資源中佔正好 4 + 39 bytes，四個角是 0，其餘是 0xFD | ghidra 0x25D19-0x25D2E main；ghidra 0x53AD1 data_fd2_resource_effect_sheet_ptr；data FDOTHER.DAT[6]；run 自寫腳本解這一張：到下一張的位移差 43 bytes，第一列與最後一列是 00 FD 00，其餘各列是 FD FD FD | 修改 | 補上其餘像素的值 |

## L10-12 2:b522c1dfcb0c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 0 的長度正好是 4 + 寬 × 高，各張圖的編號與寬高 | data FDOTHER.DAT[5]；data FDOTHER.DAT[6]；run 自寫腳本由規格的位移算出圖的編號並讀標頭：15 個案例的長度都等於 4 + 寬 × 高 | 保留 | |
| 累加器小於來源大小時取樣才前進；最後一列與最後一欄落在最後一個來源列與欄，讀的範圍不超過標頭加像素 | ghidra 0x4EB35-0x4EB49, 0x4EB61-0x4EB6C, 0x4EB6F fd2_blit_sprite_scaled_with_skip；run 自寫腳本照 asm 的累加方式算 15 個案例：最後一次取樣都是來源的最後一列與最後一欄，累加器沒有超過 16 位元 | 修改 | 原句「在累加器不小於來源大小時才停止前進」改成較好懂的說法，意思不變 |
| 長度是上限，讀過結尾時案例會失敗 | repo tools/func_io/func_io.py:695-704 | 保留 | |

## L13-15 3:d1690d59578c

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 緩衝區 1 從快照複製工作區的內容，寫入範圍之外以原有內容比對 | repo tools/func_io/func_io.py:301-305,354-356；ghidra 0x4EB75, 0x4EB7E fd2_blit_sprite_scaled_with_skip | 保留 | |
| 列距 0x140 的案例最多 48 列，複製工作區開頭起的 0x3C00 bytes | repo tests/func_io/blit_sprite_scaled_with_skip.md；run 計算：48 × 0x140 = 0x3C00，15 個案例寫入的最後一個位置都在複製的長度之內 | 保留 | |
| 這一段在視窗上方，除了 13 個 byte 以外都是 0；圖的像素都不是 0，看得出寫在哪些位置 | ghidra 0x53A49 data_fd2_graphics_work_area_ptr；src src/include/gfx.h:47-49；run 自寫腳本讀原版 CH02 待命快照：0x3C00 bytes 中 13 個不是 0；data FDOTHER.DAT[5] | 修改 | 原寫這一段是真實的戰場畫面；戰場視窗從工作區 +0x8088 才開始，這一段在它上方，幾乎全是 0。第 0x7D 張的三個案例已改用戰場視窗 |
| 列距 0x1C8 的案例複製戰場視窗，8 列的 0x2400 bytes、最多 26 列的 0x3C00 bytes；第 0x7D 張的透明像素 32、15、1 個，底下都不是 0 | src src/include/gfx.h:47-49；ghidra 0x4EB6F-0x4EB75 fd2_blit_sprite_scaled_with_skip；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：三個案例沒有寫入的像素是 32、15、1 個，底下原有的值沒有一個是 0，最後寫到的位置是 0x2C93 | 修改 | 第 0x7D 張的案例原本畫在工作區開頭，透明像素底下大多是 0，誤寫成 0 看不出來；改畫在戰場視窗 |

## L17-17 1:ea01ffde74e6

commit：f8e8814ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 欄數是 LOOP 的計數，列數是 rows_remaining 的倒數 | ghidra 0x4EB5B, 0x4EB78, 0x4EB25, 0x4EB84-0x4EB8B fd2_blit_sprite_scaled_with_skip；src src/include/gfx.h:544-547 | 保留 | |
| 目的寬或高為 0、來源的寬或高不是 0 時取樣的迴圈永遠不會結束，不放進規格 | ghidra 0x4EB35-0x4EB47, 0x4EB54-0x4EB6A fd2_blit_sprite_scaled_with_skip | 修改 | 原寫會跑 2^32 欄或 65536 列；目的寬或高為 0 時累加器從 0 開始、每次加 0，永遠小於來源的寬或高（來源的寬或高也是 0 時不成立，例外已寫進條件），在畫第一個像素之前就停在取樣迴圈裡 |

## L19-19 1:904a1e131fc4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體，沒有回傳值，不比 EAX | ghidra 0x4EAE9, 0x4EB8D-0x4EB8F fd2_blit_sprite_scaled_with_skip；src src/include/gfx.h:729；repo tools/func_io/func_io.py:624-631 | 修改 | 原寫 C 版留在 EAX 的值不同；改成說明原因：原版還原 EAX，C 版的原型允許改變它，不保證相同 |
| 寫入的五個全域由工具依名稱比對 | ghidra 0x4EAF3, 0x4EAFC, 0x4EB06, 0x4EB10, 0x4EB18, 0x4EB25, 0x4EB84 fd2_blit_sprite_scaled_with_skip；repo tools/func_io/func_io.py:459-479,707-714 | 保留 | |

## L21-84 64:0a1b9b099c46

commit：b8245aa7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH02 待命快照、回傳值不比、15 個案例 | repo tools/func_io/func_io.py:121-255；run 自寫腳本解析規格區塊：15 個案例名稱中的圖編號與位移（6 + 編號 × 4）一致，參數順序是圖、目的、列距、寬、高，縮放寬高與正文相符；run 自寫的 Unicorn 腳本以 func_io.py 的 parse_spec、build_cases 產生案例，在原版快照的映像上執行：每個案例都執行完，沒有讀到沒提供的 byte | 修改 | 第 0x7D 張的三個案例改用戰場視窗與列距 0x1C8 |
