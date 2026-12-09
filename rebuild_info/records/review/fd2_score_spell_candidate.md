# fd2_score_spell_candidate

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015b77-00015b85 | src/battle/btl_aisc.c:44-54 | 行為相同 | 入口 `PUSH 0x34`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x10` 配置區域變數。cdecl、三個堆疊參數在入口 +4、+8、+0xC，呼叫者清除（`watcom_abi.md`）。重建版因為函式內有浮點運算，改用 EBP 框架並把 ESP 對齊到 8（探測量 0x38），保存的暫存器相同，只是區域變數的位置不同 |
| 00015b88-00015b8c | src/battle/btl_aisc.c:56-57 | 行為相同 | EBP＝第 3 個參數（目標編號陣列位址），EDI＝總分清 0；src/ 的 target_idx_array 與 total_score |
| 00015b8e-00015b9d | src/battle/btl_aisc.c:58 | 行為相同 | 推入第 1 個參數呼叫 fd2_get_spell_effect_entry（0x4E516，cdecl 一個參數），`MOVZX word [EAX]` 零延伸讀出 `spell_effect.damage`（+0）存進框架 −0x20；src/ 的 damage 是 uint16，指定給 int 同樣零延伸。每個法術編號都執行，不只攻擊法術 |
| 00015ba0-00015bad | src/battle/btl_aisc.c:60-61 | 行為相同 | `CMP [ESP+0x24],0xD`、`JGE` 是有號比較：法術編號 < `SPELL_HEAL` 才進攻擊法術迴圈；src/ 兩邊都轉成 int。ESI（i）清 0 後跳到 0x15BD7 的迴圈條件，所以目標數 ≤ 0 時迴圈 0 次 |
| 00015baf-00015baf | src/battle/btl_aisc.c:70 | 行為相同 | 0x15C15 `JGE` 成立（hp_current ≥ damage）時單一目標分數寫 8＝`AI_SCORE_SPELL_DAMAGE_TARGET` |
| 00015bb7-00015bce | src/battle/btl_aisc.c:72-78 | 行為相同 | `MOVZX byte [EBX+0x8]` 讀目標的 `char_id`，為 0（`CHAR_SOL`）時 `FILD` 分數、`FMUL` 0x50144 的 double（字面值區的 1.5，Ghidra 標籤 `data_fd2_battle_ai_enemy_spell_score_multiplier_15`）、`CALL __CHP` 把捨入改成向零截斷後 `FISTP` 寫回；src/ 的 `(int)((float)x * AI_ENEMY_SPELL_SCORE_MULTIPLIER)`（浮點字面值 1.5 的巨集，double）編出同一串指令（FILD、`FMUL` double、__CHP、FISTP），`FMUL` 的 fixup 指向 `CONST` 段中這個字面值；分數只有 8 與 0x18 兩種，轉成 float 沒有誤差，編出的指令也沒有捨入成 float 的步驟（值留在 x87 堆疊上直接相乘）。寫成 `(double)x` 時編譯器會替這個函式建一個對齊到 8 的堆疊框架（`MOV EBP,ESP`、`AND ESP,-8`），原版沒有 |
| 00015bd2-00015bdb | src/battle/btl_aisc.c:79, 61 | 行為相同 | 分數加進 EDI；0x15BD6 `INC ESI` 也是飛行目標 `continue` 的落點；`CMP ESI,[ESP+0x28]`、`JGE` 有號比較 i ≥ 目標數時跳到 0x15D98 回傳。src/ 的 `i < (int)n_targets` 同為有號 |
| 00015be1-00015bf7 | src/battle/btl_aisc.c:62-65 | 行為相同 | `CMP [ESP+0x24],0xA`、`JL` 有號：法術編號 ≥ `SPELL_STONE_BREAK` 才以 `MOVZX byte [ESI+EBP]` 零延伸的目標編號呼叫 fd2_check_char_is_flying（0x1F183，cdecl 一個參數）；回傳非 0 跳到 0x15BD6，不計分。src/ 的 `&&` 先比法術編號，小於 0xA 時不呼叫，呼叫次數相同 |
| 00015bf9-00015c0c | src/battle/btl_aisc.c:66 | 行為相同 | 重讀目標編號（uint8 零延伸），`SHL 2`、`ADD`、`SHL 4` 得 ×0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值；src/ 以 `runtime_char *` 的索引取址，編出同樣的 ×0x50 |
| 00015c0e-00015c1f | src/battle/btl_aisc.c:67-68 | 行為相同 | `MOVZX word [EBX+0x40]` 零延伸 `hp_current`，與框架 −0x20 的 damage 以 `JGE` 有號比較（兩邊都是 0～0xFFFF 的 32 位元值）：hp_current < damage 時分數寫 0x18＝`AI_SCORE_SPELL_KO_TARGET`，跳到 0x15BB7。src/ 的 uint16 與 int 比較提升成 int，重建版同為 `MOVZX`、`CMP EAX,[ESP]`、`JGE` |
| 00015c21-00015c2e | src/battle/btl_aisc.c:81-82 | 行為相同 | `CMP [ESP+0x24],0x11`、`JGE` 有號：法術編號 < `SPELL_MAGIC_BLADE`（且已知 ≥ 0xD）進回復法術迴圈；ESI 清 0 後跳到 0x15C62 的條件 |
| 00015c30-00015c4b | src/battle/btl_aisc.c:88-91 | 行為相同 | hp_max（ECX，零延伸）以 `SAR 31`、`SUB`、`SAR 1` 做有號向零的 ÷2，`CMP EAX,[ESP+0x4]`、`JLE` 有號：hp_max/2 > hp_current 時分數 3＝`AI_SCORE_SPELL_HEAL_HALF_TARGET`，否則 0。src/ 的 hp_max、hp_current 是 int，`/ 2` 與 `>` 都有號，重建版指令相同 |
| 00015c53-00015c59 | src/battle/btl_aisc.c:93-95 | 行為相同 | `TEST byte [EBX+0x34],0x1`：目標 `ai_class` 的 bit 0 成立時 `SHL dword [ESP+0x8],1` 把分數 ×2；src/ 的 `& 0x01` 與 `<<= 1` |
| 00015c5d-00015c66 | src/battle/btl_aisc.c:96, 82 | 行為相同 | 分數加進 EDI、`INC ESI`；`CMP ESI,[ESP+0x28]`、`JGE` 有號比較，i ≥ 目標數時跳到 0x15D98 |
| 00015c6c-00015c7f | src/battle/btl_aisc.c:83 | 行為相同 | 目標編號零延伸後 ×0x50 加陣列基底，同 0x15BF9 一段 |
| 00015c81-00015c89 | src/battle/btl_aisc.c:84-85 | 行為相同 | `MOVZX word [EBX+0x40]` 存進框架 −0x1C（hp_current），`MOVZX word [EBX+0x42]` 到 ECX（hp_max）；src/ 兩個 uint16 欄位指定給 int，同樣零延伸 |
| 00015c8d-00015cae | src/battle/btl_aisc.c:86-87 | 行為相同 | 除數 3 寫進框架暫存槽，`SAR EDX,31` 符號擴展後 `IDIV` 有號除法得 hp_max/3，`CMP EAX,[ESP+0x4]`、`JLE` 有號：hp_max/3 ≤ hp_current 跳到 0x15C30 改比 ÷2，否則分數 8＝`AI_SCORE_SPELL_HEAL_LOW_TARGET`，跳到 0x15C53。src/ 的 int `/ 3` 與 `>`，重建版同為 `IDIV` 與 `JLE`；改寫前 src/ 寫成無號除法與比較，數值範圍 0～0xFFFF 內結果相同，現在號性也一致 |
| 00015cb0-00015cc1 | src/battle/btl_aisc.c:98-104 | 行為相同 | `CMP [ESP+0x24],0x14`、`JGE` 有號：法術編號 0x11～0x13 時推入 3＝`AI_SCORE_SPELL_BUFF_TARGET`（第 4 個參數）與法術編號 + 0x11（第 3 個參數，`status_turns` 的位移 0x22 減 `SPELL_MAGIC_BLADE`），跳到 0x15D89 的共用呼叫 |
| 00015cc6-00015cd1 | src/battle/btl_aisc.c:105-106 | 行為相同 | `JNZ` 沿用 0x15CB0 的比較旗標（中間沒有改旗標的指令）：等於 `SPELL_CURE_POISON` 時 ESI 清 0 進迴圈；`CMP ESI,[ESP+0x28]`、`JGE` 有號比較。0x15CCC 的 `INC ESI` 是迴圈遞增 |
| 00015cd7-00015cf7 | src/battle/btl_aisc.c:107-110 | 行為相同 | 目標編號零延伸 ×0x50，`MOVZX byte [EBX+EAX+0x25]` 讀 `status_turns[STATUS_POISON]`（0x22+3），非 0 時 `ADD EDI,6`＝`AI_SCORE_SPELL_CURE_TARGET`；重建版以 `CMP byte ...,0` 判斷，條件相同 |
| 00015cf9-00015d09 | src/battle/btl_aisc.c:112-113 | 行為相同 | `CMP [ESP+0x24],0x15`、`JNZ`：等於 `SPELL_CURE_PARALYSIS` 時進迴圈，有號的迴圈條件同上 |
| 00015d0f-00015d2e | src/battle/btl_aisc.c:114-117 | 行為相同 | 同解毒術一段，讀的是 +0x26 `status_turns[STATUS_PARALYSIS]`，非 0 時加 6 |
| 00015d30-00015d40 | src/battle/btl_aisc.c:119-120 | 行為相同 | `CMP [ESP+0x24],0x16`、`JNZ`：等於 `SPELL_SILENCE` 時進迴圈，有號的迴圈條件同上 |
| 00015d42-00015d6f | src/battle/btl_aisc.c:121-126 | 行為相同 | 目標編號（ECX，零延伸）×0x50，`MOVZX byte [EBX+EAX+0x27]` 讀 `status_turns[STATUS_SILENCE]`，非 0 跳過；為 0 時推入這個 0（`PUSH EAX`，第 2 個參數：沒有輸出緩衝區）與目標編號，呼叫 fd2_build_usable_spell_list（0x1C269，cdecl 兩個參數），回傳非 0 時 `ADD EDI,6`＝`AI_SCORE_SPELL_SILENCE_TARGET`。src/ 的 `&&` 只在未封咒時呼叫，推入常數 0 與重讀的目標編號，值相同 |
| 00015d71-00015d7c | src/battle/btl_aisc.c:128-132 | 行為相同 | `CMP [ESP+0x24],0x1A`、`JNZ`：等於 `SPELL_POISON_STRIKE` 時推入 4＝`AI_SCORE_SPELL_AILMENT_TARGET` 與 0x25＝`offsetof(runtime_char, status_turns[STATUS_POISON])`，跳到共用呼叫 |
| 00015d7e-00015d87 | src/battle/btl_aisc.c:133-137 | 行為相同 | `CMP [ESP+0x24],0x1B`、`JNZ`：等於 `SPELL_PARALYZE` 時推入 4 與 0x26＝`offsetof(runtime_char, status_turns[STATUS_PARALYSIS])`；其餘法術編號跳到 0x15D98，總分維持 0。src/ 沒有 else，同樣回傳 0 |
| 00015d89-00015d96 | src/battle/btl_aisc.c:101-104, 129-132, 134-137 | 行為相同 | 三條路徑共用：再推入 EBP（目標編號陣列位址）與目標數（此時 `[ESP+0x34]` 即入口 +8），呼叫 fd2_tally_chars_with_zero_at_field（0x15DA2，cdecl 四個參數：數量、陣列、欄位位移、分數），`ADD ESP,0x10` 後回傳值成為總分。重建版同樣把三處呼叫合併成一段 |
| 00015d98-00015da1 | src/battle/btl_aisc.c:139-140 | 行為相同 | EAX＝EDI 的總分，釋放 0x10 byte 區域變數、還原 EBP、EDI、ESI、EBX 後 `RET`，不清除參數（cdecl）。0x15D9A 起的尾段在原版也被 fd2_wait_for_input_dialog_with_blink 由 0x16E1F 跳入共用，那是編譯器合併相同尾段的結果，與本函式的行為無關 |
