# rebuild_info/verification.md

判斷者：agent
commit：5cc4e4942

## L3-5 3:5febaf1337f5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| binary 層與 runtime 層的手段各做什麼 | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py；repo tools/fd2_play/compare.py；repo tools/wgd/cases.py | 修改 | 原寫「四種手段，兩種在 binary 層」，但本檔的關卡還有組語逐條比對、計數等，數目對不上；改成不寫數目 |

## L9-10 2:8ae8d1092df2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只改名稱用 eqcheck，只改註解用 hash_check | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py | 修改 | 原寫「`src_refine` Stage 2 對 symbol 改名時」與「一般 src/ 改動用 byte-identical」；前者是已結束的階段名稱，後者與下面的關卡表不符 |

## L12-18 7:aa4985700f77

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| wlink 寫出 fixup record 的次序隨名稱改變，multiset 不變 | commit 121320714；repo tools/src_refine/eqcheck.py | 修改 | 原寫「依 symbol 名排序」；實測只證明次序隨名稱改變，沒有證明是排序 |
| 資料重定位改變 fixup site 值與 target 欄 | commit 9f2eea31b；repo tools/src_refine/eqcheck.py | 保留 |  |
| 效果 1 的映像相同，效果 2 只移動資料 | commit 121320714；commit 9f2eea31b | 修改 | 原寫兩者對載入後的映像都無影響；資料移動後映像的位址不同，只是行為不變 |
| WCC386 的 _BSS 順序隨宣告改變，WPP386 依定義先後 | repo tools/compiler_id/test_compiler_id.py；repo tools/compiler_id/micro/bss.c；repo tools/compiler_id/micro/bssdecl.c；commit c7ec68287 | 修改 | 刪去「64 個目的檔」的單次實測數字，改指固定這件事的測試 |
| 只有 ail/dllload.c 用 WCC386，它沒有未初始化的全域 | repo tools/fd2_build/build_fd2.py；repo src/ail/dllload.c；run 讀正式建置的 wlink map：`ail/dllload.c` 的 `_BSS` 是 0 byte、`_DATA` 是 0xC byte | 修改 | 原寫這個檔會有效果 2；它的三個全域都有初值，依同一機制沒有東西會被重排 |

## L20-24 5:496750ebd720

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| STRICT 與 RELOC 的判定、LE 表界即時解析 | repo tools/src_refine/eqcheck.py；run `python tools/src_refine/eqcheck.py`，exit 0，PASS[STRICT] | 修改 | 「兩級通過」易誤讀成兩級都要過，改成通過任一級；「真的改到的 byte 都落在 fixup site 之外」與盲點矛盾，改成只有 fixup site 以外的改動會被抓到 |

## L26-28 3:e5cb01eb88f0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| RELOC 看不出換掉 fixup 指向的符號 | repo tools/src_refine/eqcheck.py；repo rebuild_info/equivalence/rules.md | 修改 | 改成 Markdown 連結；只保證位元組差異的是 `PASS[RELOC]`，STRICT 會比對 fixup site 的值 |

## L30-30 1:55186d639221

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用法與 baseline 檔的位置 | repo tools/src_refine/_index.md；repo tools/src_refine/data/baseline_eq.json | 保留 |  |

## L34-41 6:c9876b8fad6d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| replay 的用途 | repo tests/play/replay.c；repo tests/play/capture.c | 修改 | 刪去「原封不動」：讀 tick 的函式在 replay 版不同 |
| 編譯器與旗標相同，另加 -DFD2_REPLAY 與 tests/play 的程式 | repo tools/fd2_play/build_replay.py；repo tools/fd2_build/build_fd2.py | 修改 | 原寫這是「唯一差別」；連結設定也不同（沒有正式版的兩個 `reference`） |
| 四個檔有 hook | src src/life/main.c:127-138 main；src src/input/input.c:29-31 fd2_check_keyboard_buffer_nonempty；src src/anim/aniend.c:273-275 fd2_title_attract_and_main_menu；src src/save/save.c:676-678 fd2_save_slot_selector_ui | 保留 |  |
| BIOS_TICK_WORD 在 replay 版改成虛擬時鐘 | src src/include/common.h:789-801 | 修改 | 原來沒有列這一處差別 |

## L43-45 3:4874b35b6f41

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有 hook 或讀 tick 的函式機器碼不同 | src src/include/common.h:789-801 | 修改 | 原寫「replay 測到的 codegen 與出貨版完全相同」，不成立：讀 tick 的函式多一個呼叫 |
| replay 建置也跑組語逐條比對 | repo tools/fd2_play/build_replay.py | 保留 |  |

