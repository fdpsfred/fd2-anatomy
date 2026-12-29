# rebuild_info/build_test/playtest_bugs.md

判斷者：agent
commit：cb9be7560

## L3-5 3:36eb440b2fd8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 收錄的問題是與原版實跑對照才發現的，編譯與單元測試都沒有發現 | commit e8dc10e；commit a9b772e；commit 68bddc104 | 修改 | 原寫長句並重述「功能等價 emit」；改成直接說明漏掉的是隱性條件 |
| 分成 A～H 八類 | repo rebuild_info/build_test/playtest_bugs.md | 保留 |  |

## L7-8 2:97572c588faf

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| A～G 由使用者實機確認 | commit e8dc10e；commit 329ca2a；commit 4ca8ad0；commit a9b772e；commit a195696；commit f44a0a1；commit fea1328e9；commit 395221d7 | 修改 | 原寫每個問題都已由使用者實機確認；H 沒有這種紀錄 |
| H 由 `ch07_town_menu` 案例驗證，兩邊金錢相同 | commit af9353828；commit a3acb81f7 | 修改 | 原來沒有說明 H 的依據 |
| 建置與定位流程的正本 | repo rebuild_info/build_test/workflow.md | 改成連結 | 原來是反引號檔名，改成 Markdown 連結 |

## L12-16 4:0c23485368a8

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 使用者與 AI 的分工 | commit 329ca2a | 修改 | 只把「實機 playtest 除錯」改寫成中文，分工不變 |

## L20-30 11:6e8733e631fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| A～G 各列的症狀、根因與 commit | commit e8dc10e；commit 329ca2a；commit 4ca8ad0；commit a9b772e；commit a195696；commit f44a0a1；commit 15d32073；commit 395221d7 | 修改 | B 的法術名稱原寫「炙焰刀」，正名是熾炎刀；E 原寫 `fd2_load_dat_resource` 自己寫死位址，實際是呼叫它的程式 |
| H 的 commit | commit 68bddc104 | 修改 | 原寫 `0c3ffe12`，這個 commit 不存在 |

## L32-32 1:681bad297bb6

commit：be492d71e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 開場黑畫面停住的原因屬於 B 與 E | commit c1af615cd | 修改 | 原寫修正之後就不再發生，是過程；只留原因 |

## L36-44 6:c93464ab80b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| sample 位移留在 EBX 跨過 `AIL_init_sample` | commit e8dc10e；ghidra 0x391D1 AIL_init_sample；ghidra 0x3FEF6 | 保留 |  |
| 原版把位址與長度存在堆疊再讀回 | ghidra 0x25AEE-0x25AFA fd2_play_sfx_with_handle | 修改 | 原來沒有寫原版的做法 |
| 每個公開宣告都有 pragma，遊戲經 audio.h 引用 | repo libs/ailv3/ailv3.h:94-95；src src/include/audio.h:13 | 修改 | pragma 全文留在正本，不重複 |
| 必須完整列出會破壞的暫存器 | repo rebuild_info/ail/calling_convention.md | 改成連結 | 原寫 EBX 屬於 caller-saved，而且說與 G 類同源；A 是遊戲呼叫程式庫，G 是中斷中的呼叫，根因不同，已刪 |

## L48-49 2:14df41a72e66

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩個案例的共同根因，WCC386 不依定義的順序排列 | commit 329ca2a；commit 4ca8ad0；repo tools/compiler_id/micro/bss.c；repo tools/compiler_id/test_compiler_id.py | 修改 | 原寫由 linker 拆散；排列 `_BSS` 的是編譯器 |

## L51-54 4:61f3bc50f1c8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以畫格編號除以 3 的餘數索引三個指標 | ghidra 0x29CB4-0x29CC2 fd2_animate_bg_scroll_right_transition | 保留 |  |
| 第三個圖層排在最低位址，讀到鄰居而當機 | commit 329ca2a | 保留 |  |
| 0x1C 跳過這段平移 | ghidra 0x27B85-0x27BC1 fd2_execute_special_attack_skill；repo assets/proper_nouns.md:435 | 修改 | 法術名稱改成熾炎刀 |
| 定義成一個陣列 | src src/anim/anicine.c:64 data_fd2_battle_special_cinematic_bg_layers | 修改 | 原寫 `uint32[3]`，現在的元素是指標 |

