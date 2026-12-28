# tests/timing/dialog_pixel_blits.md

判斷者：agent
commit：c03e15032

## L3-3 1:338a5e2bc2f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個繪製函式的位址與所在檔案；每個像素呼叫一次解碼函式，以 AX 與 ESI 傳遞狀態 | ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8AF-0x4E8E0 fd2_dialog_sprite_blit_normal；ghidra 0x4E8E1-0x4E914 fd2_dialog_sprite_blit_mirrored；ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；src src/gfx/blitspr.c:2425-2428 fd2_blit_sprite_with_decoded_pixels | 保留 | 補上位址，以及後文使用的「透明版、不透明版、鏡像版」是哪一個函式 |
| 執行的指令只取決於寬高與串流內容；目的位址、列距與目的內容不影響；透明版依像素值是否為 0 決定寫不寫 | ghidra 0x4E868-0x4E88E fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8BC-0x4E8DC fd2_dialog_sprite_blit_normal；ghidra 0x4E8EE-0x4E910 fd2_dialog_sprite_blit_mirrored；ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte | 保留 | |

## L5-5 1:20325e1c97e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩種計時快照的等待迴圈畫戰場時都不會呼叫透明版與鏡像版；不透明版只有顯示移動範圍時會呼叫，所以用補拍快照 | ghidra 0x11ADF fd2_wait_for_input_with_idle；ghidra 0x11CAC-0x11D3F fd2_composite_battle_frame；ghidra 0x18BCA-0x18C58, 0x18C14 fd2_wait_input_with_status_panel_repaint；ghidra 0x18CC1 fd2_render_mini_char_status_panel；run 查三個繪製函式的全部交叉參考：透明版 9 處、鏡像版 5 處都不在這兩個迴圈畫戰場的函式之內，不透明版只有 0x18CC1 在 | 修改 | 原寫「兩種計時快照呼叫不到透明版與鏡像版」；規格可以直接呼叫任何函式，不會呼叫的是畫戰場的路徑，所以寫明兩種快照各由哪個函式畫戰場 |
| 快照是 CH02 戰場的「行軍」確認框，肖像已載入 | repo tests/timing/snap/battle_march_prompt.md；src src/ui_menu/menu.c:63-72 fd2_field_command_menu_loop；run 自寫腳本讀兩邊的快照：FDOTHER.DAT 第 5 項與 DATO.DAT 第 0 項都整項在記憶體中 | 保留 | 加上連結 |
| 輸入都是遊戲以同一個函式畫的圖 | ghidra 0x1DDCD, 0x1DE3A fd2_play_death_animation_and_mark_dead；ghidra 0x18CC1 fd2_render_mini_char_status_panel；ghidra 0x17F85 fd2_render_status_screen_static_layout；ghidra 0x16573-0x165A2 fd2_paint_portrait_to_dialog_area | 保留 | |

## L7-7 1:5a662e2d66ed

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 死亡動畫的 12 格是第 0x44～0x4F 張，位移表在 sheet + 6 + 編號 × 4，列距 0x1C8 | ghidra 0x1DDB6-0x1DDCD, 0x1DE23-0x1DE3A fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:557-581 fd2_play_death_animation_and_mark_dead | 保留 | 補上函式名稱 |
| 目的是工作區的視窗左上角 +0x8088；遊戲畫在死亡單位的位置 | src src/include/gfx.h:47-49；ghidra 0x1DBE7-0x1DC29 fd2_play_death_animation_and_mark_dead | 修改 | 原寫會讀成遊戲就畫在視窗左上角；補上遊戲實際的位置與為什麼不影響 |

## L8-8 1:71af421cb56a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 迷你狀態面板的底圖是第 0x16 張，位移表 +0x5E | ghidra 0x18CB3-0x18CC1 fd2_render_mini_char_status_panel；data FDOTHER.DAT[5]+0x5E | 保留 | 補上畫在緩衝區開頭 |
| 狀態畫面的面板是第 0x14 張，位移表 +0x56，畫在 0x91C（第 7 列第 0x5C 欄） | ghidra 0x17F6C-0x17F85 fd2_render_status_screen_static_layout；data FDOTHER.DAT[5]+0x56 | 保留 | 補上函式名稱 |
| 肖像四格的位移是資源開頭四個 dword；上方對白位置 0x728，列距 0x140；目的是緩衝區 1，初值為 0 | data DATO.DAT[0]+0x0-0xF；ghidra 0x16573-0x16591 fd2_paint_portrait_to_dialog_area；src src/include/dialog.h:210-213；repo tools/timing/spec.md | 保留 | |

