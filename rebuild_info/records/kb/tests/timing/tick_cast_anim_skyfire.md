# tests/timing/tick_cast_anim_skyfire.md

判斷者：agent
commit：8d38a8276

## L3-3 1:217679050393

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個參數、所在的檔案與原版位址 | src src/anim/anisummn.c:942-944 fd2_tick_cast_anim_skyfire；ghidra 0x26795 fd2_tick_cast_anim_skyfire | 保留 | |
| 法術 3（天火術）的階段處理函式 | ghidra 0x523C5 data_fd2_battle_spell_cast_cinematic_phase_handler_table；src src/table/btltab.c:262；data FDTXT.DAT[0] | 保留 | 表的第 3 筆是 0x26795；entry 0 第 0x1BC 頁（0x1B9 + 3）是「天火術」 |
| 一般 C 函式 | ghidra 0x26795-0x2679A fd2_tick_cast_anim_skyfire | 保留 | 有堆疊探測開頭 |
| 每個 FRONT 階段依序處理 12 個槽，畫格計數在 0～10 的槽各畫一個精靈 | ghidra 0x2686B-0x2687E, 0x2689D-0x268F0 fd2_tick_cast_anim_skyfire | 修改 | 原寫「對 12 個槽各畫一個精靈」；還沒開始（負值）與播完（11 以上）的槽不畫 |
| 之後呼叫者把畫面推到 VGA 並等 1 個 BIOS tick | ghidra 0x2AC98-0x2ACBC, 0x2AF97-0x2AFC4, 0x2B1C0-0x2B1E4 fd2_play_spell_cast_sequence；ghidra 0x2BAF5-0x2BB19, 0x2BC02-0x2BC26 fd2_animate_spell_hit_cinematic；ghidra 0x17AB7-0x17ADD | 保留 | |

## L5-8 4:8bc8483e51ff

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 陣營：敵方多跑 12 次的迴圈，把每個位置右移 0x14 | ghidra 0x267E6-0x267FF fd2_tick_cast_anim_skyfire | 保留 | 原來只有位址，補上影響是什麼 |
| 階段的分派 | ghidra 0x26801-0x26878 fd2_tick_cast_anim_skyfire | 保留 | |
| 五個狀態全域各在哪裡決定路徑 | ghidra 0x268B0-0x268C0, 0x268F8-0x26901, 0x26908, 0x26911-0x2691C, 0x2693B, 0x26944-0x2694F, 0x26970, 0x2697D-0x269AE fd2_tick_cast_anim_skyfire | 修改 | 原來列 0x268B0、0x268F8、0x26908、0x2693B、0x26970、0x2697D 六處，漏了上限的比較 0x268B9，以及由位置編號決定播不播音效的 0x26917 與 0x2694A；改成按全域列出 |
| 精靈內容決定解碼的指令數 | ghidra 0x268F0 fd2_tick_cast_anim_skyfire；ghidra 0x29371-0x29393 fd2_blit_indexed_sprite；ghidra 0x4E68C-0x4E6F4 fd2_rle_blit_sprite | 保留 | |

## L10-10 1:cda8e690c34b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CH02 待命快照中 0 號單位是我方（team 2）、11 號單位是敵方（team 0） | run 自寫腳本讀 CH02 待命快照的單位陣列：21 個單位，0～4 號 team 2、5～10 號 team 1、11～20 號 team 0；src src/include/common.h:80-82 | 保留 | |
| 各段的階段編號 | src src/include/anim.h:140-148 | 保留 | |
| 格數 2、40、20 是函式對 0、3、6 的回傳值 | ghidra 0x2683C, 0x2684B, 0x26861 fd2_tick_cast_anim_skyfire | 保留 | |
| 遊戲中每格先呼叫 4 或 7，它們在 0x26878 直接跳到回傳 0 | ghidra 0x2ADA1-0x2ADC2, 0x2B223-0x2B23B fd2_play_spell_cast_sequence；ghidra 0x2686B-0x26878, 0x269C9 fd2_tick_cast_anim_skyfire | 修改 | 原來只寫各呼叫一次，補上與遊戲不同的地方與理由 |
| 走到函式的每一條路徑 | run 自寫腳本依 asm 的規則逐次推演 138 個驅動呼叫的狀態：兩個施法者都走到還沒開始、繪製、推進、不推進、離開畫格 0 與到達畫格 3 的有音效與沒有音效、回傳 0 與 1、換位置重播 6 次、設了結束旗標後播完 10 次與不再繪製 90 次；ghidra 0x2687E-0x269C9 fd2_tick_cast_anim_skyfire | 修改 | 原寫「畫格 11 的換色重播」；換的是位置編號（x 位移、上移列數與精靈組），不是顏色。並補上沒有音效的情形與播完後不再繪製的槽 |
| 精靈表是 FDOTHER.DAT 的 0x27（我方）與 0x2B（敵方），依陣營載入 | ghidra 0x2AAB2-0x2AAE8 fd2_play_spell_cast_sequence；ghidra 0x525BC, 0x525C5；data FDOTHER.DAT[0x27]；data FDOTHER.DAT[0x2B] | 修改 | 位址範圍原寫 0x2AAC1-0x2AAE8，補上陣營的比較 0x2AAB2-0x2AABF；兩筆各有 33 個精靈，等於三組各 11 格 |

