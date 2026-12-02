# fd2_compute_equipped_stats_with_item_preview

判斷者：agent

## 輸入

- 第 1 個參數（角色索引）：0～20。函式只把它乘 0x50 當 `data_fd2_battle_runtime_char_array_ptr` 的筆索引（0x2EFDB-0x2EFEF），不檢查範圍；單位 0 用快照的值，單位 1～5 每次執行前以 `patch` 改寫（見下），單位 6～20 用兩章各自的快照值。
- 第 2 個參數（預覽道具的道具編號）：0～0xD6，道具表的全部 215 筆。它的 `type` 決定加總哪一類已裝備道具（0x2F052、0x2F061），`ap`、`ht`、`dp`、`ev` 是四個合計的初值（0x2EFF8、0x2F016、0x2F009、0x2F021）。表外的編號不取：fd2_get_item_effect_entry（0x4E56C）會指到表外的相鄰資料，兩邊的相鄰資料本來就不同。
- 第 3 個參數（輸出區塊）：測試提供的緩衝區 `buf2`，函式只寫入 +0、+4、+8、+0xC 四個 32 位元值（0x2F098-0x2F0A8），不讀。
- 道具表（`data_fd2_battle_item_effect_table`）：實際的道具中武器只有 `ap`、`ht`，防具只有 `dp`、`ev`，數值都是正的。為了讓四個欄位在兩類道具上都有非零而且彼此不同的值、並看得出 `MOVSX` 的有號延伸（0x2EFF8-0x2F021、0x2F070-0x2F086），每次執行前改寫兩筆的 +1～+8：道具 0x00（類型 0x01）成 `ap` −100、`ht` 0x1234、`dp` 0x7FFF、`ev` −0x8000；道具 0x7B（類型 0x15）成 `ap` 0x0101、`ht` −1、`dp` −0x7FFF、`ev` 0x0302。`type` 不改，類型的邊界由實際的道具提供：0x57 是類型 0x14（武器的最後一種）、0x7B 是 0x15（防具的第一種）、0x5E 是 0x20、0x58 是 0x22。
- 單位資料（`data_fd2_battle_runtime_char_array_ptr` 所指的堆積區塊）：函式讀 `base_ap`（0x2EFF4）、`base_dp`（0x2F005）、`base_dx`（0x2F012），以及 `inventory` 8 格的 `flags`（0x2F04D）與 `item_id`（0x2F03E）。改寫的單位：
  - 單位 1：`base_ap` 0x7FFF、`base_dp` −0x8000、`base_dx` −1（int16 的兩端與有號延伸）；8 格依序是已裝備的 0x00（武器）、已裝備的 0x7B（防具）、未裝備的 0x7F、空格（旗標 0x80、編號 0xFF）、已裝備的 0x57（類型 0x14）、已裝備的 0x5E（類型 0x20）、旗標 0xC0 的 0x7F、已裝備的 0x86（最後一格）。
  - 單位 2：沒有任何一格已裝備（旗標 0 與 0x80），合計只有基值加預覽道具。
  - 單位 3：`base_ap` −0x8000、`base_dx` 0x7FFF；8 格全是已裝備的武器（0x00、0x01、0x14、0x20、0x4A、0x4F、0x57、0x3E），預覽武器時全部不加、預覽防具時全部加。
  - 單位 4：8 格全是已裝備而類型大於 0x14 的道具（0x7B、0x7F、0x86、0xB3、0xB9、0xBA、0x5E、0x58）。
  - 單位 5：旗標的其他位元不影響 `TEST 0x40`（0x2F04D）：0xBF、0x01、0x3F 不算已裝備，0xFF、0x41、0x7F、0xC0 算。
  - 已裝備的格都放表內的編號；空格的 0xFF 只被 fd2_get_item_effect_entry 換算成位址，不會被讀。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH20 的戰場起點。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x53A45，0x2EFE9 讀出後當陣列基底）。函式除了輸出區塊不寫任何資料；結束時 EAX 只是最後寫出的閃避合計（0x2F0A4），已在輸出區塊 +0xC 比對，所以不另比回傳值。

每章 21 × 215 = 4515 次執行。

```emu
function fd2_compute_equipped_stats_with_item_preview
returns void
snapshots 2,20
arg 0-20
arg 0-0xD6
arg buf
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch data_fd2_battle_item_effect_table+0x1=9cff3412ff7f0080      # item 0x00: ap -100, ht 0x1234, dp 0x7FFF, ev -0x8000
patch data_fd2_battle_item_effect_table+0xb0e=0101ffff01800203    # item 0x7B: ap 0x0101, ht -1, dp -0x7FFF, ev 0x0302
patch *data_fd2_battle_runtime_char_array_ptr+0x5a=4000407b007f80ff4057405ec07f4086   # unit 1: inventory
patch *data_fd2_battle_runtime_char_array_ptr+0x87=ff7f0080       # unit 1: base_ap 0x7FFF, base_dp -0x8000
patch *data_fd2_battle_runtime_char_array_ptr+0x8e=ffff           # unit 1: base_dx -1
patch *data_fd2_battle_runtime_char_array_ptr+0xaa=0000007b0057007f80ff80ff005e0086   # unit 2: nothing equipped
patch *data_fd2_battle_runtime_char_array_ptr+0xfa=4000400140144020404a404f4057403e   # unit 3: eight equipped weapons
patch *data_fd2_battle_runtime_char_array_ptr+0x127=0080          # unit 3: base_ap -0x8000
patch *data_fd2_battle_runtime_char_array_ptr+0x12e=ff7f          # unit 3: base_dx 0x7FFF
patch *data_fd2_battle_runtime_char_array_ptr+0x14a=407b407f408640b340b940ba405e4058   # unit 4: eight equipped items of types above 0x14
patch *data_fd2_battle_runtime_char_array_ptr+0x19a=bf00bf7bff7b41007f7f01573fb3c000   # unit 5: other flag bits
```
