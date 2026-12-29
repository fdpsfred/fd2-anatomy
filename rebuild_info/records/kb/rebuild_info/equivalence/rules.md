# rebuild_info/equivalence/rules.md

判斷者：agent
commit：57c44b3fd

## L3-5 3:ff4eaeec3bcb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔的範圍與對應文件 | repo rebuild_info/equivalence/pool_classification.md；repo rebuild_info/equivalence/watcom_abi.md | 保留 |  |
| 行為以原版執行檔為正解 | repo GLOSSARY.md | 修改 | 原寫 `src/` 是本專案的 ground truth；行為的正解是原版執行檔，`src/` 是重建的原始碼 |

## L9-20 8:b5cc8d1aea22

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版外顯行為與原版一致的四項 | repo GLOSSARY.md；src src/save/save.c:75-90 | 修改 | 原寫每一 frame 的 mode13h buffer 都相同；時序容許有紀錄的差異，改成相同起始狀態與輸入畫出相同畫面 |
| 各項的驗證手段 | repo rebuild_info/verification.md | 改成連結 | 補上連結，原來沒有寫 |

## L24-32 7:b497e0d5d694

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| src/ 重建的函式有三類；`crt_equivalent_*` 也是程式庫的內容 | repo tools/program_analysis/build_call_graph.py:83-96；repo rebuild_info/equivalence/pool_classification.md；src src/crt/crt.c:9-12；src src/ail/dllload.c:1-22 | 修改 | 原寫兩類，漏掉音效程式庫隨附的 `DLLLOAD.C` 模組；原寫 `crt_equivalent_*` 的 byte 不符合任何程式庫目的檔，實際四個都與程式庫模組相同 |
| crt_equivalent_* 的清單 | ghidra 0x36DE3 crt_equivalent_atexit_default_stub；ghidra 0x3D26E crt_equivalent_fpe_default_handler；ghidra 0x4D340 crt_equivalent_matherr_default_thunk；ghidra 0x4D8EA crt_equivalent_matherr_default_return_zero；repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 清單留在正本；刪去怎麼取得數量的說明 |
| 相同輸入下回傳值與寫入的記憶體相同 | repo rebuild_info/verification.md | 修改 | 原寫暫存器狀態也全部相同；暫存器配置不同時不會相同，改成依呼叫慣例 |
| 不要求指令逐 byte 相同 | repo rebuild_info/original_compiler.md:23-25 | 修改 | 原寫「原 1998 年 FD2 source」；1998 是合輯版的年份，不是原始碼的年份 |
| 驗證手段 | repo rebuild_info/verification.md | 改成連結 | 原寫只對純計算函式跑 emulator 雙邊 trace；現在的關卡是靜態 review 加函式級模擬差分，改成連結 |

## L36-38 3:a1e5637dbcae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不追求整支執行檔逐 byte 相同 | repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 保留 |  |
| CRT 由程式庫連結；ailv3.lib 從原版抽出重組，由 verify_lib.py 檢查 | repo tools/program_analysis/build_call_graph.py:83-96；repo tools/ail_extract/verify_lib.py；repo rebuild_info/verification.md:552-571 | 修改 | 原寫 AIL 也是同版廠商程式庫直接連結的副產物；重建版用的 `ailv3.lib` 是從原版抽出重組的 |

## L42-51 8:7b847198a4f5

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三類例外、時序敏感函式的定義 | repo GLOSSARY.md | 保留 |  |
| 認定的證據是 `tools/timing/` 列出的畫格迴圈 | repo tools/timing/FrameLoops.java:7-8,49-51；repo tools/timing/output.md:41-43 | 修改 | 原來只寫等 BIOS tick 的迴圈；工具也列出等 DOS 時間（CRT 的 `delay()`）的 |
| 化簡為 >>7 會改變指令數 | ghidra 0x2FC67-0x2FC73 fd2_blit_scaled_town_picture；commit a1956966e | 保留 |  |

## L53-56 4:025b9af90b60

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版的有號 /128 是 6 條指令 | ghidra 0x2FC67-0x2FC73 fd2_blit_scaled_town_picture | 保留 |  |
| 過場 0.93 秒縮到 0.80 秒，短於約 0.9 秒的腳步聲 | commit a1956966e；data FDOTHER.DAT[31] | 修改 | 補上是實測的數字 |
| src/ 保留有號除法 | src src/gfx/blittile.c:286-323 fd2_blit_scaled_town_picture；src src/include/gfx.h:498 | 保留 |  |

