# fd2_score_item_candidate

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 00015880-00015891 | src/battle/btl_aisc.c:171-184 | 行為相同 | 入口 `PUSH 0x1c`、`CALL __CHK` 是編譯器的堆疊探測；保存 EBX、ESI、EDI、EBP 後 `SUB ESP,0x4` 配置一個 4 byte 槽（只給 0x1590D 的除數用）。cdecl、三個堆疊參數在入口 +4、+8、+0xC，呼叫者清除（`watcom_abi.md`）。`XOR EDI,EDI` 是 total_score = 0；重建版探測量、保存的暫存器與槽都相同 |
| 00015893-000158a3 | src/battle/btl_aisc.c:185-187 | 行為相同 | 推入第 1 個參數呼叫 fd2_get_item_effect_entry（0x4E56C，cdecl 一個參數，`ADD ESP,0x4`）；回傳的是該筆的位址，`MOVZX EBP,word [EAX+0xE]` 零延伸 `item_effect.use_param`、`MOVZX ESI,byte [EAX+0xD]` 零延伸 `use_effect`。src/ 的 `(uint16)item->use_param`（欄位宣告為 int16）與 uint8 指定給 int，同樣零延伸，重建版指令相同 |
| 000158a7-000158b7 | src/battle/btl_aisc.c:189-190 | 行為相同 | `CMP ESI,0x5`、`JZ`，`CMP ESI,0xD`、`JNZ 0x15929`：use_effect 是 `USE_EFFECT_HEAL_HP` 或 `USE_EFFECT_HEAL_HP_KEEP_ITEM` 才進第一段迴圈（相等比較，號性無關）；`XOR ESI,ESI` 後跳到 0x158E1 的迴圈條件，所以目標數 ≤ 0 時迴圈 0 次 |
| 000158b9-000158cf | src/battle/btl_aisc.c:196-200 | 行為相同 | hp_current > hp_max/3 時從 0x15920 跳來：hp_max（ECX）以 `SAR EDX,31`、`SUB`、`SAR 1` 做有號向零 ÷2，`CMP EBP,EAX`、`JG` 有號：hp_current ≤ hp_max/2 時分數 3＝`AI_SCORE_ITEM_HEAL_HALF_TARGET`，否則 0。src/ 的 int `/ 2` 與 `<=` 有號，`if` 寫 3、`else` 寫 0，重建版的區塊順序與跳躍相同 |
| 000158d1-000158de | src/battle/btl_aisc.c:201-204 | 行為相同 | `TEST byte [EBX+0x34],0x80`：目標 `ai_class` 的 `AI_FLAG_HEAL_ITEM_PRIORITY` 成立時 `MOV EBX,EAX`、`SHL EAX,2`、`SUB EAX,EBX` 把分數 ×3；`ADD EDI,EAX` 加進總分。src/ 的遮罩寫成 `(int)AI_FLAG_HEAL_ITEM_PRIORITY`，才編成 `TEST byte [mem],imm`（不轉型時先 `MOVZX` 再測試，`src_conventions.md`）；`*= 3` 編成同樣的移位減法 |
| 000158e0-000158e5 | src/battle/btl_aisc.c:190 | 行為相同 | `INC ESI`；`CMP ESI,[ESP+0x1c]`（入口 +8，目標數）、`JGE` 有號：i ≥ 目標數時跳到 0x15983 的共用尾段（`MOV EAX,EDI` 後到 0x22BBE 的共用結尾）回傳總分。src/ 的 `i < (int)n_targets` 同為有號；重建版在自己的結尾 `MOV EAX,EDI` 後還原同樣的暫存器返回，回傳值相同 |
| 000158eb-00015909 | src/battle/btl_aisc.c:191-193 | 行為相同 | `MOV EAX,[ESP+0x20]`（入口 +0xC，目標編號陣列位址）、`MOVZX EBX,byte [ESI+EAX]` 零延伸第 i 個目標編號，`SHL 2`、`ADD`、`SHL 4` 得 ×0x50（`runtime_char` 大小），加上 0x53A45 `data_fd2_battle_runtime_char_array_ptr` 的值成為 target；`MOVZX word [EBX+0x40]`、`[EBX+0x42]` 零延伸 hp_current 到 EBP、hp_max 到 ECX。src/ 直接以參數轉成的 uint8 指標取第 i 項、以 `runtime_char *` 索引取址，兩個 uint16 欄位指定給 int，重建版指令相同（fixup 指向同一個全域） |
| 0001590d-00015927 | src/battle/btl_aisc.c:194-195 | 行為相同 | 除數 3 寫進框架的 4 byte 槽，`MOV EDX,ECX`、`SAR EDX,31` 符號擴展後 `IDIV dword [ESP]` 有號除法得 hp_max/3；`CMP EBP,EAX`、`JG` 有號：hp_current > hp_max/3 跳到 0x158B9 改比 ÷2，否則分數 8＝`AI_SCORE_ITEM_HEAL_LOW_TARGET`，跳到 0x158D1。src/ 的 int `/ 3` 與 `<=`；重建版同樣把 3 放進槽再 `IDIV`（EBP 已被 hp_current 佔用） |
| 00015929-00015936 | src/battle/btl_aisc.c:206-208 | 行為相同 | `CMP ESI,0x14`、`JZ`，`CMP ESI,0x15`、`JZ`，`CMP ESI,0x18`、`JNZ 0x15983`：use_effect 是 `USE_EFFECT_SPELL_DAMAGE`、`USE_EFFECT_FLASH_SPELL_DAMAGE`、`USE_EFFECT_BEAM_SPELL_DAMAGE` 之一才進第二段，否則回傳仍為 0 的 EDI（其他使用效果都不計分）。src/ 的 `else if` 不成立時直接 `return total_score` |
| 00015938-00015946 | src/battle/btl_aisc.c:209-213 | 行為相同 | `PUSH EBP`（use_param 當法術編號）呼叫 fd2_get_spell_effect_entry（0x4E516，cdecl 一個參數，`ADD ESP,0x4`），三種效果碼都呼叫；`CMP ESI,0x18`、`JZ` 跳過時 EBP 保留 use_param 本身，否則 `MOVZX EBP,word [EAX]` 改成 `spell_effect.damage`（+0，零延伸）。src/ 的 spell->damage 是 uint16，指定給 int 同樣零延伸 |
| 00015949-0001594b | src/battle/btl_aisc.c:214 | 行為相同 | `XOR ESI,ESI` 後跳到 0x15955 的迴圈條件，目標數 ≤ 0 時迴圈 0 次 |
| 0001594d-00015954 | src/battle/btl_aisc.c:218, 220, 214 | 行為相同 | 0x1597A `JGE` 成立（門檻 ≥ hp_current）時分數 0x12＝`AI_SCORE_ITEM_KO_TARGET`；`ADD EDI,EAX` 加進總分（8 的那一邊也跳到這裡）、`INC ESI` 是迴圈遞增 |
| 00015955-00015959 | src/battle/btl_aisc.c:214 | 行為相同 | `CMP ESI,[ESP+0x1c]`、`JGE` 有號：i ≥ 目標數時跳到 0x15983 的共用尾段回傳總分；src/ 的 `(int)n_targets` 有號，重建版以自己的結尾回傳 |
| 0001595b-00015981 | src/battle/btl_aisc.c:215-217 | 行為相同 | 第 i 個目標編號零延伸 ×0x50，`MOV EBX,[0x53A45]` 後 `MOVZX EAX,word [EBX+EAX+0x40]` 零延伸 hp_current；`CMP EBP,EAX`、`JGE` 有號（兩邊都是 0～0xFFFF）：門檻 < hp_current 時分數 8＝`AI_SCORE_ITEM_DAMAGE_TARGET`，跳到 0x15952。src/ 的 int `<` 有號，`if` 寫 8、`else` 寫 0x12，重建版的區塊順序與定址相同 |