## L56-59 4:84ebbe83b334

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 0x53A8D 是 28 byte 的 `union REGS`，AL 與 AH 是按鍵與掃描碼 | src src/include/input.h:66-68；ghidra 0x53A8D data_fd2_input_int16_regs | 保留 |  |
| 掃描碼寫到鄰居；設定顯示模式時清掉音效旗標 | commit 4ca8ad0 | 修改 | 原來只寫「互相踩踏」，沒有寫實際的寫入 |
| 原版遊戲程式 19 處 `int386` 都用這一塊，範圍內沒有其他全域 | ghidra 0x36D98 int386；ghidra 0x53AA9 data_fd2_battle_view_window_origin_x | 修改 | 原寫 23 處，那是加上音效支援模組的數量 |

## L61-62 2:627aff18a73d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 必須定義成一個陣列或結構並用 map 確認 | repo rebuild_info/equivalence/rules.md | 改成連結 | 原來重述規則，改成一句話加連結 |

## L66-74 7:767ae24fdcbb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 症狀與宣告成 `uint32` 的根因 | commit a9b772e | 保留 |  |
| 四個函式都是有號分支 | ghidra 0x11B5B fd2_cursor_move_up；ghidra 0x11BB3 fd2_cursor_move_down；ghidra 0x11C12 fd2_cursor_move_right；ghidra 0x11C6C fd2_cursor_move_left | 保留 |  |
| 往上走時由 `fd2_walk_step_up` 減成負值 | ghidra 0x13205 fd2_walk_step_up | 修改 | 原來沒有指出是哪個函式 |
| `fd2_cursor_move_down` 與 5 比較，無號時走進捲動分支 | ghidra 0x11BB3 fd2_cursor_move_down；commit a9b772e | 修改 | 原寫 `< 6`，原版的指令是與 5 比較 |
| 場景轉換後座標歸零 | ghidra 0x2064B fd2_init_battle_state_for_chapter | 保留 |  |

## L76-82 5:f509e315309b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 宣告成有號 `int32` | src src/include/ui_menu.h:320-321；src src/ui_menu/cursor.c:397-410 | 修改 | 原寫 `int`，現在是 `int32` |
| 號性錯了會在負值時走錯分支 | ghidra 0x11BB3 fd2_cursor_move_down | 保留 |  |
| 走路與游標移動各用哪個繪圖函式 | ghidra 0x13185 fd2_walk_step_up；ghidra 0x11CAC fd2_composite_battle_frame | 修改 | 刪去逐步排除的經過，只留可重用的定位方法 |

## L86-89 3:64a6f7d8a274

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 縮放函式用在進入與離開城鎮設施 | ghidra 0x2D228 fd2_enter_town_facility；ghidra 0x2E648 fd2_run_town_shop_menu；ghidra 0x2FF46 fd2_run_town_tavern_menu；ghidra 0x309BC fd2_run_town_church_menu | 修改 | 原寫離開城鎮設施時的過場；進入時也用，而且問題發生在進入時 |
| `>>7` 指令較少，過場短於腳步聲 | ghidra 0x2FC67-0x2FC73 fd2_blit_scaled_town_picture；commit a195696 | 保留 |  |
| 播放下一個音效時先停止前一個 | ghidra 0x394B5 AIL_stop_sample；src src/audio/audio.c:193 | 保留 |  |

## L91-96 4:2cac411ed6dc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 除以 128 後指令與原版相同 | run `python tools/compiler_id/fndiff.py fd2_blit_scaled_town_picture`：差 0；src src/gfx/blittile.c:286-323 fd2_blit_scaled_town_picture | 保留 |  |
| 指令數與時間的規則 | repo rebuild_info/equivalence/rules.md | 改成連結 | 數字與規則留在正本 |
| `delay` 正常而節奏不同時改查指令數 | commit a195696；repo tools/timing/_index.md | 修改 | 原寫「整條過場路徑 src 與機器碼都相同」，與實際的差別（縮放函式）矛盾，已刪 |