## L58-61 4:9142bf70ff52

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐次呼叫計數的驗收方式 | repo tools/timing/output.md；repo tools/timing/snapshots.md；repo rebuild_info/verification.md:361-416 | 保留 |  |

## L65-75 8:0ed38800c8fc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版呼叫具名的 sqrt、sin、cos | ghidra 0x3C6FC sqrt；ghidra 0x3C898 sin；ghidra 0x3C885 cos；ghidra 0x21A5E fd2_render_circle_anim_row；ghidra 0x21E57 fd2_scatter_sprite_around_origin_with_random_offset；ghidra 0x2700D fd2_tick_cast_anim_thunderclap | 保留 |  |
| 兩個編譯器對 math.h 的反應 | repo tools/compiler_id/test_compiler_id.py:1110-1126；repo tools/compiler_id/micro/mathi.c；repo tools/compiler_id/micro/mathn.c | 修改 | 刪去「引數留在 ST(0)」，不影響規則 |
| 用到 math.h 的三個檔 | src src/anim/anisummn.c:9-11；src src/gfx/rndscene.c:11-15；src src/spell/spellcin.c:26-28 | 保留 |  |

## L77-78 2:4bfacc8307c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| IF@DSQRT 以 FTST 檢查正負，原版沒有引用它 | ghidra 0x3C736-0x3C74A | 修改 | 原寫「原版沒有執行過這條路徑」；改成查得到的事實：沒有任何引用 |
| sin、cos 具名函式呼叫 IF@SIN、IF@COS，與 IF@DSIN、IF@DCOS 同一位址 | ghidra 0x3C89C sin；ghidra 0x3C889 cos；run 讀目前建置的 `fd2.map`：IF@SIN 與 IF@DSIN、IF@COS 與 IF@DCOS 各在同一個位址 | 保留 | 補上兩個位址 |

## L82-86 5:00774f2a1813

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有堆疊探測的遊戲函式 91 個，68 個手寫組語，其餘 23 個是 15 個結尾片段與 8 個相同本體 | run Ghidra 逐函式檢查開頭是不是 `PUSH n`／`CALL __CHK`：632 個遊戲函式中 91 個不是；repo tools/compiler_id/data/no_probe.tsv；ghidra 0x335A0 fd2_chapter_16_init；ghidra 0x33674 fd2_chapter_19_20_21_init_shared；ghidra 0x34C6C fd2_chapter_event_handler_22__ch10_boss_defeat；ghidra 0x34D68 fd2_chapter_event_handler_05__ch13_reinforcement；ghidra 0x360E3 fd2_chapter_event_handler_56__unused_event；ghidra 0x360EA fd2_chapter_event_handler_57__unused_event；ghidra 0x360F1 fd2_chapter_event_handler_58__unused_event；ghidra 0x360F8 fd2_chapter_event_handler_59__unused_event | 修改 | 原寫「FD2 函式必有」，後來把 23 個都說成合併結尾的片段；其中 8 個是 `PUSH n` 加 `JMP` 到內容相同的函式的 `CALL __CHK` |
| 兩段位址 | ghidra 0x36AE7 fd2_ani_decoder_chunk_palette_fill_byte；ghidra 0x36C9E fd2_ani_decoder_decode_frame_bytes；ghidra 0x4DB84 fd2_get_password_answer_entry；ghidra 0x4EB90 fd2_blit_buffer_with_per_row_offset | 保留 |  |
| 判定的依據 | repo rebuild_info/original_compiler.md:338-370 | 保留 |  |

## L88-96 8:5a2ecb5e0838

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩份實作與 FD2_PORTABLE_C | repo tests/asm_align/functions.tsv；repo tools/fd2_build/build_fd2.py:81-96；repo tools/fd2_play/build_replay.py:59-62 | 保留 |  |
| fd2_noop_ret_pad 沒有區段 | src src/util/noop.c:29-39；ghidra 0x4E915 fd2_noop_ret_pad | 保留 |  |
| 讀 tick 的只有 fd2_read_bios_midnight_tick，呼叫者只有色盤循環 | ghidra 0x4DFC0-0x4DFCB fd2_read_bios_midnight_tick；ghidra 0x4DFCC-0x4E030 fd2_update_palette_cycle_anim | 保留 |  |
| replay 中受影響的只有循環色與兩個全域，不在 golden 比對 | ghidra 0x4DFD3-0x4E028 fd2_update_palette_cycle_anim；src src/include/gfx.h:670-671；repo tools/fd2_play/compare.py:1-22 | 保留 |  |
| 可攜 C 版經 BIOS_TICK_WORD 讀 tick | src src/input/input.c:124-128 fd2_read_bios_midnight_tick；src src/include/common.h:798-800 | 修改 | 原寫「寫 BIOS_TICK_WORD」，會看成寫入 |