## L9-9 1:8a43eb2f5def

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 目的是確認框自己畫肖像的位置，列距 0x140；快照中的位移是下方對白位置 0x9017（最右像素） | ghidra 0x19BAD-0x19BBF, 0x19C13-0x19C25 fd2_dialog_yes_no_prompt_loop；ghidra 0x19660 fd2_dialog_open_speaker_portrait；ghidra 0x4E906-0x4E908 fd2_dialog_sprite_blit_mirrored；run 自寫腳本讀原版快照：位移是 0x9017，`data_fd2_battle_tile_map_ptr` 不是 0，走鏡像版 | 保留 | 寫明 0x9017 是位移的值 |

## L11-11 1:8e3a4ed30958

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走到解碼的三條路徑與透明版的寫入、略過；沒有寬或高為 0 的圖 | ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；ghidra 0x4E880-0x4E884 fd2_blit_sprite_with_decoded_pixels；data FDOTHER.DAT[5]；data DATO.DAT[0]；run 自寫腳本逐 byte 解碼 18 張圖：每張都有三條路徑，死亡動畫 12 格都有值為 0 與不為 0 的像素，寬高都不是 0 | 修改 | 新增：原文沒有寫涵蓋哪些路徑，`tests/timing/_index.md` 要求寫明 |

## L13-13 1:a7d8f13f989f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檢查點不穩定，因為確認框等待時抽亂數；圖資料與亂數、tick 無關 | ghidra 0x1997C, 0x19BE0 fd2_dialog_yes_no_prompt_loop；repo tests/timing/snap/battle_march_prompt.md；run 自寫腳本：兩邊快照中的 sheet 與肖像都與遊戲檔逐 byte 相同 | 保留 | |

## L15-19 4:b9651880c2a8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 透明版：最長的一張 2502 bytes，0xA00 全部涵蓋而且在 sheet 之內 | data FDOTHER.DAT[5]+0x56FC；run 自寫腳本解碼 12 格：最長是第 0x4A 張 2502 bytes，最後一張在 0x70FF，加 0xA00 仍小於資源長度 0xAC95 | 保留 | |

## L20-20 1:6c29a16c7d6e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩張面板 959 與 2602 bytes；肖像四格 3654、3662、3686、3652 bytes，最後一格到資源結尾 0x394E；0xE44 使前三格只剩 2～34 bytes 沒涵蓋 | data FDOTHER.DAT[5]+0x1A6C；data FDOTHER.DAT[5]+0x93E；data DATO.DAT[0]+0x2B0A；run 自寫腳本解碼得到相同長度 | 保留 | |
| 資源結尾之後是兩邊內容不同的 heap | run 自寫腳本讀兩邊快照：肖像之後的 16 bytes 中，原版是 98 B6 26 00 E8 37 27 的地方，重建版（較早的建置拍的快照）是 98 36 26 00 E8 B7 26 | 保留 | |
| 前三格只有嘴形附近不同，第四格是閉眼；取 0xA00 時前三格雜湊相同 | data DATO.DAT[0]；ghidra 0x19C02-0x19C07 fd2_dialog_yes_no_prompt_loop；run 自寫腳本逐像素比較：前三格之間的差別在第 45～69 列，第四格與第一格差在第 26～29 列、第 34～47 欄，前三格的資料從第 0xA03 個 byte 起才不同，第四格從 0x5C7 起不同 | 修改 | 原寫「四格只有嘴形附近不同」；第四格是眨眼用的閉眼圖，不同的是眼睛 |
| 兩邊的圖來自同一份 DATO.DAT，沒涵蓋的結尾由 func_io 規格比對 | repo tests/func_io/dialog_pixel_blits.md:78-109；run 自寫腳本：兩邊快照中的肖像都等於 DATO.DAT 第 0 項 | 修改 | 原寫「以整份資源的內容比對」；那份規格提供整份資源，比對的是畫出的結果 |

## L21-21 1:1a0807798dc9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AH 是剩餘重複次數、AL 是上次的像素；路徑只看 AH 與命令 byte | ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte | 修改 | 原寫「路徑只看這些」；AL 與第二個 byte 在指紋內，但不影響路徑 |
| EAX 高半兩邊都是 0：驅動呼叫開始時清為 0，之後的指令不改 | repo tools/timing/CallCount.java:234；ghidra 0x4E868-0x4E874 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8BC-0x4E8C8 fd2_dialog_sprite_blit_normal；ghidra 0x4E8EE-0x4E8FA fd2_dialog_sprite_blit_mirrored | 修改 | 原寫「在 0x4E872 之前就由驅動清為 0」，讀起來像是在那個位址清除；改成說明清除的時機 |

## L23-51 29:e431e871e491

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：補拍快照、22 個呼叫（死亡動畫 12 格、面板 2 張、肖像四格各以不透明版與鏡像版畫一次）與四個函式的指紋項，都與正文相同 | repo tools/timing/spec.md；run 以 `parse_spec` 解析：1 張快照、22 個呼叫、4 個 `track`，另以自寫腳本依兩邊快照中的圖算出解碼函式的指紋，各 18031 種，完全相同 | 保留 | |