## L47-47 1:2dc42c771eb3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用法與 hook 清單的位置 | repo tools/fd2_play/_index.md；repo tests/play/harness.md | 修改 | hook 清單在 `tests/play/harness.md`，改正引用 |

## L51-52 2:36a66a7fdd52

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用腳本驅動 replay 版並比對凍結的 golden | repo tools/fd2_play/run_play.py；repo tools/fd2_play/compare.py；run `python tools/fd2_play/run_play.py`，exit 0 | 保留 |  |

## L54-60 7:d0b55674812b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 放檔、silent 啟動、鍵盤環注入 | repo tools/fd2_play/run_play.py；repo tests/play/replay.c | 保留 |  |
| FB、PAL、ST 三種 dump 與 16 個 int32 header | repo tests/play/capture.c | 保留 |  |
| 決定論靠虛擬時鐘與輪詢時注入 | repo tests/play/replay.c；src src/include/common.h:789-801；src src/input/input.c:29-31 fd2_check_keyboard_buffer_nonempty | 修改 | 原寫「選單確認鍵看 ASCII」是決定論機制；那只是按鍵內容，讓等待不依真實時間的是輪詢時注入 |
| 色盤循環的組語版直接讀真實 tick | src src/gfx/palette.c:220-248 fd2_update_palette_cycle_anim；src src/input/input.c:125-141 fd2_read_bios_midnight_tick | 保留 |  |
| PALnn 只用來轉圖，不比對 | repo tools/fd2_play/compare.py；repo tools/fd2_play/fb2png.py；repo rebuild_info/equivalence/rules.md | 修改 | 引用改成 Markdown 連結 |

## L62-64 3:8efa2dbcb034

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| framebuffer 容許 0 個不同像素、state 逐 byte 相同 | repo tools/fd2_play/compare.py；run `python tools/fd2_play/run_all.py --cov --build`，exit 0，5 個場景都 PASS | 修改 | 補上容許值預設 0，它是不同像素的比例；檔案清單不同也不通過 |
| combat_attack 的傷害 oracle | repo tools/fd2_play/expect.py；repo tests/play/scenarios/combat_attack.json；run `python tools/fd2_play/expect.py --scenario combat_attack`，exit 0 | 保留 |  |
| run_all.py 跑整個套件 | repo tools/fd2_play/run_all.py；commit 57c44b3fd | 保留 |  |

## L66-68 3:4d837045ca42

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| golden 不是與原版一致的證據 | repo tools/fd2_play/compare.py；repo tools/fd2_play/build_replay.py | 保留 |  |
| golden 負責畫面比對與傷害 oracle | repo tools/wgd/snapshot.py；commit c4c33c1d4 | 保留 |  |

## L70-70 1:b35cecd9a573

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用法的位置 | repo tools/fd2_play/_index.md | 保留 |  |

## L74-75 2:34a213db94b4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以未修改的原版當正解 | repo tools/wgd/dosrun.py | 修改 | 原寫 `~FD2.EXE`，沒有這個檔；工具用的是 `fd2_game_files/FD2.EXE`。「證明忠實複刻」改成「檢查是否一致」 |

## L77-81 5:72ee7d4bfe9d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以 DGROUP 的 CONST 簽章定位 | repo tools/fd2_diff/extract_state.py | 保留 |  |
| 輸出與 STnn header 欄位順序相同，亂數種子讀不到 | repo tools/fd2_diff/extract_state.py；repo tests/play/capture.c；src src/include/battle.h:338 data_fd2_shared_rng_seed | 修改 | 原寫 layout「完全相同」；種子在另一個 LE 物件，這個工具印 n/a。該物件不叫 FAR_DATA，改稱 object 3 |

## L83-87 5:386e3a95ff7a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Memory 元件的版面與標頭 136 byte | run 讀 save-state 的 `Memory` 元件：17055880 − 16777216 − 16384 − 262144 = 136；repo tools/wgd/snapshot.py | 保留 |  |
| 堆積指標就是實體位址 | repo tools/fd2_diff/extract_state.py；repo tools/wgd/snapshot.py | 保留 |  |
| 四個區塊與存檔相同 | repo tools/fd2_diff/verify_battle_saves.py；commit b87093165；run `python tools/fd2_diff/verify_battle_saves.py --only 8,23`，exit 0 | 保留 |  |
| 區塊集合與長度與 DUMPMEM 一致 | repo tests/play/replay.c；repo tools/fd2_diff/extract_state.py | 保留 |  |

