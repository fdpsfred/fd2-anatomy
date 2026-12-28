# tests/timing/load_save_and_init_engine.md

判斷者：agent
commit：92920360d

## L3-5 2:4f7f9c34710a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從 CH02 待命快照呼叫一次；緩衝區 0 放真實存檔 0x59CB byte，`fread` 不執行 | ghidra 0x10021-0x10082 fd2_load_save_and_init_engine；repo tests/saves/battle/ch02.sav；run 自寫腳本解密 ch02.sav：大小 0x59CB、檢查碼相符、chapter_id 是 1、單位數 21 | 保留 | |
| 照常執行的程式、21 個單位、9 格橫幅與 4 格落下 | ghidra 0x10099, 0x100AD, 0x1010A, 0x101D7, 0x10396, 0x104B9, 0x105D3-0x105E6 fd2_load_save_and_init_engine；run 以 x86 模擬器從原版 CH02 待命快照執行規格：逐單位的呼叫 21 次、橫幅 9 次、落下 4 次 | 修改 | 補上也照常執行的 `fd2_load_chapter_background_layers`；檢查碼相符的說明移到「沒有走到的路徑」 |
| 結尾動畫的等待與拷貝 | ghidra 0x104BE-0x1051D, 0x105A7, 0x105B1, 0x105FA fd2_load_save_and_init_engine | 修改 | 原寫「其間每格把戰場視窗拷到畫面」，可讀成橫幅也拷；只有落下的 4 格才拷，橫幅直接畫在畫面上。補上最後的 `delay(200)` |

## L7-11 4:40e712e758e3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三次 `malloc` 都得到緩衝區 0 | ghidra 0x10026, 0x1018B, 0x102BB fd2_load_save_and_init_engine；run 模擬：`malloc` 被呼叫 3 次 | 保留 | |
| 戰場設定的 `memmove` 直接返回，沒有計到搬移 | ghidra 0x101C3-0x101CF fd2_load_save_and_init_engine；ghidra 0x373D2-0x373D4 | 修改 | 新增；來源與目的都是緩衝區 0，與遊戲中搬 0x8A3 byte 不同，要寫明 |
| 單位陣列搬 0x690 byte，只蓋掉戰場設定的前段 | ghidra 0x102F3-0x10311 fd2_load_save_and_init_engine；src src/include/save.h:15；run 模擬：這次搬移寫入緩衝區的 +0 到 +0x690 | 修改 | 原寫「最多 0x1E00 byte，重疊由 `memmove` 處理」、蓋掉戰場設定與名冊；實際是 21 筆 0x690 byte，來源與目的不重疊，也碰不到 +0x8A3 的名冊 |
| 三個設定欄位在配置單位陣列之前讀完 | ghidra 0x10233-0x102BB fd2_load_save_and_init_engine | 保留 | 位址改成讀取的那三條指令 |
| 名冊已先搬走；事件旗標與純量不在被蓋掉的範圍 | ghidra 0x1010F-0x10121, 0x10319-0x10328, 0x103DC-0x10443 fd2_load_save_and_init_engine | 保留 | |

