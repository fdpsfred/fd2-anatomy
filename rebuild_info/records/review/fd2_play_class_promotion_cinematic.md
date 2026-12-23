# fd2_play_class_promotion_cinematic

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0002a2e8-0002a2f6 | src/anim/anispell.c:286-294 | 行為相同 | 編譯器序言：`PUSH 0x38`、`CALL __CHK`、保存 EBX／ESI／EDI／EBP、`SUB ESP,0xC`。整個函式的配置：EBP 是 bg_layer_idx、EDI 是 composite、ESI 是 step，堆疊 [ESP]、[ESP+4]、[ESP+8] 是 saved_screen、new_form_sheet、old_form_sheet；last_tick 沒有暫存器也沒有堆疊槽。重建版 218 條指令與原版逐條相同（`tools/compiler_id/fndiff.py` 印出 differing 0）。cdecl，兩個參數在入口 +4、+8 |
| 0002a2f9-0002a307 | src/anim/anispell.c:288,298-300 | 行為相同 | `XOR EBP,EBP` 是 bg_layer_idx = 0，接著以同一個 0 清掉 0x5410B、0x5410F、0x54113，即 `data_fd2_battle_special_cinematic_bg_layers` 的三項 |
| 0002a30d-0002a31c | src/anim/anispell.c:301-302 | 行為相同 | 由後往前推入 0（`BG_SPECIAL_CINEMATIC_LAYER_0`）、0（沒有要釋放的舊緩衝區）、0x52381（BG.DAT），呼叫 fd2_load_dat_resource（0x111BA），回傳值寫進第 0 項 |
| 0002a321-0002a336 | src/anim/anispell.c:303-305 | 行為相同 | 資源編號 1（`BG_SPECIAL_CINEMATIC_LAYER_1`），第 2 個參數重新讀 0x5410F（剛清成 0，不釋放），回傳值寫進第 1 項 |
| 0002a33b-0002a350 | src/anim/anispell.c:306-308 | 行為相同 | 資源編號 2（`BG_SPECIAL_CINEMATIC_LAYER_2`），第 2 個參數讀 0x54113（0），回傳值寫進第 2 項 |
| 0002a355-0002a362 | src/anim/anispell.c:310 | 行為相同 | malloc（0x36D16）配置 0x1F400（`COMPOSITE_AREA_SIZE`），結果放 EDI；兩邊都不檢查配置失敗 |
| 0002a364-0002a392 | src/anim/anispell.c:311-314 | 行為相同 | 入口 +4 的索引乘 0x50 加 `data_fd2_battle_runtime_char_array_ptr`（0x53A45），`MOVZX` 讀 +7 的 `form_id`（uint8），×3（`FIGANI_SHEETS_PER_FORM`，`FIGANI_SHEET_IDLE` 是 0）當資源編號；檔名 0x52388 是 FIGANI.DAT，舊緩衝區是 0；回傳值存 [ESP+8] |
| 0002a396-0002a3b0 | src/anim/anispell.c:315-317 | 行為相同 | 入口 +8 的 target_form ×3 當資源編號，沒有截斷寬度；同樣從 FIGANI.DAT 載入，回傳值存 [ESP+4]。呼叫者 0x3154C 推入的值在本函式返回後由 0x3157A 寫進 `form_id`，所以是形態編號 |
| 0002a3b4-0002a3c1 | src/anim/anispell.c:318 | 行為相同 | malloc 配置 0xFA00（`SCREEN_SIZE`），結果存 [ESP] |
| 0002a3c4-0002a3d4 | src/anim/anispell.c:319 | 行為相同 | memmove（0x373C4）的參數依序是剛配置的緩衝區、0xA0000（`SCREEN_BASE`）、0xFA00：備份目前的畫面 |
| 0002a3d7-0002a3e3 | src/anim/anispell.c:321-322 | 行為相同 | 呼叫 fd2_play_palette_fade_to_black（0x1F882），再以 1 呼叫 fd2_wait_n_bios_ticks（0x17AA9） |
| 0002a3e6-0002a3eb | src/anim/anispell.c:325 | 行為相同 | step = 8，`JMP` 到 0x2A459 的條件判斷 |
| 0002a3ed-0002a405 | src/anim/anispell.c:336-338 | 行為相同 | 推入 −1（`RLE_PALETTE_OP_PASSTHROUGH`）、0x280（`COMPOSITE_AREA_PITCH`）、composite、0x32（第 50 列）、0、`[EBP*4+0x5410b]`，呼叫 fd2_rle_blit_sprite（0x4E63D）；索引是更新後的 bg_layer_idx，第一個畫格是第 1 項 |
| 0002a408-0002a420 | src/anim/anispell.c:339-340 | 行為相同 | 推入 −1、0x280、composite + step × 10、姿勢 0、old_form_sheet，呼叫 fd2_blit_indexed_sprite（0x2935B）；x 從 80 每畫格減 10 到 0 |
| 0002a423-0002a442 | src/anim/anispell.c:341-342 | 行為相同 | 推入 0xC8、0x140、0x280、composite、0x140、0xA0000，呼叫 fd2_blit_rectangle（0x11EB0）：把合成工作區左邊 320×200 複製到畫面 |
| 0002a445-0002a455 | src/anim/anispell.c:343 | 行為相同 | fd2_set_vga_palette_range（0x11D40）的參數是 0、0xFF（`VGA_DAC_LAST_INDEX`）、step × 6：減去的亮度從 48 降到 0，畫面由暗轉亮；迴圈中沒有任何等待 |
| 0002a458-0002a45b | src/anim/anispell.c:325 | 行為相同 | `DEC ESI`、`TEST`、`JL` 離開：有號比較，step 從 8 到 0 共 9 圈 |
| 0002a45d-0002a46a | src/anim/anispell.c:326 | 行為相同 | memset（0x375C0）以 0 清掉 composite 的 0x1F400 bytes |
| 0002a46d-0002a475 | src/anim/anispell.c:333 | 行為相同 | 原版載入 0x46C、`MOVSX` 讀 tick 的 word 後直接接 `JZ 0x2a3ed`，中間沒有 `CMP`；`MOV` 與 `MOVSX` 不改旗標，所以 `JZ` 看的是 0x2A46A `ADD ESP,0xC` 的結果，ESP 不會是 0，永遠不跳。src/ 寫成 `(int)(int16)BIOS_TICK_WORD != last_tick`，last_tick 沒有指定初值，WPP386 編出的正是這三條指令，沒有警告。試過的其他寫法（與常數比較、有初值的變數、相減、位元運算、取餘數）都多出 `TEST`、`CMP`，或少了 `JZ`，或整段消失。這一段的行為取決於編譯結果而不是 C 的語意，由計數規格 `tests/timing/play_class_promotion_cinematic.md` 在 tick 為 0 與不為 0 時各執行一次固定 |
| 0002a47b-0002a48c | src/anim/anispell.c:334 | 行為相同 | bg_layer_idx 加 1 後以 `SAR EDX,31`、`IDIV` 3（`CINEMATIC_BG_LAYER_COUNT`）取有號餘數寫回，`JMP` 回迴圈本體；每個畫格都執行 |
| 0002a491-0002a49d | src/anim/anispell.c:347 | 行為相同 | 以 old_form_sheet、composite、0x10 呼叫 fd2_cycle_sprite_anim_with_bg_frames（0x2A5D0）：16 個畫格 |
| 0002a4a0-0002a4a2 | src/anim/anispell.c:350 | 行為相同 | step = 0，`JMP` 到條件判斷 |
| 0002a4a4-0002a4b8 | src/anim/anispell.c:351 | 行為相同 | fd2_set_vga_palette_range_with_add（0x11DF2）的參數是 0、0xFF、step × 3：加上的亮度從 0 升到 57 |
| 0002a4bb-0002a4c2 | src/anim/anispell.c:352 | 行為相同 | 以 10 呼叫 delay（0x375B2） |
| 0002a4c5-0002a4c9 | src/anim/anispell.c:350 | 行為相同 | `INC ESI`、`CMP ESI,0x14`、`JL`：有號比較，共 20 圈，離開時 step 是 20 |
| 0002a4cb-0002a4d8 | src/anim/anispell.c:357 | 行為相同 | memset 以 0 清掉 composite 的 0x1F400 bytes |
| 0002a4db-0002a4f2 | src/anim/anispell.c:358-359 | 行為相同 | 以第 0 項背景圖層（0x5410B）呼叫 fd2_rle_blit_sprite，參數同滑入段 |
| 0002a4f5-0002a50d | src/anim/anispell.c:360-361 | 行為相同 | `IMUL ESI,ESI,0xA` 用的是閃光迴圈結束時的 step（20），所以 new_form_sheet 的姿勢 0 畫在 x 200；src/ 同樣沿用 step |
| 0002a510-0002a52f | src/anim/anispell.c:362-363 | 行為相同 | 把合成工作區左邊 320×200 複製到畫面，參數同滑入段 |
| 0002a532-0002a540 | src/anim/anispell.c:364 | 行為相同 | fd2_set_vga_palette_range(0, 0xFF, 0)：減去 0，色盤回到原色 |
| 0002a543-0002a54f | src/anim/anispell.c:365 | 行為相同 | 以 new_form_sheet、composite、0x18 呼叫 fd2_cycle_sprite_anim_with_bg_frames：24 個畫格 |
| 0002a552-0002a56d | src/anim/anispell.c:368-370 | 行為相同 | 淡出到黑（0x1F882），memmove 把 saved_screen 的 0xFA00 bytes 寫回 0xA0000，再淡入（fd2_play_palette_fade_in，0x1F525） |
| 0002a572-0002a5c5 | src/anim/anispell.c:372-378 | 行為相同 | 依序以 free（0x37416）釋放 saved_screen、三個背景圖層、old_form_sheet、new_form_sheet、composite，順序與 src/ 相同；全域的三個指標沒有清零，兩邊相同 |
| 0002a5c8-0002a5cf | src/anim/anispell.c:379 | 行為相同 | `ADD ESP,0xC`、還原暫存器、`RET`：cdecl，沒有回傳值。fd2_animate_spell_hit_cinematic 也由 0x2BC31 跳進這段結尾，是編譯器的尾段合併 |