## L100-108 6:cae1a5e838be

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 9 處呼叫把檔名位址寫死 | commit f44a0a1；ghidra 0x51A70；ghidra 0x51A4D | 修改 | 原寫寫死的是 `fd2_load_dat_resource` 自己 |
| 都改成符號 | src src/dialog/dialog.c:192；src src/ui_menu/shop.c:658；src src/field/chinit.c:1099；src src/field/chtrans.c:391 | 保留 |  |
| 完整規則 | repo rebuild_info/equivalence/rules.md | 改成連結 | 原來重述規則 |

## L112-117 5:f1803f5ec1ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 當機的環境與正常的環境 | commit 15d32073；commit 930bbc8a5 | 修改 | 原寫治療、傳送、第 30 章召喚共用的白光柱；其他章節的演出也用，改成舉例 |
| 長度 0 時 `LOOP` 下溢 | ghidra 0x4DB9C fd2_apply_palette_remap_run | 保留 |  |
| 原版呼叫具名的 `sqrt`，以整數指令判斷正負 | ghidra 0x3C6FC sqrt；ghidra 0x21A5E fd2_render_circle_anim_row；commit 15d32073 | 保留 |  |

## L119-127 8:db04c210ab92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `IF@DSQRT` 的指令與錯誤路徑 | ghidra 0x3C736-0x3C74A；ghidra 0x45CC3 __math87_err；ghidra 0x4CCEE _matherr；ghidra 0x51770；ghidra 0x517F5 | 修改 | 指令名稱改成 `FSTSW`、`JNC`，編碼含 `WAIT` |
| 模擬執行的結果 | run `python tools/t108_86box/ftst_fault.py`：原版 34，兩個修正前的版本都是 0 | 保留 |  |
| v4.0 到 v6.0 的 `codegen_FTST` 都以自己減自己產生 0 | run 逐一取 v4.0、v4.0.1、v4.1、v4.1.1、v4.2、v4.2.1、v5.0、v5.1、v5.2、v5.3、v6.0 的 `codegen_backend_arm64_uops.c`，都含同一行 `FSUB_D` | 修改 | 原寫已發行的各版本；改成實際查過的範圍 |
| commit `c2d835ede6` 修正並註解原因 | ext https://github.com/86Box/86Box/commit/c2d835ede6e5f40591f87362728373eb50d8a8b9 | 保留 |  |
| x86-64 以 `PXOR` 產生 0 | ext https://raw.githubusercontent.com/86Box/86Box/v6.0/src/codegen_new/codegen_backend_x86-64_uops.c | 保留 |  |

## L129-133 4:ec51879c668c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 當機時 `sqrt` 傳回 0.0，原因是 `FTST` 缺陷 | infer 由 commit 15d32073 記錄的暫存器與 86Box 的原始碼推得，沒有在 86Box 上量到 | 保留 |  |
| `sqrt` 與 `__@DSQRT` 不讀協同處理器種類 | ghidra 0x527F4；ghidra 0x527F5 | 保留 |  |
| 模擬器在有浮點硬體時不安裝 | repo rebuild_info/original_compiler.md | 改成連結 | 原來重述控制字等細節，留在正本 |
| 有沒有連結模擬器，錯誤時長度都是 0 | run `python tools/t108_86box/ftst_fault.py`：GAMEA 與 GAMEB 都是 0 | 保留 |  |

## L135-139 4:29e46ed39f66

commit：c3610b4c7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 修法是呼叫具名函式，WPP386 一律如此 | repo tools/compiler_id/micro/mathi.c；src src/gfx/rndscene.c:11-15 | 修改 | 刪去當時的巨集做法 |
| 圓心的 x 都是格數 × 24 + 12 | ghidra 0x218C4-0x218D3 fd2_play_rising_pre_cast_effect；ghidra 0x21EC6-0x21ED0 fd2_play_variant_b_slide_pre_effect；ghidra 0x222EA-0x222F4 fd2_animate_warp_teleport_char；ghidra 0x24632-0x2463A fd2_cast_screen_wide_spell_with_fade；run 用腳本列出 `fd2_render_circle_anim_row` 的 3 個呼叫與 `fd2_render_filled_circle_band_anim` 的 6 個呼叫，圓心 x 都來自這四個函式 | 修改 | 原寫「都在視窗內（第幾格 ×24＋12）」；在不在視窗內改成長度的條件 |
| 這一格在視窗內時長度至少是 2 | ghidra 0x219CA-0x21A99 fd2_render_circle_anim_row；run `python tools/t108_86box/ftst_fault.py`：圓心 x 取 12、156、300 共 40007 列，最小是 2 | 修改 | 刪去第 27 章結尾的例子 |

