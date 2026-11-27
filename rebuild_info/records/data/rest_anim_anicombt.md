# rest_anim_anicombt
判斷者：agent-design
審核者：agent-review
審核結果：通過

## 設計

本單位是 `src/anim/anicombt.c` 七個函式（`fd2_animate_spell_overlay_blink`、`fd2_play_death_animation_and_mark_dead`、`fd2_show_damage_number`、`fd2_show_miss_indicator`、`fd2_animate_combat_hit_with_hp_drain`、`fd2_animate_attack_hit_sequence`、`fd2_animate_combat_speech_bubbles`）中沒有其他單位列為候選的 23 筆必要紀錄，另外認領兩筆不在候選中、但屬於本設計新 struct 的 array_elem 紀錄（M:0001ea63:R、M:0001eab5:R）。本單位沒有全域，也沒有 Ghidra 項目。設計分成下列幾項。

**1. 攻擊動畫腳本的版面（`src/include/table.h`，新增 struct `attack_anim_step`、`attack_anim_script` 與 enum `attack_anim_sfx`）。** `fd2_get_attack_anim_pattern_for_weapon`（0x4E52D）回傳指標表 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 的一個元素（0x4E536 `MOV EAX,[EBX+0x61955]`），指向腳本池 `data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b` 中的一筆腳本。`fd2_animate_attack_hit_sequence` 把它存進 EDI（0x1E9D1），+0 讀成步數（0x1E9D3 `MOVZX EAX,byte ptr [EAX]`，0x1E9D6 存進 `[ESP+0x8]`，0x1EAA9 `CMP EBX,[ESP+0x8]`／0x1EAAD JGE 當迴圈上限），第 n 步讀 `[EDI + n×2 + 2]` 當音效（0x1EAB5）、`[EDI + n×2 + 1]` 當精靈索引（0x1EA63，0x1EA68 推入成為 fd2_alloc_and_blit_indexed_sprite_chunk 的最後一個參數）。所以一筆腳本是「步數 1 byte，接著步數筆（精靈索引、音效索引）各 1 byte 的步」，長度 1 + 2 × 步數。腳本池 84 byte 的實際內容（read_memory 0x619A9）是步數 6、6、6、8、8、5 的六筆腳本首尾相接（13 + 13 + 13 + 17 + 17 + 11 = 84），與這個版面一致。

| 型別 | 位移 | 欄位 | 型別 | 意義與依據 |
| --- | --- | --- | --- | --- |
| `attack_anim_step` | +0 | `sprite_id` | uint8 | 這一步畫在防守方格上的 UI 精靈索引（0x1EA63、0x1EA68-0x1EA81） |
| `attack_anim_step` | +1 | `sfx_id` | uint8 | 這一步的音效索引；`ATTACK_ANIM_NO_SFX`（0xFF）表示不播（0x1EAB5、0x1EABA-0x1EABF） |
| `attack_anim_script` | +0 | `step_count` | uint8 | 步數（0x1E9D3、0x1EAA9-0x1EAAD） |
| `attack_anim_script` | +1 | `steps` | `attack_anim_step[1]` | 步陣列；實際有 `step_count` 筆，宣告成 1 筆（變長記錄，見下） |

- 腳本是變長記錄：宣告的 `steps[1]` 只是陣列的起點，`ASSERT_SIZE(attack_anim_script, 3)` 是宣告的大小，不是一筆腳本的長度。腳本池本身維持 `const uint8[84]`、指標表維持 `const uint8 *[21]`（屬於 object3_00060000，已 commit）；`fd2_animate_attack_hit_sequence` 把回傳的 `uint8 *` 轉型成 `const attack_anim_script *` 再存取欄位。指標表與回傳型別要不要改成 `const attack_anim_script *` 交給逐函式改寫（見「交出的事項」）。
- `enum attack_anim_sfx` 只有一個成員 `ATTACK_ANIM_NO_SFX = 0xFF`：0x1EABA `CMP EAX,0xff`／0x1EABF JZ 跳過播放音效，直接到 0x1EA28 的姿勢判斷。音效索引的其他值是音效庫的索引（0x1EA1A-0x1EA20 推給 fd2_play_sfx_with_handle），不在這個 enum 中，所以 `sfx_id` 不加 `/* enum */` 註明。

**2. 戰鬥面板座標的哨兵（`src/include/anim.h`，新增 enum `combat_bubble_pos_sentinel`）。** object2_000539a0 已把 0x53A30 定成 `combat_bubble_pos[2]`，第 1 筆（攻擊方）的 x 等於 −1 表示防守方不能反擊、這一筆不用：0x1EB2C 呼叫 fd2_check_can_counter_attack 的結果不是 1 時 0x1EB4C `MOV dword ptr [0x53a38],0xffffffff`，之後 0x1EB8E、0x1EBE0、0x1EC0E 三處 `CMP dword ptr [0x53a38],-0x1`／JZ 決定要不要畫、還原、釋放這一筆的氣泡。四筆是同一個哨兵，具名 `COMBAT_BUBBLE_POS_NONE = -1`。enum 有負值成員，9.5a 把它當成有號 `int`，與 `int32 x` 比較與指定都是 32 位元的 −1，三處比較是相等比較，沒有號性問題。

