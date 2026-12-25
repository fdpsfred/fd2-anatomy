# data_fd2_battle_character_base_table

`.object3 @ 0x61DA1`，32 筆，每筆 24 bytes，共 768 bytes，是 32 名角色的種族、職業與初始能力。型別是 `character_base[32]`，
struct 定義在 `src/include/table.h`，資料在 `src/table/btltab3.c`。緊接在表後的 0x620A1 是
`data_fd2_battle_character_growth_table`。與檔案 offset 的換算見 [`_index.md`](_index.md)。

各角色的數值見 [`assets/characters.md`](../characters.md) 的「基礎值」。

## 欄位

| offset | size | 欄位 | 內容 |
|---|---|---|---|
| +0 | 1 | `race_id` | 種族，見 [`assets/races.md`](../races.md) |
| +1 | 1 | `job_id` | 職業，見 [`assets/jobs.md`](../jobs.md) |
| +2 | 1 | `level` | 加入隊伍時的等級 |
| +3 | 2 | `hp` | 1 級時的 HP |
| +5 | 2 | `mp` | 1 級時的 MP |
| +7 | 1 | `move_range` | 移動力，與等級無關 |
| +8 | 4 | `initial_spell_bitmap[4]` | 加入隊伍時已學會的法術，每個位元代表一項法術 |
| +12 | 2 | `equipped_items[2]` | 加入隊伍時裝備的兩件道具，放進道具欄第 0、1 格 |
| +14 | 4 | `carried_items[4]` | 加入隊伍時攜帶但沒有裝備的道具，放進道具欄第 2～5 格；0xFF 表示空格 |
| +18 | 2 | `ap` | 還沒有加上等級成長的 AP，不含裝備 |
| +20 | 2 | `dp` | 還沒有加上等級成長的 DP，不含裝備 |
| +22 | 2 | `dx` | 還沒有加上等級成長的 DX |

攻略本的縮寫依序是 RA（`race_id`）、CL（`job_id`）、LV、HP、MP、MV（`move_range`）、MG（`initial_spell_bitmap`）、
IT（`equipped_items` 與 `carried_items`）、AP、DP、DX。

2 bytes 的能力欄位都是無號 16 位元，低位在前。

`initial_spell_bitmap` 第 n 個 byte 的位元 b（最低位是 0）代表法術 n × 8 + b，所以能表示法術 0x00～0x1F。角色資料中的
法術位元陣列有 5 bytes，加入時第 5 個 byte 清為 0。例如索菲亞的 `00 40 40 00` 是法術 0x0E（回復術）與 0x16（封咒術）。

`equipped_items` 的兩格一律標成已裝備，程式不檢查是不是 0xFF；表中 32 筆的這兩格都有道具。道具欄第 6、7 格在加入時一律是空的。

## 索引與讀取端

索引是角色編號（`char_id`），範圍是 0x00～0x1F。取得一筆的函式是 `fd2_get_char_base_entry @ 0x4E4E8`，它不檢查範圍。呼叫它的有兩個函式：

| 函式 | 用途 | 讀取的欄位 |
|---|---|---|
| `fd2_init_runtime_char_from_base_growth @ 0x112A5` | 角色加入隊伍 | 全部 |
| `fd2_init_runtime_char_for_battle @ 0x10C50` | 出場紀錄中的角色在戰場上出場 | `level`、法術與道具以外的欄位；這三項取自出場紀錄 |

出場紀錄的編號是 0x44 以上時是單位而不是角色，改用 [`enemy_data.md`](enemy_data.md) 的表。

兩個函式都再從 [`character_growth.md`](character_growth.md) 的表取得同一名角色的最小成長，加到能力上。公式見
[`program_info/battle.md`](../../program_info/battle.md) 的「出場數值 pipeline」；哪些角色最後以出場紀錄的等級、道具與法術留在隊伍中，見
[`assets/characters.md`](../characters.md) 的「由出場紀錄決定的角色」。

## 範例

索引 0（索爾）的 24 bytes 是 `01 01 01 2A 00 00 00 04 00 00 00 00 00 84 C0 FF FF FF 00 00 00 00 00 00`：

| 欄位 | 值 |
|---|---|
| `race_id`、`job_id` | 1（人類）、1（劍士） |
| `level` | 1 |
| `hp`、`mp` | 42、0 |
| `move_range` | 4 |
| `initial_spell_bitmap` | 全部是 0，沒有法術 |
| `equipped_items` | 0x00（短劍）、0x84（皮甲） |
| `carried_items` | 0xC0（藥草），其餘三格是空的 |
| `ap`、`dp`、`dx` | 都是 0 |

索爾每級的最小成長是 AP 6、DP 4、DX 2，所以 1 級加入時不含裝備的 AP 是 6、DP 是 4，DX 是 2，HP 是 42。
