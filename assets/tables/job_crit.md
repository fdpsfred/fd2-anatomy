# data_fd2_battle_job_crit_rate_table

`.object2 @ 0x5239B`，28 bytes，每個職業的基礎暴擊率。Ghidra 型別 `byte[28]`，`src/` 是
`const uint8 [28]`（`src/table/btltab.c`）。與檔案 offset 的換算見 [`_index.md`](_index.md)。

## 內容與索引

每個 byte 是一個職業的暴擊率，單位是 %，無號。索引是 `job_id − 1`，28 筆依序對應 job_id 0x01..0x1C：

- index 0 是 job 0x01（劍士），值 5；index 22 是 job 0x17（忍者），值 30。
- index 24..27 是 job 0x19（機兵）、0x1A（？？？）、0x1B（女村民、男村民、卡納恩三世）、0x1C（達克塞與
  沼澤怪物），值都是 0。這四筆是真的資料，不是填充：這些職業的單位做物理攻擊時就讀這幾筆。
- job 0x00（不是職業，見 [`jobs.md`](../jobs.md)）在表中沒有資料。角色、敵人、轉職三張資料表都沒有使用職業 0x00，所以不會以它查表。

表後的 0x523B7..0x523B8 是兩個沒有任何引用的 0，不屬於這張表；0x523B9 起是另一張表
`data_fd2_battle_spell_cast_cinematic_phase_handler_table`。

每個職業的數值見 [`assets/jobs.md`](../jobs.md)。

## 讀取端

只有兩個物理攻擊的計算函式讀這張表，都以攻擊者的 `job_id` 查：

- `fd2_execute_attack_damage_calculation @ 0x1ECC7`
- `fd2_calculate_combat_hit_outcome @ 0x29F72`

讀出的值是暴擊率的起點，武器的特效是增加暴擊率（`ITEM_SPECIAL_CRIT_BONUS`）時再加上武器的數值，所以值為 0
的職業拿這種武器仍會暴擊。判定的順序與暴擊的效果見
[`program_info/battle.md`](../../program_info/battle.md) 的「物理傷害公式」。

職業的魔法傷害係數（`int32` 28 筆）也以 `job_id − 1` 索引，見 [`job_magic_resist.md`](job_magic_resist.md)。
