# fd2_init_runtime_char_from_base_growth

判斷者：agent

## 輸入

- 第 1 個參數（角色編號）：0～31，角色表的全部 32 筆。函式以它呼叫 fd2_get_char_base_entry 與 fd2_get_char_growth_entry（0x112CE-0x112E2），兩者都不檢查範圍；角色表只有 32 筆，0x20 以上會讀到表外的相鄰資料，兩邊的配置不同，不取。成長表有 68 筆，0～31 都在表內。
- 角色表與成長表（`data_fd2_battle_character_base_table`、`data_fd2_battle_character_growth_table`）：用快照中的真實內容，只改兩筆的等級。真實的等級在 1～0x19 之間，HP、MP 乘的是等級 − 1（0x112FA-0x11319），AP、DP、DX 乘等級（0x113DD、0x113F5、0x11417），結果都只留低 16 位元（0x113E8、0x11400、0x11422、0x1142A-0x1143A）；真實資料沒有等級 0，也沒有讓乘積超過 16 位元的等級。所以把第 0x1E 筆的等級改成 0（等級 − 1 是 −1，HP、MP 是基值減去成長值，以有號 32 位元算後截成 16 位元）、第 0x1F 筆的等級改成 0xFF（`MOVZX` 零延伸成 255，不是 −1）。其餘 30 筆是遊戲中真的會出現的值。
- 初始裝備（base +0x0C、+0x0D）：32 筆都是表內的道具（第 0 格 0x00～0x48，第 1 格 0x80～0xC0）。函式不檢查 0xFF（0x1134D-0x1135E），fd2_recompute_runtime_char_total_stats 以已裝備的格查道具表，0xFF 會讀到表外，兩邊的配置不同；真實資料沒有這種情形，不另外造。攜帶的 4 格（base +0x0E～+0x11）在真實資料中有 0xFF 與表內的道具兩種（第 0 筆是 0xC0、0xFF、0xFF、0xFF，第 0x0B 筆是 0xD1 後三格 0xFF，其餘四格都是 0xFF），0x11383 的比較兩種結果都走到。
- 名冊（`data_fd2_shared_menu_party_roster_buffer_ptr` 所指的區塊）與名冊人數（`data_fd2_shared_menu_party_member_count`）：用快照的值。新的一筆寫在第「人數」筆（0x112B6-0x112CC），函式不檢查容量；CH02 與 CH26 的人數都小於容量 0x20。函式不寫的 byte（+0x00～+0x04、+0x17、+0x19、+0x28～+0x30、+0x32～+0x36、+0x3D）不在寫入紀錄中；+0x48～+0x4F 由 fd2_recompute_runtime_char_total_stats 寫入。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH26 的戰場起點，名冊人數不同，新的一筆寫在不同的位置。
- 堆積擁有者與指標欄位：`data_fd2_shared_menu_party_roster_buffer_ptr`（0x112C6 讀出當名冊基底，新的一筆寫在它所指的區塊）。這個全域本身是指標欄位（兩邊的堆積位址不同），它所指的區塊中沒有指標欄位。
- 回傳值：沒有（0x1144C 之後落入共用結尾，EAX 是 fd2_recompute_runtime_char_total_stats 留下的值，呼叫者不讀），不比。結果是名冊新的一筆與 `data_fd2_shared_menu_party_member_count` 的遞增（0x1144C），由遊戲資料寫入的比對涵蓋。

每章 32 次執行。

```emu
function fd2_init_runtime_char_from_base_growth
returns void
snapshots 2,26
arg 0-31
owner data_fd2_shared_menu_party_roster_buffer_ptr
pointer data_fd2_shared_menu_party_roster_buffer_ptr+0
patch data_fd2_battle_character_base_table+0x2d2=00   # entry 0x1E: level 0
patch data_fd2_battle_character_base_table+0x2ea=ff   # entry 0x1F: level 255
```