## L88-93 6:6e79f5d163af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| Vga 元件的版面與平面交錯 | repo tools/wgd/snapshot.py；run 讀 save-state 的 `Vga` 元件，2641736 byte | 保留 |  |
| 踏步每次呼叫就前進一格 | src src/gfx/palette.c:316-340 fd2_tick_map_anim_phases；commit c4c33c1d4 | 修改 | 原寫格數「取決於一個 tick 內迴圈轉幾圈」；程式是每次呼叫前進一格，而戰場待命每個 tick 只重畫一次，所以改寫成程式的行為 |
| 加速與不加速的踏步不同、讀鍵 tick 不同、判準會誤報 | commit c4c33c1d4 | 保留 |  |

## L94-98 5:c77f24bddc0d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 標題圖不看按鍵、開場動畫可結束、長圖可直達選單 | src src/anim/aniend.c:100-138,217-219 fd2_title_attract_and_main_menu；src src/anim/anispell.c:77-91 fd2_play_ani_file_animation_sequence | 修改 | 原寫「有些場景的按鍵跳過片頭、有些不被讀取」；依程式寫出每一段 |
| 插入的動畫每格清空緩衝區，選單前再清空 | src src/anim/anispell.c:86-90 fd2_play_ani_file_animation_sequence；src src/anim/aniend.c:228,249 fd2_title_attract_and_main_menu | 修改 | 原寫按鍵「不會被讀取」；其實是被丟掉 |
| 片頭全長約半分鐘 | run 以 `ANI.DAT` 的格數乘延遲加上捲動的延遲重算，約 29 秒（未含淡入淡出與載入）；commit b87093165 | 修改 | 原寫約 33 秒；重算少了載入時間，只能確認約半分鐘 |
| Esc、Up、Enter 的讀檔序列 | src src/anim/aniend.c:283-303 fd2_title_attract_and_main_menu | 修改 | 原寫繞到「第 3 項」；繞到的是最後一項，項數依存檔而定 |

## L99-102 4:353c7763f510

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| autotype 的限制 | commit 2d0681a0d | 修改 | 刪去除錯過程的細節，保留原因與限制 |

## L103-108 6:559d99ddbe0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| TSR 掛 INT 1Ch，把鍵寫進 BIOS 緩衝區 | repo tools/wgd/keyinj.S | 保留 |  |
| 原版只透過 BIOS 讀鍵 | src src/input/input.c:25-38 fd2_check_keyboard_buffer_nonempty；src src/input/input.c:266-267 fd2_wait_input_with_recruitment_repaint | 保留 |  |
| 固定 cycles 可重現；turbo 的倍率 | commit 2d0681a0d；repo tools/key_timing/measurement.md；run `python tools/key_timing/key_timing.py diff ch01_new_game --sides orig,orig2`，exit 0，沒有鍵不同 | 修改 | 「可重現的條件」一節在 `measurement.md`，改正引用 |
| run_original.py 也用這支 TSR | repo tools/fd2_diff/run_original.py；repo tools/wgd/dosrun.py | 保留 |  |

## L109-122 14:0ae99764a4fe

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個等待迴圈抽亂數的時機 | src src/input/input.c:640-693 fd2_wait_for_input_dialog_with_blink；src src/input/input.c:349-405 fd2_wait_input_with_town_menu_blink；src src/dialog/dialog.c:904-1011 fd2_dialog_yes_no_prompt_loop | 修改 | 原寫倒數歸零就再抽；歸零時先閉眼，下一步睜眼才抽 |
| 一次一鍵的送鍵規則 | repo tools/wgd/keyinj.S | 保留 |  |
| 確認框的方向鍵不結束呼叫，眨眼跨鍵累積 | src src/dialog/dialog.c:964-1098 fd2_dialog_yes_no_prompt_loop；commit 5efc6d556 | 保留 |  |
| 城鎮巨集連續上限 2 個 | repo tools/wgd/townmenu.py | 保留 |  |
| CH01 巨集的檢查點逐 byte 一致 | commit 2d0681a0d；commit ad964e037 | 修改 | 原寫「第 0 章」；章號從 1 起算 |
| 速度差異由計數與整局計時驗證 | repo tools/timing/timing.py；repo tools/key_timing/key_timing.py | 保留 |  |

