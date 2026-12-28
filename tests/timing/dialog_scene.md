# 文字頁直譯與對話框展開的逐次呼叫計數

從 CH02 待命計時快照直接呼叫 `src/dialog/dialog.c` 的兩個函式。

`fd2_display_dialog_scene` 十二次：

- 共用文字（`data_fd2_all_game_text_ptr`）畫進測試緩衝區 3。第 1 頁是人名（行高 0、不眨眼），第 0x257 與 0x258 頁是 CH02 的勝利與失敗條件（行高 0x13、不眨眼），用的是狀態畫面與部隊總覽的顏色與行高；部隊總覽滑入時以列距 0x140、停留時以列距 0x1C8 畫這兩頁，這裡各用一種。
- 共用文字的第 0x1A9、0x1AA、0x1B7、0x1EA 頁是訊息頁，涵蓋內嵌文字頁（運算碼 −4、−5，遞迴呼叫自己）、內嵌數字（−6，`sprintf` 後逐位畫）、換行（−2）與換頁（−3）。前兩頁不眨眼、後兩頁眨眼；遊戲顯示這些頁時都眨眼，不眨眼的兩頁讓逐字與逐位迴圈也走到不呼叫眨眼的路徑（0x16137、0x1649C）。內嵌的頁碼與數字取快照中的全域，都是 0，所以內嵌的是第 0 頁（36 個字模）與一位數字。
- 本章劇情文字（`data_fd2_current_chapter_text_ptr`）第 1～4 頁，照 CH02 開場與增援事件的引數（畫面、0xCD、0x4C、0x4A、行高 0x13、眨眼旗標 1）：走到三種開對話框的運算碼（−0x11～−0x13）、換行、換頁與捲動一行，其間呼叫 `fd2_play_dialog_open_animation` 28 次。第 4 頁有三個說話者是第 0x15～0x17 號單位，要到增援事件才出場，快照中沒有；函式照樣從單位陣列之後的記憶體取座標與肖像編號，但它們只傳給不執行的函式，不影響路徑。
- 序章文字（FDTXT.DAT 第 32 筆，以 `dat` 讀進測試緩衝區 2）第 3 頁，引數與本章劇情文字相同：走到以單位編號開下方對話框的運算碼 −0x14（0x163E8-0x1645A）兩次，說話者是第 0、1 號單位。

`fd2_play_dialog_open_animation(3, 3, row)` 另外直接呼叫五次：上方（2）、下方（0x70），以及三次 0（不移動游標，也沒有飛行動畫）。0 的三次之中，第一次沒有開著的對話框，肖像位置是 0，列位置維持 0；後兩次之前以 `set` 把肖像位置寫成上方（0x728）與下方（0x9017），列位置依序改成第 2 列與第 0x70 列（0x166AD、0x166C3）。

這份規格沒有走到的情形：

- 說話者找不到時列位置取 0（0x1619A、0x16284）。
- 還沒有開著的對話框時遇到運算碼 −0x11（0x1614E 跳走），以及 −0x11 的運算元是肖像編號 0x27（`PORTRAIT_HERO_BADGE_GIVER`，0x161A5 跳走）。
- 游標在視窗左上角，飛行動畫的步數是 0（0x16610 跳走）。
- 有按鍵時清掉眨眼旗標（0x1612A、0x1648F）：替身固定回報沒有按鍵。

時序敏感的是下面兩段：

- 逐字繪製的迴圈（0x1630D 起）。眨眼旗標是 0 時，字與字之間沒有任何等待；是 1 時，每個字畫完之後由 `fd2_portrait_blink_animation_step` 等 1 個 tick（0x16550），而且從呼叫當時的 tick 起算（0x17AB7），所以畫字花的時間會加進每個字的間隔。等按鍵只在換頁與關閉對話框之前。
- `fd2_play_dialog_open_animation` 的兩段動畫：介面精靈表第 0 張的標記從游標格飛到對話框位置，每一步等 `delay(10)`（0x1666F）；框的 5 段展開之間各等 `delay(10)`（0x16736、0x1677C、0x167C2、0x16808）。

