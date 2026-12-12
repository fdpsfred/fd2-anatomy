# fd2_apply_damage_and_award_xp

判斷者：agent

## 輸入

- 第 1 個參數（受傷單位的索引，0x1C830-0x1C843 乘 0x50 加上 `data_fd2_battle_runtime_char_array_ptr`）：0～20。函式讀它的 HP、HP 上限、角色編號與等級（0x1C845、0x1C849、0x1C8A3、0x1C8C0），寫它的 HP（0x1C89F）。兩張起始快照的前 21 個單位涵蓋：
  - 角色編號有號小於 0x44（0x1C8A7-0x1C8AA 的 `JL` 成立，不累加經驗值）與不小於 0x44（走 0x1C8B0 之後的經驗值段）：CH02 的 0～10 是玩家與 NPC、11～20 是敵方；CH26 的 0～15 是玩家、16～20 是敵方。
  - 打倒與沒打倒（0x1C89B 的 `JGE`、0x1C8CD 的 `JZ`）：CH02 的敵方 HP 小，第 2 個參數取到的值大多會打倒；CH26 有四位數 HP 的單位，同一範圍內兩種結果都出現，沒打倒時走 0x1C8CF-0x1C8DA 依傷害比例縮放經驗值的有號除法。
- 第 2 個參數（基礎傷害，有號，0x1C850、0x1C87F）：0～1023 與 −1023～−1（以 uint32 傳入，0xFFFFFC01～0xFFFFFFFF）。
  - 正值涵蓋 0（傷害 0、HP 不變、經驗值縮放為 0）、10 以下（9/10 的截斷，0x1C865）、浮動部分的 1000 除法截斷（0x1C891），以及超過兩張快照多數單位 HP 的值。
  - 負值是呼叫者 fd2_execute_special_attack_skill 傳入的「威力 ÷ 10 − 防守方 DP」會出現的情形：三個有號除法（0x1C865、0x1C891、0x1C8D7）向零截斷，HP 減去負的傷害後變大，經驗值以負的傷害縮放。
- 亂數（fd2_advance_rng_state，0x1C869，抽一次）：種子 0～2，讓同一組參數的浮動部分各取三個不同的餘數。
- 其他讀到的遊戲資料用快照的值：敵方資料表（fd2_get_enemy_data_entry，0x1C8B4，讀 +9 的每級經驗值）。
- 起始快照：CH02 與 CH26 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1C83E 讀出當陣列基底，HP 寫在它所指的區塊）。
- 回傳值：實際傷害（0x1C895 的 EBP，經共用尾段 0x14230 的 `MOV EAX,EBP` 回傳），比 32 位元。其他結果寫在受傷單位的 `runtime_char` +0x40、`data_fd2_battle_pending_xp_credit`（0x1C8E2）與亂數種子，由遊戲資料寫入的比對涵蓋。

每章 21 × 2047 × 3 = 128961 次執行。

```emu
function fd2_apply_damage_and_award_xp
returns value
snapshots 2,26
arg 0-20
arg 0-1023,0xFFFFFC01-0xFFFFFFFF
seed 0-2
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
```
