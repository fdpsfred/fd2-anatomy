# tests/timing/dialog_scene.md

判斷者：agent
commit：046482f21

## L3-12 7:40cc1525d4b6

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照直接呼叫 dialog.c 的兩個函式，十二次與五次 | repo tests/timing/dialog_scene.md；src src/dialog/dialog.c:95-101 fd2_display_dialog_scene；src src/dialog/dialog.c:366 fd2_play_dialog_open_animation | 修改 | 原是十一次與三次；補上 −0x14 與依肖像位置選列的呼叫 |
| 第 1、0x257、0x258 頁的內容與引數；兩種列距 | data FDTXT.DAT[0]；ghidra 0x1B578-0x1B5E5 fd2_render_party_status_overview_content；src src/gfx/rndstat.c:232-234 fd2_render_full_char_stat_panel；src src/ui_menu/status.c:463,486-487 fd2_open_party_status_overview_screen | 修改 | 補上行高與眨眼旗標，並說明兩種列距部隊總覽都會用；原句可讀成只有失敗條件才用 0x1C8 |
| 四個訊息頁涵蓋的運算碼；內嵌第 0 頁與一位數字 | ghidra 0x16050-0x1613E fd2_display_dialog_scene；run 以 x86 模擬器從原版 CH02 待命快照執行規格的 14 個呼叫並列出每個運算碼：四頁走到 −2～−6，內嵌頁碼與數字都是 0 | 修改 | 補上內嵌的內容 |
| 前兩頁不眨眼、後兩頁眨眼，遊戲中都眨眼 | src src/ui_menu/menufld.c:129-131,165-167；src src/ui_menu/shop.c:366-376；ghidra 0x1E572-0x1E5A3 fd2_roll_stat_gain_and_show_message；ghidra 0x16137, 0x1649C fd2_display_dialog_scene | 修改 | 新增；前兩頁的旗標與遊戲不同，要寫明用意 |
| 劇情第 1～4 頁的引數，走到的運算碼，展開動畫 28 次 | ghidra 0x32D9C-0x32DBB, 0x32E05-0x32E24, 0x32E6E-0x32E87 fd2_chapter_02_init；ghidra 0x34472-0x34491 fd2_chapter_event_handler_06__ch2_reinforcement；run 模擬 14 個呼叫：四頁各開 3、6、10、9 次對話框，運算碼只有 −0x11、−0x12、−0x13 | 修改 | 原寫四種開對話框的運算碼（−0x11～−0x14）都走到，但 −0x14 沒有執行過 |
| 第 4 頁有三個說話者不在快照中，不影響路徑 | data FDTXT.DAT[2]；ghidra 0x163A1-0x163B7, 0x161CA-0x161D7 fd2_display_dialog_scene；run 讀快照：單位只有 0～0x14 號，而且原版與重建版的模擬，兩個函式每次呼叫的指紋輸入都相同 | 修改 | 新增 |
| 直接呼叫展開動畫五次的意義：0 的三次依序是列位置維持 0、改成第 2 列、改成第 0x70 列 | ghidra 0x165B9-0x165BE, 0x166A1-0x166CB fd2_play_dialog_open_animation；src src/dialog/dialog.c:399-402 fd2_play_dialog_open_animation；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：第三次時肖像位置是 0，後兩次走到 0x166AD 與 0x166C3，全部返回 | 修改 | 原來只有三次，兩條依肖像位置選列的路徑沒有走到 |
| 序章文字第 32 筆第 3 頁走到 −0x14 兩次，說話者是第 0、1 號單位 | ghidra 0x163E3-0x1645A fd2_display_dialog_scene；data FDTXT.DAT[32]；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：這一次呼叫 `fd2_play_dialog_open_animation` 2 次，0x163E8-0x1645A 全部走到 | 修改 | 新增 |

