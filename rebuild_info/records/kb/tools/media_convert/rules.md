# tools/media_convert/rules.md

判斷者：agent
commit：ba4f583b5

## L3-3 1:011353647980

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 位址是 FD2.LE 的位址 | ghidra 0x4EA2A fd2_blit_glyph_1bpp_with_outline；ghidra 0x25977 fd2_set_bgm_track_with_fade | 保留 | |

## L9-14 5:420f57887e48

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種編碼的內容在 codecs.md，檔頭沒有記載編碼，由繪圖函式決定 | repo resource_info/codecs.md；ghidra 0x4E63D fd2_rle_blit_sprite；ghidra 0x4E9BB fd2_blit_sprite_raw_with_header | 保留 | |
| 工具取剛好在資料結尾畫完的編碼，順序是 RLE、dialog-pixel、raw；RLE 每一列要結束在指令邊界 | repo tools/media_convert/pictures.py:27；repo tools/media_convert/pictures.py:63 | 保留 | |
| 每一張圖都至少符合一種編碼；RLE 與 raw 都符合的只有列出的 8 格；dialog-pixel 與 raw 都符合時像素相同 | run 以自寫腳本解全部圖像資源檔的每一張圖，沒有一張解不開，RLE 與 raw 都符合的就是這 8 格，dialog-pixel 與 raw 都符合的 45 張解出的像素全部相同；data FDOTHER.DAT[0x05]；data FDOTHER.DAT[0x0E] | 保留 | |
| 那 8 格由 fd2_blit_indexed_sprite_rle 畫 | src src/gfx/rndstat.c:563 fd2_render_decimal_number_to_buffer；src src/anim/aniui.c:559 fd2_animate_shop_transaction_feedback | 保留 | |
| 遊戲不會畫出來的圖例如 0x05 的 0x3A、0x06 的 0x7D、0x62，編碼與透明是推論 | run python tools/rsrc_unresolved/verify_dead.py，第 0x60、0x61、0x62 條都沒有程式載入；ghidra 0x21BD0 fd2_animate_radial_scatter_rising_sprites；infer 沒有會執行到的繪圖函式可以決定編碼，只能依資料是否剛好用完判斷 | 修改 | 原來寫「沒有任何程式畫的圖」。第 0x06 條的圖另有 0x21BD0 這個沒有呼叫者的函式能畫，圖號由參數給，不能說沒有任何程式，所以改成遊戲不會畫出來 |
| 第 0x60、0x61 條看來由沒有呼叫者的 fd2_render_password_screen 使用 | ghidra 0x34010 fd2_render_password_screen；ghidra 0x3415E fd2_blit_24x24_sheet_tile_at_pos；run 以 convert.py 轉出第 0x60 條，第 0x40～0x49 個圖塊是數字 0～9，轉出的第 0x61 條，是 320×200、有號碼欄的底圖；infer 沒有呼叫者傳入資源，只能由圖號與底圖大小對應 | 修改 | 原來直接寫「有畫它們的程式」。這個函式沒有呼叫者，圖與底圖都是參數，無法證明就是這兩條，改寫成有依據的推論 |

## L16-22 6:96d863a88104

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各檔資料開頭是寬高、anim_frame 加寬高，或沒有寬高的 24×24 RLE | run 以自寫腳本依這張表解全部圖像資源檔，每一張都剛好用完資料；src src/include/anim.h:95 anim_frame；ghidra 0x4DEDA fd2_tile_blit_24x24_passthrough | 保留 | |
| draw_x、draw_y 在單張 PNG 看不到，合成一張時才用 | repo tools/media_convert/pictures.py:81；repo tools/media_convert/pictures.py:101 | 保留 | |

