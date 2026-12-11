# fd2_score_item_candidate

判斷者：agent

## 輸入

- 第 1 個參數（道具編號）：0～0xD6，道具表的全部 215 筆。函式以 fd2_get_item_effect_entry 取該筆的 `use_effect` 與 `use_param`（0x15897-0x158A3），依 `use_effect` 分成 5／0xD（回復迴圈，0x158A7、0x158AC）、0x14／0x15／0x18（法術傷害迴圈，0x15929-0x15933）與其他（回傳 0）三種走法；表中 5 有 5 筆、0xD 有 4 筆、0x14 有 3 筆、0x15 有 4 筆、0x18 有 1 筆（0x4F，使用參數 3），其餘 198 筆走「不計分」。法術傷害道具的使用參數是法術編號 0、1、2、6、7（傷害 50、120、250、220、450），0x18 的 0x4F 以使用參數 3 本身當門檻（0x15941-0x15946），所以每個編號都取。表外的編號不取：fd2_get_item_effect_entry 會讀到表外的相鄰資料，遊戲的呼叫者 fd2_ai_score_item_use 只傳背包中的道具編號。
- 第 2 個參數（目標數）：0～21。兩段迴圈都以有號比較當上限（0x158E1、0x15955），0 是迴圈 0 次的邊界；分數是逐目標累加，所以目標陣列固定成單位 0～20 依序排列，目標數 n 取前 n 個，每個單位的貢獻都能從相鄰兩個 n 的差看出來。
- 第 3 個參數（目標編號陣列）：測試提供的緩衝區 `buf2`，每次執行前寫入 0x00～0x14。函式只讀不寫（0x158EF、0x1595F）。
- 單位資料（`data_fd2_battle_runtime_char_array_ptr` 所指的堆積區塊）：函式只讀每個目標的 `hp_current`（0x15905、0x15973）、`hp_max`（0x15909）與 `ai_class` 的 0x80（0x158D1）。戰場起點的單位都是滿 HP，所以每次執行前以 `patch` 改寫單位 0～20 的這三個欄位，讓每個分支的兩側與邊界值都有目標；每個單位的 HP 同時落在回復與傷害兩種門檻上：
  - 回復迴圈的 hp_max/3（有號 `IDIV`，0x1591B）與 hp_max/2（有號 `SAR`，0x158C2），比較是 `JG`（0x15920、0x158C6），等於門檻算「不大於」：50/150、220/660、450/1350、3/9 正好等於 1/3（8 分），51/150、221/660、451/1350 在 1/3 之上（3 分），120/240、250/500、4/9 正好等於 1/2（3 分），121/240、251/500 在 1/2 之上（0 分）；91 配 30 與 46（奇數的向零取整）；0xFFFF 配 21845／21846／32767／32768／65535（超過 0x7FFF 的值仍當正數，兩個門檻的兩側）；1 配 0 與 1（兩個門檻都是 0）。
  - 法術傷害迴圈的門檻 ≥ hp_current（有號 `JGE`，0x1597A）：上面的 hp_current 中 50／51、120／121、220／221、250／251、450／451、3／4 是五個法術傷害與 0x4F 門檻 3 的「等於」與「大一」，另有 0、0xFFFF 等極端值。
  - `ai_class` 的 0x80（×3，0x158D5-0x158DC）：0x80、0xFF 與 0（不成立），另有 0x7F（其他位元全滿但 0x80 不成立）；121/240 帶 0x80 讓 0 分的 ×3 也被執行。
- 亂數：函式與它呼叫的函式都不抽亂數，不設種子。
- 起始快照：CH02 與 CH26 的戰場起點（兩章都至少 21 個單位）。改寫的欄位以外函式不讀單位資料；道具表與法術表是唯讀表，用快照的值。
- 堆積擁有者與指標欄位：`data_fd2_battle_runtime_char_array_ptr`（0x53A45，0x158FD、0x1596D 讀出後當陣列基底）。函式不寫任何遊戲資料，回傳值 EAX 由呼叫者 fd2_ai_score_item_use 整個當有號整數比較（0x15806），所以比 32 位元。

