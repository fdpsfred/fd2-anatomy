# 對話框與文字顯示 (dialog)

`src/dialog/dialog.c` 負責把一頁文字畫到畫面上，並處理對話框的外框、開關動畫、說話者的嘴型、是／否確認框。
文字的格式與控制碼見 [`fdtxt.md`](../resource_info/fdtxt.md)，頭像的畫格與位置見 [`dato.md`](../resource_info/dato.md)，
字模的編號與格式見 [`chinese_glyph_encoding.md`](../resource_info/chinese_glyph_encoding.md)。

## 主要函式

| 位址 | 名稱 | 用途 |
|---|---|---|
| 0x15F84 | `fd2_display_dialog_scene` | 顯示一頁文字，並執行其中的控制碼 |
| 0x165AC | `fd2_play_dialog_open_animation` | 說話者對話框的開啟動畫 |
| 0x16B43 | `fd2_close_dialog_panels_then_slide_out_to_cursor` | 說話者對話框的關閉動畫 |
| 0x168B6 | `fd2_assemble_dialog_frame_layered` | 用小圖拼出任意大小的外框 |
| 0x16559 | `fd2_paint_portrait_to_dialog_area` | 在目前的位置重畫頭像的一個畫格 |
| 0x164E8 | `fd2_portrait_blink_animation_step` | 每顯示一個字執行一次：嘴型、音效與等待 |
| 0x16C57 | `fd2_wait_for_input_dialog_with_blink` | 等待按鍵，期間頭像眨眼、提示箭頭閃動 |
| 0x16E24 | `fd2_scroll_portrait_dialog_text_up_one_line` | 對話框的文字往上捲一行 |
| 0x1956B | `fd2_dialog_open_speaker_portrait` | 開啟從畫面下方滑入的對話框 |
| 0x1974C | `fd2_slide_panel_down_step` | 滑入與滑出的一個畫格 |
| 0x196CB | `fd2_close_battle_dialog_with_slide_out` | 滑出對話框，再重畫戰場 |
| 0x2D31B | `fd2_close_intro_dialog_with_slide_out` | 滑出對話框，不重畫戰場 |
| 0x2C39B | `fd2_show_portrait_dialog_with_input` | 顯示結局動畫中的一段對話：滑入、顯示一頁、等按鍵、滑出 |
| 0x19953 | `fd2_dialog_yes_no_prompt_loop` | 是／否確認框：展開選項並等待選擇 |
| 0x197E5 | `fd2_animate_dialog_page_advance_collapse` | 收起是／否確認框 |
| 0x4EA2A | `fd2_blit_glyph_1bpp_with_outline` | 畫一個字 |
| 0x175A9 | `fd2_backup_cross_menu_area_to_buffer` | 保存十字選單下面的畫面 |
| 0x17643 | `fd2_restore_cross_menu_area_from_buffer` | 貼回十字選單下面的畫面 |

