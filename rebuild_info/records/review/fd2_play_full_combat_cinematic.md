# fd2_play_full_combat_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00028a6c-00028aa5 | src/anim/anicine.c:391-419 | 行為相同 | 整個函式：cdecl 兩個堆疊參數（入口 ESP+4 攻擊方索引、+8 防守方索引，框架內是 [ESP+0x44]、[ESP+0x48]），以不帶位元組數的 RET 返回、沒有回傳值；`PUSH 0x64`／`CALL __CHK` 是編譯器的堆疊探測，保存 EBX/ESI/EDI/EBP 後 `SUB ESP,0x30`，重建版同樣是 0x64 與 0x30。暫存器：ESI 是攻擊方紀錄、EBX 先是防守方紀錄後是另一方、EBP 是 backdrop、EDI 是 workbuf。重建版與原版的指令序列逐條相同，只有堆疊上區域變數的位移不同（原版 [ESP+8] other_terrain、+0xC attacker_form、+0x10 defender_form、+0x14 lead_in_scene、+0x18 spotlight_terrain、+0x1C attacker_attack_sheet、+0x20 defender_attack_sheet、+0x24 defender_idle_sheet、+0x28 attacker_idle_sheet、+0x2C platform，[ESP]～[ESP+7] 是 tile），宣告順序不改變重建版的位移（original_compiler.md「區域變數在堆疊上的先後」），每個變數的讀寫對應不變。本段：五個資源變數寫 0（0x28A7D-0x28A9D，重建版因位移不同，0x24 與 0x28 兩槽的寫入先後對調，都只是寫 0），聚光燈背景指標 0x54107 寫 0 |
| 00028aaf-00028ae2 | src/anim/anicine.c:420-423 | 行為相同 | 兩個索引各乘 0x50（`SHL 2`、`ADD`、`SHL 4`），以 0x53A45 的陣列起點得攻擊方 ESI、防守方 EBX；防守方與攻擊方的 `form_id`（+7，MOVZX）存成 dword |
| 00028ae6-00028b19 | src/anim/anicine.c:424-429 | 行為相同 | 0x540FF 為 0 時依序 free 0x53A61、0x53A49、0x53A5D，再把 0x53A5D 寫 0；比較是 32 位元與 0 的相等 |
| 00028b23-00028b4e | src/anim/anicine.c:430-432 | 行為相同 | malloc(0xFA00) 存 EBP、malloc(0x1F400) 存 EDI，memset(EBP, 0, 0xFA00) |
| 00028b51-00028b5f | src/anim/anicine.c:434-440 | 行為相同 | 攻擊方 `team`（+6，MOVZX）為 0：聚光燈 EAX＝攻擊方、另一方 EBX 維持防守方；否則 EAX＝防守方、EBX＝攻擊方。if 的區塊先寫，與原版落下的一邊相同 |
| 00028b61-00028bb2 | src/anim/anicine.c:442-450 | 行為相同 | 章節預設值以 0x53C03 的章節編號索引 0x52363 的 byte（MOVZX）存 dword；`job_id`（+0x20）等於 0x13 或 `race_id`（+0x1F）等於 4、5，而且預設值非 0、`form_id` 不等於 0x1C 時跳過讀格；其餘以 (`pos_x`, `pos_y`, &tile) 呼叫 fd2_read_tile_attribute_at_pos（cdecl，0xC 清除），取 tile +6（`attr.cinematic_terrain`）。條件的短路順序與原版跳躍相同，都是相等比較 |
| 00028bb6-00028c11 | src/anim/anicine.c:452-467 | 行為相同 | 先無條件讀另一方的格；EAX 與 other_terrain 都取章節預設值。另一方屬三種類別而 `form_id` 不等於 0x1C：預設值非 0 時兩者不變，為 0 時只有 other_terrain 改成 tile +6、EAX（platform_idx）保持 0；不屬三種類別或是 0x1C：兩者都取 tile +6 |
| 00028c15-00028c3c | src/anim/anicine.c:469-476 | 行為相同 | 0x540FF 非 0 時 spotlight_terrain 與 EAX 都取它的值；攻擊方 form 等於 0x1A、0x36 或防守方 form 等於 0x37 時 EAX 改為 3（`TAI_EMPTY`） |
| 00028c41-00028cb4 | src/anim/anicine.c:478-489 | 行為相同 | fd2_load_dat_resource（cdecl 三參數，0xC 清除）：TAI.DAT（0x52393）以 platform_idx、舊緩衝區 platform（0）；FIGANI.DAT（0x52388）防守方 form×3、攻擊方 form×3、攻擊方 form×3+1（×3 為 `SHL 2` 後 `SUB`，+1 為 `INC EBX`），舊緩衝區各是自己的變數（0）；回傳寫回各變數；攻擊姿勢表 +1 byte（`lead_in_scene`，MOVZX）存 dword |
| 00028cb8-00028cd4 | src/anim/anicine.c:490-495 | 行為相同 | fd2_play_palette_fade_to_black；BG.DAT（0x52381）以 spotlight_terrain、舊緩衝區 0x54107（0）載入，回傳寫 0x54107 |
| 00028cd9-00028cec | src/anim/anicine.c:496-498 | 行為相同 | 0x540FF 為 0 時 fd2_render_mini_char_status_panel_by_team(EBP, 攻擊方索引)，cdecl 8 清除 |
| 00028cef-00028d2b | src/anim/anicine.c:499-504 | 行為相同 | fd2_check_can_counter_attack(攻擊方, 防守方) 等於 1，或 0x540FF 非 0 時，載入 FIGANI.DAT 防守方 form×3+1（舊緩衝區 defender_attack_sheet＝0），回傳寫回 |
| 00028d2f-00028d6a | src/anim/anicine.c:506-512 | 行為相同 | lead_in_scene 為 0：fd2_rle_blit_sprite(0x54107, 0, 0x32, EBP, 0x140, −1)，cdecl 0x18 清除；0x540FF 為 0 時 fd2_render_mini_char_status_panel_by_team(EBP, 防守方索引)；之後跳到 0x28E35 |
| 00028d6f-00028df8 | src/anim/anicine.c:513-533 | 行為相同 | lead_in_scene 非 0：0x54103 與 0x5410B/0F/13 寫 0；BG.DAT 以 other_terrain、舊緩衝區常數 0 載入寫 0x54103；三個圖層以資源 0、1、2、舊緩衝區為各自的全域（0）載入寫回 |
| 00028dfd-00028e32 | src/anim/anicine.c:534-544 | 行為相同 | 攻擊方 `team` 為 0 時交換 0x54107 與 0x54103（EAX 讀 0x54107、EDX 讀 0x54103 再交叉寫回）；fd2_rle_blit_sprite(0x54103, 0, 0x32, EBP, 0x140, −1) |
| 00028e35-00028e5b | src/anim/anicine.c:546-551 | 行為相同 | 0x540FF 為 0 時 fd2_load_figani_sfx_bank(攻擊姿勢表) 寫 0x54117、fd2_load_figani_sfx_bank(防守方攻擊姿勢表) 寫 0x5411B；腳本模式不寫，兩者保留先前呼叫留下的值 |
| 00028e60-00028e7b | src/anim/anicine.c:552-554 | 行為相同 | fd2_play_char_intro_slide_in_anim(攻擊方索引, lead_in_scene, attacker_idle_sheet, defender_idle_sheet, EDI, EBP, platform)，cdecl 0x1C 清除 |
| 00028e7e-00028ea4 | src/anim/anicine.c:555-558 | 行為相同 | fd2_execute_combat_hit_cinematic(攻擊方, 防守方, attacker_attack_sheet, defender_idle_sheet, EDI, EBP, platform, [0x54117])，cdecl 0x20 清除；回傳 `TEST EAX,EAX` 為 0 時跳到 0x28EE8 |
| 00028ea6-00028ee5 | src/anim/anicine.c:559-565 | 行為相同 | fd2_check_can_counter_attack 等於 1 而且 0x540FF 為 0：fd2_execute_combat_hit_cinematic(防守方, 攻擊方, defender_attack_sheet, attacker_idle_sheet, EDI, EBP, platform, [0x5411B])，回傳不用 |
| 00028ee8-00028f1c | src/anim/anicine.c:567-573 | 行為相同 | 0x540FF 非 0 時寫 1，再以同一組參數（[0x5411B] 是先前留下的值）呼叫反擊的 fd2_execute_combat_hit_cinematic |
| 00028f1f-00028fbe | src/anim/anicine.c:575-587 | 行為相同 | lead_in_scene 與 0x540FF 都為 0：fd2_blit_rectangle(EDI, 0x280, EBP, 0x140, 0x140, 0xC8)；fd2_rle_blit_sprite(platform, 0xA4, 0x9D, EDI, 0x280, −1)；fd2_blit_indexed_sprite(防守方待機表, 0, EDI, 0x280, −1)、攻擊方待機表同上（cdecl 0x14 清除）；fd2_blit_rectangle(0xA0000, 0x140, EDI, 0x280, 0x140, 0xC8) |
| 00028fc1-0002900e | src/anim/anicine.c:589-595 | 行為相同 | 依序 free EBP、EDI、defender_idle_sheet、attacker_idle_sheet、attacker_attack_sheet、[0x54107]、platform |
| 00029011-00029053 | src/anim/anicine.c:596-604 | 行為相同 | lead_in_scene 為 0 時 free(defender_attack_sheet)；否則 free 0x54103、0x5410B、0x5410F、0x54113，defender_attack_sheet 不釋放（原版的洩漏）。兩邊的最後一個 free 在原版與重建版都共用 0x2904E 的同一條 CALL（編譯器合併相同的結尾） |
| 00029056-00029093 | src/anim/anicine.c:606-612 | 行為相同 | 0x540FF 為 0：malloc(0x25680) 寫 0x53A49；FDSHAP.DAT（0x51A65）以 0x53A55 所指 `tile_set_id`（+0，MOVZX）×2（`ADD EAX,EAX`）、舊緩衝區 0x53A5D 載入，寫回 0x53A5D |
| 00029098-000290c7 | src/anim/anicine.c:613-617 | 行為相同 | fd2_restore_map_sprite_cache_from_tmp；fd2_wait_n_bios_ticks(6)；fd2_play_palette_fade_to_black；memset(0xA0000, 0, 0xFA00)；fd2_composite_battle_frame(1) |
| 000290ca-0002910a | src/anim/anicine.c:618-625 | 行為相同 | fd2_play_sfx_with_handle([0x54117], −1, 1)；0x54117、0x5411B 各自非 0 時 free（`CMP dword,0`），不清 0；fd2_play_palette_fade_in |
| 0002910f-00029116 | src/anim/anicine.c:626-627 | 行為相同 | `ADD ESP,0x30`、還原 EBP/EDI/ESI/EBX、RET；這段尾巴也被 fd2_play_char_intro_slide_in_anim 0x292EB 跳入共用，重建版各自有結尾，不影響本函式 |