## L12-12 1:e9b74d37c608

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開始階段是工作區起點與 0x140 | ghidra 0x2AC11-0x2AC16, 0x2B0A5-0x2B0AA, 0x2B152-0x2B157 fd2_play_spell_cast_sequence | 保留 | |
| 其餘是起點加 0x4BA0 與 0x280 | ghidra 0x2AC4A, 0x2AC5E-0x2AC7F fd2_play_spell_cast_sequence | 保留 | |
| 另一個呼叫者用起點加 0x49C0，不影響執行的指令 | ghidra 0x2BA33, 0x2BA4F, 0x2BA89-0x2BA99 fd2_animate_spell_hit_cinematic；ghidra 0x268CB-0x268DF fd2_tick_cast_anim_skyfire | 修改 | 原寫「照呼叫者傳的值」，沒有提到還有第二個呼叫者傳不同的位址 |

## L14-16 3:91593b1b8905

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個播放音效的函式進入 AIL 音效程式庫 | ghidra 0x26928, 0x2695B fd2_tick_cast_anim_skyfire；ghidra 0x25AC7-0x25B38 fd2_play_sfx_with_handle；ghidra 0x25B76-0x25BE7 fd2_play_sfx_sample_from_bank | 修改 | 只改語句：原寫「屬於別的單位」，改成不在這份規格的計數範圍 |
| 它們不寫本函式讀的狀態，回傳值也不讀 | ghidra 0x25A96-0x25B44 fd2_play_sfx_with_handle；ghidra 0x25B45-0x25BF3 fd2_play_sfx_sample_from_bank；ghidra 0x2692D-0x26932, 0x26960-0x2696D fd2_tick_cast_anim_skyfire | 保留 | |

## L18-26 8:9845e6050ce6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `caster_unit_id` 決定陣營，兩邊的快照來自同一份存檔 | ghidra 0x267D8-0x267EC fd2_tick_cast_anim_skyfire；repo tools/emu/battlesnap.py:4-6 | 保留 | |
| `sprite_sheet` 的內容由同一筆 `dat` 寫入 | repo tools/timing/timing.py:411-421 | 保留 | |
| `dst_origin`、`dst_stride` 只用來算目的位址，不影響執行的指令 | ghidra 0x268C4, 0x268CB-0x268DF fd2_tick_cast_anim_skyfire；ghidra 0x4E65C-0x4E672, 0x4E6EB fd2_rle_blit_sprite | 保留 | |
| `phase` 決定走哪一個階段 | ghidra 0x26801-0x26878 fd2_tick_cast_anim_skyfire | 修改 | 只改語句：原來只寫「分派」 |
| 五個狀態全域決定每個槽畫不畫、畫哪一張、播不播音效、換不換位置 | ghidra 0x268B0-0x269BE fd2_tick_cast_anim_skyfire | 修改 | 原寫「色彩索引」與「換不換色」；0x268C5-0x268E0 以它取 x 位移、上移列數與精靈組，是位置編號 |

## L28-173 146:eefa4a1a6415

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L29-31：CH02 待命快照，精靈表 0x27 寫入緩衝區 0、0x2B 寫入緩衝區 1 | repo tools/timing/spec.md；data FDOTHER.DAT[0x27]；data FDOTHER.DAT[0x2B] | 保留 | |
| L32-169：兩個施法者的驅動呼叫 | run 自寫腳本讀出每個呼叫：兩個施法者的階段序列相同，依序是 0、1、2、1、2、3、4、5（40 次）、6、8、7、8（19 次），精靈表、目的位址與列距都與正文相同 | 保留 | |
| L170-171：兩個替身 | ghidra 0x26928, 0x2695B fd2_tick_cast_anim_skyfire | 保留 | |
| L172：指紋涵蓋全部 5 個參數與 5 個狀態全域，長度 48、48、1、1、1 | ghidra 0x53F81-0x53FE3；src src/anim/anisummn.c:853-886 | 保留 | |