## L13-25 13:a3a9875b27d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 等待函式 | ghidra 0x3DCFB-0x3DD02；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks | 保留 | |
| `malloc`、`free` | ghidra 0x10030, 0x10198, 0x102C8, 0x1017E, 0x102AE, 0x1033F, 0x1044C, 0x1045A fd2_load_save_and_init_engine；run 模擬：`free` 被呼叫 5 次，釋放兩塊測試緩衝區與三塊快照中的區塊 | 保留 | |
| 檔案 I/O 的函式，回傳值不檢查 | ghidra 0x1006F-0x1008B, 0x10351-0x10359, 0x103B3-0x103D4 fd2_load_save_and_init_engine | 保留 | |
| 六次資源載入；只讀地圖的寬與高 | ghidra 0x10136, 0x10162, 0x101EE, 0x10214-0x1022E, 0x10249, 0x10263, 0x10454-0x1045A fd2_load_save_and_init_engine；data FDFIELD.DAT[3]；run 自寫腳本：這一筆的寬 27、高 21，與模擬後的全域相同 | 修改 | 原寫其他五個指標「只交給不執行的函式」；它們多半只存進全域，改成照常執行的程式不讀它們的內容 |
| `fd2_load_map_sprites_to_cache` | ghidra 0x1036A-0x10391 fd2_load_save_and_init_engine；ghidra 0x11019-0x111B9 fd2_load_map_sprites_to_cache；src src/rsrc/rsrc.c:226-300 fd2_load_map_sprites_to_cache | 修改 | 原寫讀「頭像」，FDICON.B24 是 24×24 的地圖小圖；補上回傳值的用途 |
| `fd2_battle_reset_tile_transient_state` 的計數有自己的規格 | ghidra 0x10270-0x1027B fd2_load_save_and_init_engine；repo tests/timing/battle_reset_tile_transient_state.md | 保留 | |
| 事件圖塊、戰場重繪與淡入三個函式不執行的理由 | ghidra 0x12291 fd2_tick_tile_event_animations；ghidra 0x12E86-0x12E8E；ghidra 0x11CE8 fd2_composite_battle_frame；ghidra 0x11F07-0x11F0F, 0x121EC, 0x12247 fd2_composite_battle_tile_map；ghidra 0x1F53F fd2_play_palette_fade_in；ghidra 0x11D87 fd2_set_vga_palette_range | 修改 | 原寫計數由它們自己的單位與 `composite_battle_frame.md` 負責，但沒有任何規格追蹤這三個函式；真正的理由是它們要讀的指標在這裡指向地圖資料 |
| `fd2_set_bgm_track_with_fade` | ghidra 0x259FA-0x25A8C fd2_set_bgm_track_with_fade | 修改 | 補上它也要從檔案載入樂曲；刪去「本單位的這個函式不是時序敏感函式」 |
| 橫幅的繪圖與還原 | ghidra 0x104D6-0x104DE, 0x104B0, 0x1054C-0x10551, 0x105CA fd2_load_save_and_init_engine；ghidra 0x15F0E-0x15F7F fd2_alloc_and_blit_indexed_sprite_chunk；ghidra 0x15E71-0x15E9D fd2_cleanup_dialog_sprite_buffer；ghidra 0x187D6-0x1888F fd2_render_decimal_number_to_buffer | 修改 | 刪去「屬於別的單位」，改寫它們做什麼 |
| `fd2_clear_keyboard_buffer` | ghidra 0x4E031-0x4E03F fd2_clear_keyboard_buffer；repo tests/timing/clear_keyboard_buffer.md | 修改 | 原寫「屬於別的單位」；改寫它做什麼並連到負責計數的規格 |

## L27-33 5:6ec4dccedf0b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 套用的共用結尾紀錄 | ghidra 0x1061B fd2_load_save_and_init_engine；ghidra 0x22BBE；repo tests/timing/shared_epilogue.tsv:3 | 保留 | |
| 指紋是第幾次呼叫，與決定路徑的輸入兩邊相同 | ghidra 0x1016F, 0x1029F, 0x10330 fd2_load_save_and_init_engine；ghidra 0x1066C, 0x1068D fd2_load_chapter_background_layers；ghidra 0x11D91-0x11D97, 0x11DB9-0x11DBF, 0x11DE1-0x11DED fd2_set_vga_palette_range；run 讀兩邊的 CH02 待命快照：前三個指標都不是 0，後兩個都是 0，調色盤 768 byte 相同，模擬兩邊，各函式的呼叫次數相同 | 修改 | 原寫輸入只有存檔；快照中的調色盤與五個指標也決定路徑，補上並說明為什麼兩邊相同 |
| 沒有走到的路徑 | ghidra 0x10034, 0x100BD-0x10105, 0x1019C, 0x102CC fd2_load_save_and_init_engine；ghidra 0x10675, 0x10696, 0x106C9-0x106CB, 0x106F8-0x107D3, 0x107DD-0x10849, 0x1085C-0x10883 fd2_load_chapter_background_layers；src src/rsrc/rsrc.c:102-190 fd2_load_chapter_background_layers；run 模擬原版：這兩個函式中只有這些路徑沒有執行到 | 修改 | 新增；規格沒有走到的路徑要寫明。準備背景的各段之間是章號的比較，第 2 章會執行，不列入 |

## L35-61 27:80f77b73b3de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快照、`load`、`dat`、`call` | repo tools/timing/spec.md；data FDFIELD.DAT[3]；run `parse_spec` 解析通過，驅動呼叫在兩邊快照的模擬都返回 | 保留 | |
| `marker`、`stub` 與效果、`track`、`epilogue` | repo tools/timing/spec.md；repo tools/timing/exceptions.md | 保留 | 與正文的兩張表逐項相同 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不執行的函式的計數由它們自己的單位負責 | repo tests/timing/_index.md | 刪除 | 原在不執行的函式表；只有 `fd2_battle_reset_tile_transient_state` 與 `fd2_clear_keyboard_buffer` 有追蹤它們的規格 |