## L123-135 13:1033dac010b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 地點選單不抽亂數、不理會 Esc | src src/field/chtrans.c:434-505 fd2_chapter_transition_menu | 保留 |  |
| 商店、教會、酒店的等待都抽亂數 | src src/ui_menu/shop.c:93 fd2_shop_menu_input_loop；src src/ui_menu/promote.c:125 fd2_revive_member_select_loop；src src/ui_menu/chintro.c:38 fd2_town_facility_menu_input_loop；src src/input/input.c:349-405 fd2_wait_input_with_town_menu_blink | 保留 |  |
| 服務內按 Esc 會退出 | repo tools/wgd/townmenu.py；commit 5efc6d556 | 保留 |  |
| 編成畫面不抽亂數，是／否對話會抽 | src src/input/input.c:249-276 fd2_wait_input_with_recruitment_repaint；src src/field/chtrans.c:384 fd2_chapter_transition_menu；src src/dialog/dialog.c:904 fd2_dialog_yes_no_prompt_loop；ghidra 0x2CBF7 fd2_chapter_transition_menu；ghidra 0x526B9 data_fd2_chapter_no_town_flag_table；src src/field/chtrans.c:372-384 fd2_chapter_transition_menu | 修改 | 原寫「戰鬥章的存檔嗎」；問存檔的條件是 0x526B9 的旗標不為 0，表中是第 23～25、28～30 章 |
| 存檔欄位選單依參數決定等鍵方式 | src src/save/save.c:673-690 fd2_save_slot_selector_ui；src src/save/save.c:523 fd2_load_state_from_selected_slot；src src/ui_menu/chintro.c:336 fd2_run_town_tavern_menu；src src/life/main.c:280 fd2_main_menu_dispatcher；src src/field/chtrans.c:393 fd2_chapter_transition_menu | 修改 | 原來沒有寫；標題讀檔與沒有城鎮的章節存檔不抽亂數，是「所有等待都抽」的例外 |
| 標題主選單直接以 INT 16h 等鍵 | src src/anim/aniend.c:271-304 fd2_title_attract_and_main_menu | 保留 |  |
| 三塊堆積區塊不是遊戲狀態 | ghidra 0x25D3D main；ghidra 0x25D61 main；repo rebuild_info/records/exceptions/town-consumed-flags.md；repo rebuild_info/records/exceptions/boot-title-heap-residue.md；repo rebuild_info/records/exceptions/new-game-roster-position-bytes.md | 修改 | 原寫旗標區塊在城鎮階段「尚未寫入」；打完一場再回城鎮時裡面留著上一場的旗標，改成城鎮階段沒有用到 |

## L136-140 5:71bf95d49d35

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| runtime_char 換成 malloc(0xA0) | ghidra 0x1FA78 fd2_title_attract_and_main_menu；src src/anim/aniend.c:139-142 fd2_title_attract_and_main_menu | 保留 |  |
| 回合數與人數保留，旗標清 0 再設回 1 | src src/life/main.c:145-150 main | 修改 | 原寫旗標也「保留戰敗前的值」；程式是清成 0 後設回 1 |
| 以可用長度為上限讀取 | repo tools/wgd/snapshot.py | 保留 |  |
| 殘值依例外紀錄不比對 | repo rebuild_info/records/exceptions/title-attract-runtime-char.md | 保留 |  |

## L141-143 3:bec4a5e86ba2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 判定要兩張以上、跨過中點 | repo tools/wgd/decode.py；commit c6e2983d9 | 保留 |  |
| 200 與 500 tick 的窗口 | commit 3cd4afd1c；repo tools/wgd/macro.py | 保留 |  |

## L144-147 4:151fe50a28a2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 3533 個檢查點有 3530 個判定得出 | commit ad964e037 | 保留 |  |
| 同時 8 個時的結果 | commit c6e2983d9 | 保留 |  |

## L148-153 6:fd9947e39487

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 重建版沒有 FAR_DATA | run 讀兩支 EXE 的 LE 物件表：原版 3 個物件，重建版 2 個；run 讀正式建置的 wlink map：全部資料段都在 DGROUP | 修改 | 原寫沒有「FAR_DATA」；原版的那個物件改稱 object 3 |
| 以 64 byte 簽章投票定位、符號位置的來源 | repo tools/wgd/snapshot.py | 保留 |  |
| 涵蓋的層級與位元圖的位置 | repo tools/wgd/blockcov.md；repo tools/fd2_play/usage.md；repo tools/fd2_play/golden_cov.py；run `python tools/wgd/blockcov.py verify`，exit 0 | 修改 | golden 函式名單的規則在 `usage.md`，改正引用 |

## L154-156 3:c30946264bd4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有音效卡，兩個旗標都是 0 | repo tools/wgd/dosrun.py；run 讀原版與重建版的 save-state，兩個旗標都是 0 | 修改 | 原寫原因是設定沒有指定音效卡與 `BLASTER`；真正的原因是 `-silent` 模式沒有音效卡 |
| 不執行音樂與音效的載入與播放 | src src/audio/audio.c:36-48 fd2_set_bgm_track_with_fade；src src/life/main.c:72-82 main | 保留 |  |

