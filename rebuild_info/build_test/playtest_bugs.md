# 實機遊玩時發現並修正的重建版問題

這裡收錄把重建的 `FD2.EXE` 放進完整的遊戲環境、與原版對照實跑才發現的問題。它們的共同點是：編譯沒有錯誤與警告、單元測試也通過，
實際執行時卻與原版不同，因為重建版漏掉了原版在真實環境中依賴的某個隱性條件。
本檔依根因分成 A～H 八類，每類寫症狀、根因、修法與教訓；機制的完整說明在各類連結的文件。

A～G 的修正都由使用者在實機確認。H 沒有使用者確認的紀錄，由原版與重建版的差分案例 `ch07_town_menu` 驗證：兩邊都復活兩位陣亡者，之後的金錢相同（[案例說明](../../tests/wgd/case_values.md)）。
建置與定位的流程見 [`workflow.md`](workflow.md)。

## 分工鐵則

實機遊玩時除錯的分工由使用者訂定：

- 要當場聽音效內容對不對的驗證由使用者執行，AI 不能代聽。
- 看數值或看畫面行為的診斷由 AI 執行，例如反組譯比對、記錄執行時的狀態、推導邏輯。
- 編譯與連結 `FD2.EXE` 由 AI 執行。

## 根因類別總覽

| 類別 | 症狀 | 一句話根因 | 修正的 commit |
|---|---|---|---|
| A. 跨程式庫呼叫的暫存器破壞 | 音效全部靜音，背景音樂正常 | AIL 函式的宣告沒有說明會破壞 EBX，編譯器把值留在 EBX 裡跨過呼叫 | `e8dc10e` |
| B. 未初始化全域的相鄰與順序 | 熾炎刀施法的平移畫面當機 | 被當成陣列索引的三個指標宣告成三個獨立的全域，擺放順序相反 | `329ca2a` |
| B. 同上 | 鍵盤失效、音效旗標被清成 0 | 28 byte 的 `union REGS` 拆成獨立的全域，相鄰的 byte 被拆散 | `4ca8ad0` |
| C. 資料型別的號性 | 開場的畫面跳到地圖底部 | 游標的螢幕座標宣告成無號，原版是有號 | `a9b772e` |
| D. 熱迴圈的時序 | 進入商店的腳步聲被對話音效打斷 | 縮放的除法寫成 `>>7`，指令比原版少，過場變快 | `a195696` |
| E. 寫死的絕對位址 | 開場顯示 "File not found" 後結束 | 呼叫 `fd2_load_dat_resource` 時把檔名字串的位址寫死成常數 | `f44a0a1` |
| F. 數學函式的呼叫形式 | 圓形亮光特效在 86Box 的 macOS 版上當機 | `sqrt()` 編成呼叫 `IF@DSQRT`，它以原版沒有執行的 `FTST` 判斷正負 | `15d32073` |
| G. 堆疊探測的分布 | 音效初始化時顯示 "Stack Overflow!" 後結束 | 在 AIL 私有堆疊上執行的函式帶了堆疊探測 | `395221d7` |
| H. 位址歸給錯的符號 | 教會復活的確認金額與扣款和清單不同 | 編譯器折疊過的表格位址被當成前一個表格的索引 | `68bddc104` |

開場第一個場景之後黑畫面停住的問題不另列一類，它在 B（`union REGS`）與 E 修正之後就不再發生。

## A. 跨程式庫呼叫的暫存器破壞：音效全部靜音

**症狀**：所有音效都沒有聲音，背景音樂正常。

**根因**：以堆疊傳引數（`-3s`）編譯時，編譯器認為被呼叫的函式會保留 EBX，於是把 sample 的位移留在 EBX 裡跨過 `AIL_init_sample`（0x391D1）。
這個函式呼叫的內部函式其實會改寫 EBX（0x3FEF6）而不還原，接著 `AIL_set_sample_address`（0x39344）就拿到錯的位址。原版的 `fd2_play_sfx_with_handle`（0x25A96）把位址與長度存在堆疊，呼叫後再讀回。

