# fd2_cast_earthquake_spell_with_screen_shake

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00021548-00021556 | src/spell/spellcin.c:69-86 | 行為相同 | 編譯器序言 `PUSH 0x6C`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x40` 配置框架；重建版的探測同為 0x6C、框架同為 0x40。四個堆疊參數、cdecl，由呼叫者清除（`watcom_abi.md`），與 header 的原型 `(uint32, uint32, uint32, uint8 *)` 相同；唯一的呼叫者 fd2_cast_spell_0a_basic 的 0x2153F（0xB、0xC 的處理函式推入法術編號後跳到 0x2153B 共用這個呼叫） |
| 00021559-0002157c | src/spell/spellcin.c:73-75 | 行為相同 | 三個帶初值的區域陣列：`LEA EDI` 指向框架上的陣列，`MOV ESI` 載入初值的位址，各接三個 MOVSD 複製 3 個 dword；依宣告順序是 `src_x_offsets`（0x52096：0x80、0、−0x80）、`src_y_offsets`（0x520A2：0x80、0、0x80）、`src_steps`（0x520AE：0x83、0x80、0x7D），第二、三次照原版重新載入 ESI。初值在 spellcin 模組的 `_DATA`（`original_compiler.md`「記憶體模型」）。框架位置：原版 x 偏移在 +0x1C、步長在 +0x10，重建版兩者對調（x 偏移 +0x10、步長 +0x1C，y 偏移同在 +0x28），各陣列只以自己的位移讀寫，行為相同；區域變數在堆疊上的先後不隨寫法改變（`original_compiler.md`「在個別函式上實測的寫法」末段），改變三個陣列彼此的宣告順序、以及它們與其他區域變數的前後，都不能讓兩者回到原版的位置 |
| 0002157d-0002158b | src/spell/spellcin.c:88-89 | 行為相同 | 0x53A5D（`data_fd2_battle_scene_tile_gfx_ptr`）的原值存進框架 −0x14（`saved_tile_gfx`），呼叫 fd2_convert_battle_tiles_to_24px（0x1399C，無參數）後把回傳的 24px 圖塊庫寫回 0x53A5D |
| 00021590 | src/spell/spellcin.c:90 | 行為相同 | 以 dword 把 0 寫進 0x53EC4（`data_fd2_battle_spell_aoe_count_and_fx_queue_idx`），清空這次施法的效果佇列 |
| 0002159a-000215a7 | src/spell/spellcin.c:91 | 行為相同 | 由右至左推入 `spell_id`（[ESP+0x58]，入口 +8）與 `caster_idx`（一個 PUSH 後的 [ESP+0x58]，入口 +4），呼叫 fd2_deduct_caster_mp（0x1CA89），`ADD ESP,0x8` |
| 000215aa-000215e5 | src/spell/spellcin.c:93-95 | 行為相同 | `malloc(SCREEN_SIZE)`（0xFA00，CRT malloc 0x36D16）存入 EBP（`screen`），為 0 時跳到 0x215E7；接著兩次 `malloc(WORK_AREA_SIZE)`（0x25680）各存入 `work_areas[1]`（框架 −0x4C）、`work_areas[2]`（−0x48），為 0 時跳到同一處；`\|\|` 的短路求值與原版的三個條件跳躍次序相同，第三個不為 0 時跳到 0x215FB |
| 000215e7-000215f6 | src/spell/spellcin.c:96-97 | 行為相同 | 推入 0x501CF 的字串「Out of memory at Earth Quack !!\n」呼叫 printf（0x36DC1），`ADD ESP,0x4`；推入 0 後以 `JMP` 進入 exit（0x36DE4），不返回。重建版字串內容相同 |
| 000215fb-00021607 | src/spell/spellcin.c:99-100 | 行為相同 | `work_areas[0]`（[ESP]，−0x50）= 0x53A49（`data_fd2_graphics_work_area_ptr`）的原值；`work_areas[3]`（−0x44）= `work_areas[1]` |
| 0002160b-00021618 | src/spell/spellcin.c:102 | 行為相同 | `malloc(SCALED_TILE_TABLE_SIZE)`（0x4000），回傳值存入 EDI（`tile_table`）；原版不檢查是否為 0，src/ 也不檢查 |
| 0002161a-0002161c | src/spell/spellcin.c:103 | 行為相同 | 列迴圈 `i`（EBX）設為 0，跳到 0x2165B 的條件 |
| 0002161e-0002162a | src/spell/spellcin.c:105 | 行為相同 | 由右至左推入框架 −0x1C 的 8 byte 輸出區塊位址（`&tile`，`tile_info`）、`i`（EBX，列 y）、`j`（ESI，欄 x），呼叫 fd2_read_tile_attribute_at_pos（0x12E38），`ADD ESP,0xC` |
| 0002162d-0002164e | src/spell/spellcin.c:106-107 | 行為相同 | `MOVZX` 零擴展讀 `tile.tile_id`（+0 word），×9（SHL 3 加回原值）再 SHL 6 得 ×0x240（`TILE_SIZE * TILE_SIZE`）；加上 0x53A5D 的新圖塊庫 +6（`sizeof(tile_sheet_header)`），以 dword 寫入 `tile_table` 的第 `i * SCALED_TILE_TABLE_COLS + j` 項（`SHL EAX,6` 加 ESI、SIB 倍率 4）。原版在乘法之前先把圖塊庫指標載入 ECX、最後以 `LEA EAX,[ECX+6]` 相加，重建版在乘法之後以 `MOV EAX,[0x53A5D]`、`ADD EAX,6` 相加，指令數相同、這段之間沒有呼叫，讀到的值相同；改變加數的次序與括號、寫成 `(int)sizeof`、byte 指標運算或取陣列元素的位址，都不能讓載入回到乘法之前 |
| 00021651-00021658 | src/spell/spellcin.c:104 | 行為相同 | `j++`，與 0x53AC1（`data_fd2_battle_map_width_tiles`，`int32`）有號比較，`JL` 回到本體 |
| 0002165a-00021665 | src/spell/spellcin.c:103-104 | 行為相同 | `i++`，與 0x53AC5（`data_fd2_battle_map_height_tiles`，`int32`）有號比較，`JGE` 離開；否則 `j` 設為 0 並跳到內層條件。地圖高或寬 ≤ 0 時不填表 |
| 00021667-0002166f | src/spell/spellcin.c:111 | 行為相同 | 慢速抖動 `j`（ESI）從 0 起，與 3（`EARTHQUAKE_SLOW_SHAKE_FRAME_COUNT`，`int` 與有號數比較，常數加不加 `(int)` 指令相同）有號比較，`JGE` 到 0x21744 |
| 00021675 | src/spell/spellcin.c:112 | 行為相同 | 0x53A49 = EBP（`screen`），讓 fd2_blit_scaled_tile_map_view 畫進畫面大小的緩衝區 |
| 0002167b-000216d5 | src/spell/spellcin.c:113-120 | 行為相同 | 由右至左推入：EDI（`tile_table`）；`src_steps[j]`（一個 PUSH 後的 [ESP+ESI*4+0x14]，重建版是 +0x20，即各自框架上的步長陣列）；0x53AAD（`data_fd2_battle_view_window_origin_y`）×0xC00（`SCALED_BLIT_FP_TILE`，×3 再 SHL 0xA）加 0x51A8B（`data_fd2_battle_view_window_height_tiles`）×0x600（`SCALED_BLIT_FP_TILE / 2`，×3 再 SHL 9）加 `src_y_offsets[j]`；同樣以 0x53AA9（`_origin_x`）、0x51A87（`_width_tiles`）與 `src_x_offsets[j]` 算出的第 1 個參數。原版兩個參數都先算原點項，src/ 依此把原點項寫在前面（寫在後面時順序對調）。都是 32 位元的乘法與加法，沒有號性差別；呼叫 fd2_blit_scaled_tile_map_view（0x1F558），`ADD ESP,0x10`。0x2167C `MOV EBX,ESI` 把 `j` 複製到 EBX，供 0x21711 使用 |
| 000216d8-00021706 | src/spell/spellcin.c:121-123 | 行為相同 | 由右至左推入 0xC0（`BATTLE_VIEW_HEIGHT`）、0x138（`BATTLE_VIEW_WIDTH`）、0x140（`SCREEN_PITCH`）、0x53A49（此時是 `screen`）+ 0x504（`BATTLE_VIEW_SCREEN_OFFSET`）、0x1C8（`WORK_AREA_PITCH`）、`work_areas[j]` + 0x8088（`WORK_AREA_VIEW_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18` |
| 00021709-0002170c | src/spell/spellcin.c:124 | 行為相同 | 0x53A49 = `work_areas[j]`（[ESP+ESI*4]），之後的角色畫進這個畫格緩衝區 |
| 00021711-0002171c | src/spell/spellcin.c:125 | 行為相同 | 角色迴圈 `i`（EBX）的初值：`XOR EBX,ESI` 時 EBX 是 0x2167C 複製的 `j`，結果為 0；重建版產生同一條指令（`i`、`j` 照原版共用於各迴圈，見函式內的註解）。`i++` 與 0x53BEB（`data_fd2_battle_runtime_char_count`，`int32`）有號比較，`JGE` 回到 0x2166B 的 `j++` |
| 00021722-00021742 | src/spell/spellcin.c:126-127 | 行為相同 | `i` ×0x50（×5 再 SHL 4）加 0x53A45（`data_fd2_battle_runtime_char_array_ptr`），`TEST byte ptr [+5],1`：`runtime_char.flags` 的 `CHARFLAG_DEAD`，遮罩寫成 `(int)CHARFLAG_DEAD` 才是這條 `TEST byte`（`src_conventions.md`「列舉、旗標與常數」）；設定時跳過，否則推入 `i` 呼叫 fd2_paint_char_sprite_at_world_pos（0x127E0），`ADD ESP,0x4` |
| 00021744-00021746 | src/spell/spellcin.c:132 | 行為相同 | 快速抖動 `i`（EBX）設為 0，跳到 0x2178C 的條件 |
| 00021748-0002177e | src/spell/spellcin.c:136-138 | 行為相同 | 由右至左推入 0xC0、0x138、0x1C8、`work_areas[i % EARTHQUAKE_TREMOR_CYCLE]` + 0x8088、0x140、0xA0504（`SCREEN_BASE + BATTLE_VIEW_SCREEN_OFFSET`），呼叫 fd2_blit_rectangle（0x11EB0），`ADD ESP,0x18`。取餘數是 `SAR EDX,0x1F`／`IDIV` 的有號運算（`i` 是 `int`，`i` 不為負所以餘數 0～3）；原版的除數放 ECX，重建版放 ESI（此時 ESI 已不再使用，到 0x21824 才重新設定），結果相同 |
| 00021781-00021788 | src/spell/spellcin.c:139 | 行為相同 | 推入 10 呼叫 delay（0x375B2），`ADD ESP,0x4` |
| 0002178b-0002178f | src/spell/spellcin.c:132 | 行為相同 | `i++`，與 0x3C 有號比較，`JGE` 到 0x217BC；共 60 個畫格 |
| 00021791-000217a6 | src/spell/spellcin.c:133 | 行為相同 | `i` 與 0x2B 有號比較，`JGE` 跳過音效；否則 `i % 6` 以 `SAR`／`IDIV` 有號求餘，不為 0 時跳過（除數同樣原版在 ECX、重建版在 ESI）。播放的畫格是 0、6、…、0x2A，共 8 次 |
| 000217a8-000217ba | src/spell/spellcin.c:134 | 行為相同 | 由右至左推入 1、0xD 與 0x53B13（`data_fd2_audio_status_effect_sfx_handle_ptr`）的值，呼叫 fd2_play_sfx_with_handle（0x25A96），`ADD ESP,0xC`，`JMP` 回到畫面複製 |
| 000217bc-000217da | src/spell/spellcin.c:142-144 | 行為相同 | 依序 free（0x37416）`screen`（EBP）、`work_areas[1]`、`work_areas[2]`，各 `ADD ESP,0x4` |
| 000217dd-000217e0 | src/spell/spellcin.c:145 | 行為相同 | 0x53A49 = `work_areas[0]`（原本的工作區） |
| 000217e5-000217f7 | src/spell/spellcin.c:146-147 | 行為相同 | free 0x53A5D 目前的值（24px 圖塊庫），再把 `saved_tile_gfx`（框架 −0x14）寫回 0x53A5D |
| 000217fc-00021803 | src/spell/spellcin.c:148 | 行為相同 | 推入 0 呼叫 fd2_composite_battle_frame（0x11CAC），`ADD ESP,0x4` |
| 00021806-00021808 | src/spell/spellcin.c:150 | 行為相同 | 目標迴圈 `i`（EBX）設為 0，跳到 0x2181A 的條件 |
| 0002180a-00021816 | src/spell/spellcin.c:155 | 行為相同 | 命中的區塊（編譯器排在迴圈條件之前）：重讀 ESI 所指的目標索引（`MOVZX` 零擴展），由右至左推入它、0x5E（`UI_SPRITE_FLOAT_DIGITS_WHITE`）與 EAX（fd2_calc_magic_damage 的回傳值），呼叫 fd2_show_damage_number（0x1E0DB），`ADD ESP,0xC` |
| 00021819-0002181e | src/spell/spellcin.c:150 | 行為相同 | `i++`，與 `target_count`（[ESP+0x5C]，入口 +0xC）有號比較，`JGE` 到 0x21848；src/ 寫成 `i < (int)target_count`，目標數 ≤ 0 時不處理任何目標 |
| 00021820-00021833 | src/spell/spellcin.c:151 | 行為相同 | 推入 `spell_id`（[ESP+0x58]），ESI = `target_idx_array`（一個 PUSH 後的 [ESP+0x64]，入口 +0x10）+ `i`，`MOVZX` 零擴展讀出目標索引推入，呼叫 fd2_calc_magic_damage（0x1C75E），`ADD ESP,0x8`；回傳值以 `int` 接收 |
| 00021836-00021838 | src/spell/spellcin.c:152 | 行為相同 | `TEST EAX,EAX`／`JNZ` 0x2180A：`damage == 0` 的相等比較，號性無關 |
| 0002183a-00021846 | src/spell/spellcin.c:153 | 行為相同 | 回傳 0 時重讀 ESI 所指的目標索引（`MOVZX`），推入後呼叫 fd2_show_miss_indicator（0x1E1DC），`ADD ESP,0x4`，`JMP` 到 0x21819 的 `i++` |
| 00021848-0002184f | src/spell/spellcin.c:159 | 行為相同 | 推入 0 呼叫 fd2_composite_battle_frame（0x11CAC），`ADD ESP,0x4` |
| 00021852-0002185e | src/spell/spellcin.c:160-161 | 行為相同 | 呼叫 fd2_animate_spell_projectile_paths（0x1DF58），`ADD ESP,0x40` 釋放框架，還原 EBP、EDI、ESI、EBX，以不帶位元組數的 `RET` 返回；沒有設定 EAX，函式沒有回傳值 |