**3. HP 條面板的座標就是 `combat_bubble_pos`。** `fd2_animate_combat_hit_with_hp_drain` 的第 3 個參數（0x1E867 `MOV ESI,[ESP+0x28]`）是呼叫端 fd2_execute_ai_physical_attack 傳入的 `combat_bubble_pos` 位址：0x1554C 呼叫 fd2_animate_combat_speech_bubbles，回傳值（0x1EC20 `MOV EAX,0x53a30`）在 0x15556 存進 EDI，0x155A1 以 EDI（第 0 筆，防守方）、0x15603-0x15606 以 EDI + 8（第 1 筆，攻擊方）推入當第 3 個參數。所以 0x1E948 讀的 +4 是 `combat_bubble_pos.y`（加 6 後乘 0x140 得列位移，0x1E94B-0x1E955），0x1E95D 讀的 +0 是 `combat_bubble_pos.x`（加到位址上當欄位移）。src/ 的參數維持 `uint32 panel_xy_ptr`，存取處轉型成 `combat_bubble_pos *`（參數型別的修改交給逐函式改寫）。

**4. 浮動數字的格子（`src/include/anim.h`，新增 enum `floating_damage_sprite_id` 與 `floating_damage_layout`；沿用 `FLOATING_DAMAGE_SPRITES_PER_ENTRY`）。**

- 兩個入列函式的迴圈上限 4（fd2_show_damage_number 0x1E16B `CMP EBX,0x4`／0x1E16E JGE；fd2_show_miss_indicator 0x1E260 `CMP EDX,0x4`／0x1E263 JGE）就是每筆佔的佇列格數：迴圈結束後兩函式都把佇列長度加同樣的 4（0x1E1D0、0x1E286，object2_00053a81 已寫成 `FLOATING_DAMAGE_SPRITES_PER_ENTRY`）。寫 `FLOATING_DAMAGE_SPRITES_PER_ENTRY`；比較是有號的，寫成 `(int)FLOATING_DAMAGE_SPRITES_PER_ENTRY`。
- 精靈編號 0 是「這格不畫」：fd2_show_damage_number 位數不夠的格在 0x1E162 寫 `MOV byte ptr [EAX+0x53c6c],0x0`；消費者 fd2_animate_spell_projectile_paths 在 0x1E012 讀出、0x1E019 `TEST EDX,EDX`／0x1E01B JZ 跳過該格，非 0 才當精靈索引（0x1E03D-0x1E045）。具名 `FLOATING_DAMAGE_SPRITE_NONE = 0`（enum `floating_damage_sprite_id`）。佇列元素的其他值是精靈索引，不在 enum 中，所以佇列宣告不加 `/* enum */`。
- 水平間距 5：兩函式都以 `MOV AL,格序`、`MOV AH,0x5`、`MUL AH` 算格序 × 5（0x1E183-0x1E187；0x1E26D-0x1E271），再加 2（0x1E18B `ADD DL,0x2`；miss 的第 1 格以外是 0x1E282 `ADD AL,0x2`）或 3（miss 的第 1 格，0x1E278 `ADD AL,0x3`）後寫進 X 偏移佇列（0x1E193、0x1E27A）；消費者在 0x1E060-0x1E067 把 X 偏移直接加到目的像素位址。5 是相鄰兩個浮動圖示的像素間距，具名 `FLOATING_DAMAGE_SPRITE_STEP_X = 5`（enum `floating_damage_layout`）。加上的 2、3 是起點的位移，不是本單位的候選，保留字面；fd2_show_miss_indicator 第 1 格 src/ 寫成合併的 `8`（= 1 × 5 + 3），不動。

**5. 法術命中標示的色帶旋轉（`src/include/gfx.h`，新增 enum `tint_ramp`）。** `fd2_tile_blit_24x24_with_tint_offset`（0x4DC34）把每個不透明像素畫成「((來源像素 + 第 5 個參數) & 7) + 第 4 個參數」（0x4DC49-0x4DC4E 把第 5 個參數放進 AH、7 放進 DH，0x4DC6B `ADD AL,AH`、0x4DC6D `AND AL,DH`、0x4DC6F `ADD AL,DL`；另兩種模式 0x4DC83-0x4DC87、0x4DC9F-0x4DCA3 相同）：色帶有 8 色，第 5 個參數是在色帶內的旋轉量。fd2_animate_spell_overlay_blink 的旋轉量是 `7 − 畫格 % 8`：0x1CDD3 `MOV ECX,0x8`、0x1CDD8-0x1CDDF 以畫格 ESI 有號 IDIV，0x1CDE1 `MOV EAX,0x7`、0x1CDE6 `SUB EAX,EDX`，0x1CDE8 最先推入成為第 5 個參數。新增 `TINT_RAMP_COLOR_COUNT = 8`：除數寫 `(int)TINT_RAMP_COLOR_COUNT`（有號 IDIV），7 寫 `(int)TINT_RAMP_COLOR_COUNT - 1`（色帶內最大的旋轉量）。callee 的遮罩 7（I:0004dc4e:1）屬於 rest_gfx_blittile，建議沿用（見「交出的事項」）。

