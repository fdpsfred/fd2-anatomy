# tests/timing/blit_rectangle.md

判斷者：agent
commit：c03e15032

## L3-3 1:cb49bf29ad20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參數、檔案、位址；逐列以 `memmove` 複製矩形 | ghidra 0x11EB0-0x11EED fd2_blit_rectangle；src src/gfx/blitspr.c:112-122 fd2_blit_rectangle | 修改 | 補上函式做什麼 |
| 戰場畫格合成的最後一步在 0x11D36 | ghidra 0x11D12-0x11D3F fd2_composite_battle_frame | 保留 | |
| 法術與過場動畫把整個畫面推到 VGA 經過這裡；迴圈還會等 BIOS tick 或 `delay`，複製時間影響畫格長度 | ghidra 0x2ACB2, 0x2ACBC fd2_play_spell_cast_sequence；ghidra 0x24BC4-0x24BCE fd2_animate_screen_shake；ghidra 0x2A5F4, 0x2A684 fd2_cycle_sprite_anim_with_bg_frames | 修改 | 原寫每個畫格都是先複製、「之後才等待」；有的迴圈先等待再複製，改成不提先後 |
| 130 個畫格迴圈，81 個不必經過另一個有畫格迴圈的函式 | run `python tools/timing/timing.py loops fd2_blit_rectangle`：exit 0，130 frame loops, 81 direct；repo tools/timing/output.md | 修改 | 原寫 81 個「直接呼叫」；工具的 `direct` 包括經過中間函式的呼叫，迴圈裡直接有呼叫點的只有 42 個 |

## L5-5 1:db9d606c1475

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 函式本身不讀全域，輸入只有 6 個堆疊參數，一張快照就夠 | ghidra 0x11EB0-0x11EED fd2_blit_rectangle；ghidra 0x36CEA-0x36D06；ghidra 0x373C4-0x37415 memmove | 修改 | 原寫不讀任何全域；`__CHK` 會讀 0x52814 與 0x52794，補上 |
| CH01 待命快照，來源與目的是測試緩衝區 | repo tools/timing/spec.md；repo tests/timing/blit_rectangle.md | 保留 | |

## L7-13 6:6b7ec3ebe258

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 最常見的四種形狀，116 個呼叫點中有 112 個 | run 自寫腳本反組譯原版全部 116 個 `CALL 0x11EB0` 之前的 `PUSH`：依文中順序是 46、23、21、22 個；ghidra 0x11D12-0x11D36 fd2_composite_battle_frame；ghidra 0x2ACB2 fd2_play_spell_cast_sequence；ghidra 0x27B7D fd2_execute_special_attack_skill；ghidra 0x1FABB fd2_title_attract_and_main_menu | 修改 | 原寫呼叫者實際傳的就是這四種；另有 4 個呼叫點的列距不同。第三種原寫「畫面存回合成區」，來源多半是背景圖像，也改正 |
| 其餘 4 個呼叫點只有列距不同，不影響路徑 | ghidra 0x11FA4-0x120FE fd2_composite_battle_tile_map；ghidra 0x21701 fd2_cast_earthquake_spell_with_screen_shake；ghidra 0x2987A, 0x29A91 fd2_execute_combat_hit_cinematic；src src/gfx/rndscene.c:1431-1470 fd2_composite_battle_tile_map；src src/spell/spellcin.c:105-125 fd2_cast_earthquake_spell_with_screen_shake；src src/anim/anicine.c:943-944,982-983 fd2_execute_combat_hit_cinematic；run 自寫腳本反組譯：尺寸都是 0x138 × 0xC0 或 0x140 × 0xC8 | 修改 | 新增：說明規格為什麼不列這些呼叫點 |

## L14-16 3:efe5345f0fc9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 列數 0 與 -1 都不複製，有號比較；遊戲不會傳 | ghidra 0x11EE3-0x11EE7 fd2_blit_rectangle；run 自寫腳本反組譯全部 116 個呼叫點：列數都是常數 0xC0 或 0xC8 | 修改 | 補上遊戲不會傳這兩個值 |
| 每列 0、1、2、3、5、7 bytes 時 `MOVSD`、`MOVSB` 的次數 | ghidra 0x37405-0x3740F memmove | 修改 | 補上除數是 4，以及長度 0 時不搬 |
| 重疊的三種安排各走哪條路徑 | ghidra 0x373D2-0x373FC memmove；run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 16 個驅動呼叫：目的在後 1 byte 的兩次每列都倒著複製，在前的順向，相同時字串重複 0 次 | 修改 | 寫明目的是走到 `memmove` 的其餘路徑 |

## L18-18 1:56fb01830ffc

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 走到每一條指令與每個條件跳躍的兩個方向 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 16 個驅動呼叫並記錄執行過的位址：兩邊都沒有未執行的指令，也沒有只走一個方向的條件跳躍 | 修改 | 新增：說明涵蓋的程度 |

## L20-20 1:19839a7dfc2b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `memmove` 照常執行並計入，兩邊的程式碼相同 | ghidra 0x373C4-0x37415 memmove；run 比較原版與目前重建的 FD2.EXE：`memmove` 的 82 bytes 相同 | 修改 | 原寫是同一份程式庫的程式碼；改成直接比對過的說法 |

## L22-29 7:e257bb4c06b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `dst`、`src` 取位址記號，`memmove` 依先後與重疊選路徑 | ghidra 0x11ED2-0x11EDE fd2_blit_rectangle；ghidra 0x373D2-0x373DD memmove；repo tools/timing/spec.md | 保留 | |
| 兩個列距取值，決定第二列起兩個位址的相對位置 | ghidra 0x11EDC-0x11EDE fd2_blit_rectangle | 修改 | 補上與執行路徑的關係，句子改通順 |
| `row_bytes` 取值，順向與倒著的複製次數 | ghidra 0x11ECE fd2_blit_rectangle；ghidra 0x37406-0x3740F, 0x373EE-0x373F7, 0x373D8-0x373DD memmove | 修改 | 補上它也影響重疊的判斷 |
| `row_count` 取值，唯一的分支是列數迴圈 | ghidra 0x11EE3-0x11EE7 fd2_blit_rectangle | 保留 | |

## L31-33 2:158f6ac9a214

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩條複製路徑都沒有看位址低位的分支 | ghidra 0x373DF-0x37411 memmove | 保留 | |
| 沒有等待 BIOS tick 的呼叫，不需要 `marker` | ghidra 0x11EB5, 0x11ED4 fd2_blit_rectangle | 保留 | |

## L35-54 20:82d7022945e2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 規格區塊：CH01 待命快照、16 個呼叫、指紋項都與正文相同 | repo tools/timing/spec.md；run 以 `tools/timing/timing.py` 的 `parse_spec`、`write_job` 解析：1 張快照、16 個驅動呼叫、1 個追蹤 | 保留 | |

## L56-56 1:783ad901670e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 16 次呼叫、16 種指紋，計數相等；各形狀的指令數與重複次數 | run 以 Unicorn 對原版與重建版的 CH01 待命快照執行規格的 16 個驅動呼叫並計數：兩邊逐次相同，6749／14976、7029／16000、7629／16000、29／0，16 組參數互不相同 | 修改 | 數字不變；原寫「來源在目的之前」，改成位址較低而且不重疊，並寫明 7629 條是整個畫面的數字 |
