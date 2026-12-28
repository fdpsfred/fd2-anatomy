# tests/timing/summon_anim_variant_c_radial.md

判斷者：agent
commit：a5515c60d

## L3-3 1:5271dd38ae98

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式在 `src/anim/anisummn.c`，是處理函式表 0x523B9 中編號 6 的一項，等於轟雷術的法術編號 | src src/anim/anisummn.c:1258-1262 fd2_tick_cast_anim_thunderclap；ghidra 0x523D1；src src/include/common.h:612；ghidra 0x2AC25 fd2_play_spell_cast_sequence | 修改 | 原寫「第 6 項」，看不出從 0 還是從 1 起算；0x523D1 = 0x523B9 + 6×4，值是 0x26E39 |
| `fd2_play_spell_cast_sequence` 每個畫格呼叫它兩次，後方層與前方層 | ghidra 0x2AD13, 0x2AC8E, 0x2ADC2, 0x2AEB6, 0x2AF8D, 0x2B23B, 0x2B1B6 fd2_play_spell_cast_sequence | 保留 | |
| 畫完整個畫面後只等 1 個 BIOS tick，指令數計入畫格時間 | ghidra 0x2ACBA, 0x2AFC2, 0x2B1E2 fd2_play_spell_cast_sequence；ghidra 0x17AC4-0x17ADD fd2_wait_n_bios_ticks | 保留 | |
| 計時快照不在施法演出中，從 CH02 待命快照直接呼叫 | repo tools/timing/snapshots.md；repo tools/timing/timing.py | 保留 | 計時快照只有待命與顯示移動範圍兩種 |

## L5-5 1:a91e2f21dc5f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 階段 0、3、6 各一次；1、2 交替 7 次；4、5 交替 12 次；7、8 交替 7 次 | ghidra 0x26EDD, 0x26F46, 0x26F6E fd2_tick_cast_anim_thunderclap；ghidra 0x2AC25-0x2ACCC, 0x2AFCD-0x2AFD4, 0x2B0A3-0x2B0B9, 0x2B150-0x2B1F4 fd2_play_spell_cast_sequence | 保留 | 三個 BEGIN 階段回傳 7、12、7，就是各段的畫格數 |
| 階段 5 的次數涵蓋畫格計數的每個值（-4～4），以及每一槽附加效果由開始到結束 | ghidra 0x26EFB-0x26F11, 0x27133, 0x271FB-0x27227, 0x27266-0x27278 fd2_tick_cast_anim_thunderclap；run 依 asm 的規則照規格的階段順序推算：計數出現 -4～4，附加效果畫到精靈 5～9 並歸 0，兩種施法者相同 | 修改 | 補上計數的範圍 |

## L7-7 1:ba83e3b95c0d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 階段 6 之前插入第二個目標的開頭：階段 3 一次，4、5 交替 2 次 | repo tests/timing/summon_anim_variant_c_radial.md | 修改 | 原來只說「第二次階段 3 是第二個目標」，沒有說之後的 4、5 只放 2 次，讀起來像完整的第二個目標 |
| 鎖定旗標已設時不重設狀態，直接回傳 12 | ghidra 0x26EEC-0x26EF5, 0x26F3F-0x26F4B fd2_tick_cast_anim_thunderclap | 保留 | |
| 兩個目標之間 `fd2_animate_spell_hit_cinematic` 交替呼叫階段 4、5 共 9 輪 | ghidra 0x2BA7D-0x2BB25, 0x2BB8A-0x2BC31 fd2_animate_spell_hit_cinematic；ghidra 0x2B01B-0x2B059 fd2_play_spell_cast_sequence | 修改 | 新增；前半 4 格、後半 5 格，每格各呼叫階段 4 與 5 一次 |
| 省略的呼叫只是重複 5 格循環，兩個目標之間的目的位址不同 | ghidra 0x27201-0x2720A fd2_tick_cast_anim_thunderclap；ghidra 0x2BA4F fd2_animate_spell_hit_cinematic；run 依 asm 的規則推算：五個計數都離開負值之後，狀態每 5 格重複一次，規格的 14 次已走完整個循環 | 修改 | 新增；目的位址是工作區加 0x49C0 |