**6. 額外攻擊機率（暫時保留字面 3，交編排者定案）。** 0x1E8BE 呼叫 fd2_advance_rng_state，0x1E8C3-0x1E8CD 以 100（`MOV EBX,0x64`）有號 IDIV，0x1E8CF `CMP EDX,0x3`／0x1E8D2 JGE：餘數小於 3 時 0x1E8D4 把剩餘攻擊次數設成 2，也就是 3% 的機率多打一下。`src/anim/anicine.c` 的 0x2946A-0x29480（I:0002947b:1，rest_anim_anicine 的候選）是逐指令相同的同一條規則（同樣 CALL 0x4E893、`MOV EBX,0x64`、`IDIV EBX`、`CMP EDX,0x3`／`JGE`、剩餘攻擊次數設成 2）。兩份紀錄都還沒審核通過，rest_anim_anicine 已保留字面並把「兩處要不要具名、由哪個單位定義」交給編排者；依共同規則，本單位不單方面具名，暫時保留字面 `3`，並在「交出的事項」交給編排者定案。除數 100 不是本單位的候選，保留字面。

**7. 沿用既有常數的三組。**

- 0x1E930 `IMUL EDX,EDI,0x45`（EDI 是 0x1E917 存下的攻擊後 HP），0x1E935-0x1E938 有號除以最大 HP，0x1E93B `LEA EDI,[EAX+0x1]` 得扣血動畫的下限段數：與 consts_hp_bar_geometry 的 0x1E827 是同一個換算式（HP × 0x45 ÷ 最大 HP + 1，HP 等於最大 HP 時得滿格 0x46），照該單位的建議寫 `HP_BAR_FULL_SEGMENTS - 1`。
- 0x1DD09 `MOV ECX,0x4`、0x1DD0E-0x1DD15 以畫格索引 EDI 有號 IDIV，0x1DD17 把餘數 DL 寫進 runtime_char +0x03（`facing`）：4 是面向值的個數，照 runtime_char 的建議寫 `FACING_COUNT`，有號除法寫 `(int)FACING_COUNT`。
- 0x1E1BD-0x1E1C4：數字精靈基底加上數字字元後 `SUB DL,0x30`，0x30 是字元碼 `'0'`，src/ 已寫成字元字面 `'0'`，保留。

**8. 記憶體存取的 struct 欄位。** fd2_show_damage_number（0x1E10E-0x1E118）與 fd2_show_miss_indicator（0x1E1F6-0x1E20A）以「索引 × 0x50 + `data_fd2_battle_runtime_char_array_ptr`」取得目標角色，`MOVZX` 讀 +0、+1，就是 runtime_char 已定案的 `pos_x`、`pos_y`（之後與視窗原點 0x53AA9、0x53AAD 比較）。

## 型別、長度、邊界與依據

- `attack_anim_step`：2 byte，`sprite_id` +0、`sfx_id` +1（0x1EA63 `[EDI+EAX*2+0x1]`、0x1EAB5 `[EDI+EAX*2+0x2]`，EDI 是腳本起點，步距 2）。`attack_anim_script`：`step_count` +0、`steps` +1，宣告大小 3（變長，實際長度 1 + 2 × `step_count`，腳本池中最長 17 byte）。步數是無號 byte（0x1E9D3 MOVZX），與步序以有號比較（0x1EAAD JGE），src/ 已寫成 `(int)step_iter < (int)(uint32)step_count`，不變。
- 兩個 struct 都只以指標存取（沒有任何全域或欄位以值宣告成這兩個型別），Ghidra 由腳本建立在 `/fd2/table`；不改任何全域、參數或回傳的型別。
- 新增的五個 enum：`attack_anim_sfx`（0xFF）、`combat_bubble_pos_sentinel`（−1）、`floating_damage_sprite_id`（0）、`floating_damage_layout`（5）、`tint_ramp`（8）。沒有任何儲存位置以 `/* enum */` 註明它們，Ghidra 端由腳本新建（取放得下的最小大小），不涉及既有 enum 的大小。
- 號性與轉型（`src_conventions.md`「enum 常數用在有號比較時要轉型」）：沒有負值成員的 enum 常數在 9.5a 是無號的，下列有號運算都加 `(int)`：0x1E16B／0x1E16E 與 0x1E260／0x1E263（JGE）、0x1CDDF（IDIV）、0x1DD15（IDIV）。`7 − 餘數` 的 7 寫成 `(int)TINT_RAMP_COLOR_COUNT - 1`，結果與原本的 `int` 運算相同（0x1CDE1-0x1CDE6）。`COMBAT_BUBBLE_POS_NONE` 所屬 enum 有負值成員，本身就是有號 `int`。`HP_BAR_FULL_SEGMENTS - 1` 是乘數（0x1E930 IMUL 取低 32 位元），乘積已在 src/ 轉成 `int` 再做有號除法，號性不影響指令。`ATTACK_ANIM_NO_SFX` 與 `FLOATING_DAMAGE_SPRITE_NONE` 只用在相等比較與 byte 指定，`FLOATING_DAMAGE_SPRITE_STEP_X` 是乘數（0x1E187、0x1E271 8 位元 MUL，結果截成 uint8），不需要轉型。
- 邊界：旋轉量 0～7（畫格 0～9 依序為 7、6、5、4、3、2、1、0、7、6，0x1CD9C `CMP ESI,0xa` 跑 10 格）；面向 0～3；每筆浮動數字佔 4 格，X 偏移 2、8、12、17（miss）或 2、7、12、17（數字）。