同一個檔裡的 `fd2_scroll_map_bg_down_by_rows` @ 0x24D22 捲動的是第 24 章的戰場背景，見
[`gfx.md`](gfx.md#背景與圖磚fd2_composite_battle_tile_map--0x11eee)；
`fd2_cleanup_dialog_sprite_buffer` @ 0x15E71 把先前保存的一塊畫面貼回去並釋放記憶體，戰場的動畫也使用它。

## 兩種對話框

| | 說話者對話框 | 滑入式對話框 |
|---|---|---|
| 由誰開啟 | 文字頁裡的說話者控制碼 | 呼叫者先呼叫 `fd2_dialog_open_speaker_portrait` |
| 位置 | 畫面上方或下方，由控制碼決定 | 一律在下方 |
| 開啟動畫 | 標記從說話者的位置飛到對話框，外框分五段長大 | 從畫面下方滑入 |
| 由誰關閉 | `fd2_display_dialog_scene` 自己關閉 | 呼叫者呼叫兩個滑出函式之一 |
| 用在哪裡 | 章節劇情 | 系統訊息、戰場訊息、城鎮設施、結局動畫 |

## 顯示一頁文字 `fd2_display_dialog_scene` @ 0x15F84

```c
uint32 fd2_display_dialog_scene(uint32 text_base, uint32 page_idx, uint32 render_pos, uint32 render_pitch,
                                uint32 glyph_fill_color, uint32 glyph_outline_color, uint32 glyph_bg_color,
                                uint32 line_height, uint32 blink_flag);
```

- `text_base` 是一筆 FDTXT.DAT 的內容：本章的文字 `data_fd2_current_chapter_text_ptr`，或全遊戲共用的文字
  `data_fd2_all_game_text_ptr`。`page_idx` 是頁碼。
- `render_pos` 是第一個字左上角的位址，`render_pitch` 是目的畫面一列的 bytes。目的地可以是畫面，也可以是暫存的緩衝區。
- 三個顏色依序是筆畫、陰影與背景，直接交給畫字的函式；背景是 0 時不填底色。
- `line_height` 是行距，不是字的高度。字高 16 列，一般文字的行距是 19 列；結局的角色介紹用 20 列，結局開頭的旁白用 25 列。
- `blink_flag` 不是 0 時逐字顯示，是 0 時一次畫完。
- 回傳下一個字的位址。插入共用文字時，靠它接著往下畫。

除了對話，選單、狀態畫面與清單上的文字也由它畫出。

函式逐個讀出 16-bit 的值，直到 `END`。負數是控制碼，意義見 [`fdtxt.md`](../resource_info/fdtxt.md#頁的內容)；其他值是字模編號，
畫完後往右移 16 像素。它不會自動換行，也不檢查是否超出對話框。插入共用文字（`EMBED_LAST_ACTION_TEXT`、
`EMBED_DROP_SWAP_TEXT`）時以固定的顏色與行距遞迴呼叫自己，不沿用外層的設定。

### 逐字顯示

每畫一個字，就先看鍵盤緩衝區有沒有按鍵：

- 沒有按鍵：呼叫 `fd2_portrait_blink_animation_step`。它每 2 次換一個嘴型，播放一次打字音效，再等 1 個 BIOS tick。
- 有按鍵：這次呼叫剩下的文字不再停頓，嘴也不動，直到下一次 `PAGE_BREAK` 或換人說話才恢復。

這裡只檢查有沒有按鍵，不把它讀走。所以按鍵催完文字之後，接下來的等待會馬上讀到同一個鍵而結束，
除非呼叫者先清空鍵盤緩衝區（例如出戰編成後的最後確認）。

### 換行與捲動

說話者對話框的文字區寬 208 像素，每行可放 13 個字，一共 4 行。上方對話框從第 15 欄第 9 列開始，下方對話框從第 95 欄
第 119 列開始。已經在第 4 行時換行，會先呼叫 `fd2_scroll_portrait_dialog_text_up_one_line`，把文字分六次往上搬，共 19 列；
每次之間不等待。

有幾行文字超過 13 個字：第 10 章第 4 頁有一行 15 個字，第 23 章第 12 頁有三行 14 個字（頁碼從 0 起算），會畫到文字區外，
其中畫在頭像上的部分會被蓋掉，見 [`known_bugs.md`](known_bugs.md#62-對話的一行太長超出對話框)。

是否捲動，看的是 `data_fd2_dialog_active_portrait_blit_offset` 是不是上方或下方對話框的位置，所以頭像在下方的滑入式對話框也會捲動。
搬動的範圍比文字區偏左 1 像素（0x16E7D、0x16E8B），最右一欄因此沒有搬到。大多數字的最右一欄是空白，捲動後留下看得出來的殘影的只有四處對話，
這是原版的 bug，見 [`known_bugs.md`](known_bugs.md#49-對話捲動後留下殘影)。

## 說話者對話框

讀到說話者控制碼時依序執行：

1. 已有對話框開著時，把嘴畫回閉合，等待按鍵，再關閉它。
2. 記下頭像位置，找出說話者，載入他的頭像。
3. 播放開啟動畫，畫上頭像，文字回到第一行。

以角色編號指定的說話者由 `fd2_find_char_by_id_or_template` @ 0x12C60 尋找，結果放在 `data_fd2_dialog_current_speaker_char_ptr`。
戰場與隊伍名單中都沒有這個角色時，指標是 0，函式不檢查就拿來使用（0x161A7、0x1628C），把記憶體位址 7 的內容當成頭像編號，畫面上會出現索爾轉職前的頭像。
例如隊伍中沒有凱麗時的第 14 章開場。這是原版的 bug，會遇到的對話見 [`known_bugs.md`](known_bugs.md#33-說話者不在隊伍中時頭像變成索爾)。

頁面結束時若對話框開著，同樣先等待按鍵再關閉，並把 `data_fd2_dialog_active_portrait_blit_offset` 設成 0。

### 開啟與關閉動畫

`fd2_play_dialog_open_animation` 先把游標移到說話者所在的格子，再讓一個標記（FDOTHER.DAT[5] 的第 0 張圖）從那一格沿直線飛到
對話框的左上角。每個位置停 10 毫秒，步數是游標在戰場視窗中的欄數加列數，所以說話者在視窗左上角那一格時不飛。

以角色編號指定說話者，而戰場上沒有活著的這個單位時（例如尚未上場的隊員），略過游標移動與飛行，直接在原地開啟；
關閉時也不飛回去。

外框接著分五段長大，內部依序是 4×2、8×3、12×4、16×5、19×5 格，每格 16×16 像素，前四段之後各停 10 毫秒。每一段之前都把
對話框範圍的畫面（310×86）存進一塊新配置的緩衝區，五個指標放在 `data_fd2_dialog_frame_layer_save_buffer_ptrs`。

`fd2_close_dialog_panels_then_slide_out_to_cursor` 由最後一段往前逐一貼回並釋放，畫面就恢復成開啟前的樣子，再讓標記飛回游標所在的格子。

## 滑入式對話框

`fd2_dialog_open_speaker_portrait` 配置三塊 64,000 bytes 的緩衝區：

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53C5F | `data_fd2_ui_slide_bg_snapshot_buf_ptr` | 開啟前的畫面 |
| 0x53C63 | `data_fd2_ui_slide_composed_target_buf_ptr` | 加上對話框與頭像的完成畫面 |
| 0x53C5B | `data_fd2_ui_slide_anim_accumulator_buf_ptr` | 滑動時組合每個畫格的地方 |

滑入共 6 個畫格，每格上移 13 列，最後停在第 112 列。每一格都由 `fd2_slide_panel_down_step` 從開啟前的畫面重新組合，再整張複製到
畫面；畫格之間不等待。只有對話框那一帶（第 112 列起、310×86）會滑動，城鎮設施的頭像在畫面上半部，滑入時不會畫出來。

文字的起點由呼叫者指定：頭像在下方時大多是第 95 或 99 欄，城鎮設施的頭像在上方，文字從第 12 欄開始。

兩個滑出函式的動作相同：以 5 個畫格往下滑出，貼回開啟前的畫面，釋放三塊緩衝區。戰場上用的
`fd2_close_battle_dialog_with_slide_out` 最後再重畫一次戰場。

## 外框 `fd2_assemble_dialog_frame_layered` @ 0x168B6

參數是目的地、一列的 bytes、起點的欄與列，以及內部的格數（寬、高），每格 16×16 像素，四邊的框線各厚 3 像素。
圖取自 FDOTHER.DAT[5]（`data_fd2_ui_anim_sprite_sheet_ptr`）的第 0x01～0x11 張：

| 部位 | 編號 | 大小 |
|---|---|---|
| 四個角：左上、右上、左下、右下 | 0x01、0x02、0x03、0x04 | 3×3 |
| 上邊：第一格、中間各格、最後一格 | 0x05、0x09、0x06 | 16×3 |
| 下邊：第一格、中間各格、最後一格 | 0x07、0x0C、0x08 | 16×3 |
| 左邊：第一格、中間各格、最後一格 | 0x0E、0x0A、0x10 | 3×16 |
| 右邊：第一格、中間各格、最後一格 | 0x0F、0x0B、0x11 | 3×16 |
| 內部 | 0x0D | 16×16 |

兩種對話框都是 19×5 格，加上框線共 310×86 像素。狀態畫面與結局的角色介紹也用它畫頭像的外框（5×5 格）。

## 等待按鍵 `fd2_wait_for_input_dialog_with_blink` @ 0x16C57

等待期間調色盤的循環動畫照常進行，每 2 個 BIOS tick 推進一步：

- 眨眼：以亂數決定倒數的步數（2～31），數完後閉眼一步，再重新抽一次。
- 提示箭頭：只有參數是 1 時才畫，FDOTHER.DAT[5] 的第 0x12 與 0x13 張每 3 步交替。按鍵後以外框的底圖蓋掉。
  `PAGE_BREAK` 與部分城鎮選單傳 1；換人說話與頁面結束傳 0，不畫箭頭。

箭頭畫在文字區第 4 行的位置。`data_fd2_battle_tile_map_ptr` 不是 0 時離文字區左緣 96 像素，是 0（城鎮）時離 48 像素。

等到按鍵後以 INT 16h 讀出，回傳掃描碼。數字鍵盤的 Enter、Insert 與 Delete 會先換碼，見 [`input.md`](input.md#掃描碼)。

這個函式沒有處理 tick 計數變小的情形（0x16D13～0x16D18）：計數由正轉負或午夜歸零時，眨眼與箭頭會停住，按鍵仍然有效。
這是依 asm 得出的，未能以 runtime 確認，見 [`known_bugs.md`](known_bugs.md)。

## 是／否確認框

呼叫者先開啟滑入式對話框並顯示問題，再呼叫 `fd2_dialog_yes_no_prompt_loop`。它本身不顯示任何文字：

1. 把目前的畫面存進 `data_fd2_ui_slide_composed_target_buf_ptr`，游標放在「是」。
2. 兩個選項框從同一個位置（第 248 欄、第 168 列）往左右分開，共 4 個畫格，每格各移 4 像素。
3. 等待按鍵。每 2 個 BIOS tick 推進一步：選中的框在兩張圖之間交替，每 2 步換一次；說話者的頭像隨機眨眼，
   第一次從 2～31 開始倒數，之後每次從 10～39 開始。

| 按鍵 | 結果 |
|---|---|
| Enter、數字鍵盤的 Enter、Insert、空白鍵 | 回傳 1 |
| Esc、Delete | 回傳 −1 |
| 左、右 | 游標移到「是」、「否」，繼續等待 |

回傳 1 只表示按了確認，選的是「是」（0）還是「否」（1）要看 `data_fd2_ui_menu_cursor_idx` @ 0x53C57。

不論結果如何，呼叫者都接著呼叫 `fd2_animate_dialog_page_advance_collapse`：兩個框以 4 個畫格靠回中間，再從保存的畫面貼回
對話框那一帶。

兩個函式都依 `data_fd2_battle_tile_map_ptr` 決定畫法：

| 值 | 情形 | 重畫戰場 | 頭像 |
|---|---|---|---|
| 0 | 城鎮設施 | 否 | 原樣 |
| 1（`BATTLE_TILE_MAP_DIALOG_ONLY`） | 不在戰場，但對話框與戰場上的相同，例如進入戰場前的詢問 | 否 | 左右翻轉 |
| 其他 | 戰場，值是地圖的指標 | 是 | 左右翻轉 |

## 畫字 `fd2_blit_glyph_1bpp_with_outline` @ 0x4EA2A

1. 背景色不是 0 時，先把 16×16 的範圍填滿背景色。
2. 字模編號不是 0x0A 時，逐列由左到右讀出字模。每個有筆畫的像素畫上筆畫色，並在它的正下方與左下方各畫一個陰影色的像素。

編號 0x0A 是字母 A 的字模，但函式遇到它只填背景；真正的空白字是 0x00B5。陰影可能超出 16×16 的範圍 1 像素。函式不檢查字模編號。

七個參數先存進 `data_fd2_graphics_glyph_blit_state` @ 0x627A3 再讀出來用，只有背景色存入後不再讀取。這個結構的列距欄位（+0）另外由
`fd2_blit_sprite_with_stride_setup` 寫入、`fd2_blit_sprite_with_stride_loop` 讀取，其餘欄位只有這個函式使用。

## 十字選單的底圖

`fd2_open_cross_menu_with_slide` 開啟十字選單時，先畫好戰場，再呼叫 `fd2_backup_cross_menu_area_to_buffer`，把工作區中以游標為中心的
3×3 格（72×72 像素，5,184 bytes）存進新配置的緩衝區。選單的四個圖示滑開與收合時，每個畫格都先以
`fd2_restore_cross_menu_area_from_buffer` 貼回底圖，再畫圖示。

緩衝區在選單關閉後仍然保留，下一次開啟選單時才釋放並重新配置。

## 全域變數

| 位址 | 名稱 | 內容 |
|---|---|---|
| 0x53C67 | `data_fd2_dialog_active_portrait_blit_offset` | 目前頭像在畫面上的位置，各種值見 [`dato.md`](../resource_info/dato.md#顯示位置)；說話者對話框關閉後是 0，其他頭像用完後仍留著原值 |
| 0x53A85 | `data_fd2_portrait_sprite_buf_ptr` | 目前載入的頭像 |
| 0x53C1B | `data_fd2_dialog_current_speaker_char_ptr` | 以角色編號找到的說話者 |
| 0x53A79 | `data_fd2_current_chapter_text_ptr` | 本章的文字 |
| 0x53A7D | `data_fd2_all_game_text_ptr` | 全遊戲共用的文字 |
| 0x53A75 | `data_fd2_chinese_font_sheet` | 中文字模 |
| 0x53A81 | `data_fd2_ui_anim_sprite_sheet_ptr` | 外框、提示箭頭與其他介面圖 |
| 0x53A89 | `data_fd2_menu_dialog_box_sprite_sheet_ptr` | 是／否選項框與十字選單的圖 |
| 0x53AD9 | `data_fd2_dialog_last_action_text_id_param` | `EMBED_LAST_ACTION_TEXT` 插入的頁碼，顯示訊息前寫入，是人名、道具、法術或職業的名稱頁 |
| 0x53ADD | `data_fd2_dialog_drop_swap_text_id_param` | `EMBED_DROP_SWAP_TEXT` 插入的頁碼，是撿取道具時換下的那一件的名稱頁 |
| 0x53AE1 | `data_fd2_dialog_last_action_value_param` | `EMBED_NUMBER` 顯示的數值 |
| 0x53A18 | `data_fd2_dialog_frame_layer_save_buffer_ptrs` | 說話者對話框五段外框底下的畫面 |
| 0x53A71 | `data_fd2_cross_menu_area_backup_buffer` | 十字選單的底圖 |
| 0x53A10 | `data_fd2_dialog_portrait_blink_frame_idx` | 嘴型的順序 0～3，依序顯示畫格 0、1、2、1；換對話時不重設 |
| 0x53A14 | `data_fd2_dialog_portrait_blink_subtick_counter` | 距離上次換嘴型的次數；換對話時不重設 |
| 0x53C13 | `data_fd2_dialog_blink_phase_oscillator` | 是／否確認框與十字選單中，選中的圖閃動的步數 |
| 0x53C17 | `data_fd2_dialog_blink_phase_oscillator_tick_latch` | 上一步的 BIOS tick |