## L9-9 1:b2744a57a45c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 階段 0、3、6 傳工作區起點與列距 0x140，其餘傳工作區加 0x4BA0 與列距 0x280 | ghidra 0x2AC0F-0x2AC25, 0x2AC4A, 0x2ACFD-0x2AD13, 0x2ADA3-0x2ADC2, 0x2B0A3-0x2B0B9, 0x2B150-0x2B166, 0x2B225-0x2B23B fd2_play_spell_cast_sequence；src src/include/anim.h:323 | 保留 | |
| 轟雷術精靈：不是 `TEAM_ENEMY` 用 FDOTHER.DAT 0x20，是 `TEAM_ENEMY` 用 0x21 | ghidra 0x2AAB2-0x2AACB fd2_play_spell_cast_sequence；ghidra 0x525BF；ghidra 0x525C8；data FDOTHER.DAT[0x20]；data FDOTHER.DAT[0x21] | 修改 | 原寫「我方」「敵方」；程式只看隊伍是不是 `TEAM_ENEMY`，友軍也用 0x20 |
| 工作區用測試緩衝區 2 | repo tests/timing/summon_anim_variant_c_radial.md；repo tools/timing/spec.md | 保留 | |
| 0 號單位不是 `TEAM_ENEMY`，11 號單位是 | run 讀原版 CH02 待命快照的單位陣列：0 號的隊伍是 2，11 號是 0 | 保留 | |
| `TEAM_ENEMY` 時後方層不畫、前方層畫全部五槽 | ghidra 0x270B8-0x270E4, 0x271C1-0x271CB fd2_tick_cast_anim_thunderclap | 保留 | |

## L11-11 1:ec31514b8d3e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `__CHP` 與 `fd2_blit_indexed_sprite` 照常執行並計入 | ghidra 0x26FF1, 0x2703F, 0x270AB, 0x27191, 0x2725E fd2_tick_cast_anim_thunderclap；repo tests/timing/summon_anim_variant_c_radial.md | 保留 | 規格沒有把它們列為替身 |
| 0x271DF 的 `i != 5` 永遠成立 | ghidra 0x271DF, 0x27224-0x27227, 0x2728D-0x27294 fd2_tick_cast_anim_thunderclap | 保留 | 迴圈中 EBX 小於 5 |
| 階段不是 0～8 時直接回傳 0，遊戲只傳 0～8 | ghidra 0x2710F-0x27117 fd2_tick_cast_anim_thunderclap；ghidra 0x2AC0F, 0x2AC78, 0x2ACFD, 0x2ADA3, 0x2AE97, 0x2AF77, 0x2B0A3, 0x2B150, 0x2B1A0, 0x2B225 fd2_play_spell_cast_sequence；ghidra 0x2BA89, 0x2BADB, 0x2BB96, 0x2BBE8 fd2_animate_spell_hit_cinematic | 修改 | 新增；規格沒有走到的分支要寫明 |

## L13-16 4:852f0125c25d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `cos`、`sin` 在 0x26FBB、0x2700D 呼叫，double 由 EDX:EAX 回傳；替身設 `EAX` 為 0，EDX 不變 | ghidra 0x26FBB-0x26FC8, 0x2700D-0x2701A fd2_tick_cast_anim_thunderclap；ghidra 0x3C885-0x3C897 cos；ghidra 0x3C898-0x3C8AA sin；repo tools/timing/spec.md | 保留 | |
| 內部以 `FCOS`（0x3C7C5）、`FSIN`（0x3C7DA）計算 | ghidra 0x3C7B6-0x3C7CE；ghidra 0x3C7CF-0x3C7E3；run 讀原版 CH02 待命快照：0x527F4 是 3，走直接執行這兩條指令的一邊 | 修改 | 原來兩條指令只附 0x3C7C5，那是 `FCOS` 的位址；補上 `FSIN` 的 0x3C7DA |
| 模擬器沒有實作這兩條指令 | ext Ghidra 12.1.2 的 `x86/data/languages/ia.sinc`：`fcos`、`fsin` 只宣告為 pcodeop；repo tools/timing/CallCount.java:196-212 | 保留 | 計數腳本也沒有替它們註冊處理 |
| 兩邊連結的是同一個數學庫 | run 逐 byte 比較原版與重建版 CH02 待命快照中 `cos`、`sin` 與它們的內部函式：只有指向資料的位址運算元不同；repo rebuild_info/crt/matched_function_sources.md:64 | 保留 | 重建版的 map 列出它們來自 `MATH387S.LIB` 的 `trig387` 模組 |
| 回傳值只決定精靈座標，不影響路徑與繪圖指令數；`fd2_blit_indexed_sprite` 不裁切 | ghidra 0x26FC8-0x2704C, 0x2708A-0x270AB fd2_tick_cast_anim_thunderclap；ghidra 0x2935B-0x2939C fd2_blit_indexed_sprite；ghidra 0x4E63D-0x4E6FA fd2_rle_blit_sprite | 保留 | |
| 座標換算（`FILD`～`FISTP`、`__CHP`）照常執行 | ghidra 0x26FCF-0x26FF6, 0x27021-0x27044 fd2_tick_cast_anim_thunderclap；ghidra 0x377A4 __CHP | 保留 | |
| 兩個音效函式的呼叫位址 | ghidra 0x26EC7, 0x26F5F, 0x271EE, 0x272A4 fd2_tick_cast_anim_thunderclap | 保留 | |
| 它們會進入 AIL 音效程式庫，不寫本函式讀的狀態，本函式不讀回傳值 | ghidra 0x25A96-0x25B44 fd2_play_sfx_with_handle；ghidra 0x25B45-0x25BF3 fd2_play_sfx_sample_from_bank；ghidra 0x26ECC-0x26EDD, 0x26F64-0x26F6E, 0x271F3-0x271F6 fd2_tick_cast_anim_thunderclap | 修改 | 只改語句：原寫「屬於別的單位」，讀起來不清楚 |