## 後續事項

本單位的 followups.tsv 是空的。其他設計紀錄中指名本單位的有四項（前三項來自已 commit 的紀錄，第 4 項來自同批未 commit 的 rest_anim_anicine），都讀過 asm：

1. consts_hp_bar_geometry「交出的事項」（I:0001e930:2，0x1E930）：成立。0x1E930-0x1E93B 是攻擊後 HP × 0x45 ÷ 最大 HP + 1，與 0x1E827 同式，寫 `HP_BAR_FULL_SEGMENTS - 1`。依據：0001e917, 0001e930-0001e93b
2. runtime_char「交出的事項」（I:0001dd09:1，0x1DD09）：成立。除數 4 的餘數寫進 +0x03 `facing`，寫 `FACING_COUNT`（有號 IDIV，加 `(int)`）。依據：0001dd09-0001dd17
3. object2_000539a0 的設計第 1 項說 −1 哨兵「不是本單位的候選，維持 `0xffffffff` 的字面寫法」：那是該單位自己的範圍；這四筆是本單位的候選，本單位改寫成 `COMBAT_BUBBLE_POS_NONE`，與該單位定的 `combat_bubble_pos` 版面不衝突。依據：0001eb4c, 0001eb8e, 0001ebe0, 0001ec0e
4. rest_anim_anicine「交出的事項」給編排者的「3% 多打一下」（I:0002947b:1 與本單位的 I:0001e8cf:1）：成立。兩處 asm 逐指令相同：0x2946A／0x1E8BE `CALL 0x4E893`（fd2_advance_rng_state），0x29471／0x1E8C5 `MOV EBX,0x64`，0x29479／0x1E8CD `IDIV EBX`，0x2947B／0x1E8CF `CMP EDX,0x3`，0x2947E／0x1E8D2 `JGE`，0x29480／0x1E8D4 把剩餘攻擊次數設成 2。是同一條規則，兩處寫法應一致；兩份紀錄都未審核通過，本單位與 rest_anim_anicine 一樣暫時保留字面 3，並在「交出的事項」交給編排者定案。依據：0002946a-00029480, 0001e8be-0001e8d4

## 重大翻案

- `src/anim/anicombt.c` fd2_animate_spell_overlay_blink 的函式標頭說命中標示的「tint team-offset steps 7..0 across the loop so the mark fades out」不對：這個參數是 8 色色帶內的旋轉量（callee 以 `((像素 + 旋轉量) & 7) + 色帶起點` 上色），10 個畫格依序是 7、6、5、4、3、2、1、0、7、6，是色帶循環而不是淡出，也與隊伍無關。依據：0001cd9c, 0001cdd3-0001cde8, 0004dc49-0004dc4e, 0004dc6b-0004dc6f

## 交出的事項

- 給 rest_gfx_blittile：fd2_tile_blit_24x24_with_tint_offset 的色帶遮罩 7（I:0004dc4e:1，0x4DC4E `MOV DH,0x7`，0x4DC6D、0x4DC85、0x4DCA1 `AND AL,DH`）是 8 色色帶內的色號遮罩，建議寫 `TINT_RAMP_COLOR_COUNT - 1`（本單位在 `src/include/gfx.h` 新增的 `enum tint_ramp`；定義段見「套用」第 2 項，該單位若也要插入，需逐字相同）。
- 給逐函式改寫（第 36 張），`src/anim/anicombt.c`：
  1. fd2_animate_spell_overlay_blink 的函式標頭（第 309-310 行「the per-frame tint team-offset steps 7..0 across the loop so the mark fades out」）依「重大翻案」改寫；標頭與 Ghidra plate 是同一份文字，本單位不動。依據：0001cdd3-0001cde8, 0004dc6b-0004dc6f
  2. fd2_play_death_animation_and_mark_dead 的函式標頭第 420-421 行「an hp_current==0 char gets sprite_state[1] = f % 4 as a 4-frame blink key」：實際是把畫格 % 4 寫進 runtime_char +0x03 `facing`，陣亡角色輪流轉四個方向（程式碼已寫成 `.facing`）。依據：0001dd09-0001dd17
  3. fd2_animate_combat_hit_with_hp_drain 的第 3 個參數 `uint32 panel_xy_ptr` 指向 `combat_bubble_pos`（呼叫端 0x155A1、0x15603-0x15606 推入 fd2_animate_combat_speech_bubbles 回傳的陣列位址與位址 + 8），可改成 `const combat_bubble_pos *` 並改名；函式標頭第 874-876 行「panel_xy is a 2-int (x, y) from the caller」一併改。src/include/anim.h 的原型與呼叫端 src/battle/ 的引數一起改，要以關卡確認不變。依據：0001e867, 0001e948-0001e95d, 00015556, 000155a1, 00015603-00015606
  4. fd2_animate_attack_hit_sequence 的函式標頭（第 946、951-952 行 `pattern[0]`、`pattern[step*2 + 1]`、`pattern[step*2 + 2]`）可改用 `attack_anim_script` 的欄位名。`fd2_get_attack_anim_pattern_for_weapon` 的回傳型別（src/include/table.h、src/table/table.c）與 `data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21` 的元素型別（src/table/btltab3.c、src/include/table.h、tests/table/table.c）可改成 `const attack_anim_script *`，屆時本單位加的轉型可以拿掉；本單位不改，因為那兩項屬於已 commit 的 object3_00060000 與 table 子系統的函式簽章。依據：0004e52d-0004e536, 0001e9c9-0001e9d6
