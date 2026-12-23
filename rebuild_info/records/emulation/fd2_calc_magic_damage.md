# fd2_calc_magic_damage

判斷者：agent

## 輸入

- 第 1 個參數（目標單位的索引，0x1C77C-0x1C792 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`）：0～20。函式讀它的 `job_id`（+0x20，0x1C792），並原樣傳給 fd2_check_char_is_flying（0x1C7DA）與 fd2_apply_damage_and_award_xp（0x1C805）。八個呼叫者（0x20FCB、0x21176、0x2129F、0x21331、0x2142F、0x214ED、0x2182E、0x2B114）傳入的都是目標陣列中的單位索引（`MOVZX` 讀 byte），三張起始快照的前 21 個單位都在場。
- 第 2 個參數（法術編號，0x1C797 傳給 fd2_get_spell_effect_entry，0x1C7C6-0x1C7D8 有號比較）：0～35，法術效果表的全部 36 項。呼叫者傳入的是法術編號或道具的法術參數，都在這個範圍內，不會是負值。涵蓋：
  - 0x1C7CE 的 `JLE` 與 0x1C7D8 的 `JGE` 兩邊都走到：只有 0x0A～0x0C（碎岩術、地震術、裂地術）呼叫 fd2_check_char_is_flying，其餘法術直接擲骰。
  - 法術威力（`spell_effect.damage`，0x1C7A8 有號讀 word）有 0、10 到 999 的值，乘抗性倍率後 0x1C7BA 的有號除法截斷。
  - 命中率（`spell_effect.hit_rate`，0x1C7BE）有 0（必定未中）、50、80、85、90、95、100（必定命中），0x1C802 的 `JGE` 兩邊都走到。
- 目標的職業（`job_id`，0x1C7AB 以 job−1 索引職業魔法抗性表的堆疊副本）：表的 28 項（職業 0x01～0x1C）都由執行結果涵蓋。快照中 CH02 有 0x01、0x02、0x03、0x05、0x07、0x19、0x1B，CH05 有 0x01、0x02、0x03、0x04、0x05、0x07、0x19，CH26 有 0x09、0x0B、0x0D、0x0F、0x10、0x11、0x13、0x14、0x15、0x16、0x19。其餘十種以 `patch` 補上，改的是在三張快照中都與別的單位重複的十個單位：7 號 0x06、8 號 0x08、10 號 0x0A、12 號 0x0C、14 號 0x0E、15 號 0x12、16 號 0x17、17 號 0x18、18 號 0x1A、20 號 0x1C（`JOB_UNKNOWN_1C`，表的最後一項）。改過之後三章仍各自保留原有的每一種職業（CH02 的 5、6、9 號仍是 0x1B，11、13、19 號仍是 0x07；CH05 的 5 號 0x04，9、11、13、19 號仍是 0x07；CH26 的 6 號 0x09、5 號 0x14、11 號 0x16、13 號 0x0F、3 號 0x13、19 號 0x0B、4 號 0x19）。CH02 與 CH26 合起來缺十一種職業，在兩張快照中都重複的單位卻只有十個，所以 0x04 取自 CH05 的 5 號。職業 0（`JOB_DRAGON`）沒有單位持有（`src/battle/battle.c` 的標頭說明），不取。
- 飛行判定（fd2_check_char_is_flying，0x1F1A3-0x1F1C1：`form_id` 0x1C 不飛行，否則 `job_id` 0x13 或 `race_id` 4、5 飛行）：CH26 的 1 號（種族 5）、13 號（種族 4）、3 號（職業 0x13）飛行，0x1C7EB 的 `JNZ` 成立而回傳 0、不擲骰；CH02 與 CH05 的 21 個單位都不飛行（種族 1 或 6，職業都不是 0x13）。把 15 號的 `form_id` 改成 0x1C：CH26 的 15 號是種族 4，因此走到 0x1F1AA 的 `JZ` 而不飛行。
- 亂數（fd2_advance_rng_state，0x1C7ED，抽一次；命中時 fd2_apply_damage_and_award_xp 再抽一次決定浮動）：種子 0～63，讓命中率 50～95 的法術在同一組目標與法術上命中與未中都出現。
- 其他讀到的遊戲資料用快照的值：法術效果表（fd2_get_spell_effect_entry）、單位的 HP、HP 上限、角色編號與等級（fd2_apply_damage_and_award_xp），以及敵方資料表（角色編號不小於 0x44 時讀每級經驗值）。CH02 的敵方 HP 28，大多一擊打倒；CH26 有四位數 HP 的單位，打倒與沒打倒都出現；角色編號小於與不小於 0x44 三章都有。
- 起始快照：CH02、CH05 與 CH26 的戰場起點。CH26 提供飛行單位、進階職業與高 HP；CH02 提供三種隊伍與低 HP；CH05 提供職業 0x04。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1C78D 讀出當陣列基底，HP 由 fd2_apply_damage_and_award_xp 寫在它所指的區塊）。
- 回傳值：命中時是 fd2_apply_damage_and_award_xp 回傳的實際傷害，飛行目標或未命中時是 0（0x1C816），比 32 位元；呼叫者以它是否為 0 決定顯示傷害數字或未命中。其他結果寫在目標的 `runtime_char` +0x40、`data_fd2_battle_pending_xp_credit` 與亂數種子，由遊戲資料寫入的比對涵蓋。

每章 21 × 36 × 64 = 48384 次執行。

```emu
function fd2_calc_magic_damage
returns value
snapshots 2,5,26
arg 0-20
arg 0-35
seed 0-63
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x250=06   # unit 7 job_id 0x06
patch *data_fd2_battle_runtime_char_array_ptr+0x2a0=08   # unit 8 job_id 0x08
patch *data_fd2_battle_runtime_char_array_ptr+0x340=0a   # unit 10 job_id 0x0A
patch *data_fd2_battle_runtime_char_array_ptr+0x3e0=0c   # unit 12 job_id 0x0C
patch *data_fd2_battle_runtime_char_array_ptr+0x480=0e   # unit 14 job_id 0x0E
patch *data_fd2_battle_runtime_char_array_ptr+0x4d0=12   # unit 15 job_id 0x12
patch *data_fd2_battle_runtime_char_array_ptr+0x4b7=1c   # unit 15 form_id 0x1C (never flying)
patch *data_fd2_battle_runtime_char_array_ptr+0x520=17   # unit 16 job_id 0x17
patch *data_fd2_battle_runtime_char_array_ptr+0x570=18   # unit 17 job_id 0x18
patch *data_fd2_battle_runtime_char_array_ptr+0x5c0=1a   # unit 18 job_id 0x1A
patch *data_fd2_battle_runtime_char_array_ptr+0x660=1c   # unit 20 job_id 0x1C
```
