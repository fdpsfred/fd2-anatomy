# fd2_apply_hp_heal_and_award_xp

判斷者：agent

## 輸入

- 第 1 個參數（單位索引）：0～20。函式只把它乘 0x50 加到 `data_fd2_battle_runtime_char_array_ptr`（0x1C927-0x1C93A），不檢查範圍；CH02 有 21 個單位、CH20 有 83 個。單位 0、8～20 用快照的值，單位 1～7 每次執行前以 `patch` 改寫（見下）。
- 第 2 個參數（基礎治療量，有號，0x1C95C、0x1C971、0x1C980）：0～200、0xFFF0～0xFFFF 與 −200～−1（以 uint32 傳入，0xFFFFFF38～0xFFFFFFFF）。呼叫者傳法術效果表的有號 word（fd2_apply_heal_spell_to_target 以 `MOVSX` 擴展，0x1C904，所以可能是負值）、常數 `STATUS_CURE_HEAL_BASE`（10），以及群體治療法術的量（道具的 `use_param` 以 `MOVZX` 擴展，最大 0xFFFF）。0～10 檢查 ×9÷10 的有號截斷（0x1C95C），11 起浮動量 (亂數 mod 100)×base÷1000（0x1C96F、0x1C980）才可能不是 0；0xFFF0～0xFFFF 檢查 word 上端的乘積與截斷；負值檢查三個有號除法向零截斷，以及 HP 減少時回復量為負、經驗值以負數縮放（0x1C9CC）。
- 單位資料：函式讀 `hp_current`（0x1C93C、0x1C990）、`hp_max`（0x1C940）、`level`（0x1C99C）、`job_id`（0x1C9A0）、`form_id`（0x1C9B1），寫 `hp_current`（0x1C998）。改寫的單位涵蓋每個邊界：
  - 職業 8、9、0x18、0x19（0x1C9A4 的 `JLE` 與 0x1C9A9 的 `JGE`，有號）與 0x10、0；
  - 編號 0x4A、0x4B（0x1C9B5 的 `JGE`）、0、1、0x10、0xFF；
  - HP 已滿（回復量 0）、最大 HP 1（一定截斷）、目前 HP 大於最大 HP（回復量為負，0x1C9CC 的有號除法）、最大 HP 0xFFFF 與 0x8000 配上等級 0xFF（等級加 30 後 ×40×回復量仍在 31 位元內）。
  - 最大 HP 為 0 的單位在編號小於 0x4B 時會除以零（原版同樣不檢查），不放進輸入；兩章快照的單位 0、8～20 在全部執行中兩邊都是 `ok`，沒有這種單位。
- 亂數：每次執行前把種子設成 0～7（0x1C960 抽一次）。
- 全域：`data_fd2_battle_pending_xp_credit`（0x1C9CF 讀加寫），用快照的值。
- 起始快照：CH02 與 CH20 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1C935 讀出後當陣列基底）。回傳值是治療量，三個呼叫者都拿來顯示數字，比 32 位元。

每章 21 × 417 × 8 = 70056 次執行。

```emu
function fd2_apply_hp_heal_and_award_xp
returns value
snapshots 2,20
arg 0-20
arg 0-200,0xFFF0-0xFFFF,0xFFFFFF38-0xFFFFFFFF
seed 0-7
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x57=4a   # unit 1: form 0x4A (last credited), job 8 (no bonus), level 0xFF, HP 0 of 0xFFFF
patch *data_fd2_battle_runtime_char_array_ptr+0x70=08ff
patch *data_fd2_battle_runtime_char_array_ptr+0x90=0000ffff
patch *data_fd2_battle_runtime_char_array_ptr+0xa7=00   # unit 2: form 0, job 9 (first advanced), level 1, HP already full
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=0901
patch *data_fd2_battle_runtime_char_array_ptr+0xe0=64006400
patch *data_fd2_battle_runtime_char_array_ptr+0xf7=4b   # unit 3: form 0x4B (first not credited), job 0x18 (last advanced)
patch *data_fd2_battle_runtime_char_array_ptr+0x110=1832
patch *data_fd2_battle_runtime_char_array_ptr+0x130=00003200
patch *data_fd2_battle_runtime_char_array_ptr+0x147=4a   # unit 4: job 0x19 (past the advanced range)
patch *data_fd2_battle_runtime_char_array_ptr+0x160=1914
patch *data_fd2_battle_runtime_char_array_ptr+0x180=05003c00
patch *data_fd2_battle_runtime_char_array_ptr+0x197=01   # unit 5: HP max 1: every heal is capped
patch *data_fd2_battle_runtime_char_array_ptr+0x1b0=1863
patch *data_fd2_battle_runtime_char_array_ptr+0x1d0=00000100
patch *data_fd2_battle_runtime_char_array_ptr+0x1e7=10   # unit 6: HP above HP max: the restored amount is negative
patch *data_fd2_battle_runtime_char_array_ptr+0x200=101e
patch *data_fd2_battle_runtime_char_array_ptr+0x220=ffff6400
patch *data_fd2_battle_runtime_char_array_ptr+0x237=ff   # unit 7: form 0xFF, HP max 0x8000
patch *data_fd2_battle_runtime_char_array_ptr+0x250=000a
patch *data_fd2_battle_runtime_char_array_ptr+0x270=0a000080
```