- 給編排者：請與 rest_anim_anicine 交出的同一項一起定案「3% 多打一下」的寫法。`src/anim/anicombt.c` 第 908 行（I:0001e8cf:1，本單位，0x1E8BE-0x1E8D4）與 `src/anim/anicine.c` 第 812 行（I:0002947b:1，rest_anim_anicine，0x2946A-0x29480）asm 相同（見「後續事項」第 4 項），兩個單位目前都保留字面 3。要定案的是：(1) 兩處是否具名；(2) 具名時由哪個單位定義 `enum combat_extra_hit_rule`（另一個單位寫明前置單位，或兩份紀錄寫出逐字相同的整段、以 HEAD 中不會被改動的固定錨點插入並採「沒有才插入」的套用方式）。本單位的建議定義（推論：值是 asm 確定的 3，名稱是本單位的提議）是在 `src/include/anim.h` 的 `enum floating_damage_queue` 結尾之後插入 `/* Chance in percent that a physical attack strikes one extra time (fd2_animate_combat_hit_with_hp_drain). */ enum combat_extra_hit_rule { EXTRA_HIT_CHANCE_PERCENT = 3 };`。定案具名時，本單位要改的是：決定表 `expr:INT_SREM`／0x3 那一列改成 `EXTRA_HIT_CHANCE_PERCENT`、第 908 行改成 `if ((int)fd2_advance_rng_state() % 100 < (int)EXTRA_HIT_CHANCE_PERCENT) {`（有號比較，0x1E8D2 JGE）、第 906-907 行函式內註解「the proc threshold is the literal 3」改成「the proc threshold is EXTRA_HIT_CHANCE_PERCENT」。依據：0001e8be-0001e8d4, 0002946a-00029480。

## 套用

src/ 的修改只有新增型別與常數、把字面值換成常數名（加轉型）、以及 fd2_animate_attack_hit_sequence 改用新 struct 的欄位存取；FD2.EXE 預期逐 byte 不變（`apply.py gate` 應為 identical）。任何一項使 FD2.EXE 改變時，還原那一項並回報 blocked，不自行改寫。函式標頭註解一律不動（Ghidra plate 不變）。行號以本紀錄寫成時的 src/ 為準。本單位不依賴任何未 commit 單位。

1. `src/include/table.h`：在 `ASSERT_SIZE(chapter_intro_metadata_entry, 31);` 那一行之後、`#pragma pack()`（第 370 行）之前，插入下面一段（前後各空一行）：

```c
/* ========================================================================
 * attack_anim_script  (variable length)
 *
 * One weapon attack-hit animation script in
 * data_fd2_battle_weapon_attack_anim_pattern_script_pool_84b, reached through
 * data_fd2_battle_weapon_attack_anim_pattern_ptr_table_21 and
 * fd2_get_attack_anim_pattern_for_weapon: a step count followed by
 * step_count steps, 1 + 2 * step_count bytes in all. steps is declared with
 * one element; a script has step_count of them.
 * ======================================================================== */

/* sfx_id of an attack_anim_step that plays no sound. */
enum attack_anim_sfx {
    ATTACK_ANIM_NO_SFX = 0xFF
};

typedef struct {
    uint8  sprite_id;           /* +0  UI sprite drawn over the defender's tile in this step */
    uint8  sfx_id;              /* +1  sound played in this step, ATTACK_ANIM_NO_SFX = none */
} attack_anim_step;

ASSERT_OFFSET(attack_anim_step, sprite_id, 0);
ASSERT_OFFSET(attack_anim_step, sfx_id,    1);
ASSERT_SIZE(attack_anim_step, 2);

typedef struct {
    uint8            step_count; /* +0  number of steps */
    attack_anim_step steps[1];   /* +1  step_count steps (variable length) */
} attack_anim_script;

ASSERT_OFFSET(attack_anim_script, step_count, 0);
ASSERT_OFFSET(attack_anim_script, steps,      1);
ASSERT_SIZE(attack_anim_script, 3);
```

2. `src/include/gfx.h`：在 `/* Combat panel HP bar. fd2_render_combat_hp_bar_segments draws the bar as` 那一行註解之前插入下面一段（後面空一行）。檔中已有逐字相同的這一段（其他單位先插入）就跳過，不同就停下回報 blocked：