## L18-26 8:929f15cb5f93

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 施法者索引：單位的隊伍決定位移表的改寫與畫哪些槽 | ghidra 0x26E79-0x26EB2, 0x27053, 0x2713A fd2_tick_cast_anim_thunderclap | 保留 | |
| 精靈表決定繪圖的工作量；目的位址與列距只影響像素的位置 | ghidra 0x29366-0x29393 fd2_blit_indexed_sprite；ghidra 0x4E656-0x4E672, 0x4E693-0x4E6F4 fd2_rle_blit_sprite | 保留 | |
| 階段決定走哪一段處理，以及畫後方層或前方層的槽 | ghidra 0x26EB4-0x26F85, 0x2705A-0x27084, 0x270E6-0x27117, 0x27145-0x27161, 0x271CD fd2_tick_cast_anim_thunderclap | 修改 | 原寫「每個分支都由它決定」；隊伍、鎖定旗標、畫格計數與附加效果也決定分支（0x26E96、0x26EF5、0x271AB、0x27236） |
| 0x54095 是圓環座標的乘數，0x54096 為 0 時階段 3 才初始化 | ghidra 0x26FCF, 0x27021, 0x26EEC-0x26EF5 fd2_tick_cast_anim_thunderclap | 修改 | 原來把兩個變數的理由並排，分不出哪個理由屬於哪個變數；補上乘數只影響像素位置 |
| 畫格計數 20 bytes 與附加效果 5 bytes 決定精靈、音效、是否歸 0 與附加效果 | ghidra 0x271A4, 0x27201, 0x2722D, 0x2727F fd2_tick_cast_anim_thunderclap；src src/include/anim.h:480-481 | 保留 | 5 個 int32 與 5 個 uint8 |

## L28-159 132:04861ec342b2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| L29-31：CH02 待命快照，FDOTHER.DAT 0x20、0x21 放進緩衝區 0、1 | repo tools/timing/spec.md；data FDOTHER.DAT[0x20]；data FDOTHER.DAT[0x21]；run `parse_spec` 讀出的快照是 idle 第 2 章 | 保留 | |
| L32-92：0 號單位用緩衝區 0 的 60 個呼叫；L93-153：11 號單位用緩衝區 1 的 60 個呼叫 | run 逐行解析 120 個 `call`：兩組的階段順序都是 0、（1、2）×7、3、（4、5）×12、3、（4、5）×2、6、（7、8）×7，階段 0、3、6 的目的位址與列距是 `buf2`、0x140，其餘是 `buf2+0x4ba0`、0x280 | 保留 | 與正文相同，沒有例外 |
| L154-157：四個替身 | repo tools/timing/spec.md；ghidra 0x26EC7, 0x26FBB, 0x2700D, 0x271EE fd2_tick_cast_anim_thunderclap | 保留 | |
| L158：追蹤的函式與指紋項 | src src/include/anim.h:480-481；ghidra 0x54095；ghidra 0x54096；ghidra 0x5407C；ghidra 0x54090 | 保留 | 與正文的指紋表逐項相同 |
