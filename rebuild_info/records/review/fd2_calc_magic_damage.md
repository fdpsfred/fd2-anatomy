# fd2_calc_magic_damage

判斷者：agent

| asm | src | 判斷 | 理由 |
| --- | --- | --- | --- |
| 0001c75e-0001c76b | src/battle/battle.c:201-210 | 行為相同 | 編譯器序言 `PUSH 0x8c` 加 `CALL __CHK`（0x36CD7）是堆疊探測，回來時推入的值已清掉；保存 EBX/ESI/EDI 後 `SUB ESP,0x74` 配置框架，ESP 為入口 −0x80。參數 `target_idx`、`spell_id` 都是 32 位元堆疊參數（入口 +4、+8），由呼叫者清除，與原型 `int fd2_calc_magic_damage(uint32, uint32)` 的堆疊呼叫慣例相符；重建版框架較小（只配置區域變數），框架大小不是可觀察行為 |
| 0001c76e-0001c77a | src/battle/battle.c:215 | 行為相同 | `MOV ECX,0x1c`／`MOV EDI,ESP`／`MOV ESI,0x51f96`／`REP MOVSD` 把整張 `data_fd2_battle_job_magic_resist_table`（28 個 dword）複製到框架 −0x80 的區域陣列；src/ 不做複本，在第 215 行直接以索引讀全域表。表沒有寫入者（const），複本與原表內容恆同；複製只寫自己的堆疊、不讀寫其他狀態，ESI/EDI/ECX 之後都被重新設定，所以省略它只影響堆疊內容 |
| 0001c77c-0001c792 | src/battle/battle.c:212 | 行為相同 | 讀入口 +4 的 `target_idx`，`SHL 2`／`ADD`／`SHL 4` 算 idx×0x50（`RUNTIME_CHAR_SIZE`，無號乘法取低 32 位元）加上 [0x53A45] `data_fd2_battle_runtime_char_array_ptr`，`MOVZX` 讀 +0x20 `job_id`（uint8，零擴充）；src/ 存進 `uint8 job_id`，第 215 行以 `(uint32)job_id - 1` 零擴充後相減，與原版 ESI 的零擴充值相同 |
| 0001c797-0001c7a5 | src/battle/battle.c:213 | 行為相同 | 推入入口 +8 的 `spell_id`（32 位元）呼叫 0x4E516 `fd2_get_spell_effect_entry`，呼叫者以 `ADD ESP,4` 清除；回傳的項目位址存在 EBX 供 0x1C7BE 使用，對應 `spell_entry` |
| 0001c7a8-0001c7bc | src/battle/battle.c:214-216 | 行為相同 | `MOVSX EDX,word ptr [EAX]` 有號讀 `spell_effect.damage`，對應 `*(const int16 *)&spell_entry->damage` 轉 int；`IMUL EDX,[ESP+ESI*4-4]` 乘複本第 job_id−1 項，對應 `data_fd2_battle_job_magic_resist_table[job_id - 1]`（int32，有號乘法取低 32 位元）；`SAR EDX,0x1F`／`IDIV ESI`（ESI=10）是有號除法，對應 `(int)(…) / 10`，商留在 ESI 當 `base_damage`。職業編號 0 時原版讀框架 −0x84（0x1C797 推入的法術編號所在的槽）、src/ 讀全域表前 4 byte，兩邊不同；但 `runtime_char.job_id` 的寫入只有 0x10E84、0x113B7（角色基本資料表 +1）、0x10DDE（敵方資料表 +1）、0x31573（轉職資料表的職業），三張表（src/table/btltab3.c，與原版逐 byte 相同）沒有任何一項是 0，其他路徑只整筆複製既有紀錄，所以職業編號 0 不會出現，這個差異走不到。職業 0x1B、0x1C 確實存在（敵方資料 0x35、0x41～0x43，角色基本資料 0x1C），讀表的第 26、27 項，兩邊相同 |
| 0001c7be-0001c7c2 | src/battle/battle.c:217 | 行為相同 | `MOVZX EAX,byte ptr [EBX+2]` 零擴充讀 `spell_effect.hit_rate`，存進框架 −0x10；對應 `hit_rate = (uint32)spell_entry->hit_rate` |
| 0001c7c6-0001c7d8 | src/battle/battle.c:219-220 | 行為相同 | `CMP [入口+8],0x9`／`JLE` 與 `CMP …,0xd`／`JGE` 都是 32 位元有號比較，跳過時直接到 0x1C7ED 擲骰；對應 `(int)spell_id > (int)SPELL_DEATH_CURSE && (int)spell_id < (int)SPELL_HEAL`，短路順序相同（先比下界），只有 0x0A～0x0C（碎岩術、地震術、裂地術）進入飛行單位判定 |
| 0001c7da-0001c7eb | src/battle/battle.c:221-224 | 行為相同 | 推入入口 +4 的 `target_idx` 呼叫 0x1F183 `fd2_check_char_is_flying`，呼叫者清除；`TEST EAX,EAX`／`JNZ 0x1c816` 非 0（目標是飛行單位）時回傳 0，此路徑不抽亂數，對應 `is_flying != 0` 時 `return 0` |
| 0001c7ed-0001c802 | src/battle/battle.c:227-230 | 行為相同 | 呼叫 0x4E893 `fd2_advance_rng_state` 抽一次亂數（回傳值高 16 位元為 0）；原版以 `SAR`／`IDIV` 有號除以 100，src/ 以 `roll % 100`（uint32）無號取餘，被除數非負所以餘數相同（0～99）；`CMP EDX,[ESP+0x70]`／`JGE` 是有號比較，對應 `(int)(roll % 100) >= (int)hit_rate` 時 `return 0`（未命中） |
| 0001c804-0001c814 | src/battle/battle.c:232 | 行為相同 | 依序推入 ESI（`base_damage`）與入口 +4 的 `target_idx`，呼叫 0x1C81F `fd2_apply_damage_and_award_xp`，`ADD ESP,8` 由呼叫者清除；其回傳值（實際傷害）留在 EAX 當本函式回傳值，對應 `return fd2_apply_damage_and_award_xp(target_idx, (uint32)base_damage)` |
| 0001c816 | src/battle/battle.c:223,229 | 行為相同 | `XOR EAX,EAX`：目標是飛行單位與未命中兩條路徑共用的回傳 0 |
| 0001c818-0001c81e | src/battle/battle.c:233 | 行為相同 | 釋放框架、還原 EDI/ESI/EBX，`RET` 不帶清除位元組數，參數由呼叫者清除；回傳 int 在 EAX |
