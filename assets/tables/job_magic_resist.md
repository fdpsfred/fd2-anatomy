# data_fd2_battle_job_magic_resist_table

`.object2 @ 0x51F96`，28 個 `int32`，共 112 bytes，每個職業承受魔法傷害的比例。Ghidra 型別 `int[28]`。
`src/` 沒有這個全域：這段資料是 `fd2_calc_magic_damage`（`src/battle/battle.c`）的區域陣列
`job_damage_tenths` 的初值。與檔案 offset 的換算見 [`_index.md`](_index.md)。

## 內容與索引

每個值是該職業承受的魔法傷害，單位是十分之一：10 是全額傷害，值越低抗性越高。換算成魔法抗性是
`(10 − 值) × 10%`，例如法師的值 7 是 30%，大法師的值 5 是 50%，職業 0x1A（？？？）的值 4 是 60%。

索引是 `job_id − 1`，28 筆依序對應 job_id 0x01..0x1C，每一筆都是真的資料，不是填充：

- index 0..25 是 job 0x01（劍士）到 0x1A（？？？）。
- index 26 是 job 0x1B，使用它的單位是女村民、男村民、卡納恩三世，值 10，沒有抗性。
- index 27 是 job 0x1C，使用它的單位是達克塞與沼澤怪物，值 7，抗性 30%。
- job 0x00（不是職業，見 [`jobs.md`](../jobs.md)）在表中沒有資料。角色、敵人、轉職三張資料表都沒有使用職業 0x00，所以不會以它查表。

緊接在表後的 0x52006 是另一個區域陣列的初值，由 `fd2_animate_spell_overlay_blink` 使用。

每個職業的數值見 [`assets/jobs.md`](../jobs.md)。

## 讀取端

只有 `fd2_calc_magic_damage @ 0x1C75E` 讀這張表。它先把 28 筆整批複製到堆疊，再以目標的 `job_id` 查堆疊上的
副本：

```
基礎傷害 = 法術威力 × job_damage_tenths[job_id − 1] / 10
```

法術威力是 [`spell_effect.md`](spell_effect.md) 的 `damage` 欄。乘除都是有號整數運算，小數捨去。命中判定與
其餘步驟見 [`program_info/battle.md`](../../program_info/battle.md) 的「法術傷害公式」。