## L97-108 12:d26868fa19cf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用標頭與 modify 宣告的規則 | src src/include/gfx.h:728-776；repo tools/compiler_id/data/asm_decl.tsv；repo rebuild_info/original_compiler.md:459-502 | 保留 |  |
| 不寫宣告與寫超出暫存器的例子 | ghidra 0x4E16E-0x4E1A5 fd2_flood_fill_neighbor_step；ghidra 0x4E916-0x4E92B fd2_decode_dialog_pixel_byte；src src/include/gfx.h:737 | 保留 |  |
| EBP 不能列進 modify | repo tools/fd2_build/test_build_fd2.py:218-223；ghidra 0x4EA01 fd2_blit_sprite_with_stride_loop；src src/gfx/blitspr.c:1684-1688 | 保留 |  |
| 指標表中的 10 個處理函式例外 | src src/anim/anidec.c:17-36；src src/table/anitab.c:76；commit 142c4491b | 保留 |  |

## L109-116 8:f4b9f156619b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 經暫存器傳參的函式共用 C 原型 | repo rebuild_info/src_conventions.md:41-62 | 保留 |  |
| 可攜 C 版的邊界行為 | ghidra 0x4E160 fd2_flood_fill_movement_range_recursive；ghidra 0x4EA18-0x4EA27 fd2_blit_sprite_with_stride_loop；repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 保留 |  |

## L117-128 12:0e52182c0a9a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DLLLOAD.C 的 18 個函式也用同一行宣告並以 -4s 編譯 | src src/include/ail.h:195-238；repo tools/fd2_build/build_fd2.py:147；repo rebuild_info/original_compiler.md:372-442 | 保留 |  |
| 共用暫存器狀態的一組整組改 | repo rebuild_info/records/register_state/functions.tsv；ghidra 0x36CAF-0x36CBC fd2_ani_decoder_decode_frame_bytes | 保留 |  |
| 不用 memset／memcpy 展開、內嵌組譯器的限制 | repo docs/adr/0001-handwritten-asm-functions-as-inline-asm.md | 保留 |  |
| 驗收方式 | repo rebuild_info/verification.md:361-371；repo tests/timing/_index.md:136；repo tests/func_io/_index.md:53 | 保留 |  |

## L130-143 13:8aea6390e9af

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 68 個函式都有兩份實作 | repo tests/asm_align/functions.tsv；run `functions.tsv` 的 `asm` 列數：68；repo tools/fd2_play/build_replay.py:179-185；repo tools/timing/timing.py:76-77,110；repo tools/func_io/test_func_io.py:6 | 修改 | 原寫兩支建置腳本都不定義 `FD2_PORTABLE_C`；replay 的涵蓋率版與計數、輸入輸出差分用的 C 版建置會定義 |
| 戰場重繪與走路的計數 | commit 77e0fc1c2 | 修改 | 原寫「手寫組語函式全部編譯成可攜 C 版的建置」，沒有說是哪一版；數字量自當時的 src/，補上 commit。「第 0 章」改成第 1 章 |
| 兩邊遊戲狀態相同 | commit 77e0fc1c2 | 修改 | 原寫遊戲狀態逐 byte 相同；當時比對的是亂數種子與全部 runtime_char |
| 片頭 ANI 解碼的計數 | commit d2dcdfcb6 | 保留 |  |

