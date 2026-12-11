# fd2_recalculate_combat_stats

判斷者：agent

## 輸入

- 第 1 個參數（單位索引）：0～20。函式只把它乘 0x50 加到 `data_fd2_battle_runtime_char_array_ptr`（0x1B760-0x1B774），不檢查範圍；CH02 與 CH20 都有 21 個以上的單位。單位 0、7～20 用快照的值，單位 1～6 每次執行前以 `patch` 改寫（見下）。
- 道具表（`data_fd2_battle_item_effect_table`）：實際的道具中武器只有 `ap`、`ht`，防具只有 `dp`、`ev`，數值都是正的。為了讓四個欄位都有非零、有正有負的值，看得出 `MOVSX` 的有號延伸（0x1B7C6-0x1B7DD），並讓合計大到超過 16 位元，每次執行前改寫兩筆的 +1～+8：道具 0x00 成 `ap` 0x7FFF、`ht` −1、`dp` 0x7FFF、`ev` −0x8000；道具 0x7B 成 `ap` −100、`ht` 0x7FFF、`dp` −0x7FFF、`ev` 0x0302。
- 單位資料（`data_fd2_battle_runtime_char_array_ptr` 所指的堆積區塊）：函式讀 `base_ap`（0x1B776）、`base_dp`（0x1B77E）、`base_dx`（0x1B786）、`status_turns` 的 DX 增益（+0x24，0x1B78E）、AP 增益（+0x22，0x1B7E7）、DP 增益（+0x23，0x1B802），以及 `inventory` 8 格的 `flags`（0x1B7B4）與 `item_id`（0x1B7B9）。快照中所有單位的三個增益都是 0，所以由改寫的單位提供增益：
  - 單位 1：三個增益都是 1；`base_ap`、`base_dp`、`base_dx` 都是 0x7FFF；8 格都是已裝備的道具 0x00。AP、DP 合計是 0x7FFF × 9，乘 1.15 後超過 16 位元（0x1B7EF-0x1B7FE、0x1B80A-0x1B819 的取整與 0x1B821、0x1B829 的截斷）；命中與迴避都從 0x7FFF + `STATUS_DX_UP_BONUS` 起算，迴避加 8 次 −0x8000 成為負數。
  - 單位 2：AP、DP 增益是 1、DX 增益是 0；`base_ap` −0x8000、`base_dp` −1、`base_dx` −0x8000；8 格都是已裝備的道具 0x7B。AP 合計 −33568 乘 1.15 是 −38603.2，向零取整（`__CHP`，0x1B7F9）得 −38603，向下取整會是 −38604。
  - 單位 3：DP、DX 增益是 1、AP 增益是 0；`base_ap` 5、`base_dp` 7、`base_dx` 3；旗標的其他位元不影響 `TEST 0x40`（0x1B7B4）：8 格依序是 0x40 的 0x00、0xBF 的 0x00、0x00 的 0x7B、0xFF 的 0x7B、0x41 的 0x7B、0x80 的 0x7B、0xC0 的 0x00、0x01 的 0x7B，其中 0x40、0xFF、0x41、0xC0 算已裝備。
  - 單位 4：AP、DX 增益是 1、DP 增益是 0；`base_ap` 100、`base_dp` 200、`base_dx` 10；沒有任何一格已裝備（旗標 0、0x80、0x3F、0xBF、0x01）。100 乘 double 1.15（略小於 1.15）是 114.99999…，取整得 114。
  - 單位 5：三個增益是 0xFF、0x80、0x02（不是 1 的非零值，0x1B792、0x1B7EB、0x1B806 都只測是否為 0）；其餘用快照的值。
  - 單位 6：三個增益都是 0；8 格輪流是已裝備的 0x00 與 0x7B；基值用快照的值。
  - 已裝備的格都放表內的編號；空格的 0xFF 不會被讀。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH20 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x1B76E 讀出後當陣列基底）。函式只寫入該單位的 +0x48～+0x4F（0x1B821、0x1B829、0x1B830、0x114FB）；結束時 EAX 是迴避合計，呼叫者不讀，不比回傳值。

每章 21 次執行。

```emu
function fd2_recalculate_combat_stats
returns void
snapshots 2,20
arg 0-20
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch data_fd2_battle_item_effect_table+0x1=ff7fffffff7f0080      # item 0x00: ap 0x7FFF, ht -1, dp 0x7FFF, ev -0x8000
patch data_fd2_battle_item_effect_table+0xb0e=9cffff7f01800203    # item 0x7B: ap -100, ht 0x7FFF, dp -0x7FFF, ev 0x0302
patch *data_fd2_battle_runtime_char_array_ptr+0x5a=40004000400040004000400040004000   # unit 1: eight equipped item 0x00
patch *data_fd2_battle_runtime_char_array_ptr+0x72=010101         # unit 1: AP, DP, DX buffs
patch *data_fd2_battle_runtime_char_array_ptr+0x87=ff7fff7f       # unit 1: base_ap, base_dp 0x7FFF
patch *data_fd2_battle_runtime_char_array_ptr+0x8e=ff7f           # unit 1: base_dx 0x7FFF
patch *data_fd2_battle_runtime_char_array_ptr+0xaa=407b407b407b407b407b407b407b407b   # unit 2: eight equipped item 0x7B
patch *data_fd2_battle_runtime_char_array_ptr+0xc2=010100         # unit 2: AP, DP buffs
patch *data_fd2_battle_runtime_char_array_ptr+0xd7=0080ffff       # unit 2: base_ap -0x8000, base_dp -1
patch *data_fd2_battle_runtime_char_array_ptr+0xde=0080           # unit 2: base_dx -0x8000
patch *data_fd2_battle_runtime_char_array_ptr+0xfa=4000bf00007bff7b417b807bc000017b   # unit 3: other flag bits
patch *data_fd2_battle_runtime_char_array_ptr+0x112=000101        # unit 3: DP, DX buffs
patch *data_fd2_battle_runtime_char_array_ptr+0x127=05000700      # unit 3: base_ap 5, base_dp 7
patch *data_fd2_battle_runtime_char_array_ptr+0x12e=0300          # unit 3: base_dx 3
patch *data_fd2_battle_runtime_char_array_ptr+0x14a=00008000807b80ff3f00bf7b01000000   # unit 4: nothing equipped
patch *data_fd2_battle_runtime_char_array_ptr+0x162=010001        # unit 4: AP, DX buffs
patch *data_fd2_battle_runtime_char_array_ptr+0x177=6400c800      # unit 4: base_ap 100, base_dp 200
patch *data_fd2_battle_runtime_char_array_ptr+0x17e=0a00          # unit 4: base_dx 10
patch *data_fd2_battle_runtime_char_array_ptr+0x1b2=ff8002        # unit 5: buff counts other than 1
patch *data_fd2_battle_runtime_char_array_ptr+0x1ea=4000407b4000407b4000407b4000407b   # unit 6: alternating 0x00 / 0x7B
patch *data_fd2_battle_runtime_char_array_ptr+0x202=000000        # unit 6: no buffs
```
