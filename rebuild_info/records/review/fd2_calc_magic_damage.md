# fd2_calc_magic_damage

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c75e-0001c76b | src/battle/battle.c:330-344 | 行為相同 | 編譯器序言 `PUSH 0x8c` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；保存 EBX/ESI/EDI 後 `SUB ESP,0x74` 配置框架：0x70 byte 的區域陣列 job_damage_tenths 在 [ESP]，其後 4 byte 是 `hit_rate`。參數 `target_idx`、`spell_id` 都是 32 位元堆疊參數（入口 +4、+8），由呼叫者清除，與原型 `int fd2_calc_magic_damage(uint32, uint32)` 相符。整個函式 57 條指令與重建版逐條相同（`tools/compiler_id/fndiff.py`） |
| 0001c76e-0001c77a | src/battle/battle.c:332-340 | 行為相同 | `MOV ECX,0x1c`／`MOV EDI,ESP`／`MOV ESI,0x51f96`／`REP MOVSD` 在第一個遊戲函式呼叫之前把 28 個 dword 複製到框架，就是帶初值的區域陣列 job_damage_tenths（維度 `JOB_COUNT - 1`）；0x51F96 起 112 byte 與 src/ 的 28 個初值逐項相同 |
| 0001c77c-0001c792 | src/battle/battle.c:346 | 行為相同 | 讀入口 +4 的 `target_idx`，`SHL 2`／`ADD`／`SHL 4` 算 idx×0x50（`RUNTIME_CHAR_SIZE`，取低 32 位元）加上 [0x53A45] `data_fd2_battle_runtime_char_array_ptr`，`MOVZX ESI` 讀 +0x20 `job_id`（uint8 零擴充），對應 `int job_id` |
| 0001c797-0001c7a5 | src/battle/battle.c:347 | 行為相同 | 推入入口 +8 的 `spell_id` 呼叫 0x4E516 `fd2_get_spell_effect_entry`，呼叫者以 `ADD ESP,4` 清除；回傳的項目位址存在 EBX，對應 `spell_entry` |
| 0001c7a8-0001c7bc | src/battle/battle.c:348 | 行為相同 | `MOVSX EDX,word ptr [EAX]` 有號讀 `spell_effect.damage`，對應 `*(const int16 *)&spell_entry->damage`；`IMUL EDX,[ESP+ESI*4-4]` 乘堆疊副本第 job_id−1 項，對應 job_damage_tenths 的第 `job_id - 1` 項（int32）；`SAR EDX,0x1F`／`IDIV ESI`（ESI=10）是有號除法，商留在 ESI 當 `base_damage`。職業 0x1B、0x1C 有單位持有（敵方資料 0x41～0x43、0x35，角色基本資料 0x1C），讀第 26、27 項。職業 0 時兩邊都讀副本的第 −1 項；但 `runtime_char.job_id` 的寫入只有 0x10E84、0x113B7（角色基本資料表 +1）、0x10DDE（敵方資料表 +1）、0x31573（轉職資料表的職業），三張表沒有任何一項是 0，其他路徑只整筆複製既有紀錄，所以職業 0 不會出現 |
| 0001c7be-0001c7c2 | src/battle/battle.c:349 | 行為相同 | `MOVZX EAX,byte ptr [EBX+2]` 零擴充讀 `spell_effect.hit_rate`，存進 [ESP+0x70]，對應 `int hit_rate` |
| 0001c7c6-0001c7d8 | src/battle/battle.c:352 | 行為相同 | `CMP [入口+8],0x9`／`JLE` 與 `CMP …,0xd`／`JGE` 都是 32 位元有號比較，任一成立就跳到 0x1C7ED 擲骰；對應 `(int)spell_id > (int)SPELL_DEATH_CURSE && (int)spell_id < (int)SPELL_HEAL`，短路順序相同，只有 0x0A～0x0C（碎岩術、地震術、裂地術）進入飛行單位判定 |
| 0001c7da-0001c7eb | src/battle/battle.c:353-354 | 行為相同 | 推入入口 +4 的 `target_idx` 呼叫 0x1F183 `fd2_check_char_is_flying`，呼叫者清除；`TEST EAX,EAX`／`JNZ 0x1c816`：非 0（目標是飛行單位）時回傳 0，此路徑不抽亂數 |
| 0001c7ed-0001c802 | src/battle/battle.c:357 | 行為相同 | 呼叫 0x4E893 `fd2_advance_rng_state` 抽一次亂數；`SAR`／`IDIV` 有號除以 100 取餘數，對應 `(int)fd2_advance_rng_state() % 100`；`CMP EDX,[ESP+0x70]`／`JGE` 有號比較，餘數小於 `hit_rate` 才往下走 |
| 0001c804-0001c814 | src/battle/battle.c:358 | 行為相同 | 依序推入 ESI（`base_damage`）與入口 +4 的 `target_idx`，呼叫 0x1C81F `fd2_apply_damage_and_award_xp`，`ADD ESP,8` 由呼叫者清除；其回傳值（實際傷害）留在 EAX 當本函式回傳值，`JMP` 到共用的結尾 |
| 0001c816 | src/battle/battle.c:354,361 | 行為相同 | `XOR EAX,EAX`：目標是飛行單位與未命中兩條路徑共用的回傳 0 |
| 0001c818-0001c81e | src/battle/battle.c:362 | 行為相同 | 釋放框架、還原 EDI/ESI/EBX，`RET` 不帶清除位元組數；回傳 int 在 EAX |