## L149-164 12:d6fb0eda9919

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個編譯器對重複字串的處理 | repo tools/compiler_id/test_compiler_id.py:1101-1109；repo rebuild_info/original_compiler.md:42-57 | 保留 |  |
| src/ 不把重複的字串併成一份；五個錯誤訊息各定義一個具名陣列 | src src/table/strtab.c:12-55；src src/life/main.c:392,433,472；src src/rsrc/rsrc.c:399,410；ghidra 0x50004；ghidra 0x50023；ghidra 0x50037；ghidra 0x50064；ghidra 0x50086 | 修改 | 原寫每個使用處都寫字串 literal；`strtab.c` 的五個訊息是具名全域，份數與原版相同 |
| 音效程式庫的字串隨 ailv3.lib 連結 | repo tools/fd2_build/build_fd2.py；repo libs/ailv3/ailv3.lib | 修改 | 原寫 `link_vendor`，那是分類工具的處理代號 |
| 重複字串的位址與使用者 | ghidra 0x5128C；ghidra 0x51580；ghidra 0x51428；ghidra 0x5146D；ghidra 0x3F7E5 AIL_internal_install_driver_inner；ghidra 0x43C36 AIL_internal_mdi_driver_setup_full；ghidra 0x41BBA AIL_internal_allocate_file_sample_inner；ghidra 0x41CDD AIL_internal_set_sample_file_inner | 修改 | 來源原寫 `install_driver.OBJ` 等目的檔名；沒有原廠目的檔可證實這些名稱，改成引用字串的函式 |
| " Out of Memory !!!\n" 四份 | ghidra 0x10051 fd2_load_save_and_init_engine；ghidra 0x101B9 fd2_load_save_and_init_engine；ghidra 0x102E9 fd2_load_save_and_init_engine；ghidra 0x10A01 fd2_load_chapter_battle_data；ghidra 0x50064 | 修改 | 原來漏掉第四份 0x50064 |

## L168-169 2:f819b6bc295b

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相鄰的字串常數各寫各的 | ghidra 0x5026C-0x50282；src src/rsrc/rsrc.c:42；src src/table/strtab.c:12-55 | 修改 | 原寫 Ghidra 的一個字串項目會涵蓋相鄰幾個常數，並舉 `IRQ` 為例；現在 Ghidra 中它們是各自的項目，沒有任何字串項目內含另一個字串。原寫 `src/` 不另外定義具名全域，與 `src/table/strtab.c` 不符，改成各寫自己的字串 |

## L173-180 7:1e555b193103

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 原版以絕對位址引用字串 | ghidra 0x1F84D fd2_load_and_fade_in_cinematic_image | 修改 | 補上實例的位址；載入時由 fixup 重定位 |
| File not found 的實證 | commit f44a0a113 | 修改 | 原寫成 `fd2_load_dat_resource` 把位址寫死；寫死的是呼叫它的 9 處 |

## L184-186 3:47b01bcaa7fb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| WPP386 依定義的先後連續排列全域、不插填充 | repo tools/compiler_id/test_compiler_id.py:1148-1169；run 以目前建置的 `fd2.map` 比對 src/ 各檔定義的 317 個全域：每個檔的已初始化與未初始化全域都依定義的先後排列 | 修改 | 原寫 Watcom 都是如此；WCC386 對未初始化全域不是。刪去 `uint32` 的寫法例子，src/ 用的是指標型別 |
| data_fd2_animation_ani_decoder_dst_buf 在不對齊的位址 | ghidra 0x52762 data_fd2_animation_ani_decoder_dst_buf；src src/anim/anidec.c:55-61 data_fd2_animation_ani_decoder_dst_buf | 保留 |  |

## L190-205 15:abbf402d183c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相鄰的全域當陣列用時要定義成一個陣列或結構 | repo tools/compiler_id/test_compiler_id.py:1148-1169；repo tools/compiler_id/micro/bss.c；repo tools/compiler_id/micro/bssdecl.c | 保留 |  |
| 熾炎刀的實證 | ghidra 0x29CB4-0x29CC2 fd2_animate_bg_scroll_right_transition；commit 329ca2abb；src src/anim/anicine.c:55-64 data_fd2_battle_special_cinematic_bg_layers | 修改 | 原寫宣告成 `uint32 …[3]`；src/ 現在是 `uint8 *` 陣列，元素數寫常數；法術正名是熾炎刀 |
| 28 byte 的 union REGS | ghidra 0x53A8D data_fd2_input_int16_regs；src src/include/input.h:66-68；commit 4ca8ad0 | 保留 |  |
| 以 wlink map 驗證排列 | repo tools/fd2_build/build_fd2.py | 保留 |  |

## L209-214 6:4d2165bb1408

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 被當成一塊存取的資料合併成一個項目 | ghidra 0x5410B data_fd2_battle_special_cinematic_bg_layers；repo rebuild_info/src_conventions.md:113-135 | 修改 | 原寫 src/ 寫成 `static <type> name[N]`；src/ 的全域不是 static，改成「單一的陣列或結構」 |

