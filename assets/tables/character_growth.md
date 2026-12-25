# data_fd2_battle_character_growth_table

`.object3 @ 0x620A1`，68 筆，每筆 11 bytes，共 748 bytes，是每個形態升級與轉職時的能力成長。型別是 `character_growth[68]`，
struct 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。緊接在表後的 0x6238D 是
`data_fd2_chapter_town_metadata_table`，中間沒有填充。與檔案 offset 的換算見 [`_index.md`](_index.md)。

各形態的數值見 [`assets/characters.md`](../characters.md)。

## 欄位

前 10 bytes 是五項能力的成長範圍，每項是一個 2 bytes 的 `stat_growth_range`：

| offset | size | 欄位 | 內容 |
|---|---|---|---|
| +0 | 2 | `ap` | AP 的成長範圍 |
| +2 | 2 | `dp` | DP 的成長範圍 |
| +4 | 2 | `dx` | DX 的成長範圍 |
| +6 | 2 | `hp` | HP 上限的成長範圍 |
| +8 | 2 | `mp` | MP 上限的成長範圍 |
| +10 | 1 | `spell_learning_idx` | [`spell_learning.md`](spell_learning.md) 那張表的索引；0xFF（`SPELL_LEARNING_IDX_NONE`）表示升級時不學法術 |

`stat_growth_range` 的兩個欄位都是無號 byte：

| offset | 欄位 | 內容 |
|---|---|---|
| +0 | `min` | 一次成長的最小值 |
| +1 | `max` | 成長的上界，不含這個值，所以最大成長是 `max − 1`；與 `min` 相等時，成長固定是 `min` |

以第 0 筆（索爾）為例，內容是 `06 08 04 06 02 03 08 0C 00 00 FF`：

| 能力 | `min`、`max` | 一次成長 |
|---|---|---|
| AP | 6、8 | 6～7 |
| DP | 4、6 | 4～5 |
| DX | 2、3 | 固定 2 |
| HP 上限 | 8、12 | 8～11 |
| MP 上限 | 0、0 | 固定 0 |

最後的 0xFF 表示索爾轉職前升級不會學到法術。

## 索引

索引是形態編號，也就是 `runtime_char` 的 `form_id`：

- 0x00～0x1F 是 32 名角色加入時的形態，與角色編號相同。
- 0x20～0x31 是形態 0x00～0x11 的一般轉職，編號加 0x20。
- 0x32～0x43 是形態 0x00～0x11 持有專屬道具時的轉職，編號加 0x32。例外是 0x34：鐵諾沒有專屬道具，這一筆是悠妮
  持有精靈契印時轉職的召喚師。

轉職選單排除蘭斯洛特，所以他對應的 0x27 與 0x39 用不到。0x42 與 0x43 對應凱拉斯與米亞斯多德，這兩人沒有專屬道具。
轉職的條件與結果見 [`class_promotion.md`](class_promotion.md)。

## 讀取端

所有讀取都經過 `fd2_get_char_growth_entry @ 0x4E4D1`，它以索引乘 11 算出位址，不檢查範圍。呼叫它的有四個函式：

| 函式 | 用途 |
|---|---|
| `fd2_init_runtime_char_for_battle @ 0x10C50` | 角色在戰場上出場時的能力，只用 `min` |
| `fd2_init_runtime_char_from_base_growth @ 0x112A5` | 角色加入隊伍時的能力，只用 `min` |
| `fd2_process_xp_and_level_up_for_char @ 0x1E292` | 升級：五項能力各成長一次，再依 `spell_learning_idx` 學法術 |
| `fd2_execute_class_promotion_with_dialog @ 0x31602` | 轉職：以新形態的那一筆讓五項能力各成長一次，不看 `spell_learning_idx` |

升級與轉職的成長都由 `fd2_roll_stat_gain_and_show_message @ 0x1E529` 決定，讀 `max` 的只有這個函式。出場能力與成長的公式見
[`program_info/battle.md`](../../program_info/battle.md) 的「出場數值 pipeline」與「升級與屬性成長」。

## 「升級必最大成長」修改版執行檔

另有一個讓每次升級都得到最大成長的修改版 `FD2.EXE`，以另一個發行版為底。它把相當於 0x1E548 的那道指令從 `JZ` 改成 `JMP`
（`74` 改成 `EB`），於是跳過亂數，直接把 `max − min` 整個加到 `min` 上，每次成長都等於 `max`。這比原版真正的最大成長
`max − 1` 多 1；`min` 與 `max` 相等的能力不受影響。轉職也用同一個函式，所以同樣受影響。

以索爾為例，劍士升到 40 級後轉職成英雄，再升到 40 級，每次都得到最大成長時，不含裝備的能力是：

| 執行檔 | AP | DP | DX |
|---|---|---|---|
| 原版 | 839 | 559 | 200 |
| 修改版 | 918 | 638 | 279 |

用這個修改版玩出來的數值不能當作原版的數值。
