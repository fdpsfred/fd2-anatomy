# tests/func_io/dialog_pixel_blits.md

判斷者：agent
commit：7afa7b167

## L3-3 1:61e9158b90f4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個函式的位址、所在檔案與參數（目的位址、圖、列距） | ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8AF-0x4E8E0 fd2_dialog_sprite_blit_normal；ghidra 0x4E8E1-0x4E914 fd2_dialog_sprite_blit_mirrored；src src/gfx/blitspr.c:2365-2391 fd2_blit_sprite_with_decoded_pixels | 修改 | 補上原版位址與參數 |
| 透明版略過值為 0 的像素；不透明版與鏡像版每個像素都寫，鏡像版每列由右往左 | ghidra 0x4E880-0x4E886 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8D4 fd2_dialog_sprite_blit_normal；ghidra 0x4E906-0x4E908 fd2_dialog_sprite_blit_mirrored | 修改 | 原寫沒有說鏡像版也每個像素都寫 |
| 圖與計數規格相同，取自「行軍」確認框的快照，說話者的肖像已載入 | repo tests/timing/dialog_pixel_blits.md；repo tests/timing/snap/battle_march_prompt.md；src src/ui_menu/menu.c:63-72 fd2_field_command_menu_loop；run 自寫腳本讀原版快照：sheet 指標處的內容等於 FDOTHER.DAT 第 5 項，肖像指標處的內容等於 DATO.DAT 第 0 項，肖像位置是 0x9017 | 修改 | 原寫「輸入相同」；兩份規格的目的緩衝區與複製長度不同，相同的是圖。加上連結 |

## L5-5 1:808c0900d945

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 死亡動畫的 12 格是第 0x44～0x4F 張，遊戲以透明版畫，列距 0x1C8 | ghidra 0x1DDB6-0x1DDCD, 0x1DE23-0x1DE3A fd2_play_death_animation_and_mark_dead；src src/anim/anicombt.c:557-581 fd2_play_death_animation_and_mark_dead | 保留 | |
| 最長的一張是 2502 bytes；最高的幾格是 71 列 | data FDOTHER.DAT[5]+0x56FC；run 自寫腳本解碼 12 格：第 0x4A 張 2502 bytes 最長，第 0x4C～0x4F 張都是 72×71 | 修改 | 原寫「最大的一格 71 列」；71 列的有四格 |
| 目的是工作區視窗左上角起的 0x8000 bytes，71 × 0x1C8 = 0x7E78 在範圍內 | src src/include/gfx.h:47-49；run 自寫腳本計算 12 格的列數乘列距，最大是 0x7E78 | 保留 | |
| 透明像素底下是戰場畫面，值都不是 0 | run 自寫腳本以原版快照逐格比對：12 格的透明像素位置，原有的值沒有一個是 0，寫入的像素也沒有一個與原有的值相同 | 修改 | 補上「值都不是 0」，這是多寫 0 看得出來的前提 |
| 遊戲畫在死亡單位的位置，不是視窗左上角；目的位址不影響路徑 | src src/anim/anicombt.c:496-502 fd2_play_death_animation_and_mark_dead；ghidra 0x4E85B-0x4E892 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte | 修改 | 新增：原寫會讀成遊戲就畫在視窗左上角 |

## L6-7 2:8cd040aa3bb6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 迷你狀態面板的底圖是第 0x16 張，959 bytes | ghidra 0x18CB3-0x18CC1 fd2_render_mini_char_status_panel；data FDOTHER.DAT[5]+0x1A6C；run 自寫腳本解碼：959 bytes | 保留 | |
| 狀態畫面的面板是第 0x14 張，2602 bytes，畫在 0x91C | ghidra 0x17F6C-0x17F85 fd2_render_status_screen_static_layout；data FDOTHER.DAT[5]+0x93E；run 自寫腳本解碼：2602 bytes | 保留 | |
| 肖像是 DATO.DAT 的第 0 項，整項 0x394E bytes | data DATO.DAT[0]；run 自寫腳本：長度 0x394E 的只有第 0 項，內容與原版快照的肖像緩衝區相同 | 修改 | 原寫「DATO.DAT 的一項」；補上是哪一項 |
| 上方對白位置 0x728、下方對白位置 0x9017（最右像素）；下方以鏡像版畫 | src src/include/dialog.h:210-213；ghidra 0x1657E-0x165A2 fd2_paint_portrait_to_dialog_area | 保留 | |
| 鏡像版的目的也是清零的緩衝區，列距 0x140 | repo tests/func_io/dialog_pixel_blits.md:92-107 | 修改 | 補上緩衝區與列距，原本只寫位置 |

