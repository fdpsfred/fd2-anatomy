# fd2_play_figani_char_intro_animation

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00028784-00028795 | src/anim/anicine.c:231-245 | 行為相同 | 整個函式：cdecl 一個堆疊參數 char_idx（入口 ESP+4，框架內是 [ESP+0x38]），以不帶位元組數的 RET 返回、沒有回傳值；`PUSH 0x54`／`CALL __CHK` 是編譯器的堆疊探測，保存 EBX/ESI/EDI/EBP 後 `SUB ESP,0x24`，重建版同樣是 0x54 與 0x24。暫存器：EBX 先是單位紀錄、迴圈中是 frame；ESI 先是 form_id、後是 attack_sheet；EDI 是 frame_idx；EBP 是 workbuf。框架：[ESP]～[ESP+7] 是 tile，+8 是 terrain，+0xC 與 +0x14 是 platform，+0x10 與 +0x18 是 idle_sheet，+0x1C 與 +0x20 是 backdrop（同一個回傳值各存兩次，重建版相同）。重建版與原版的指令數相同（208 條），逐條比較只有三種差別：platform 與 idle_sheet 給 free 用的那兩份的位移對調（+0xC、+0x10）；0x28952、0x28960 的暫存值與 0x289E5-0x289F0 的圖塊組編號用 EAX 而不是 EBX、EDI。這一段把 0x54107 寫 0 |
| 0002879f-000287b5 | src/anim/anicine.c:246-247 | 行為相同 | char_idx × 0x50（`SHL 2`、`ADD`、`SHL 4`）加上 0x53A45 的陣列起點得單位紀錄 EBX；`form_id`（+7，MOVZX）放在 ESI |
| 000287b9-000287d5 | src/anim/anicine.c:248-250 | 行為相同 | 依序 free 0x53A49（工作區）、0x53A5D（戰場圖塊組），只有後者寫 0；兩個都不檢查是否為 0 |
| 000287df-00028813 | src/anim/anicine.c:251-253 | 行為相同 | malloc(0xFA00) 是 backdrop，malloc(0x1F400) 是 workbuf，都不檢查回傳值；memset(backdrop, 0, 0xFA00) |
| 00028816-0002882f | src/anim/anicine.c:255-256 | 行為相同 | fd2_read_tile_attribute_at_pos（0x12E38）參數依序是 `pos_x`（+0）、`pos_y`（+1）的 MOVZX 與框架底部的 tile；讀回 tile +6（`attr.cinematic_terrain`，MOVZX）存成 dword |
| 00028833-00028848 | src/anim/anicine.c:257-258 | 行為相同 | fd2_load_dat_resource（0x111BA）參數是 TAI.DAT（0x52393）、舊緩衝區 0、編號 3（TAI_EMPTY）。這一筆是 7 byte 的空白圖，不畫任何像素，所以畫面上沒有地形底座 |
| 0002884c-00028869 | src/anim/anicine.c:259-261 | 行為相同 | FIGANI.DAT（0x52388）、舊緩衝區 0、編號 form_id × 3（`SHL 2`、`SUB`）：待機姿勢表 |
| 0002886d-0002887e | src/anim/anicine.c:262-264 | 行為相同 | 同一個乘積 `INC EBX` 後是 form_id × 3 + 1：攻擊姿勢表，回傳存進 ESI |
| 00028880-0002889c | src/anim/anicine.c:265-270 | 行為相同 | fd2_play_palette_fade_to_black（0x1F882）；BG.DAT（0x52381）以舊緩衝區 [0x54107]（入口已寫 0，不釋放）與 terrain 載入，寫回 0x54107 |
| 000288a1-000288ae | src/anim/anicine.c:272 | 行為相同 | fd2_render_mini_char_status_panel_by_team（0x2A289）參數 backdrop、char_idx |
| 000288b1-000288cb | src/anim/anicine.c:273-274 | 行為相同 | fd2_rle_blit_sprite（0x4E63D）參數 [0x54107]、0、0x32、backdrop、0x140、−1；狀態面板先畫、背景圖後畫，次序相同 |
| 000288ce-000288d7 | src/anim/anicine.c:275 | 行為相同 | fd2_load_figani_sfx_bank（0x2BC9A）參數 attack_sheet，回傳寫 0x54117 |
| 000288dc-000288f8 | src/anim/anicine.c:276-277 | 行為相同 | fd2_play_char_intro_slide_in_anim（0x29164）七個參數：char_idx、1（不畫另一方單位）、idle_sheet、idle_sheet、workbuf、backdrop、platform；該函式只有水平滑入與由暗轉亮，沒有縮放，第 7 個參數是畫面右側單位腳下的地形底座 |
| 000288fb | src/anim/anicine.c:279-280 | 原本不同、已由行為修正 commit 修正 | `JMP 0x28960` 直接進入迴圈測試，入口之後沒有任何指令寫 EDI，所以畫格索引從呼叫者留在 EDI 的值開始：唯一呼叫者 fd2_execute_ai_item_use 在 0x1511C 存進目標數，到 0x15195 呼叫前的 callee 都保存 EDI。src/ 原本從 0 開始，由「src/anim: 行為修正——fd2_play_figani_char_intro_animation 的畫格索引不給初值，從呼叫者留在 EDI 的目標數開始」改成沒有指定初值的區域變數；重建版的呼叫者與原版逐條相同，`tests/timing/figani_char_intro.md` 經由呼叫者以目標數 4 呼叫，兩邊入口的 EDI 與播放的指令數相同 |
| 000288fd-0002891b | src/anim/anicine.c:287-288 | 行為相同 | fd2_blit_rectangle（0x11EB0）把 backdrop 複製到 workbuf，兩邊列距都是 0x140，0x140 × 0xC8 |
| 0002891e-0002892d | src/anim/anicine.c:289-290 | 行為相同 | fd2_blit_indexed_sprite（0x2935B）參數 attack_sheet、frame_idx、workbuf、0x140、−1 |
| 00028930-0002894f | src/anim/anicine.c:291-292 | 行為相同 | fd2_blit_rectangle 把 workbuf 推到 0xA0000，列距都是 0x140，0x140 × 0xC8 |
| 00028952-0002895c | src/anim/anicine.c:293 | 行為相同 | `hold_count`（+6，MOVZX）傳給 fd2_wait_n_bios_ticks（0x17AA9） |
| 0002895f-00028965 | src/anim/anicine.c:280 | 行為相同 | `INC EDI`；frame_idx 與 `frame_count`（+0，MOVZX）做有號比較，`JGE` 離開：int 與 uint8 比較同樣是有號，測試在本體之前，起點不小於畫格數時執行 0 次 |
| 00028967-0002896d | src/anim/anicine.c:281-282 | 行為相同 | `frame_offsets[frame_idx]`（+8，每項 4 byte）加上表起點得 frame |
| 0002896f-0002898a | src/anim/anicine.c:283-286 | 行為相同 | `CMP byte [EBX+5],0`／`JE`：`sfx_index` 為 0 時跳過；否則 fd2_play_sfx_with_handle（0x25A96）參數 [0x54117]、sfx_index（MOVZX）、1。寫成 `if (frame->sfx_index)` 才編成 `CMP byte` |
| 0002898f-000289d0 | src/anim/anicine.c:296-301 | 行為相同 | 依序 free backdrop、workbuf、idle_sheet、attack_sheet、[0x54107]、platform；0x54107 不清 0 |
| 000289d3-00028a04 | src/anim/anicine.c:303-308 | 行為相同 | malloc(0x25680) 寫 0x53A49；FDSHAP.DAT（0x51A65）以 0x53A55 所指 `tile_set_id`（+0，MOVZX）× 2、舊緩衝區 0x53A5D（0，不釋放）載入，寫回 0x53A5D |
| 00028a09-00028a33 | src/anim/anicine.c:309-312 | 行為相同 | fd2_wait_n_bios_ticks(6)；fd2_play_palette_fade_to_black；memset(0xA0000, 0, 0xFA00)；fd2_composite_battle_frame（0x11CAC）參數 1 |
| 00028a36-00028a5c | src/anim/anicine.c:313-316 | 行為相同 | fd2_play_sfx_with_handle([0x54117], −1, 1)；0x54117 非 0（`CMP dword,0`）時 free，不清 0 |
| 00028a5f-00028a6b | src/anim/anicine.c:317-318 | 行為相同 | fd2_play_palette_fade_in（0x1F525）；`ADD ESP,0x24`、還原 EBP/EDI/ESI/EBX、RET。這段結尾在原版也被 fd2_play_final_chapter_30_ending 0x2C9E7 跳入共用，在重建版被同檔的 fd2_play_figani_animation_loop 跳入共用，都不影響本函式 |