## L26-27 2:385a136a7daf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| RLE 跳過的像素與間隔填色的空隙是透明 | ghidra 0x4E63D fd2_rle_blit_sprite；repo tools/media_convert/pictures.py:55 | 保留 | |
| dialog-pixel 與 raw 值 0 透明；以不透明方式畫的圖都沒有值 0 的像素 | ghidra 0x4E9BB fd2_blit_sprite_raw_with_header；ghidra 0x4E8B0 fd2_dialog_sprite_blit_normal；run 以自寫腳本找出全部含值 0 像素的 raw 與 dialog-pixel 圖，再與不透明繪圖函式的每一個呼叫處所畫的圖比對，沒有交集 | 保留 | |

## L31-31 1:957d3e772c3f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本體蓋過陰影，陰影到左邊一欄與下面一列，輸出 17×17，背景透明 | ghidra 0x4EA2A fd2_blit_glyph_1bpp_with_outline；repo tools/media_convert/pictures.py:127；repo program_info/dialog.md | 修改 | 畫字步驟的連結原來指向 resource_info/fdother.md，改指向說明這個函式的正本 program_info/dialog.md |
| 遊戲遇到第 0x0A 字只填背景，工具仍照字模畫 | ghidra 0x4EA9B fd2_blit_glyph_1bpp_with_outline；run 以自寫腳本查第 0x04 條第 0x0A 字的 32 byte，不是全 0；data FDOTHER.DAT[0x04] | 修改 | 新增；工具在這個字與遊戲畫面不同，原來沒有說明 |
| 顏色是 0xCD 與 0x4C | src src/include/dialog.h:187 DIALOG_TEXT_FILL_COLOR；src src/include/dialog.h:185 DIALOG_TEXT_SHADOW_COLOR | 保留 | |

## L35-46 11:6a08522a5022

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每色 3 byte、0～63；v×4＋v÷16 是工具的選擇，63 成為 255 | run 以自寫腳本查各調色盤條目，都是 768 byte、最大值 63；repo tools/decoders/rle_decoder.py:193 | 保留 | |
| 其餘的圖用 0x00，開新遊戲與讀檔時載入 | src src/life/main.c:239；src src/life/main.c:262；src src/life/main.c:419 | 保留 | |
| 0x07 用 0x08；0x45～0x49 用 0x65；0x4A、0x4B 用 0x4C；0x64 用 0x63 | ghidra 0x1F894 fd2_title_attract_and_main_menu；src src/anim/aniend.c:238 fd2_title_attract_and_main_menu；src src/anim/aniend.c:127 fd2_title_attract_and_main_menu；src src/anim/aniend.c:193 fd2_title_attract_and_main_menu；src src/anim/aniend.c:190 fd2_title_attract_and_main_menu | 保留 | |
| 0x3A 用 0x39 | src src/anim/aniend.c:643 fd2_play_game_ending_cinematic；src src/anim/aniend.c:645 fd2_play_game_ending_cinematic | 保留 | |
| TITLE.DAT 沒有程式用，內容與第 0x07 條相同，用 0x08 是推論 | run 比對 TITLE.DAT 與 FDOTHER.DAT 第 0x07 條，逐 byte 相同；run 在 FD2.EXE 搜尋檔名字串，有十個 .DAT 檔名，沒有 TITLE.DAT；infer 內容相同，所以用同一個調色盤 | 保留 | |
| 0x60、0x61、0x62 沒有程式載入，用 0x00 是推論；0x61 用到的顏色在 0x00、0x63、0x66 相同 | run python tools/rsrc_unresolved/verify_dead.py，三條都沒有程式載入；run 以 convert.py 轉出這三條的圖，顏色合理；run 以自寫腳本比對，第 0x61 條用到的 18 種顏色在 0x00、0x63、0x66 相同，在 0x08、0x39、0x4C、0x65 不同；infer 沒有程式指定調色盤，只能由圖的顏色判斷 | 保留 | |