`fd2_assemble_dialog_frame_layered` 自己的指令（算每個框精靈的位址）照常執行並計入，`fd2_dialog_sprite_blit_normal`／`_mirrored`（畫肖像）、`fd2_find_char_by_id_or_template`、`fd2_scroll_portrait_dialog_text_up_one_line`、`fd2_portrait_blink_animation_step`、`sprintf` 與 `strlen`，以及它們呼叫的函式也照常執行並計入。

| 不執行的函式 | 效果 | 理由 |
| --- | --- | --- |
| `delay`、`fd2_wait_n_bios_ticks`、`fd2_wait_one_bios_tick`（`marker`） | 無 | 等待函式；模擬器中 BIOS tick 不會動，`delay` 用的 INT 21h（0x3DCFD）不能執行。`fd2_wait_one_bios_tick` 在這條路徑上不會被呼叫 |
| `malloc` | 回傳測試緩衝區 0 | 0x166D4 配置 5 個 0x682C byte 的畫面備份；快照的 heap 不夠時 CRT 以 INT 31h 要記憶體（0x3D465）。備份只在關閉對話框時讀回，而關閉的函式不執行（見下），5 個指到同一塊不影響路徑 |
| `free` | 無 | 與上一列成對；呼叫它的函式都不執行，所以不會被呼叫到 |
| `fd2_load_dat_resource` | 回傳測試緩衝區 1（DATO.DAT 第 0 筆肖像資源） | 0x161BD、0x162A2、0x163CF、0x1644B 讀 DATO.DAT 的肖像，要做檔案 I/O（INT 21h）。回傳的是載入好的資源位址；每個說話者都得到同一張真實的肖像，函式只取它的第 1 個 byte 當位移（0x161E9、0x162CE）後交給繪製函式 |
| `fd2_wait_for_input_dialog_with_blink` | 無 | 等到有鍵才返回；本函式不用它的回傳值（0x16034、0x1615C 等） |
| `fd2_check_keyboard_buffer_nonempty` | 回傳 0 | 0x16121、0x16486：沒有按鍵時逐字眨眼照常進行（旗標不被清掉），是玩家不按鍵時的值 |
| `fd2_pan_cursor_to_tile_animated` | 無 | 0x165D6 把游標移到說話者的格子，視窗跟著捲動，每一步重畫戰場；不執行時游標留在快照的位置（第 11 欄第 1 列），飛行動畫的步數（0x16604 游標欄加列）因此固定，兩邊相同（指紋含游標位置） |
| `fd2_close_dialog_panels_then_slide_out_to_cursor`、`fd2_paint_portrait_to_dialog_area` | 無 | 關閉動畫與重畫肖像；沒有用到回傳值，也不改變本函式之後讀的狀態 |
| `fd2_blit_sheet_sprite_at_offset`、`fd2_blit_indexed_sprite_with_alloc`（回傳測試緩衝區 0）、`fd2_cleanup_dialog_sprite_buffer` | 無 | 畫精靈、備份並還原它蓋住的畫面；不設成不執行會把它們的指令算進被追蹤的函式。備份的位址在 0x16688 交給 `fd2_cleanup_dialog_sprite_buffer`，不影響路徑。手寫組語函式 `fd2_blit_glyph_1bpp_with_outline`、`fd2_save_screen_block_to_buffer` 照常執行（組語版的指令數等於原版），計入被追蹤的函式 |
| `fd2_clear_keyboard_buffer`、`fd2_play_sfx_with_handle` | 無 | 清空鍵盤緩衝區（0x16679、0x1684E）與播放逐字音效（0x16546，進入 AIL）；不影響本函式的路徑 |

套用的紀錄：`fd2_display_dialog_scene` 的共用結尾（0x164E3）與暫存器搬移（0x1635C，每次換行）、`fd2_assemble_dialog_frame_layered` 的暫存器搬移（0x16900，每畫一個框一次）。