## L14-19 5:75fc11b504e0

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有走到說話者找不到的路徑 | ghidra 0x1619A, 0x16284 fd2_display_dialog_scene；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：這兩條指令沒有執行到 | 修改 | −0x14 與依肖像位置選列的路徑已由新增的呼叫走到，從清單刪去 |
| 沒有走到清掉眨眼旗標 | ghidra 0x1612A, 0x1648F fd2_display_dialog_scene；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：這兩條沒有執行到 | 保留 |  |
| 沒有走到還沒有開著的對話框時的 −0x11、運算元 0x27 的 −0x11、飛行步數 0 | ghidra 0x1614E, 0x161A5 fd2_display_dialog_scene；ghidra 0x16610 fd2_play_dialog_open_animation；src src/include/dialog.h:218；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：這三個跳躍都沒有成立過 | 修改 | 新增；原來的清單漏列這三條路徑 |

## L21-26 4:e53ef295af06

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐字迴圈的等待：不眨眼時沒有，眨眼時每字 1 個 tick，從當時起算 | ghidra 0x16486-0x164A7 fd2_display_dialog_scene；ghidra 0x1654E-0x16550 fd2_portrait_blink_animation_step；ghidra 0x17AB7-0x17ADD fd2_wait_n_bios_ticks | 修改 | 原寫「字與字之間沒有等待」，只在不眨眼時成立；劇情對話都眨眼，每個字之後等 1 個 tick |
| 等按鍵只在換頁與關閉對話框之前 | ghidra 0x16034, 0x1615C, 0x16246, 0x1637F, 0x163FB, 0x164BF fd2_display_dialog_scene | 修改 | 原寫只在換頁時等鍵；換說話者與文字結束時也會等 |
| 飛行動畫與五段展開的 `delay(10)` | ghidra 0x16649-0x16671, 0x16736, 0x1677C, 0x167C2, 0x16808 fd2_play_dialog_open_animation；run 讀快照：介面精靈表第 0 張是 24×24 | 修改 | 原寫飛的是「肖像框」，實際是介面精靈表第 0 張的小標記；補上其餘三處等待的位址 |
| 照常執行並計入的函式 | ghidra 0x168F5-0x16B41 fd2_assemble_dialog_frame_layered；run 模擬 14 個呼叫：列出的函式都執行到，另有它們呼叫的 `memmove`、`memset`、`fd2_check_char_is_dead` 等 | 修改 | 補上「以及它們呼叫的函式」 |

## L28-41 13:31ce067f88ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待函式 | ghidra 0x3DCFB-0x3DD02；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks；ghidra 0x12F5A, 0x13123, 0x1326C, 0x133C4；repo tools/timing/spec.md | 修改 | 補上 `fd2_wait_one_bios_tick` 不會被呼叫：只有四個行走函式呼叫它 |
| `malloc`：五塊 0x682C byte，heap 不夠時用 INT 31h，只在關閉時讀回 | ghidra 0x166CF-0x166E7 fd2_play_dialog_open_animation；ghidra 0x3D57E, 0x3D465；ghidra 0x16B5F-0x16B95 fd2_close_dialog_panels_then_slide_out_to_cursor | 修改 | 呼叫的位址原寫 0x166CF，那是推入大小的指令，呼叫在 0x166D4 |
| `free` 不會被呼叫到 | ghidra 0x15E94 fd2_cleanup_dialog_sprite_buffer；run 模擬 14 個呼叫：`free` 沒有被呼叫 | 修改 | 補上這一點 |
| `fd2_load_dat_resource` 的四個呼叫與用途 | ghidra 0x161BD, 0x162A2, 0x163CF, 0x1644B, 0x161E9, 0x162CE fd2_display_dialog_scene；ghidra 0x111E1, 0x1122D fd2_load_dat_resource | 保留 | |
| 等鍵函式的回傳值不用 | ghidra 0x16034-0x1603C, 0x1615C-0x16164 fd2_display_dialog_scene | 保留 | |
| 沒有按鍵時回傳 0 | ghidra 0x16121-0x16132, 0x16486-0x16497 fd2_display_dialog_scene；ghidra 0x1062D-0x1064C fd2_check_keyboard_buffer_nonempty | 保留 | |
| 移動游標的函式；游標留在第 11 欄第 1 列 | ghidra 0x165D6, 0x16604 fd2_play_dialog_open_animation；ghidra 0x12D09-0x12D79 fd2_pan_cursor_to_tile_animated；run 讀原版與重建版的 CH02 待命快照：游標的畫面欄 11、列 1 | 修改 | 原寫「把視窗捲到說話者」，移動的是游標，視窗只在必要時跟著捲 |
| 關閉動畫與重畫肖像的函式 | ghidra 0x16B5F-0x16C52 fd2_close_dialog_panels_then_slide_out_to_cursor；ghidra 0x16563-0x165AB fd2_paint_portrait_to_dialog_area | 修改 | 原寫「計數由它們自己的單位負責」，但沒有任何規格追蹤這兩個函式 |
| 畫精靈的三個函式 | ghidra 0x16662-0x1668E fd2_play_dialog_open_animation；ghidra 0x15ED4-0x15EFF fd2_blit_indexed_sprite_with_alloc；ghidra 0x15E88-0x15E94 fd2_cleanup_dialog_sprite_buffer | 修改 | 原寫「只寫像素」，後兩個還會配置、還原與釋放備份 |
| 兩個手寫組語函式照常執行 | ghidra 0x16119, 0x16477 fd2_display_dialog_scene；ghidra 0x16712 fd2_play_dialog_open_animation；repo tests/timing/_index.md | 保留 | |
| 清鍵盤緩衝區與播放音效 | ghidra 0x16679, 0x1684E fd2_play_dialog_open_animation；ghidra 0x16546 fd2_portrait_blink_animation_step；ghidra 0x4E031-0x4E03A fd2_clear_keyboard_buffer；ghidra 0x25AFD-0x25B38 fd2_play_sfx_with_handle | 修改 | 改寫成它們做什麼，刪去「屬於別的單位」 |
| 套用的三筆紀錄 | repo tests/timing/shared_epilogue.tsv:8；repo tests/timing/register_move.tsv:2-3；ghidra 0x164E3, 0x1635C fd2_display_dialog_scene；ghidra 0x16900 fd2_assemble_dialog_frame_layered | 保留 | |