## L218-226 8:b8c7196b5031

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 索引要落在宣告範圍內、折疊基底的判準 | ghidra 0x30EE1 fd2_run_revive_menu_main；ghidra 0x5266B data_fd2_ui_per_job_revive_cost_table；ghidra 0x5265F data_fd2_dialog_shop_inventory_full_dialog_text_id_table | 保留 |  |

## L228-232 5:52337846f1db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 教會復活收費的實證 | ghidra 0x30B5A fd2_render_revive_members_grid；ghidra 0x30EE1 fd2_run_revive_menu_main；commit 68bddc104；src src/ui_menu/promote.c:933 | 修改 | 原寫重建版把兩個符號隔開 0x2E4 bytes；那是當時的建置，目前不同，改成「不相鄰」 |

## L234-245 10:ae1b3e064040

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 暴擊率表的定義域 | ghidra 0x1EE0C；ghidra 0x2A0E5；ghidra 0x5239B-0x523B6 data_fd2_battle_job_crit_rate_table；src src/battle/battle.c:556；src src/table/btltab.c:232-240 data_fd2_battle_job_crit_rate_table；ghidra 0x61AF9；ghidra 0x61DA1 | 修改 | 原寫「沼澤怪 Dakuse 會物理攻擊」，把沼澤怪物與達克塞混成一個；敵方資料表第 53 筆與角色基本資料第 28 筆是兩個單位，職業都是 0x1C |
| 魔法抗性表索引 27 的值是 7 | ghidra 0x51F96-0x52005；ghidra 0x1C76E-0x1C77A fd2_calc_magic_damage | 保留 |  |
| 掃描工具能查 (a)、不能查 (b)；掃不到的寫法見工具的限制 | repo tools/oob_index_audit/scan_oob_index.py；repo tools/oob_index_audit/_index.md；run `python tools/oob_index_audit/scan_oob_index.py`：越界三類與 `UNKNOWN_SIZE` 都是 0 筆 | 修改 | 補上 `UNKNOWN_SIZE` 的意義與限制的連結 |
| eqcheck 看不出這類修正，要讀 fixup 的符號名 | repo tools/src_refine/eqcheck.py:10-41；repo rebuild_info/build_test/workflow.md:52-62 | 修改 | 做法的連結改指向寫有步驟的文件，並註明在 DOSBox-X 內執行 |

## L249-251 3:f4aeadb0cb45

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 落入的結構與成因 | run Ghidra 逐函式找最後一條指令會落入下一個函式入口的位置：遊戲函式 13 處，其餘在 CRT 與 AIL；repo rebuild_info/original_compiler.md:504-517 | 修改 | 原寫分六種模式；AIL 的那一種不成立（見「刪除」），剩五種 |

## L255-258 4:237b0c168e0c

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 共用結尾的例子 | ghidra 0x10B3E fd2_load_chapter_battle_data；ghidra 0x10B43-0x10B4D fd2_noop_stub_b43；ghidra 0x35316 fd2_chapter_event_handler_34__ch23_spawn_cutscene；ghidra 0x353C9 fd2_chapter_event_handler_36__ch24_reinforcement；ghidra 0x353CC-0x353D9 fd2_delay_400ms；repo tools/compiler_id/data/no_probe.tsv | 修改 | 原來把 handler 34、36 歸在「只有開頭」；它們先做完自己的事才落入最後一次呼叫。原引用的兩句 src/ 註解已不存在，刪去；free 結尾的例子改成 0x10B43 |
| src/ 在每個函式結尾寫出相同效果 | src src/field/chevt2.c:335-349 fd2_chapter_event_handler_36__ch24_reinforcement；src src/field/chevt2.c:219-230 fd2_chapter_event_handler_34__ch23_spawn_cutscene | 保留 |  |

## L262-265 4:44510cd71978

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fd2_play_palette_fade_to_black 與它的迴圈 | ghidra 0x1F87A-0x1F87F fd2_load_and_fade_in_cinematic_image；ghidra 0x1F882-0x1F88F fd2_play_palette_fade_to_black；ghidra 0x1F503-0x1F524；src src/gfx/palette.c:537-558 fd2_play_palette_fade_to_black | 修改 | 原寫它是另一個函式迴圈的包裝；迴圈是它自己的，只是排在入口之前，前一個函式則以落入代替呼叫 |

## L269-277 7:89b1f4097bbf

