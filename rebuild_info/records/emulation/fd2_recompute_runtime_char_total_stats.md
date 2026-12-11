# fd2_recompute_runtime_char_total_stats

判斷者：agent

## 輸入

- 第 1 個參數（名冊的筆索引）：0～31。函式只把它乘 0x50 加到 `data_fd2_shared_menu_party_roster_buffer_ptr`（0x1146A-0x1147E），不檢查範圍；名冊區塊是 0x20 筆（`ROSTER_CHAR_CAPACITY`），0～31 都在區塊內。CH26 的名冊有 30 人：第 0～24 筆用快照的真實資料；第 25～28 筆的背包與基值、第 29 筆的背包每次執行前以 `patch` 改寫；第 30、31 筆是沒有人的筆，快照中是堆積的殘留（道具編號在表外，兩邊的內容也可能不同），所以函式讀的 byte 全部改寫（見下）。
- 道具表（`data_fd2_battle_item_effect_table`）：為了讓四個欄位都有非零、有正有負的值，看得出 `MOVSX` 的有號延伸（0x114BF-0x114D6），並讓合計大到超過 16 位元，每次執行前改寫兩筆的 +1～+8：道具 0x00 成 `ap` 0x7FFF、`ht` −1、`dp` 0x7FFF、`ev` −0x8000；道具 0x7B 成 `ap` −100、`ht` 0x7FFF、`dp` −0x7FFF、`ev` 0x0302。CH26 的真實名冊沒有裝備這兩個道具。
- 名冊資料：函式讀 `base_ap`（0x11480）、`base_dp`（0x11488）、`base_dx`（0x11490），以及 `inventory` 8 格的 `flags`（0x114AD）與 `item_id`（0x114B2），不讀增益狀態。改寫的筆：
  - 第 25 筆：`base_ap`、`base_dp`、`base_dx` 都是 0x7FFF；8 格都是已裝備的道具 0x00。AP、DP 合計是 0x7FFF × 9，寫入時截成 16 位元（0x114E4、0x114EC）；迴避加 8 次 −0x8000 成為負數。
  - 第 26 筆：`base_ap` −0x8000、`base_dp` −1、`base_dx` −0x8000；8 格都是已裝備的道具 0x7B。
  - 第 27 筆：`base_ap` 5、`base_dp` 7、`base_dx` 3；旗標的其他位元不影響 `TEST 0x40`（0x114AD）：8 格依序是 0x40 的 0x00、0xBF 的 0x00、0x00 的 0x7B、0xFF 的 0x7B、0x41 的 0x7B、0x80 的 0x7B、0xC0 的 0x00、0x01 的 0x7B，其中 0x40、0xFF、0x41、0xC0 算已裝備。
  - 第 28 筆：`base_ap` 100、`base_dp` 200、`base_dx` 10；沒有任何一格已裝備（旗標 0、0x80、0x3F、0xBF、0x01）。
  - 第 29 筆：8 格都是已裝備的真實道具（0x00、0x7B、0x57、0x5E、0x86、0x58、0x01、0xB3），基值用快照的值。
  - 第 30 筆：`base_ap` 256、`base_dp` 200、`base_dx` 60；兩格已裝備（0x01、0x81），其餘是空格（旗標 0x80、編號 0xFF）。
  - 第 31 筆：基值都是 0，8 格都是空格。
  - 已裝備的格都放表內的編號；空格的 0xFF 不會被讀。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH26 的戰場起點（名冊人數 30，真實的筆最多）。
- 堆積擁有者與指標欄位：`data_fd2_shared_menu_party_roster_buffer_ptr`（0x11478 讀出後當名冊基底）。函式只寫入該筆的 +0x48～+0x4F（0x114E4、0x114EC、0x114F3、0x114FB）；結束時 EAX 是迴避合計，兩個呼叫者都不讀，不比回傳值。

每章 32 次執行。

```emu
function fd2_recompute_runtime_char_total_stats
returns void
snapshots 26
arg 0-31
owner data_fd2_shared_menu_party_roster_buffer_ptr
pointer data_fd2_shared_menu_party_roster_buffer_ptr+0
patch data_fd2_battle_item_effect_table+0x1=ff7fffffff7f0080      # item 0x00: ap 0x7FFF, ht -1, dp 0x7FFF, ev -0x8000
patch data_fd2_battle_item_effect_table+0xb0e=9cffff7f01800203    # item 0x7B: ap -100, ht 0x7FFF, dp -0x7FFF, ev 0x0302
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x7da=40004000400040004000400040004000   # record 25: eight equipped item 0x00
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x807=ff7fff7f       # record 25: base_ap, base_dp 0x7FFF
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x80e=ff7f           # record 25: base_dx 0x7FFF
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x82a=407b407b407b407b407b407b407b407b   # record 26: eight equipped item 0x7B
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x857=0080ffff       # record 26: base_ap -0x8000, base_dp -1
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x85e=0080           # record 26: base_dx -0x8000
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x87a=4000bf00007bff7b417b807bc000017b   # record 27: other flag bits
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x8a7=05000700       # record 27: base_ap 5, base_dp 7
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x8ae=0300           # record 27: base_dx 3
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x8ca=00008000807b80ff3f00bf7b01000000   # record 28: nothing equipped
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x8f7=6400c800       # record 28: base_ap 100, base_dp 200
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x8fe=0a00           # record 28: base_dx 10
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x91a=4000407b4057405e40864058400140b3   # record 29: eight equipped real items
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x96a=4001408180ff80ff80ff80ff80ff80ff   # record 30: two equipped, six empty
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x997=0001c800       # record 30: base_ap 256, base_dp 200
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x99e=3c00           # record 30: base_dx 60
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x9ba=80ff80ff80ff80ff80ff80ff80ff80ff   # record 31: eight empty slots
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x9e7=00000000       # record 31: base_ap, base_dp 0
patch *data_fd2_shared_menu_party_roster_buffer_ptr+0x9ee=0000           # record 31: base_dx 0
```