## L141-145 4:99b3a915952b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 呼叫形式受編譯器與 header 影響 | repo rebuild_info/equivalence/rules.md | 改成連結 | 規則留在正本 |
| 要往回找錯誤的值在哪裡產生 | commit 15d32073 | 保留 |  |

## L149-154 5:cc6e607ca5f2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 設定音效時一啟動就終止 | commit 395221d7 | 保留 |  |
| 計時器中斷換到 AIL 的堆疊 | ghidra 0x3E77B-0x3E77E AIL_internal_timer_isr_master；ghidra 0x52814 data_crt_stk_check_stack_limit | 修改 | 原來沒有指出切換堆疊的位置 |
| 兩個函式呼叫 `AIL_disable_interrupts` | ghidra 0x3F22A AIL_internal_driver_timer_isr；ghidra 0x4019A AIL_internal_audio_mix_isr | 保留 |  |
| SS 不同才放行 | ghidra 0x36CEA-0x36D06 __STK | 保留 |  |

## L156-160 4:a02b9772a9c7

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ail/dllload.c` 關閉探測 | src src/ail/dllload.c:46 | 修改 | 刪去 `src/crt/crt.c`；它已從 `src/` 移除 |
| `AIL_disable_interrupts` 現在由程式庫提供 | commit 57c44b3fd | 修改 | 原來沒有寫 |
| 探測的分布要與原版相同 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 刪去「遊戲碼全帶探測」，手寫組語函式沒有；刪去與 A 類同源的說法 |

## L164-175 9:5a9bb6a9ebf1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 價格抄成前一個表的索引，那個表只有 6 個元素 | commit 68bddc104；src src/include/ui_menu.h:340 | 修改 | 刪去錯誤金額的逐項數字與間隔的 byte 數，那取決於當時的連結結果 |
| 兩處讀同一個位址 | ghidra 0x30B5A fd2_render_revive_members_grid；ghidra 0x30BAA fd2_render_revive_members_grid；ghidra 0x30EE1 fd2_run_revive_menu_main | 保留 |  |

## L177-180 3:4a8f012fd2e4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 與清單使用相同的表與索引 | src src/ui_menu/promote.c:933 fd2_run_revive_menu_main；src src/gfx/rndmenu.c:804 fd2_render_revive_members_grid | 保留 |  |
| eqcheck 驗不出來；判斷方法與掃描工具 | repo rebuild_info/verification.md；repo rebuild_info/equivalence/rules.md | 改成連結 | 原來重述 eqcheck 的機制 |

## L184-188 4:979781e42fc1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 主要方法是反組譯目的檔比對 | repo rebuild_info/build_test/workflow.md | 改成連結 | 原寫在主機上執行 WDISASM；Watcom 的程式只在 DOSBox-X 內執行 |
| 讀到不相干的資料時先查位置的依賴 | commit 329ca2a；commit f44a0a1；commit 68bddc104 | 保留 |  |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 已全盤確認沒有其他相鄰存取，只有 `last_key` 與 `scaler_loop_state` 兩處 | src src/anim/anicine.c:64 data_fd2_battle_special_cinematic_bg_layers | 刪除 | 三個背景圖層本身就是第三處，沒有「全盤」的證據 |
| 游標座標的其餘用點都只是算術 | ghidra 0x1AD2A-0x1AD58 fd2_render_terrain_info_hud_panel；ghidra 0x18B96 fd2_wait_input_with_status_panel_repaint | 刪除 | 不正確，這兩個函式也拿它做有號比較 |
| 八類依序對應的隱性條件清單 | repo rebuild_info/build_test/playtest_bugs.md | 刪除 | 與總覽表重複 |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| codegen_backend_arm64_uops.c | 86Box 的原始碼檔名，不在本專案內 |