commit：b47fb8975

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只有開頭的三個入口 | ghidra 0x205B4-0x205B9 fd2_check_battle_end_default_handler；ghidra 0x348FC-0x34901 fd2_chapter_event_handler_18__ch7_captain_defeat；ghidra 0x34BE2 fd2_chapter_event_handler_20__ch10_ally_spawn；ghidra 0x34BE7 fd2_spawn_group_1_and_show_dialog_page_1 | 修改 | 原列四個章節事件 handler（其中一個名稱已不存在）；34、36 不屬於這一種，並補上漏掉的 `fd2_check_battle_end_default_handler` |
| src/ 的寫法 | src src/battle/btl_turn.c:400-403 fd2_check_battle_end_default_handler；src src/field/chevt1.c:1044-1050 fd2_chapter_event_handler_18__ch7_captain_defeat；src src/field/chevt1.c:1394-1401 fd2_chapter_event_handler_20__ch10_ally_spawn | 保留 |  |

## L281-282 2:54ea8b83178a

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走不到的落入都在 CRT | ghidra 0x3CB8C；ghidra 0x3CB91 __exit；ghidra 0x36E08 _exit；ghidra 0x3CBBD-0x3CBC3 __exit_with_msg | 修改 | 原寫 src/ 把它們各寫成 C 函式；它們從程式庫連結，src/ 沒有。補上 `_cstart_` |

## L286-289 4:0dcdf2643b80

commit：941e4d48b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 間接 JMP 的分布 | ghidra 0x49D98 __int7；ghidra 0x3C849；ghidra 0x40409 AIL_internal_dig_driver_configure；ghidra 0x405D9 AIL_internal_dig_driver_configure；ghidra 0x41574 AIL_internal_minimum_sample_buffer_size_inner；ghidra 0x4185A AIL_internal_voc_dispatcher；ghidra 0x3EDC1；ghidra 0x3EDA5；run Ghidra 走訪全部指令數間接 JMP：`__int7` 62、`IF@SIN` 1、AIL 6、遊戲 0 | 修改 | 原寫共 63 條、CRT 57 條全在 `__int7`；重數是 69 條、CRT 63 條。AIL 的 6 條中有兩條跳到暫存器中的位址，不經過表 |
| 遊戲的 `switch` 沒有編成跳躍表 | run Ghidra 走訪全部指令：遊戲函式沒有間接 JMP | 保留 |  |
| 程式碼段中不屬於函式的範圍 | repo rebuild_info/link/code_coverage.md | 改成連結 | 原寫跳躍表清單在 `pool_classification.md`，那裡沒有這份清單 |

## L293-297 4:2c9930ccb9de

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有自動或暫時的名稱 | run Ghidra 的全部函式中以 `vendor_`、`FUN_` 開頭的 0 個，`src/` 中也沒有 | 保留 |  |
| 順序落入以 C 控制流表達 | ghidra 0x4E34D fd2_pathfind_neighbor_step_with_tiebreak；ghidra 0x4E39C fd2_pathfind_neighbor_step_with_tiebreak；repo rebuild_info/src_conventions.md:41-62 | 修改 | 原寫 Watcom 不保證原始碼順序；函式在目的檔中依定義的先後，而且有一處手寫組語的跳躍靠這個順序 |

## L301-306 6:0d2cf6121358

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相關文件的指引 | repo rebuild_info/equivalence/pool_classification.md；repo rebuild_info/equivalence/watcom_abi.md；repo rebuild_info/crt/symbol_inventory.md；repo rebuild_info/verification.md；repo rebuild_info/build_test/playtest_bugs.md | 修改 | 刪去「四種驗證手段」的列舉，補上折疊基底一類 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| AIL 的 voc 分派函式由前一個函式做初始化後落入迴圈（模式 F） | ghidra 0x41834-0x41A8A AIL_internal_voc_dispatcher | 刪除 | `XOR EBP,EBP` 與迴圈在同一個函式之內，前面的 0x4180B 是 `RET`，沒有函式之間的落入；它由 `ailv3.lib` 連結 |
| 資料片段不輸出成函式（結構性不變式第 3 項） | repo rebuild_info/link/code_coverage.md | 刪除 | 與模式 E 重複 |
| 全 binary 間接跳躍的查核工具與結論見 `tools/program_analysis/jump_table_audit/` | commit fdcb37b54 | 刪除 | 那裡只有做法，沒有結論；數字已直接寫在模式 E |