## L158-160 3:0a7c7db89acd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 相符即證明該段流程一致 | repo tools/wgd/cases.py；repo rebuild_info/records/_index.md | 保留 |  |
| extract_state.py 的欄位契約 | repo tools/fd2_diff/extract_state.py | 保留 |  |

## L162-169 8:fa2eabb048e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整局差分的入口與比對欄位 | repo tools/wgd/snapshot.py；repo tests/play/capture.c；repo tools/wgd/output.md | 保留 |  |
| fd2_diff 三支腳本 | repo tools/fd2_diff/run_original.py；repo tools/fd2_diff/extract_state.py；repo tools/fd2_diff/verify_battle_saves.py；repo tests/saves/_index.md | 保留 |  |

## L171-175 5:5241330bae29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式級模擬差分的做法 | repo tools/emu/emu.py；repo tools/emu/_index.md；run `python tools/emu/emu.py run fd2_calc_magic_damage --spec rebuild_info/records/emulation/fd2_calc_magic_damage.md`，exit 0，三章各 48384 次執行，0 個不一致 | 保留 |  |

## L179-192 13:8c99c6a360a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 警告、C++ 名稱、程式碼物件中的資料符號都算建置失敗 | repo tools/fd2_build/build_fd2.py；repo tools/fd2_play/build_replay.py；run `python tools/fd2_build/build_fd2.py`，exit 0 | 保留 |  |
| W106 的寫法 | commit ba39c6928 | 保留 |  |
| 組語逐條比對與不跑的建置 | repo tools/asm_align/asm_align.py；repo tools/asm_align/_index.md；repo tools/wgd/blockcov.py；repo tools/fd2_play/build_replay.py；repo tools/timing/timing.py；repo tools/shared_cache/shared_cache.py；repo tools/src_ghidra_refine/proto_asmalign_build.py | 修改 | 原來漏列從主線 commit 重建的建置與只供工具或測試的建置；涵蓋率版的理由補上編譯的是可攜 C 版；區塊涵蓋率版比對的對象原寫正式建置，`blockcov.py` 的 `build` 比的是它自己另外建置的參考版 |

## L194-200 6:f962e3043b62

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三級關卡 | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py；repo tools/code_compare/code_compare.py | 保留 |  |

## L204-209 5:ffbadaef4e7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| hash_check.py 的輸出 | run `python tools/src_refine/hash_check.py`，exit 0，PASS byte-identical-to-baseline；repo tools/src_refine/data/baseline_hash.txt | 保留 |  |

## L213-218 5:5e527f81f793

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| eqcheck.py 的輸出 | run `python tools/src_refine/eqcheck.py`，exit 0，PASS[STRICT] | 保留 |  |

## L222-225 4:40810171d3db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 改寫在 worktree 進行，兩條佇列都過才算完成 | repo tools/rewrite_run/merge_queue.py；repo tools/rewrite_run/ghidra_sync.py | 保留 |  |

## L229-237 7:1a97b95d17a6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 機器碼比對的指令與輸出 | run `python tools/code_compare/code_compare.py compare base workspace/fd2_build/exe`，exit 0，ALL SAME；repo tools/code_compare/code_compare.py | 保留 |  |
| 受影響函式的定義 | repo tools/code_compare/output.md | 保留 |  |

## L239-243 5:12c3ccf62f08

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快速通道的條件 | repo tools/rewrite_run/merge_queue.py；repo tools/rewrite_run/rewrite.wf.js | 修改 | 「第 3 階段的找差異步驟」改成指出它所在的提示檔；原寫只跑點名，但 `transcribe.py`、`renames.py` 與時序關卡在快速通道也要跑 |

## L244-253 10:c1d823d93460

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 沒有計數規格就拒絕收件 | repo tools/rewrite_run/merge_queue.py | 保留 |  |
| 原型、enum 寬度、型別前綴、標頭數的檢查 | repo tools/ghidra_align/ghidra_align.py；repo tools/english_check/english_check.py；repo tools/rewrite_run/merge_queue.py | 修改 | 原引用的「一個 enum 只註明在一種寬度上」不是 `src_conventions.md` 的標題，改指所在的節 |

## L254-256 3:b9a63ee8809c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 完整路徑的條件與結束碼 1、2 | repo tools/code_compare/code_compare.py；repo tools/rewrite_run/merge_queue.py | 保留 |  |

## L258-265 7:911c8532b987

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 送件的選項 | repo tools/rewrite_run/merge_queue.py；commit 869b35f78；repo tools/rewrite_run/static_only.py | 保留 |  |

