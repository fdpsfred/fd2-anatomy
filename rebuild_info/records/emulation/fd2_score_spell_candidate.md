# fd2_score_spell_candidate

判斷者：agent

## 輸入

- 第 1 個參數（法術編號）：0～0x23，法術表的全部 36 筆。函式以有號比較把它分成 <0xD、<0x11、<0x14、0x14、0x15、0x16、0x1A、0x1B 與其餘九種走法（0x15BA0、0x15C21、0x15CB0、0x15CC6、0x15CF9、0x15D30、0x15D71、0x15D7E），攻擊法術另以 0xA 為界決定要不要先問 fd2_check_char_is_flying（0x15BE1）；攻擊法術的結果還取決於法術表的 damage（0x15B9A、0x15C12），所以每個編號都取。表外的編號不取：fd2_get_spell_effect_entry 會讀到表外的相鄰資料，兩邊的相鄰資料本來就不同，而遊戲的呼叫者只傳已學會的法術編號。
- 第 2 個參數（目標數）：0～21。各迴圈以有號比較當上限（0x15BD7、0x15C62、0x15CCD、0x15D05、0x15D3C），0 是迴圈 0 次的邊界；分數是逐目標累加，所以目標陣列固定成單位 0～20 依序排列，目標數 n 取前 n 個，每個單位的貢獻都能從相鄰兩個 n 的差看出來。
- 第 3 個參數（目標編號陣列）：測試提供的緩衝區 `buf2`，每次執行前寫入 0x00～0x14。函式只讀不寫（0x15BE8、0x15BF9、0x15C6C、0x15CD7、0x15D0F、0x15D42，以及 fd2_tally_chars_with_zero_at_field）。
- 單位資料（`data_fd2_battle_runtime_char_array_ptr` 所指的堆積區塊）：函式與它呼叫的函式讀每個目標的 `char_id`（0x15BB7）、`hp_current`（0x15C0E、0x15C81）、`hp_max`（0x15C89）、`ai_class` bit 0（0x15C53）、`status_turns`[0..5]（0x15CEB、0x15D22、0x15D55 與 fd2_tally_chars_with_zero_at_field 的欄位位移 0x22～0x26）、`form_id`／`job_id`／`race_id`（fd2_check_char_is_flying）、`spells_known_bitmap`（fd2_build_usable_spell_list）。戰場起點的單位都是滿 HP、沒有狀態，所以每次執行前以 `patch` 改寫單位 0～20，讓每個分支的兩側與邊界值都有目標：
  - 攻擊法術的門檻 hp_current < damage（damage 為 40、50、80、100…）：hp_current 取 29、30、39、40、44、45、49、50、79、80、99、100、999、1000，以及 0、0x5554、0x5555、0x7FFE、0x7FFF、0xFFFF（有號比較 0x15C15 在 16 位元零延伸值上的行為）。
  - `char_id` 為 0 時 ×1.5：單位 9（可打倒，0x18 → 36）與單位 10（打不倒，8 → 12）改成 0；單位 0 維持快照的值。
  - 回復法術的 hp_max/3 與 hp_max/2（有號 `IDIV` 0x15C9C、`SAR` 0x15C39 與 `JLE` 0x15CA4、0x15C3F）：hp_max 90 配 29／30／44／45（門檻兩側），91 配 30（奇數的向零取整），3000 配 999／1000，0xFFFF 配 0x5554／0x5555／0x7FFE／0x7FFF／0xFFFF（超過 0x7FFF 的值仍當正數），1 配 0（兩個門檻都是 0）。
  - `ai_class` bit 0（×2）：0x01、0x81、0x03、0x0B 與其餘單位的快照值。
  - `status_turns`：單位 6、7、8 各有一種增益，單位 3 中毒、4 麻痺、17 兩者都有，單位 5、16 已被封咒。
  - 封咒術要看有沒有學會法術：單位 13 只有第 1 個位元、14 只有最後一個位元、15 全空、16 全滿但已被封咒。
  - 飛行：單位 10 `job_id` 0x13（龍騎士）、11 `race_id` 4（龍人）、12 `race_id` 5（魔族）但 `form_id` 0x1C（達克塞，不算飛行）。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH20 的戰場起點。改寫的欄位以外（單位 0 的 `char_id`、沒被改寫的 `ai_class`、`spells_known_bitmap`、`job_id`、`race_id`）用兩章各自的值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x53A45，0x15C07、0x15C7A、0x15CE5、0x15D1D、0x15D50 讀出後當陣列基底）。函式不寫任何遊戲資料，回傳值 EAX 由呼叫者 fd2_ai_score_offensive_spell 整個當有號整數比較，所以比 32 位元。

每章 36 × 22 = 792 次執行。

