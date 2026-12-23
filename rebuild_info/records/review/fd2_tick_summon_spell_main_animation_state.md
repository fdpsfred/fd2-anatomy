# fd2_tick_summon_spell_main_animation_state

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00026795-000267a6 | src/anim/anisummn.c:1051-1053 | 行為相同 | 編譯器序言 `PUSH 0x74`、`CALL __CHK`（0x36CD7）的堆疊探測，保存 EBX、ESI、EDI、EBP，`SUB ESP,0x4C` 開出框架：[ESP] 起 48 byte 是 `x_offset`、[ESP+0x30] 起 12 byte 是 `first_sprite`、[ESP+0x3C] 起 12 byte 是 `rows_up`、[ESP+0x48] 是 `done_flag`；`MOV EBP,[ESP+0x6C]` 載入第 4 個參數 `dst_stride`。cdecl，五個參數都在堆疊（入口 +4～+0x14），由呼叫者以 `ADD ESP,0x14` 清除，與處理函式表的元素型別一致。重建版全函式 160 條指令與原版逐條相同（`fndiff.py` 差 0 條），探測量、框架與暫存器配置相同 |
| 000267aa-000267aa | src/anim/anisummn.c:1056 | 行為相同 | `MOV dword ptr [ESP+0x48],0` 是 `done_flag = 0`，排在三次複製之前，由 src/ 先宣告並清除重現 |
| 000267b2-000267be | src/anim/anisummn.c:1059-1060 | 行為相同 | `MOV ECX,0xC`、`MOV EDI,ESP`、`MOV ESI,0x52460`、`REP MOVSD` 把 0x52460 起 12 個 dword 複製到框架，是 WPP386 對帶初值的區域陣列的編法；初值 {30,0,70,40,130,70,−30,30,110,80,−10,30} 與原版的內容逐項相同。每次呼叫、每個階段都複製 |
| 000267c0-000267cb | src/anim/anisummn.c:1061-1062 | 行為相同 | 三條 `MOVSD` 把 0x52490 起 12 byte 複製到 [ESP+0x3C]，即 `rows_up` 的初值 {0,10,0,20,5,20,0,10,0,18,0,10}，與原版的內容逐項相同 |
| 000267cc-000267d7 | src/anim/anisummn.c:1063-1064 | 行為相同 | 三條 `MOVSD` 把 0x5249C 起 12 byte 複製到 [ESP+0x30]，即 `first_sprite` 的初值 {22,0,0,0,0,0,11,0,22,0,0,0}，與原版的內容逐項相同 |
| 000267d8-000267f1 | src/anim/anisummn.c:1067-1069 | 行為相同 | `MOV EDX,[ESP+0x60]` 以 32 位元讀第 1 個參數 `caster_unit_id`，`SHL`／`ADD`／`SHL` 乘上 0x50（`sizeof(runtime_char)`），溢位時截斷，src/ 的 `uint32` 索引相同；`MOV EDX,[0x53A45]` 讀 data_fd2_battle_runtime_char_array_ptr，`CMP byte ptr [EDX+EAX+6],0`／`JNZ` 直接比較記憶體中的 `runtime_char.team`（+6），等於 0（`TEAM_ENEMY`）才加位移；src/ 寫成 `!…team` 重現這條比較（寫成 `== TEAM_ENEMY` 會編成 `MOVZX`／`TEST`，多一條）。不檢查索引範圍與指標，src/ 也不檢查 |
| 000267f3-000267ff | src/anim/anisummn.c:1070-1071 | 行為相同 | EBX 是 `i`，先跳到條件；`ADD dword ptr [ESP+EBX*4],0x14` 把第 i 項加 0x14（32 位元）；`CMP EBX,0xC`／`JL` 是有號比較，`i < (int)SUMMON_MAIN_ANIM_COLOR_COUNT` 同為有號。迴圈正好 12 次，索引落在陣列內 |
| 00026801-00026808 | src/anim/anisummn.c:1074 | 原本不同、已由行為修正 commit 修正 | `MOVZX EAX,byte ptr [ESP+0x70]` 只讀第 5 個參數的低 byte（入口 +0x14），src/ 的 `uint8 phase` 相同（由行為修正 commit「fd2_tick_summon_spell_main_animation_state 的階段參數只讀低 byte」改正）；`TEST EAX,EAX`／`JNZ` 是 `phase == CAST_PHASE_OPEN_BEGIN`（0）。之後的比較都用這個 EAX |
| 0002680a-00026826 | src/anim/anisummn.c:1075-1079 | 行為相同 | `MOV EDX,EBX`、`NEG EDX`、`ADD EDX,EDX` 得 −2i（先取負再加倍，src/ 寫成 `-i * 2`），寫進 data_fd2_battle_summon_main_anim_12slot_frame_counter_array[i]（0x53F81，倍率 4）；`MOV [EBX*4+0x53FB1],EBX` 把 i 寫進 data_fd2_battle_summon_main_anim_12slot_color_idx_array[i]。都是 32 位元寫入；`CMP EBX,0xC`／`JL` 有號，`(int)SUMMON_MAIN_ANIM_SLOT_COUNT` 同為有號，迴圈正好 12 次 |
| 00026828-00026841 | src/anim/anisummn.c:1080-1085 | 行為相同 | `MOV byte ptr [0x53FE1],BL` 把迴圈結束時的 i（12）的低 byte 寫進 data_fd2_battle_summon_main_anim_color_rotation_counter，由 src/ 的 `(uint8)i` 重現；接著以 byte 清除 data_fd2_battle_summon_main_anim_terminate_flag（0x53FE2）與 data_fd2_battle_summon_main_anim_odd_even_frame_toggle（0x53FE3），順序相同；回傳 2 |
| 00026846-00026850 | src/anim/anisummn.c:1087-1088 | 行為相同 | `CMP EAX,3`／`JNZ` 是 `phase == CAST_PHASE_HIT_BEGIN`，相等時回傳 0x28，沒有其他副作用 |
| 00026855-00026866 | src/anim/anisummn.c:1089-1092 | 行為相同 | `CMP EAX,6`／`JNZ` 是 `phase == CAST_PHASE_CLOSE_BEGIN`，相等時以 byte 把結束旗標設成 1，回傳 0x14 |
| 0002686b-00026878 | src/anim/anisummn.c:1093-1094 | 行為相同 | `CMP EAX,2`／`JZ`、`CMP EAX,5`／`JZ` 跳到每格更新，`CMP EAX,8`／`JNZ 0x269C9` 不相等時跳到最後的回傳 0；src/ 的 `\|\|` 條件包住每格更新的區塊、`return 0` 寫在區塊之後。1、4、7 與 9 以上都回傳 0 |
| 0002687e-00026897 | src/anim/anisummn.c:1095-1097 | 行為相同 | `INC byte ptr [0x53FE3]` 以 byte 遞增切換計數，`MOVZX` 後 `SAR EDX,0x1F`、`IDIV` 2 是有號取餘數，餘數以 byte 寫回；src/ 的 `uint8` 提升成 `int` 後 `% 2` 相同。被除數非負（0～255），結果 0 或 1 |
| 0002689d-000268a5 | src/anim/anisummn.c:1099 | 行為相同 | EBX 從 0 起，`INC` 在條件之前（本體以 `JMP`／`JNZ 0x268A1` 跳回）；`CMP EBX,0xC`／`JGE 0x269C3` 是有號比較，`i < (int)SUMMON_MAIN_ANIM_SLOT_COUNT` 同為有號，迴圈正好 12 次 |
| 000268ab-000268c0 | src/anim/anisummn.c:1100-1102 | 行為相同 | `SHL EAX,2` 得 i×4；`CMP dword ptr [EAX+0x53F81],0`／`JL` 與 `CMP ...,0xB`／`JGE` 都是有號比較，畫格計數在 0～10（`< (int)SUMMON_MAIN_ANIM_FRAME_COUNT`）才繪製；src/ 的 `int32` 陣列與 `(int)` 常數同為有號，每次比較都從記憶體重讀 |
| 000268c2-000268f5 | src/anim/anisummn.c:1103-1111 | 行為相同 | 由右到左推入：`PUSH -1`（`RLE_PALETTE_OP_PASSTHROUGH`）、`PUSH EBP`（`dst_stride`，原樣）；EDX＝color_idx[i]，ESI＝第 3 個參數 `dst_origin` 加 `x_offset[color]`（32 位元加法，不乘列距），減去 `MOVZX` 讀出的 `rows_up[color]` 乘 EBP（`IMUL`，低 32 位元與號性無關），`PUSH ESI`；`MOVZX` 讀 `first_sprite[color]` 加上 frame_counter[i] 當精靈索引；最後推入第 2 個參數 `sprite_sheet`；`CALL 0x2935B`（fd2_blit_indexed_sprite，cdecl），`ADD ESP,0x14` 清除。src/ 的五個引數與順序相同；color_idx 只會是 0～11，不檢查範圍，src/ 也不檢查 |
| 000268f8-00026901 | src/anim/anisummn.c:1114 | 行為相同 | `MOVZX EAX,byte ptr [0x53FE3]`、`TEST EAX,EAX`／`JNZ 0x268A1`：切換計數不是 0 時這個槽不推進，直接到下一個槽；src/ 的 `== 0` 相同，每個槽都從記憶體重讀 |
| 00026903-0002692d | src/anim/anisummn.c:1118-1121 | 行為相同 | frame_counter[i] 等於 0（從記憶體重讀）而且 `CMP byte ptr [ESP+EAX+0x30],0`／`JZ` 的 `first_sprite[color_idx[i]]` 不是 0 時，`PUSH 1`、`PUSH 2`、`PUSH [0x5411F]`（data_fd2_audio_summon_spell_sfx_bank_buf_ptr 的值）、`CALL 0x25A96`（fd2_play_sfx_with_handle，cdecl）、`ADD ESP,0xC`；src/ 的 `&&` 依序求值，引數相同，陣列項不寫 `!= 0` 以重現記憶體比較 |
| 00026930-00026942 | src/anim/anisummn.c:1123-1124 | 行為相同 | `INC dword ptr [EAX+0x53F81]` 遞增 frame_counter[i]（32 位元），`CMP ...,3`／`JNZ` 判斷是否等於 3 |
| 00026944-00026963 | src/anim/anisummn.c:1125-1128 | 行為相同 | `CMP byte ptr [ESP+EAX+0x30],0`／`JNZ`：`first_sprite[color_idx[i]]` 是 0 時 `PUSH 1`、`PUSH 1`、`PUSH [0x5411F]`、`CALL 0x25B45`（fd2_play_sfx_sample_from_bank，cdecl）、`ADD ESP,0xC`；兩種情形都接著把 [ESP+0x48]（`done_flag`）設成 1，之後不再清除，任一槽到 3 就回傳 1 |
| 0002696b-00026986 | src/anim/anisummn.c:1132-1134 | 行為相同 | frame_counter[i] 等於 0xB（`(int)SUMMON_MAIN_ANIM_FRAME_COUNT`）才 `MOVZX EAX,byte ptr [0x53FE2]`、`TEST`／`JNZ` 檢查結束旗標為 0；src/ 的 `&&` 依序求值。旗標設了之後計數繼續遞增、不再等於 11，槽不再繪製 |
| 0002698c-000269ae | src/anim/anisummn.c:1135-1140 | 行為相同 | `INC byte ptr [0x53FE1]` 以 byte 遞增輪替計數（初值 12，之後 0～11，不會繞回），`MOVZX`、`SAR EDX,0x1F`、`IDIV` 12 是有號取餘數，src/ 的 `uint8` 提升成 `int` 後 `% SUMMON_MAIN_ANIM_COLOR_COUNT` 同為有號；餘數以 byte 寫回，`MOVZX EAX,DL` 後以 32 位元寫進 color_idx[i] |
| 000269b4-000269be | src/anim/anisummn.c:1141 | 行為相同 | `MOV dword ptr [ECX+0x53F81],0` 把 frame_counter[i] 重設為 0，`JMP 0x268A1` 回到迴圈的遞增 |
| 000269c3-000269c7 | src/anim/anisummn.c:1145 | 行為相同 | 迴圈結束，`MOV EAX,[ESP+0x48]` 回傳 `done_flag`（0 或 1），`JMP` 到收尾 |
| 000269c9-000269c9 | src/anim/anisummn.c:1148 | 行為相同 | `XOR EAX,EAX` 回傳 0：不是 0、3、6、2、5、8 的階段 |
| 000269cb-000269d2 | src/anim/anisummn.c:1149 | 行為相同 | `ADD ESP,0x4C`、依相反順序 `POP` 四個暫存器、`RET`（不帶位元組數，cdecl）；重建版相同，沒有與別的函式共用結尾 |