## L269-287 13:c28a6fd43a36

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 組語逐條比對單獨執行 | run `python tools/asm_align/asm_align.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0，68 個函式 fail=0；repo tests/asm_align/_index.md | 保留 |  |
| 改到的 C 函式要查條件跳躍的號性；它列出的地方是行為差異；結束碼不表示有沒有差異 | repo tools/compiler_id/signedness.py:1-18；run `python tools/compiler_id/signedness.py fd2_game_main_loop`，exit 0，只印總數 | 修改 | 新增；原來只寫在派工提示中 |

## L289-314 23:2f107fea69ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 點名的指令與三個選項 | run `python tools/rollcall/rollcall.py --complete classify,functions,review --overlap --transcribed`，exit 0，failures 0；repo tools/rollcall/rollcall.py | 修改 | `records/_index.md` 沒有「review/」這個標題，改成現有的標題 |
| 依改名紀錄換回名稱 | repo tools/rollcall/rollcall.py；repo tools/rewrite_run/problems.md | 保留 |  |
| 紀錄的 target 與資料物件紀錄同步 | repo tools/data_design/transcribe.py；repo rebuild_info/records/_index.md | 保留 |  |
| transcribe.py 與 renames.py | run `python tools/data_design/transcribe.py --complete --settled`，exit 0，failures 0；run `python tools/data_design/renames.py`，exit 0 | 保留 |  |

## L316-342 23:085f211d8219

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 挑案例只看有沒有進入函式 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage`，exit 0，挑出 12 個案例 | 保留 |  |
| 以 EXE 的 sha256 檢查、改變的區塊三種結果 | repo tools/wgd/cases.py | 保留 |  |
| 到牆鐘時限而中止時結束碼 1，看不出行為是否不同 | repo tools/wgd/cases.py；repo tools/wgd/wgd.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，exit 1：12 個案例中 10 個全部一致，`ch30_macro_1` 與 `ch30_macro_2` 的重建版到時限而中止，已判定的檢查點都一致；run `python tools/wgd/cases.py run ch30_macro_1 ch30_macro_2 --cov --jobs 1`，exit 0，單獨重跑這兩個案例，41 個與 42 個檢查點全部一致 | 修改 | 原來沒有寫逾時怎麼算 |
| 兩種理由分開標示 | repo tools/rewrite_run/static_only.py | 保留 |  |
| 行為修正另跑最短的 12 個 | repo tools/wgd/cases.py | 保留 |  |
| 名單只由合併佇列與里程碑寫入 | repo tools/rewrite_run/merge_queue.py；repo tools/wgd/cases.py | 保留 |  |

## L344-352 8:ec07425d9d2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 第 2 層的對象、規格與快照 | repo tools/rewrite_run/merge_queue.py；repo tools/emu/emu.py；repo tools/shared_cache/shared_cache.py | 保留 |  |

## L354-365 11:02f90b7d6621

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 待補第 2 層的登記、寫入與移除 | repo tools/rewrite_run/merge_queue.py；repo tools/emu/spec.md；repo rebuild_info/records/emulation/layer2_pending.tsv | 修改 | 過場類判準的「配置記憶體」改成大到要向 DOS 擴充堆積的配置：快照的堆積有空間時 `malloc` 照常執行，不需要替身 |
| 結案時清單必須是空的 | repo tools/rewrite_run/problems.py；run `python tools/rewrite_run/problems.py check`，exit 0 | 修改 | 「第 3 階段結案」改成「改寫流程結案」 |

## L367-377 9:33e3cae53932

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計算類函式走快速通道也要跑第 2 層 | repo tools/rewrite_run/merge_queue.py | 保留 |  |
| 有號參數要列負值 | repo tools/emu/emu.py；repo tools/emu/spec.md | 保留 |  |
| snap 與 run 的參數 | repo tools/emu/emu.py；run `python tools/emu/emu.py snap --chapters 2,5,26`，exit 0 | 保留 |  |

## L379-401 20:ed0ecc3ef428

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 手寫組語函式的計數與輸入輸出差分 | repo tools/timing/timing.py；repo tools/func_io/func_io.py；run `python tools/timing/timing.py snap --chapters 1,2`，exit 0；run `python tools/timing/timing.py count tests/timing/advance_rng_state.md --sides orig,rebuild`，exit 0；run `python tools/func_io/func_io.py snap --sides orig,c --chapters 1,2`，exit 0；run `python tools/func_io/func_io.py run tests/func_io/clear_keyboard_buffer.md --sides orig,c`，exit 0 | 保留 |  |
| 時序敏感的 C 函式與 loops | repo tools/timing/timing.py；run `python tools/timing/timing.py loops fd2_wait_for_input_with_idle`，exit 0 | 保留 |  |
| 補拍快照與 reach.py | repo tools/state_snap/state_snap.py；repo tools/state_snap/reach.py；repo tests/timing/snap/_index.md；run `python tools/state_snap/state_snap.py take tests/timing/snap/battle_field_menu.md`，exit 0；run `python tools/state_snap/reach.py --chapters 1`，exit 0 | 保留 |  |

