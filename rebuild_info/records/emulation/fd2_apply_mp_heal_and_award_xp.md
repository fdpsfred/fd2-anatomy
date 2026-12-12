# fd2_apply_mp_heal_and_award_xp

判斷者：agent

## 輸入

- 第 1 個參數（單位索引）：0～20。函式只把它乘 0x50 加到 `data_fd2_battle_runtime_char_array_ptr`（0x1C9EE-0x1CA02），不檢查範圍；CH02 有 21 個單位、CH20 有 83 個。
- 第 2 個參數（基礎回復量，有號，0x1CA24、0x1CA39、0x1CA48）：0～200 與 0xFFF0～0xFFFF。唯一的呼叫者 `fd2_apply_use_effect_dispatch` 傳道具的 `use_param`，以 `MOVZX` 從 word 擴展，所以是 0～0xFFFF、不會是負值。0～10 檢查 ×9÷10 的有號截斷（0x1CA24），11 起浮動量（0x1CA37、0x1CA48）才可能不是 0；0xFFF0～0xFFFF 檢查 word 上端的乘積與截斷。
- 單位資料：函式讀 `mp_current`（0x1CA04、0x1CA58）、`mp_max`（0x1CA08）、`form_id`（0x1CA66），編號小於 0x4B 時讀 `level`（0x1CA73），寫 `mp_current`（0x1CA62）。不讀職業。
  - 21 個單位的 `mp_current`、`mp_max` 全部改寫：最大 MP 為 0 的單位在編號小於 0x4B 時會除以零（0x1C9CC；唯一的呼叫者在 `mp_max` 為 0 時不呼叫，見 `fd2_apply_use_effect_dispatch`），不用 MP 的單位最大 MP 可能是 0，所以每個單位都給非零的最大 MP。值涵蓋 MP 0、已滿（回復量 0）、最大 MP 1（一定截斷）、目前 MP 大於最大 MP（回復量為負）、最大 MP 0xFFFF 與 0x8000。
  - 單位 1～4、6、7 另改寫編號（0x4A、0、0x4B、0x4A、0x10、0xFF，0x1CA6A 的 `JGE` 兩側）與等級（0xFF、1、50、20、30、10），職業給 9 或 0x19，確認 MP 版不加進階職業的等級加成。
- 亂數：每次執行前把種子設成 0～7（0x1CA28 抽一次）。
- 全域：`data_fd2_battle_pending_xp_credit`（0x1C9CF 讀加寫），用快照的值。
- 起始快照：CH02 與 CH20 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1C9FC）。回傳值是回復量，呼叫者拿來顯示數字，比 32 位元。

每章 21 × 217 × 8 = 36456 次執行。

```emu
function fd2_apply_mp_heal_and_award_xp
returns value
snapshots 2,20
arg 0-20
arg 0-200,0xFFF0-0xFFFF
seed 0-7
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch *data_fd2_battle_runtime_char_array_ptr+0x44=00000100   # unit 0: mp_current 0, mp_max 1
patch *data_fd2_battle_runtime_char_array_ptr+0x94=0000ffff   # unit 1: mp_current 0, mp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0xe4=64006400   # unit 2: mp_current 100, mp_max 100
patch *data_fd2_battle_runtime_char_array_ptr+0x134=00003200   # unit 3: mp_current 0, mp_max 50
patch *data_fd2_battle_runtime_char_array_ptr+0x184=05003c00   # unit 4: mp_current 5, mp_max 60
patch *data_fd2_battle_runtime_char_array_ptr+0x1d4=00000100   # unit 5: mp_current 0, mp_max 1
patch *data_fd2_battle_runtime_char_array_ptr+0x224=ffff6400   # unit 6: mp_current 65535, mp_max 100
patch *data_fd2_battle_runtime_char_array_ptr+0x274=0a000080   # unit 7: mp_current 10, mp_max 32768
patch *data_fd2_battle_runtime_char_array_ptr+0x2c4=03000700   # unit 8: mp_current 3, mp_max 7
patch *data_fd2_battle_runtime_char_array_ptr+0x314=1400c800   # unit 9: mp_current 20, mp_max 200
patch *data_fd2_battle_runtime_char_array_ptr+0x364=c700c800   # unit 10: mp_current 199, mp_max 200
patch *data_fd2_battle_runtime_char_array_ptr+0x3b4=00001e00   # unit 11: mp_current 0, mp_max 30
patch *data_fd2_battle_runtime_char_array_ptr+0x404=0f001000   # unit 12: mp_current 15, mp_max 16
patch *data_fd2_battle_runtime_char_array_ptr+0x454=01000200   # unit 13: mp_current 1, mp_max 2
patch *data_fd2_battle_runtime_char_array_ptr+0x4a4=3200ff00   # unit 14: mp_current 50, mp_max 255
patch *data_fd2_battle_runtime_char_array_ptr+0x4f4=0000e703   # unit 15: mp_current 0, mp_max 999
patch *data_fd2_battle_runtime_char_array_ptr+0x544=f401e703   # unit 16: mp_current 500, mp_max 999
patch *data_fd2_battle_runtime_char_array_ptr+0x594=07000800   # unit 17: mp_current 7, mp_max 8
patch *data_fd2_battle_runtime_char_array_ptr+0x5e4=00000c00   # unit 18: mp_current 0, mp_max 12
patch *data_fd2_battle_runtime_char_array_ptr+0x634=0c000c00   # unit 19: mp_current 12, mp_max 12
patch *data_fd2_battle_runtime_char_array_ptr+0x684=28005a00   # unit 20: mp_current 40, mp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x57=4a   # unit 1: form 0x4A (last credited), level 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0x70=09ff
patch *data_fd2_battle_runtime_char_array_ptr+0xa7=00   # unit 2: form 0, level 1
patch *data_fd2_battle_runtime_char_array_ptr+0xc0=0901
patch *data_fd2_battle_runtime_char_array_ptr+0xf7=4b   # unit 3: form 0x4B (first not credited)
patch *data_fd2_battle_runtime_char_array_ptr+0x110=0932
patch *data_fd2_battle_runtime_char_array_ptr+0x147=4a   # unit 4: job 0x19; MP has no job bonus
patch *data_fd2_battle_runtime_char_array_ptr+0x160=1914
patch *data_fd2_battle_runtime_char_array_ptr+0x1e7=10   # unit 6: MP above MP max: negative restored amount
patch *data_fd2_battle_runtime_char_array_ptr+0x200=091e
patch *data_fd2_battle_runtime_char_array_ptr+0x237=ff   # unit 7: form 0xFF
patch *data_fd2_battle_runtime_char_array_ptr+0x250=090a
```
