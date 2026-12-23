# fd2_render_filled_circle_band_anim

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00022046-00022054 | src/gfx/rndscene.c:1097-1105 | 行為相同 | 編譯器序言 `PUSH 0x30`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP，沒有區域框架；`cx` 載入 EBP。重建版的 64 條指令與原版的助記符、暫存器與順序全部相同。六個參數由堆疊傳入（入口 +4～+0x18），呼叫者以 `ADD ESP,0x18` 清除，沒有回傳值 |
| 00022058-00022074 | src/gfx/rndscene.c:1109 | 行為相同 | 由右到左推入 `palette_remap_src`、`end_row`、`start_row`、0x10、`r`、`cy`、`cx`，呼叫 fd2_render_circle_anim_row（0x219AD，cdecl 七個參數），`ADD ESP,0x1C` 清除。0x10 除以 callee 的 10.0 就是 1.6 倍的水平比例 |
| 00022077-00022077 | src/gfx/rndscene.c:1110 | 行為相同 | 呼叫 fd2_composite_all_chars_overlay（0x127A9），沒有參數與回傳值，把角色畫進工作區 |
| 0002207c-00022098 | src/gfx/rndscene.c:1111 | 行為相同 | 與第一次呼叫只差第 5 個引數：0x22084 推入的是入口 +8 的 `cy`，所以這次從圓心列開始；`ADD ESP,0x1C` 清除 |
| 0002209b-0002209b | src/gfx/rndscene.c:1113 | 行為相同 | `row`（ESI）= `start_row`，排在半寬的浮點計算之前 |
| 0002209f-000220ae | src/gfx/rndscene.c:1117 | 行為相同 | `FILD` 以有號 32 位元整數載入 `r`，乘上 double 1.6（原版 0x50208，`CIRCLE_BAND_RADIUS_SCALE`），`__CHP`（0x377A4）向零取整後 `FISTP` 存回參數 `r` 的槽。src/ 寫 `(float)r`，產生的仍是整數直接 `FILD`，沒有先捨入成 float，數值與原版相同 |
| 000220b2-000220ba | src/gfx/rndscene.c:1119-1120 | 行為相同 | `left`（EDI）= `cx` − 半寬，有號 `JGE` 0 時跳到不裁切的路徑 |
| 000220bc-000220c0 | src/gfx/rndscene.c:1121-1122 | 行為相同 | `left` < 0 時 `left` = 0、`left_width`（EAX）= `cx` |
| 000220c2-000220c2 | src/gfx/rndscene.c:1123-1125 | 行為相同 | 沒有越界時 `left_width` = 半寬 |
| 000220c6-000220d2 | src/gfx/rndscene.c:1126 | 行為相同 | `cx` + 半寬與 0x138（`BATTLE_VIEW_WIDTH`）以有號比較，`JL` 成立就用整個半寬；等於 0x138 時走裁切，結果同樣是 0x138 − `cx`。src/ 兩邊都是 int，`>=` 的常數就是 0x138 |
| 000220d4-000220dd | src/gfx/rndscene.c:1127 | 行為相同 | 裁切時 `right_width` = 0x138 − `cx`，放進 EBP；`cx` 之後不再使用 |
| 000220df-000220df | src/gfx/rndscene.c:1128-1130 | 行為相同 | 沒有越界時 `right_width` = 半寬 |
| 000220e3-000220e3 | src/gfx/rndscene.c:1131 | 行為相同 | `run_length`（EBP）= `right_width` + `left_width`，在算位址之前先算好 |
| 000220e5-000220f9 | src/gfx/rndscene.c:1133 | 行為相同 | 讀 `data_fd2_graphics_work_area_ptr`（0x53A49），加 0x8088（`WORK_AREA_VIEW_OFFSET`），加到 `left` 上，再加 `start_row` × 0x1C8（`WORK_AREA_PITCH`，`IMUL` 取低 32 位元）；都是低 32 位元加法，次序不影響結果 |
| 000220fb-000220ff | src/gfx/rndscene.c:1136 | 行為相同 | 迴圈頂端以有號比較 `row` 與 `cy`，`JGE` 離開，`start_row` >= `cy` 時一次都不跑。原版直接跳進 fd2_execute_aoe_spell_with_caster_portrait_radial_scatter 本體內 0x21DAD 的結尾（`POP EBP`、`POP EDI`、`POP ESI`、`POP EBX`、`RET`），重建版的同一條 `JGE` 跳到自己這一邊的同一組指令，執行的指令數相同 |
| 00022105-00022110 | src/gfx/rndscene.c:1137 | 行為相同 | 由右到左推入 `run`、`run_length`、`palette_remap_src`，呼叫 fd2_apply_palette_remap_run（0x4DB9C，cdecl 三個參數，header 的 `modify` 是 EAX、EBX、ECX、EDX，迴圈的變數都在 ESI、EDI、EBP），`ADD ESP,0xC` 清除。長度 0 會讓 callee 跑 2^32 次，兩邊相同；呼叫者的半徑最小是 1（`fd2_play_variant_b_slide_pre_effect(1, 2)`），半寬至少 1，長度大於 0 |
| 00022113-0002211a | src/gfx/rndscene.c:1138-1140 | 行為相同 | `run` 加 0x1C8（`WORK_AREA_PITCH`），`row` 加 1，無條件跳回 0x220FB 的測試 |