每章 215 × 22 = 4730 次執行。

```emu
function fd2_score_item_candidate
returns value
snapshots 2,26
arg 0-0xd6
arg 0-21
arg buf
owner data_fd2_battle_runtime_char_array_ptr
pointer data_fd2_battle_runtime_char_array_ptr+0
patch buf2+0=000102030405060708090a0b0c0d0e0f1011121314   # target array: units 0..20 in order
patch *data_fd2_battle_runtime_char_array_ptr+0x40=32009600   # unit 0: hp_current 50, hp_max 150
patch *data_fd2_battle_runtime_char_array_ptr+0x34=00   # unit 0: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x90=33009600   # unit 1: hp_current 51, hp_max 150
patch *data_fd2_battle_runtime_char_array_ptr+0x84=80   # unit 1: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0xe0=7800f000   # unit 2: hp_current 120, hp_max 240
patch *data_fd2_battle_runtime_char_array_ptr+0xd4=00   # unit 2: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x130=7900f000   # unit 3: hp_current 121, hp_max 240
patch *data_fd2_battle_runtime_char_array_ptr+0x124=80   # unit 3: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x180=dc009402   # unit 4: hp_current 220, hp_max 660
patch *data_fd2_battle_runtime_char_array_ptr+0x174=80   # unit 4: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x1d0=dd009402   # unit 5: hp_current 221, hp_max 660
patch *data_fd2_battle_runtime_char_array_ptr+0x1c4=7f   # unit 5: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x220=fa00f401   # unit 6: hp_current 250, hp_max 500
patch *data_fd2_battle_runtime_char_array_ptr+0x214=00   # unit 6: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x270=fb00f401   # unit 7: hp_current 251, hp_max 500
patch *data_fd2_battle_runtime_char_array_ptr+0x264=00   # unit 7: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x2c0=c2014605   # unit 8: hp_current 450, hp_max 1350
patch *data_fd2_battle_runtime_char_array_ptr+0x2b4=00   # unit 8: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x310=c3014605   # unit 9: hp_current 451, hp_max 1350
patch *data_fd2_battle_runtime_char_array_ptr+0x304=ff   # unit 9: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x360=03000900   # unit 10: hp_current 3, hp_max 9
patch *data_fd2_battle_runtime_char_array_ptr+0x354=00   # unit 10: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x3b0=04000900   # unit 11: hp_current 4, hp_max 9
patch *data_fd2_battle_runtime_char_array_ptr+0x3a4=80   # unit 11: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x400=5555ffff   # unit 12: hp_current 21845, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x3f4=80   # unit 12: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x450=5655ffff   # unit 13: hp_current 21846, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x444=00   # unit 13: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x4a0=ff7fffff   # unit 14: hp_current 32767, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x494=00   # unit 14: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x4f0=0080ffff   # unit 15: hp_current 32768, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x4e4=80   # unit 15: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x540=ffffffff   # unit 16: hp_current 65535, hp_max 65535
patch *data_fd2_battle_runtime_char_array_ptr+0x534=00   # unit 16: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x590=00000100   # unit 17: hp_current 0, hp_max 1
patch *data_fd2_battle_runtime_char_array_ptr+0x584=80   # unit 17: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x5e0=01000100   # unit 18: hp_current 1, hp_max 1
patch *data_fd2_battle_runtime_char_array_ptr+0x5d4=00   # unit 18: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x630=1e005b00   # unit 19: hp_current 30, hp_max 91
patch *data_fd2_battle_runtime_char_array_ptr+0x624=00   # unit 19: ai_class
patch *data_fd2_battle_runtime_char_array_ptr+0x680=2e005b00   # unit 20: hp_current 46, hp_max 91
patch *data_fd2_battle_runtime_char_array_ptr+0x674=80   # unit 20: ai_class
```