```emu
function fd2_score_spell_candidate
returns value
snapshots 2,20
arg 0-0x23
arg 0-21
arg buf
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch buf2+0=000102030405060708090a0b0c0d0e0f1011121314   # target array: units 0..20 in order
patch *data_fd2_battle_runtime_char_array_ptr+0x40=1d005a00   # unit 0: hp_current 29, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x90=1e005a00   # unit 1: hp_current 30, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x84=01   # unit 1: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0xe0=2c005a00   # unit 2: hp_current 44, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0xd4=81   # unit 2: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x130=2d005a00   # unit 3: hp_current 45, hp_max 90
patch *data_fd2_battle_runtime_char_array_ptr+0x124=03   # unit 3: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x115=03   # unit 3: status_turns[3]
patch *data_fd2_battle_runtime_char_array_ptr+0x180=1e005b00   # unit 4: hp_current 30, hp_max 91
patch *data_fd2_battle_runtime_char_array_ptr+0x166=01   # unit 4: status_turns[4]
patch *data_fd2_battle_runtime_char_array_ptr+0x1d0=5455ffff   # unit 5: hp_current 21844, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x1c4=0b   # unit 5: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x1b7=02   # unit 5: status_turns[5]
patch *data_fd2_battle_runtime_char_array_ptr+0x220=ff7fffff   # unit 6: hp_current 32767, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x214=01   # unit 6: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x202=01   # unit 6: status_turns[0]
patch *data_fd2_battle_runtime_char_array_ptr+0x270=fe7fffff   # unit 7: hp_current 32766, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x253=01   # unit 7: status_turns[1]
patch *data_fd2_battle_runtime_char_array_ptr+0x2c0=5555ffff   # unit 8: hp_current 21845, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x2a4=01   # unit 8: status_turns[2]
patch *data_fd2_battle_runtime_char_array_ptr+0x310=27006400   # unit 9: hp_current 39, hp_max 100
patch *data_fd2_battle_runtime_char_array_ptr+0x2d8=00   # unit 9: char_id
patch *data_fd2_battle_runtime_char_array_ptr+0x360=28006400   # unit 10: hp_current 40, hp_max 100
patch *data_fd2_battle_runtime_char_array_ptr+0x328=00   # unit 10: char_id
patch *data_fd2_battle_runtime_char_array_ptr+0x340=13   # unit 10: job_id
patch *data_fd2_battle_runtime_char_array_ptr+0x3b0=3100c800   # unit 11: hp_current 49, hp_max 200
patch *data_fd2_battle_runtime_char_array_ptr+0x38f=04   # unit 11: race_id
patch *data_fd2_battle_runtime_char_array_ptr+0x400=3200c800   # unit 12: hp_current 50, hp_max 200
patch *data_fd2_battle_runtime_char_array_ptr+0x3c7=1c   # unit 12: form_id
patch *data_fd2_battle_runtime_char_array_ptr+0x3df=05   # unit 12: race_id
patch *data_fd2_battle_runtime_char_array_ptr+0x450=4f002c01   # unit 13: hp_current 79, hp_max 300
patch *data_fd2_battle_runtime_char_array_ptr+0x42a=0100000000   # unit 13: spells_known_bitmap
patch *data_fd2_battle_runtime_char_array_ptr+0x437=00   # unit 13: status_turns[5]
patch *data_fd2_battle_runtime_char_array_ptr+0x4a0=50002c01   # unit 14: hp_current 80, hp_max 300
patch *data_fd2_battle_runtime_char_array_ptr+0x47a=0000000080   # unit 14: spells_known_bitmap
patch *data_fd2_battle_runtime_char_array_ptr+0x487=00   # unit 14: status_turns[5]
patch *data_fd2_battle_runtime_char_array_ptr+0x4f0=63002c01   # unit 15: hp_current 99, hp_max 300
patch *data_fd2_battle_runtime_char_array_ptr+0x4ca=0000000000   # unit 15: spells_known_bitmap
patch *data_fd2_battle_runtime_char_array_ptr+0x4d7=00   # unit 15: status_turns[5]
patch *data_fd2_battle_runtime_char_array_ptr+0x540=64002c01   # unit 16: hp_current 100, hp_max 300
patch *data_fd2_battle_runtime_char_array_ptr+0x51a=ffffffffff   # unit 16: spells_known_bitmap
patch *data_fd2_battle_runtime_char_array_ptr+0x527=01   # unit 16: status_turns[5]
patch *data_fd2_battle_runtime_char_array_ptr+0x590=e703b80b   # unit 17: hp_current 999, hp_max 3000
patch *data_fd2_battle_runtime_char_array_ptr+0x575=01   # unit 17: status_turns[3]
patch *data_fd2_battle_runtime_char_array_ptr+0x576=01   # unit 17: status_turns[4]
patch *data_fd2_battle_runtime_char_array_ptr+0x5e0=e803b80b   # unit 18: hp_current 1000, hp_max 3000
patch *data_fd2_battle_runtime_char_array_ptr+0x630=00000100   # unit 19: hp_current 0, hp_max 1
patch *data_fd2_battle_runtime_char_array_ptr+0x624=01   # unit 19: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x680=ffffffff   # unit 20: hp_current 65535, hp_max 65535
```