## L48-49 2:b068ce6feaf0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地圖上的 0xE0～0xEF 循環變色，PNG 用原本的顏色 | ghidra 0x4DFCC fd2_update_palette_cycle_anim；src src/include/gfx.h:258 PALETTE_CYCLE_FIRST_INDEX | 保留 | |
| 第 0x66 條是閃光用的調色盤，可用 --palette 0x66 指定 | src src/anim/aniend.c:202 fd2_title_attract_and_main_menu；run python tools/media_convert/convert.py FDOTHER.DAT 0x45 --palette 0x66，成功輸出 PNG | 保留 | |

## L53-58 6:509369f2de9f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依編號由左到右、由上到下，每格一樣大；anim_frame 的圖依 draw_x、draw_y 放，其他靠左上角 | repo tools/media_convert/pictures.py:101；repo tools/media_convert/pictures.py:81 | 保留 | |
| FDSHAP 相接，其他間隔 4 點且透明 | repo tools/media_convert/convert.py:164；run 以 convert.py 把第 0x60 條的圖塊合成一張，圖與圖之間隔 4 點 | 保留 | |
| --over 畫在同一條目的底圖上；--backdrop 填透明處並加 4 點寬的邊；只能合成調色盤相同的圖 | repo tools/media_convert/convert.py:164；repo tools/media_convert/pictures.py:87；repo tools/media_convert/pictures.py:117；run python tools/media_convert/convert.py FDOTHER.DAT 0x62 --backdrop 8，透明處與四周都填成同一色 | 保留 | |

## L62-64 2:035260d70c3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引色，256 色全部寫入；透明像素用沒有用到的最小編號；影像資料不壓縮 | repo tools/media_convert/png.py:10；repo tools/media_convert/png.py:23 | 保留 | |
| FLAME.ICO 用自己的 16 色與遮罩 | repo tools/media_convert/pictures.py:141；run 以自寫腳本解 FLAME.ICO，得到 16 色的圖與遮罩 | 保留 | |

## L68-78 8:aa926444a1d0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| LLLLLL 子封存檔除 0x07、0x0C、0x3F 是圖集外都是音效庫，取樣是相鄰 offset 之間的 byte | run 以自寫腳本列出 FDOTHER.DAT 的 LLLLLL 子封存檔並逐一解析，只有這三條解得成圖；src src/audio/audio.c:238 fd2_play_sfx_sample_from_bank | 保留 | |
| 兩個播放函式只設定位址、長度與次數 | ghidra 0x25A96 fd2_play_sfx_with_handle；ghidra 0x25B45 fd2_play_sfx_sample_from_bank | 保留 | |
| +0x34＝0 是 8-bit 單聲道 | ghidra 0x411F0 AIL_internal_init_sample_inner；ghidra 0x49361-0x4938B | 保留 | |
| +0x38＝0 是無號 | ghidra 0x411F7 AIL_internal_init_sample_inner；ghidra 0x4939C-0x493A5；ghidra 0x48676-0x48686 AIL_internal_mix_loop_00；ghidra 0x48886-0x48891 AIL_internal_mix_loop_10 | 保留 | |
| +0x3C＝0x2B11 是 11025 Hz | ghidra 0x411FE AIL_internal_init_sample_inner；ghidra 0x493B2-0x493C5 | 保留 | |
| 取樣原封不動寫入，奇數長度補一個不計長度的 0 | repo tools/media_convert/wav.py:10 | 保留 | |