| 函式 | 指紋 | 理由 |
| --- | --- | --- |
| `fd2_display_dialog_scene(text_base, page_idx, render_pos, render_pitch, …, line_height, blink_flag)` | 第幾個驅動呼叫、頁碼、列距、行高、眨眼旗標、驅動呼叫內第幾次呼叫 | 走的路徑由文字頁的內容決定（0x1630D 逐個運算碼分派），內容由「哪一份文字、第幾頁」決定：文字的位址在兩邊不同，所以以驅動呼叫的序號代表；遞迴的內嵌頁以序號區分。列距與行高只進入位置計算，眨眼旗標決定是否呼叫眨眼（0x16132、0x16497）。路徑還取決於肖像位置（0x16322、0x15FCD）、內嵌的頁碼與數字、眨眼的計數，它們的初值在兩邊的快照都是 0，之後只隨相同的驅動呼叫與 `set` 改變 |
| `fd2_play_dialog_open_animation(pos_x, pos_y, dst_origin)` | 第 3 個參數、游標的畫面欄與列、肖像位置 `data_fd2_dialog_active_portrait_blit_offset` | 0x165B9 以第 3 個參數分兩條路；飛行動畫的步數是游標欄加列（0x16604）；第 3 個參數是 0 時依肖像位置選列（0x166A1-0x166C3）。前兩個參數只傳給不執行的捲動函式（0x165CE、0x165D2） |

```timing
snapshots idle 2
dat fd2_game_files/DATO.DAT 0 buf1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 1 buf3 0x140 0xCD 0x4C 0 0 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x257 buf3 0x140 0xCD 0x4C 0 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x258 buf3 0x1C8 0xCD 0x4C 0 0x13 0
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 1 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 2 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 3 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_current_chapter_text_ptr 4 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1a9 buf3 0x140 0xCD 0x4C 0x4A 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1aa buf3 0x140 0xCD 0x4C 0x4A 0x13 0
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1b7 buf3 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_display_dialog_scene *data_fd2_all_game_text_ptr 0x1ea buf3 0x140 0xCD 0x4C 0x4A 0x13 1
call fd2_play_dialog_open_animation 3 3 2
call fd2_play_dialog_open_animation 3 3 0x70
call fd2_play_dialog_open_animation 3 3 0
dat fd2_game_files/FDTXT.DAT 32 buf2
call fd2_display_dialog_scene buf2 3 0xA0000 0x140 0xCD 0x4C 0x4A 0x13 1
set data_fd2_dialog_active_portrait_blit_offset 0x28 0x07 0x00 0x00
call fd2_play_dialog_open_animation 3 3 0
set data_fd2_dialog_active_portrait_blit_offset 0x17 0x90 0x00 0x00
call fd2_play_dialog_open_animation 3 3 0
marker delay
marker fd2_wait_n_bios_ticks
marker fd2_wait_one_bios_tick
stub malloc eax=buf0
stub free
stub fd2_load_dat_resource eax=buf1
stub fd2_wait_for_input_dialog_with_blink
stub fd2_pan_cursor_to_tile_animated
stub fd2_close_dialog_panels_then_slide_out_to_cursor
stub fd2_blit_sheet_sprite_at_offset
stub fd2_blit_indexed_sprite_with_alloc eax=buf0
stub fd2_cleanup_dialog_sprite_buffer
stub fd2_check_keyboard_buffer_nonempty eax=0
stub fd2_clear_keyboard_buffer
stub fd2_paint_portrait_to_dialog_area
stub fd2_play_sfx_with_handle
track fd2_display_dialog_scene drv arg1:v arg3:v arg7:v arg8:v seq
track fd2_play_dialog_open_animation arg2:v mem:data_fd2_battle_cursor_screen_x+0:4 mem:data_fd2_battle_cursor_screen_y+0:4 mem:data_fd2_dialog_active_portrait_blit_offset+0:4
epilogue fd2_display_dialog_scene
allocation fd2_display_dialog_scene
allocation fd2_assemble_dialog_frame_layered
```