## L43-46 4:15ee4ad02828

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `fd2_display_dialog_scene` 的指紋與理由 | ghidra 0x1630D-0x1631C, 0x16132, 0x16497, 0x16322, 0x15FCD fd2_display_dialog_scene；ghidra 0x164F2-0x1652A fd2_portrait_blink_animation_step；run 讀兩邊的快照並模擬：文字的位址不同，肖像位置、內嵌的頁碼與數字、眨眼計數都是 0，14 次呼叫的指紋輸入兩邊相同 | 修改 | 補上不在指紋內、但也決定路徑的全域，以及為什麼兩邊相同 |
| `fd2_play_dialog_open_animation` 的指紋與理由 | ghidra 0x165B9, 0x165CE-0x165D6, 0x165F2, 0x16600, 0x16604, 0x166A1-0x166C3 fd2_play_dialog_open_animation | 保留 | 補上傳參數的位址 |
| 初值之後只隨相同的驅動呼叫與 `set` 改變 | repo tests/timing/dialog_scene.md；repo tools/timing/spec.md | 修改 | 規格新增兩個寫入肖像位置的 `set` |

## L48-92 45:67c072b6ac9f

commit：61a35d758

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、兩個 `dat`、17 個驅動呼叫與兩個 `set` | repo tools/timing/spec.md；data DATO.DAT[0]；data FDTXT.DAT[32]；run 以自寫的 Unicorn 腳本從原版 CH02 待命快照執行規格的 17 個驅動呼叫：全部返回，同一個指紋的每次呼叫計數都相同 | 修改 | 加上序章文字與肖像位置的呼叫 |
| `marker`、`stub` 與效果、`track` 的指紋項、`epilogue`、`allocation` | repo tools/timing/spec.md；repo tools/timing/exceptions.md | 保留 | 與正文的兩張表逐項相同 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不執行的函式的計數由它們自己的單位負責 | repo tests/timing/_index.md | 刪除 | 原在不執行的函式表；沒有規格追蹤 `fd2_close_dialog_panels_then_slide_out_to_cursor` 與 `fd2_paint_portrait_to_dialog_area` |
| 沒有走到 −0x14 的說明 | ghidra 0x163E3-0x1645A fd2_display_dialog_scene | 刪除 | 規格已走到這個運算碼 |