## L82-89 6:79636b84c13d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規則是 AIL_internal_sequence_timer_isr 播放一遍的行為 | ghidra 0x42F20 AIL_internal_sequence_timer_isr；repo tools/media_convert/midi.py:70 | 保留 | |
| 中斷每秒 120 次，遊戲沒有改；取整使實際快不到萬分之一 | ghidra 0x3F9DF AIL_internal_init_runtime_defaults；ghidra 0x43DFA-0x43E05；ghidra 0x3E894；run 計算：週期 8333 µs、除數 8333×10000÷8380＝9943，在 1193182 Hz 下是 8333.18 µs，比 1/120 秒短約十萬分之二 | 保留 | |
| 一次中斷是一個時間單位，也是 MIDI 一個 tick：每四分音符 60 tick、500000 µs | ghidra 0x43049 AIL_internal_sequence_timer_isr；repo tools/media_convert/midi.py:109 | 保留 | |
| 小於 0x80 的是等待，相鄰相加，0 佔一個單位 | ghidra 0x43049 AIL_internal_sequence_timer_isr | 保留 | |
| 0x51 只用來算拍子；速度不是 500000 的曲目小節線位置不對 | ghidra 0x43181 AIL_internal_sequence_timer_isr；run 以自寫腳本列出 FDMUS.DAT 每首曲目的速度事件，只有曲目 10、13、16 是 500000 | 保留 | |

## L93-101 8:445b5378799a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| note on 後接長度，長度 0 當成 1 | ghidra 0x42FDE-0x43008 AIL_internal_sequence_timer_isr；repo tools/media_convert/midi.py:70 | 保留 | |
| program change、pitch bend、控制器、拍號、調號照抄；速度與 port 寫成文字事件 | repo tools/media_convert/midi.py:70；run python tools/media_convert/convert.py FDMUS.DAT <編號>，15 首有內容的曲目都成功輸出 | 保留 | |
| 結尾：仍在響的音關掉，踩著的延音踏板送 0 | ghidra 0x44480 AIL_internal_stop_sequence_inner；repo tools/media_convert/midi.py:70 | 保留 | |
| 同一時間先 note off 再新事件 | ghidra 0x42FA3-0x43049 AIL_internal_sequence_timer_isr | 保留 | |

## L103-107 5:b265acdbc793

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 循環的曲目到結尾立刻從頭開始，MIDI 只有一遍 | ghidra 0x4310F AIL_internal_sequence_timer_isr | 保留 | |
| 控制器 7 乘曲目音量 ÷ 127；音樂開啟時最後都是 127 | ghidra 0x42830；ghidra 0x25977 fd2_set_bgm_track_with_fade | 修改 | 原來寫「遊戲」乘上音量，做這件事的是 AIL；又寫「在淡入後是 127」，但有兩首沒有淡入，音樂關閉時音量是 0，所以改成「音樂開啟時最後都是 127」 |
| 曲目 16、17 沒有淡入，其他曲目淡入 2 秒，不寫進 MIDI | ghidra 0x25977 fd2_set_bgm_track_with_fade；src src/audio/audio.c:34 fd2_set_bgm_track_with_fade；src src/include/audio.h:30 BGM_TRACK_PROMOTION；src src/include/audio.h:31 BGM_TRACK_REVIVE | 修改 | 原來寫成每首都有 2 秒淡入；程式對這兩首直接用 127 的音量開始 |
| TIMB 是音色清單，不轉 | run 以自寫腳本解 FDMUS.DAT，每首有內容的曲目都有 TIMB 區塊，在 EVNT 之外；repo tools/media_convert/midi.py:40 | 保留 | |
| 有特別處理的控制器、SysEx 等遊戲沒有用到，工具遇到就報錯 | ghidra 0x42630；ghidra 0x444F4 AIL_internal_stop_sequence_inner；run 以自寫腳本掃描全部曲目的事件，控制器只有 1、7、64，沒有 SysEx、按鍵壓力、聲道壓力或獨立的 note off；repo tools/media_convert/midi.py:70 | 修改 | 補上聲道壓力：曲目沒有這種事件，工具遇到也報錯，原來沒有寫 |
| 同時發聲超過 32 個時 AIL 停止播放，遊戲的曲目沒有這種情形 | ghidra 0x433F0 AIL_internal_sequence_timer_isr；run 以自寫腳本計算每首同時發聲的音數，最多 25 個；repo tools/media_convert/midi.py:48 | 保留 | |