## L403-412 10:d6cb5d1df9c1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三種容許的計數差別 | repo tools/timing/timing.py；repo tools/timing/exceptions.md；repo tests/timing/shared_epilogue.tsv；repo tests/timing/register_move.tsv；repo tests/asm_align/flow_exceptions.tsv | 修改 | 原寫合併的對象在 src/ 都不在同一個檔；`fd2_compute_aoe_targets` 的對象在同一個檔，所以只寫重建版無法這樣合併 |

## L413-420 8:dd48fd398a7b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 計數比的是總數 | repo tools/timing/timing.py | 修改 | 「上一點的兩種紀錄」改成「上一點的紀錄」：容許的紀錄有三種 |
| snap 放進快照目錄的建置 | repo tools/timing/timing.py；repo tools/func_io/func_io.py | 保留 |  |

## L421-434 12:8bc3f5407088

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 整局計時固定 7800 cycles、不是關卡 | repo tools/key_timing/key_timing.py；repo tools/key_timing/measurement.md；run `python tools/key_timing/key_timing.py diff ch01_new_game`，exit 0，125 個鍵都相同 | 修改 | 輸出、判讀與可重現的條件在 `measurement.md`，改正引用 |
| 不同的鍵可能只是 tick 邊界翻轉 | commit a152046a6；commit 32354ea66 | 保留 |  |
| 各指令的通過條件 | repo tools/emu/emu.py；repo tools/timing/timing.py；repo tools/func_io/func_io.py；repo tools/state_snap/reach.py | 保留 |  |

## L436-463 23:e53390d0755f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| golden 只跑進入受影響函式的場景 | repo tools/fd2_play/run_all.py；repo tools/fd2_play/golden_cov.py；run `python tools/fd2_play/golden_cov.py select --changes <compare.json>`，exit 0；repo tools/fd2_play/usage.md | 修改 | golden 函式名單的規則在 `usage.md`，改正引用 |
| 單元測試整個跑或不跑 | repo tools/code_emit/unit_scope.py；run `python tools/code_emit/unit_scope.py check <compare.json>`，exit 0，SKIP | 保留 |  |
| 期望值以原版為準、重新凍結的條件 | repo tools/fd2_play/compare.py；repo tools/fd2_play/fb2png.py；commit d33411769；run `python tools/fd2_play/fb2png.py --scenario combat_attack`，exit 0 | 保留 |  |

## L465-466 2:0f9d75a0da0f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| worktree 不改 baseline | repo tools/rewrite_run/merge_queue.py；commit d33411769 | 保留 |  |

## L470-486 14:8f2626d50a4a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 合併的五種結果與 --gates-rerun | repo tools/rewrite_run/merge_queue.py；commit 869b35f78；commit d33411769 | 修改 | 衝突時分支維持的是 rebase 之前的樣子（可能已接過一次主線），不一定是送件時的樣子 |

## L490-494 5:9149e3c4ff12

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 合併後工具做的事 | repo tools/rewrite_run/merge_queue.py；commit 869b35f78；commit fb89876a3 | 保留 |  |

## L498-504 6:3c11b504afa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 對齊的三個指令 | repo tools/rewrite_run/ghidra_sync.py；repo tools/rewrite_run/merge_queue.py；commit 51c38f442；commit d33411769 | 保留 |  |

## L506-521 16:c2fbd02f60f6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| apply 的 LEFT、GLOBAL、REQUEST、CARRIED、REMINDER 與呼叫者複查 | repo tools/rewrite_run/ghidra_sync.py；repo tools/rewrite_run/queues.md | 修改 | 原來漏寫 `GLOBAL` 與 `REQUEST` |
| finish 的條件與 commit | repo tools/rewrite_run/ghidra_sync.py；commit 51c38f442 | 修改 | 原寫先存檔再匯出；程式先匯出快照並檢查 error bookmark，通過才存檔與 commit |