## L9-9 1:7aeecb61402e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四格的位移是資源開頭的四個 dword，最後一格到 0x394E 結束 | data DATO.DAT[0]+0x0-0xF；run 自寫腳本解碼四格：分別在 0xE56、0x1CA4、0x2B0A、0x394E 結束；ghidra 0x16573-0x1657C fd2_paint_portrait_to_dialog_area | 保留 | |
| 複製的長度不夠時案例失敗 | repo tools/func_io/FuncIo.java:87-100；repo tools/func_io/func_io.py:694-704 | 修改 | 原寫「長度不夠或位移不對時」；位移寫成另一格的開頭時讀的仍是有提供的 byte，案例不會失敗 |

## L11-11 1:e25d08b360b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 圖涵蓋單一像素、連續段開頭與中間；死亡動畫的圖有跨列的連續段與值 0xC0 的單一像素 | ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；data FDOTHER.DAT[5]；data DATO.DAT[0]；run 自寫腳本逐 byte 解碼 18 張圖：每張都有單一像素與長度 2 以上的連續段，跨列的連續段只在死亡動畫，第 0x44～0x48 張有值為 0xC0 的單一像素 | 修改 | 新增：原本沒有寫涵蓋哪些路徑 |
| 不透明版與鏡像版寫入值為 0 的像素沒有涵蓋 | run 自寫腳本解碼：兩張面板與肖像四格都沒有值為 0 的像素；repo tools/func_io/FuncIo.java:117-144 | 修改 | 新增：寫明案例看不出的情形 |

## L13-13 1:a263f304714d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 解碼函式的原版介面是 AX 與 ESI，C 版是參數與回傳值；由三個呼叫者涵蓋 | ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；src src/gfx/blitspr.c:1076-1094 fd2_decode_dialog_pixel_byte；ghidra 0x4E87B, 0x4E8CF, 0x4E901 | 保留 | 補上位址；呼叫者只有這三個 |

## L15-15 1:f0b8e636377c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| PUSHAD／POPAD 包住本體、沒有回傳值，原版的 EAX 保留呼叫前的值 | ghidra 0x4E85E, 0x4E890 fd2_blit_sprite_with_decoded_pixels；ghidra 0x4E8B2, 0x4E8DE fd2_dialog_sprite_blit_normal；ghidra 0x4E8E4, 0x4E912 fd2_dialog_sprite_blit_mirrored | 保留 | |
| C 版結束時 EAX 留下什麼由編譯器決定，所以不比 EAX | src src/include/gfx.h:697-700,732-733；run 反組譯可攜 C 版的 FD2.EXE：三個函式結束前最後寫入 EAX 的是減到 0 的列計數，EAX 是 0；repo tools/func_io/func_io.py:624-641 | 修改 | 原寫「C 版結束時留在 EAX 的值不同」；實際的 C 版留下 0，工具呼叫前也把 EAX 設為 0，兩邊剛好相同。不比的理由是函式沒有回傳值 |

## L17-110 94:9da29eb5971c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：補拍快照、三個函式不比回傳值；22 個案例是死亡動畫 12 格、面板 2 張、肖像四格各以不透明版與鏡像版畫一次 | repo tools/func_io/func_io.py:121-255；run 自寫腳本以工具的解析器與原版快照建出 22 個案例，每個案例的圖、長度、位移、目的位置與列距都與正文相同 | 保留 | |