```c
/* Tinted 24x24 tiles (fd2_tile_blit_24x24_with_tint_offset) colour every
 * opaque pixel from a ramp of TINT_RAMP_COLOR_COUNT palette entries:
 * color_base + ((pixel + tint_offset) & (TINT_RAMP_COLOR_COUNT - 1)). */
enum tint_ramp {
    TINT_RAMP_COLOR_COUNT = 8
};
```

3. `src/include/anim.h`：
   - 在 `ASSERT_SIZE(combat_bubble_pos, 8);` 那一行之後（同一個 `#pragma pack()` 之前）插入（前面空一行）：

```c
/* x of a combat_bubble_pos entry that is not used (the attacker's entry when
 * the defender cannot counter-attack). */
enum combat_bubble_pos_sentinel {
    COMBAT_BUBBLE_POS_NONE = -1
};
```

   - 在 `enum floating_damage_queue { ... };` 的結尾 `};`（`FLOATING_DAMAGE_SPRITES_PER_ENTRY = 4` 的下一行）之後插入（前面空一行）：

```c
/* Sprite id of a floating-damage queue slot that is not drawn. */
enum floating_damage_sprite_id {
    FLOATING_DAMAGE_SPRITE_NONE = 0
};

/* Floating damage numbers and miss marks: adjacent sprites of one entry are
 * FLOATING_DAMAGE_SPRITE_STEP_X pixels apart in the x offset queue. */
enum floating_damage_layout {
    FLOATING_DAMAGE_SPRITE_STEP_X = 5
};
```

4. `src/anim/anicombt.c`（只改下列程式碼行）：
   - fd2_animate_spell_overlay_blink 第 381 行：`7 - (iVar3 % 8));` 改成 `((int)TINT_RAMP_COLOR_COUNT - 1) - (iVar3 % (int)TINT_RAMP_COLOR_COUNT));`。
   - fd2_play_death_animation_and_mark_dead 第 495 行：`(uint8)(frame_iter % 4);` 改成 `(uint8)(frame_iter % (int)FACING_COUNT);`。
   - fd2_show_damage_number：第 735 行 `for (digit_iter = 0; (int)digit_iter < 4; digit_iter++) {` 改成 `for (digit_iter = 0; (int)digit_iter < (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY; digit_iter++) {`；第 740 行 `(uint8)(digit_iter * 5 + 2);` 改成 `(uint8)(digit_iter * FLOATING_DAMAGE_SPRITE_STEP_X + 2);`；第 753 行 `[data_fd2_battle_spell_aoe_count_and_fx_queue_idx + digit_iter] = 0;` 改成 `[data_fd2_battle_spell_aoe_count_and_fx_queue_idx + digit_iter] = FLOATING_DAMAGE_SPRITE_NONE;`。同函式的 `'0'`、`magnitude_threshold = 3`、`, 5)` 不動。
   - fd2_show_miss_indicator：第 817 行 `for (char_iter = 0; (int)char_iter < 4; char_iter++) {` 改成 `for (char_iter = 0; (int)char_iter < (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY; char_iter++) {`；第 824 行 `(uint8)(char_iter * 5 + 2);` 改成 `(uint8)(char_iter * FLOATING_DAMAGE_SPRITE_STEP_X + 2);`。第 820 行的 `= 8;` 與 `sprite_ids[4]`、`memcpy(..., 4)` 不動。
   - fd2_animate_combat_hit_with_hp_drain：第 908 行的 `< 3` 與第 906-907 行的註解不動（交編排者定案，見「交出的事項」）；第 923 行 `(int)(surviving_HP * 0x45) / (int)hp_max + 1 <= (int)bar_pixels;` 改成 `(int)(surviving_HP * (HP_BAR_FULL_SEGMENTS - 1)) / (int)hp_max + 1 <= (int)bar_pixels;`；第 926-927 行 `(*(int32 *)(panel_xy_ptr + 4) + 6) * 0x140 +` 與 `*(int32 *)panel_xy_ptr + (SCREEN_BASE + 7),` 改成 `(((combat_bubble_pos *)panel_xy_ptr)->y + 6) * 0x140 +` 與 `((combat_bubble_pos *)panel_xy_ptr)->x + (SCREEN_BASE + 7),`。
   - fd2_animate_attack_hit_sequence：第 983 行 `uint8 *pattern;` 改成 `const attack_anim_script *pattern;`；第 997-998 行改成 `pattern = (const attack_anim_script *)fd2_get_attack_anim_pattern_for_weapon(weapon_entry[0]);` 與 `step_count = pattern->step_count;`；第 1005-1006 行改成 `sfx_byte = pattern->steps[step_iter].sfx_id;` 與 `if (sfx_byte != ATTACK_ANIM_NO_SFX) {`；第 1020 行改成 `sprite_id = pattern->steps[step_iter].sprite_id;`。
   - fd2_animate_combat_speech_bubbles：第 1074 行 `= 0xffffffff;` 改成 `= COMBAT_BUBBLE_POS_NONE;`；第 1085、1096、1103 行的 `!= 0xffffffff)` 都改成 `!= COMBAT_BUBBLE_POS_NONE)`。