**修法**：`libs/ailv3/ailv3.h` 的每個公開宣告都有 `#pragma aux`，列出會被破壞的四個暫存器；遊戲經 `src/include/audio.h` 引用它。

**教訓**：程式庫函式會破壞哪些暫存器是介面的一部分，宣告必須完整列出，只列一部分會把問題搬到沒列出的暫存器。
機制與寫法見 [AIL 的暫存器破壞慣例](../ail/calling_convention.md#caller-saved-暫存器-clobber-convention)。

## B. 未初始化全域不保證順序與相鄰

兩個案例的根因相同：原版把一塊連續的記憶體當成陣列或結構存取，重建版卻宣告成多個獨立的全域。它們在 `_BSS` 的順序與相鄰關係沒有保證，
兩個案例都發生在遊戲檔以 C 編譯器 WCC386 編譯的時候，它不依定義的先後排列。

**B1 熾炎刀（法術編號 0x1D）的平移畫面當機**：`fd2_animate_bg_scroll_right_transition` 以畫格編號除以 3 的餘數索引 0x5410B 起的三個背景圖層指標（0x29CB4～0x29CC2）。
宣告成三個獨立的全域時，第三個圖層排在最低的位址，索引 1 與 2 讀到鄰居的內容，`fd2_rle_blit_sprite` 把它當成指標讀取而當機。
淒煌斬（0x1C）跳過這段平移（`fd2_execute_special_attack_skill`，0x27B85），所以不受影響。
修法是定義成一個陣列 `data_fd2_battle_special_cinematic_bg_layers`。

**B2 鍵盤失效、音效旗標被清成 0**：原版的 0x53A8D 是 28 byte 的 `union REGS`，遊戲直接呼叫 BIOS 中斷時共用它；最後按下的鍵與它的掃描碼就是其中的 AL 與 AH。
拆成獨立的 `uint8` 全域之後，中斷傳回的掃描碼寫到鄰居，鍵盤讀到的一直是初值；設定顯示模式時以 16 位元寫入 AX，又把鄰居 `data_fd2_audio_sfx_driver_available_flag` 清成 0。
修法是合回單一的 `data_fd2_input_int16_regs`，`data_fd2_input_last_key_pressed` 與 `data_fd2_input_key_input_mode` 是指向其中 byte 的巨集。
原版遊戲程式的 19 處 `int386` 呼叫全部使用這一塊；它的 28 byte 範圍內沒有其他全域，下一個全域是 0x53AA9 的 `data_fd2_battle_view_window_origin_x`。

**教訓**：被當成一體存取的全域必須定義成一個陣列或結構，並用建置輸出的 map 確認實際的位置。
完整規則見 [相鄰性不變式](../equivalence/rules.md#相鄰性不變式必守)。

## C. 資料型別的號性：開場的畫面跳到地圖底部

**症狀**：開始新遊戲後的第一章序章，捲動正確，但對話框出現的瞬間畫面跳到地圖底部。

**根因**：`data_fd2_battle_cursor_screen_x`（0x53AB9）與 `data_fd2_battle_cursor_screen_y`（0x53ABD）宣告成 `uint32`，原版是有號整數。
`fd2_cursor_move_up`、`fd2_cursor_move_down`、`fd2_cursor_move_left`、`fd2_cursor_move_right` 拿它們與視窗邊緣比較，
原版是有號分支（`JGE`、`JLE`），宣告成無號就編成無號分支。兩者只有在座標是負值時不同，而序章正好會出現負值：

1. 角色往上走到地圖頂端，視窗的原點已經是 0，不能再捲動，`fd2_walk_step_up`（0x13185）改成每走一格就把 `data_fd2_battle_cursor_screen_y` 減 1，減到負值。
2. 對話框出現時，畫面移向說話的角色。`fd2_cursor_move_down` 在 0x11BB3 把座標與 5 比較，不大於 5 時只移動游標；以無號比較時，負值成了極大的數，於是走進捲動視窗的分支，把畫面捲到地圖底部。
3. 場景轉換後 `fd2_init_battle_state_for_chapter` 把座標歸零（0x2064B），之後的場景又正常。

**修法**：兩個全域宣告成有號的 `int32`（`src/include/ui_menu.h`、`src/ui_menu/cursor.c`）。

**教訓**：號性是資料型別的一部分。只要值會參與比較，號性錯了就會在負值時走錯分支。
資料的型別要依原版的條件跳轉決定：`JGE`、`JLE`、`JG`、`JL` 是有號，`JAE`、`JBE`、`JA`、`JB` 是無號。

**定位法**：先把症狀縮小到「捲動正確、對話框出現時才跳」，再分開檢查兩段的程式。走路的畫面由 `fd2_composite_battle_tile_map` 繪製，捲動正確就排除了它；
移向說話者時由游標移動函式改變視窗原點、再以 `fd2_composite_battle_frame` 重畫，所以問題在游標移動的比較。

## D. 熱迴圈的時序：進入商店的腳步聲被對話音效打斷

**症狀**：進入城鎮的商店時，腳步聲還沒播完就被店主問候的對話音效切斷。

**根因**：`fd2_blit_scaled_town_picture`（0x2FB9F）以 CPU 縮放整個畫面，是進入與離開城鎮設施的過場。它的除法寫成 `>>7` 時結果與原版的有號 `/128` 相同，但指令較少，過場就變短，
短於固定長度的腳步聲。店主問候的文字音效一開始播放，`fd2_play_sfx_with_handle` 先呼叫 `AIL_stop_sample`（0x394B5），把還沒播完的腳步聲切掉。

**修法**：兩處除法寫成有號除以 128，編譯出來的指令與原版相同。

**教訓**：時序敏感的函式不能為了簡短而改寫成等價的運算，指令數要與原版相同。指令數、過場的時間與規則見 [時序敏感函式](../equivalence/rules.md#時序敏感函式)。

**定位法**：邏輯與原版相同、`delay` 的時間也正常，節奏卻不同時，不要再找邏輯的錯誤，改用 [`tools/timing/`](../../tools/timing/_index.md) 逐次比對迴圈中函式的指令數。
音效的長度由音效卡依真實時間決定，繪圖的時間則隨 CPU 速度縮短，所以 CPU 越快，這種失衡越容易出現。

## E. 寫死的絕對位址：開場顯示 "File not found" 後結束

**症狀**：開場時顯示 "File not found" 後結束。

**根因**：9 處呼叫 `fd2_load_dat_resource`（0x111BA）的程式把原版檔名字串的位址寫死成常數（`DATO.DAT` 的 0x51A70、`FDOTHER.DAT` 的 0x51A4D）。
重建版的字串放在別的位址，`fopen` 拿到的是空字串，開檔失敗。

**修法**：9 處都改成引用符號，由連結器填入位址。

**教訓**：重建版的任何資料都不保證在原版的位址，`src/` 不能寫死原版的位址。
完整規則見 [絕對位址引用一律改 symbol](../equivalence/rules.md#e-3b絕對位址引用一律改-symbol禁-hardcoded-immediate)。

## F. 數學函式的呼叫形式：圓形亮光特效在 86Box 的 macOS 版上當機

**症狀**：畫圓形亮光的特效（例如回復法術與傳送術）在 86Box 的 macOS 版（Apple Silicon，開啟 recompiler）當機。
`fd2_apply_palette_remap_run`（0x4DB9C）以長度 0 進入，`LOOP` 從 0 減 1，一路寫到未映射的分頁。
DOSBox-X、86Box 關閉 recompiler 時，以及同一環境下的原版都正常。

**根因**：當時的遊戲檔以 WCC386 編譯，`sqrt()` 編成呼叫 `IF@DSQRT`，它用 x87 的 `FTST` 判斷引數的正負。原版呼叫具名的 `sqrt`（0x3C6FC），用整數指令判斷，不執行 `FTST`。
`FTST` 的結果錯了，正數就被當成負數而傳回 0.0，圓的半寬與要處理的長度都變成 0。

**已證實的部分**：

- `IF@DSQRT` 從 0x3C736 開始，先執行 `MOV AL,3`，再執行 `__@DSQRT`（0x3C738）的 `FTST`（0x3C73B）、`FSTSW`、`SAHF` 與 `JNC`，通過才執行 `FSQRT`；
  不通過就經 `__math87_err`（0x45CC3）與 `_matherr`（0x4CCEE）輸出 `Domain error in sqrt`，傳回 0.0。原版沒有任何程式引用 0x3C736 與 0x3C738。
- `tools/t108_86box/ftst_fault.py` 以 CPU 模擬程式庫 unicorn 執行原版與修正前的 `fd2_render_circle_anim_row`（圓心的 y 是 111、半徑 11、第 112 列）。`FTST` 正確時長度是 34；
  把它的狀態改成「無法比較」（C0、C2、C3 都是 1）時，修正前的重建版得到 0，原版仍是 34。
- 86Box 從 v4.0 到 v6.0，ARM64 recompiler 的 `FTST`（`codegen_FTST`，在它的原始碼 `codegen_backend_arm64_uops.c`）以「暫存器減自己」產生用來比較的 0。
  暫存器裡留著無限大或 NaN 時，相減得到的是 NaN，任何數都變成「無法比較」。86Box 在 commit [`c2d835ede6`](https://github.com/86Box/86Box/commit/c2d835ede6e5f40591f87362728373eb50d8a8b9) 修正，註解寫明這個原因。
  x86-64 的 recompiler 以 `PXOR` 產生 0，沒有這個缺陷。

**推論的部分**：當機的那一刻 `sqrt` 傳回 0.0，是由當時的暫存器反推的；原因是上述的 `FTST` 缺陷，則是因為程式碼與「只有 Apple Silicon 開啟 recompiler 時當機」的現象相符。
兩者都沒有在 86Box 上直接量到，也不知道暫存器裡的無限大或 NaN 從哪裡來。在 86Box 上直接檢查的程式見 [`tools/t108_86box/`](../../tools/t108_86box/_index.md)。

**與 387 模擬器無關**：`sqrt` 與 `__@DSQRT` 都不讀協同處理器的種類（0x527F4、0x527F5），有浮點硬體時模擬器也不安裝（[浮點選項](../original_compiler.md#浮點選項)）。
修正前的程式不論有沒有連結模擬器，`FTST` 出錯時都同樣得到長度 0。

**修法**：讓遊戲檔呼叫具名的 `sqrt`、`sin`、`cos`，與原版相同。這消除的是重建版與原版的差異，不是繞過 86Box 的缺陷。
遊戲檔現在以 WPP386 編譯，它一律呼叫具名函式，`src/` 不需要另外設定。

**長度 0 時原版同樣會失控**：原版的 `fd2_apply_palette_remap_run` 也不檢查 0，但 `sqrt` 正確時不會發生。`fd2_render_circle_anim_row`（0x219AD）只畫與圓心的垂直距離小於半徑的列，半徑平方減距離平方至少是 1；
乘上呼叫者給的比例（12/10 或 16/10）後，半寬至少是 1。圓心的 x 都是格子的中央（從視窗左緣算起的格數 × 24 + 12），這一格在視窗內時長度至少是 2。

**教訓**：同一版編譯器加上相同的選項，不保證呼叫形式相同；編譯器是 C 還是 C++、header 有沒有把函式宣告成 intrinsic 都會改變它。
呼叫形式不同，就會執行原版從未執行的程式庫程式碼，模擬器對那段程式碼的缺陷便只影響重建版。
規則見 [math intrinsic 呼叫形式](../equivalence/rules.md#math-intrinsic-呼叫形式)。

**定位法**：遇到只在一種模擬器上當機的問題，不能只比較當機處的指令形式，要沿著資料往回找到錯誤的值在哪裡產生（長度 ← 半寬 ← `sqrt` 的傳回值）。

## G. 堆疊探測的分布：音效初始化時顯示 "Stack Overflow!" 後結束

**症狀**：設定了音效裝置時，程式一啟動就顯示 "Stack Overflow!" 後結束。

**根因**：編譯器預設在每個函式的開頭插入堆疊探測（`PUSH n`、`CALL __CHK`），檢查 ESP 是否低於主堆疊的底線。
AIL 的計時器中斷 `AIL_internal_timer_isr_master` 把 ESP 換到 AIL 自己的堆疊（0x3E77E），它的位址低於主堆疊；在這裡執行的 `AIL_internal_driver_timer_isr`（0x3F215）與
`AIL_internal_audio_mix_isr`（0x40170）都呼叫 `AIL_disable_interrupts`（0x37F86）。當時它的本體由 `src/` 編譯而帶有探測，就被誤判成堆疊溢位。
`__CHK` 在 SS 與啟動時不同時會放行，但兩個堆疊的 SS 相同，所以沒有作用。

**修法**：不使用全域的 `-s`，它會連遊戲函式原有的溢位檢查也拿掉。`src/crt/crt.c` 與 `src/ail/dllload.c` 的函式在原版沒有探測，用 `#pragma off (check_stack)` 關閉。
`AIL_disable_interrupts` 現在由 `ailv3.lib` 提供，不經過編譯。診斷工具是 [`tools/stkdiag/`](../../tools/stkdiag/_index.md)。

**教訓**：哪些函式有堆疊探測、哪些沒有，必須與原版相同：全部關閉會失去防護，全部開啟則會在中斷的私有堆疊上誤判。
編譯設定見 [編譯旗標](../link/wlink_settings.md#編譯旗標實測)。

## H. 位址歸給錯的符號：教會復活的扣款與清單不同

**症狀**：教會的復活選單中，清單上每個人的金額正確；選定之後，確認對白的金額與實際扣款卻是另一個數字。

**根因**：`fd2_run_revive_menu_main` 讀取價格的程式抄成 `data_fd2_dialog_shop_inventory_full_dialog_text_id_table[job_id + 5]`，但這個表只有 6 個元素。
原版的編譯器把 `job_id - 1` 的減 1 折進位址，得到 0x52669，它落在價格表（0x5266B）之前的那個表裡，Ghidra 因此把它顯示成前一個表的索引。
重建版的兩個表不相鄰，讀到的就是別的資料。

原版兩處讀的是同一個位址（0x52669 + 2 × `job_id`），所以清單與扣款一定相同：

| 位置 | 指令 | 索引暫存器 |
|---|---|---|
| 清單 `fd2_render_revive_members_grid`，0x30B5A | `MOVSX EAX, word ptr [EAX*2 + 0x5266B]` | `job_id - 1` |
| 確認 `fd2_run_revive_menu_main`，0x30EE1 | `MOVSX ESI, word ptr [EAX*2 + 0x52669]` | `job_id` |

**修法**：與清單使用相同的表與索引，`data_fd2_ui_per_job_revive_cost_table[job_id - 1]`。

**教訓**：還原出的索引超出表的大小時，要先懷疑位址歸錯了符號。這類修正只改變 fixup 指向的符號，eqcheck 驗不出來（[eqcheck 的盲點](../verification.md#eqcheck--rename-功能等價-gate)），必須從目的檔直接讀出 fixup 的符號名稱。
判斷方法與掃描工具見 [跨符號讀取不變式](../equivalence/rules.md#跨符號讀取不變式禁越界索引)。

## 通用教訓

定位這類問題的主要方法是反組譯重建版的目的檔，與 Ghidra 中原版的指令逐條比對，做法見 [目的檔反組譯比對](workflow.md#目的檔反組譯比對找-codegen--layout-bug-的主力)。
A（值留在 EBX 還是堆疊）、C（有號或無號的條件跳轉）、D（除法的指令數）與 H（fixup 的符號名稱）都能這樣看出來。

症狀是數值或指標讀到不相干的資料時，先問這個讀取在原版是不是靠資料的位置才成立：相鄰的全域被當成陣列（B）、位址寫死成常數（E）、位址歸給錯的符號（H）。
重建版的編譯器與連結器會重新安排資料的位置，這些讀取就會失效。