## L525-546 20:b6ca362ecbd3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 里程碑的時機 | repo tools/rewrite_run/rewrite.wf.js | 修改 | 「第 3 階段開始前」「結束時」改成開始派工前、全部單位完成時 |
| 區塊涵蓋名單與完整案例集 | repo tools/wgd/cases.py；commit ad964e037；commit 57c44b3fd；commit 3bb0199de；repo tools/wgd/blockcov.md | 修改 | 時間差原寫 0～1 tick；實測 `ch10_macro_1` 少 2 tick、`ch20_end_turn` 多 1 tick |
| 重產名單後核對「只做靜態 review」清單 | repo tools/rewrite_run/static_only.py；repo tools/rewrite_run/queues.md；run `python tools/rewrite_run/static_only.py check`，exit 0，MISSING 0 | 修改 | 原來的里程碑步驟漏了這一步 |
| golden 與單元測試整套 | repo tools/fd2_play/run_all.py；repo tools/fd2_play/golden_cov.py；repo tools/code_emit/build_test.py；commit 57c44b3fd；commit d33411769；run `python tools/code_emit/build_test.py`，exit 0，gate_pass 為 true、30 個測試通過；run `python tools/fd2_play/run_all.py --cov --build`，exit 0 | 保留 |  |

## L550-557 7:e3d076e2169f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回報、停止派工 | repo tools/rewrite_run/problems.py；repo tools/rewrite_run/rewrite.wf.js | 修改 | 「第 3 階段進行中」改成「改寫流程進行中」 |
| 知識庫的說法另外彙整 | repo tools/rewrite_run/problems.py | 修改 | 刪去暫存清單的路徑與「由翻新的票處理」：路徑不是長存的檔案，票是一次性的安排 |

## L558-563 6:acd5cc605c53

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| add、fix、affected、revisit、verified | repo tools/rewrite_run/problems.py；commit 38e53895f | 保留 |  |
| check 的三個條件 | run `python tools/rewrite_run/problems.py check`，exit 0，no open problem；repo tools/rewrite_run/problems.py | 修改 | 「第 3 階段結案」改成「改寫流程結案」 |

## L567-574 8:f3ec04589842

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOSBox-X 上限 4 個 | run `python tools/dosbox_slots/dosbox_slots.py status`，exit 0，上限 4；repo tools/dosbox_slots/dosbox_slots.py | 保留 |  |
| Ghidra 排隊 | run `python tools/ghidra_slot/ghidra_slot.py status`，exit 0；repo tools/ghidra_slot/ghidra_slot.py；repo tools/ghidra_slot/usage.md | 修改 | 補上例外：前一個工具逾時或被中止後，它的腳本仍在 Ghidra 中執行，後面的等待會算進逾時 |
| 原版結果同時不超過 4 個 | repo tools/wgd/origcache.py | 保留 |  |

## L578-595 14:2981c0134af6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| verify_lib.py 兩種用法與失敗條件 | run `python tools/ail_extract/verify_lib.py`，exit 0，0 differences；run `python tools/ail_extract/verify_lib.py --exe workspace/fd2_build/exe/out/FD2.EXE --map workspace/fd2_build/exe/out/fd2.map`，exit 0，80 個呼叫 0 差異；repo tools/ail_extract/verify_lib.py | 保留 |  |
| 鎖定的內容見 AIL 清單 | repo rebuild_info/ail/inventory.md | 修改 | 改成 Markdown 連結 |
| run_test.py 與 sound_run.py | repo tools/ail_extract/run_test.py；repo tools/ail_extract/sound_run.py；commit 57c44b3fd | 保留 |  |

## L599-610 10:c5837ba77364

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 不經合併佇列的關卡與 baseline 更新 | repo tools/src_refine/eqcheck.py；repo tools/src_refine/data/baseline_hash.txt；commit 57c44b3fd | 修改 | 「第 3 階段以外的票」改成「不屬於改寫單位的工作」；「過期的記錄」改指它實際所在的「區塊涵蓋名單」一節 |
| 已對齊的函式要一起改 Ghidra | repo tools/rewrite_run/ghidra_sync.py；run `python tools/rewrite_run/ghidra_sync.py done`，exit 0 | 保留 |  |

## L614-619 6:e5f06b144d2f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 發現差異時的步驟 | repo tools/wgd/cases.py；repo tools/rewrite_run/merge_queue.py；repo rebuild_info/records/exceptions/_index.md | 保留 |  |

## L623-631 9:ec538b303e09

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各手段的分工 | repo tools/src_refine/eqcheck.py；repo tools/code_compare/code_compare.py；repo tools/fd2_play/compare.py | 保留 |  |
| replay 是載體 | src src/include/common.h:789-801 | 修改 | 原寫「保證被測 codegen == 出貨版」，不成立 |