5. tests/ 與其他 .c 沒有要改的地方（沒有改名；新增的型別與常數只用在上列各行）。

### 手動

- 無（新增的 struct 與 enum 由腳本依 header 建立；沒有全域、標籤、參數或欄位註解的修改）。

## Ghidra 標籤

| 位址 | 標籤 | 處置 | src/ 寫法 | 依據 |
| --- | --- | --- | --- | --- |

## 決定

| 位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明 |
| --- | --- | --- | --- | --- | --- |
| m:g:data_fd2_battle_combat_speech_bubble_pos_pairs[1].x | 0xffffffff | 4 | COMBAT_BUBBLE_POS_NONE | 0001eb34-0001eb4c, 0001eb8e, 0001ebe0, 0001ec0e | 攻擊方那一筆座標不用（防守方不能反擊）的哨兵 −1；寫入一次、相等比較三次 |
| expr:INT_ADD | 0x30 | 1 | '0' | 0001e1bd-0001e1c7 | 數字字元轉成數值的字元碼，src/ 已寫成字元字面 |
| expr:INT_SREM | 0x3 | 1 | 3 | 0001e8be-0001e8d4, 0002946a-00029480 | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2（3% 多打一下）；與 rest_anim_anicine 的 0x2947B 同一條規則，是否具名交編排者定案（見交出的事項），暫時保留字面 |
| expr:INT_SREM | 0x7 | 1 | TINT_RAMP_COLOR_COUNT - 1 | 0001cde1-0001cde8, 0004dc6b-0004dc6f | 色帶內最大的旋轉量，src/ 寫成 (int)TINT_RAMP_COLOR_COUNT - 1 |
| local:fd2_animate_spell_overlay_blink:iVar3 | 0x8 | 1 | TINT_RAMP_COLOR_COUNT | 0001cdd3-0001cddf, 0004dc4e-0004dc6f | 色帶色數，有號 IDIV 的除數，src/ 寫成 (int)TINT_RAMP_COLOR_COUNT |
| local:fd2_play_death_animation_and_mark_dead:iVar3 | 0x4 | 1 | FACING_COUNT | 0001dd09-0001dd17 | 面向值的個數，有號 IDIV 的除數，src/ 寫成 (int)FACING_COUNT |
| local:fd2_show_damage_number:digit_iter | 0x4 | 1 | FLOATING_DAMAGE_SPRITES_PER_ENTRY | 0001e16b-0001e16e, 0001e1d0 | 每筆浮動數字佔的佇列格數，有號比較，src/ 寫成 (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY |
| local:fd2_show_damage_number:digit_iter | 0x5 | 1 | FLOATING_DAMAGE_SPRITE_STEP_X | 0001e183-0001e193, 0001e060-0001e067 | 相鄰浮動圖示的像素間距 |
| local:fd2_show_miss_indicator:char_iter | 0x4 | 1 | FLOATING_DAMAGE_SPRITES_PER_ENTRY | 0001e260-0001e263, 0001e286 | 每筆未命中標示佔的佇列格數，有號比較，src/ 寫成 (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY |
| local:fd2_show_miss_indicator:char_iter | 0x5 | 1 | FLOATING_DAMAGE_SPRITE_STEP_X | 0001e26d-0001e27a, 0001e282, 0001e060-0001e067 | 相鄰浮動圖示的像素間距，與 fd2_show_damage_number 同義 |
| m:b:ret:fd2_get_attack_anim_pattern_for_weapon+0x0[] | 0xff | 1 | ATTACK_ANIM_NO_SFX | 0001eab5-0001eabf | 攻擊動畫腳本一步的「不播音效」值 |
| m:g:data_fd2_battle_floating_damage_sprite_id_queue[] | 0x0 | 1 | FLOATING_DAMAGE_SPRITE_NONE | 0001e162, 0001e012-0001e01b | 浮動數字佇列中這格不畫的精靈編號 |
| ret:fd2_execute_attack_damage_calculation | 0x45 | 1 | HP_BAR_FULL_SEGMENTS - 1 | 0001e917, 0001e930-0001e93b | 扣血動畫下限段數的乘數，與 0x1E827 同式 |

## 個別決定

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| M:0001e9d3:R | attack_anim_script.step_count | 攻擊動畫腳本 +0 的步數（MOVZX，當步序迴圈的上限，0x1EAA9-0x1EAAD） |
| M:0001ea63:R | attack_anim_step.sprite_id | 不在候選中的 array_elem：腳本第 n 步 +0 的精靈索引（[EDI+n×2+1]），本設計把它定成新 struct 的欄位 |
| M:0001eab5:R | attack_anim_step.sfx_id | 不在候選中的 array_elem：腳本第 n 步 +1 的音效索引（[EDI+n×2+2]），本設計把它定成新 struct 的欄位 |
| M:0001e948:R | combat_bubble_pos.y | 第 3 個參數是呼叫端傳入的 combat_bubble_pos（0x15556、0x155A1、0x15603-0x15606），+4 是 y |
| M:0001e95d:R | combat_bubble_pos.x | 同上，+0 是 x |
| M:0001e115:R | runtime_char.pos_x | 目標角色的格 x（索引 × 0x50 + runtime_char 陣列，MOVZX +0） |
| M:0001e118:R | runtime_char.pos_y | 目標角色的格 y（同一筆 +1） |
| M:0001e206:R | runtime_char.pos_x | 目標角色的格 x（索引 × 0x50 + runtime_char 陣列，MOVZX +0） |
| M:0001e20a:R | runtime_char.pos_y | 目標角色的格 y（同一筆 +1） |

## 紀錄對應

| key | src/ 寫法 | 說明 |
| --- | --- | --- |
| I:0001cdd3:1 | TINT_RAMP_COLOR_COUNT | 色帶色數，有號 IDIV 的除數，src/ 寫成 (int)TINT_RAMP_COLOR_COUNT |
| I:0001cde1:1 | TINT_RAMP_COLOR_COUNT - 1 | 色帶內最大的旋轉量，src/ 寫成 (int)TINT_RAMP_COLOR_COUNT - 1 |
| I:0001dd09:1 | FACING_COUNT | 面向值的個數，有號 IDIV 的除數，src/ 寫成 (int)FACING_COUNT |
| M:0001e115:R | runtime_char.pos_x | 目標角色的格 x（索引 × 0x50 + runtime_char 陣列，MOVZX +0） |
| M:0001e118:R | runtime_char.pos_y | 目標角色的格 y（同一筆 +1） |
| I:0001e162:1 | FLOATING_DAMAGE_SPRITE_NONE | 浮動數字佇列中這格不畫的精靈編號 |
| I:0001e16b:1 | FLOATING_DAMAGE_SPRITES_PER_ENTRY | 每筆浮動數字佔的佇列格數，有號比較，src/ 寫成 (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY |
| I:0001e185:1 | FLOATING_DAMAGE_SPRITE_STEP_X | 相鄰浮動圖示的像素間距 |
| I:0001e1c4:1 | '0' | 數字字元轉成數值的字元碼，src/ 已寫成字元字面 |
| M:0001e206:R | runtime_char.pos_x | 目標角色的格 x（索引 × 0x50 + runtime_char 陣列，MOVZX +0） |
| M:0001e20a:R | runtime_char.pos_y | 目標角色的格 y（同一筆 +1） |
| I:0001e260:1 | FLOATING_DAMAGE_SPRITES_PER_ENTRY | 每筆未命中標示佔的佇列格數，有號比較，src/ 寫成 (int)FLOATING_DAMAGE_SPRITES_PER_ENTRY |
| I:0001e26f:1 | FLOATING_DAMAGE_SPRITE_STEP_X | 相鄰浮動圖示的像素間距，與 fd2_show_damage_number 同義 |
| I:0001e8cf:1 | 3 | 亂數 % 100 小於 3 時剩餘攻擊次數設成 2（3% 多打一下）；與 rest_anim_anicine 的 0x2947B 同一條規則，是否具名交編排者定案（見交出的事項），暫時保留字面 |
| I:0001e930:2 | HP_BAR_FULL_SEGMENTS - 1 | 扣血動畫下限段數的乘數，與 0x1E827 同式 |
| M:0001e948:R | combat_bubble_pos.y | 第 3 個參數是呼叫端傳入的 combat_bubble_pos（0x15556、0x155A1、0x15603-0x15606），+4 是 y |
| M:0001e95d:R | combat_bubble_pos.x | 同上，+0 是 x |
| M:0001e9d3:R | attack_anim_script.step_count | 攻擊動畫腳本 +0 的步數（MOVZX，當步序迴圈的上限，0x1EAA9-0x1EAAD） |
| M:0001ea63:R | attack_anim_step.sprite_id | 不在候選中的 array_elem：腳本第 n 步 +0 的精靈索引（[EDI+n×2+1]），本設計把它定成新 struct 的欄位 |
| M:0001eab5:R | attack_anim_step.sfx_id | 不在候選中的 array_elem：腳本第 n 步 +1 的音效索引（[EDI+n×2+2]），本設計把它定成新 struct 的欄位 |
| I:0001eaba:1 | ATTACK_ANIM_NO_SFX | 攻擊動畫腳本一步的「不播音效」值 |
| I:0001eb4c:1 | COMBAT_BUBBLE_POS_NONE | 攻擊方那一筆座標不用（防守方不能反擊）的哨兵 −1；寫入一次、相等比較三次 |
| I:0001eb8e:1 | COMBAT_BUBBLE_POS_NONE | 攻擊方那一筆座標不用（防守方不能反擊）的哨兵 −1；寫入一次、相等比較三次 |
| I:0001ebe0:1 | COMBAT_BUBBLE_POS_NONE | 攻擊方那一筆座標不用（防守方不能反擊）的哨兵 −1；寫入一次、相等比較三次 |
| I:0001ec0e:1 | COMBAT_BUBBLE_POS_NONE | 攻擊方那一筆座標不用（防守方不能反擊）的哨兵 −1；寫入一次、相等比較三次 |
