# 22: Ghidra 對齊比對：型別與全域

Status: resolved
Blocked by: (none)

## What to build

機械比對 src/ 的 struct、enum、常數、全域與 Ghidra（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 3、5 節）。

## Acceptance criteria

- [x] src/ 用到的每個 struct／enum 在 Ghidra 有同名同欄位型別；「大小 N 的 enum X」對應「N byte 整數加 enum X 註解」
- [x] 能處理現在的四個 header，也能處理拆分後的子系統 header 與 Ghidra 子系統 category
- [x] 以現況跑一次，列出差異當基準
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 21 張交接：函式層級的比對在 `tools/ghidra_align/`，型別與全域的比對加在同一個資料夾、同一份報告。可沿用的部分：`AlignFacts.java` 的型別描述（typedef 留成 `td:<名>=`、`uchar`／`schar` 歸為整數、enum 帶名稱與大小）、`ghidra_align.py` 的 src/ typedef 展開與 `/* enum X */` 對應規則（`type_matches`）；這些規則與測試寫在 `tools/ghidra_align/_index.md`。
- 完成：加在 `tools/ghidra_align/`，與函式層級同一份報告（`report.tsv` 改為 `scope name where kind detail`）。`AlignFacts.java` 另外列出程式的 struct、union、enum、typedef、function definition（不含 `/_le`）、已定義欄位、enum 值與每個 `data_fd2_` 標籤處的資料狀態；`ghidra_align.py` 解析 src/ 最上層的型別（pack(1) 版面）、declarator、常數運算式、`#define` 與全域，比對同名型別的 category（`/fd2/<定義檔名主幹>`，現在的 `types.h` 對 `/fd2/types`，拆分後的子系統 header 對 `/fd2/<子系統>`）、大小、欄位名與型別（「大小 N 的 enum X」對應「N byte 整數加 `/* enum X */`」，經過指標、陣列與函式指標）、enum 成員與值、`/fd2` 下 Ghidra 獨有的型別、未定義的 enum 註解、應改為 enum 常數的整數 `#define`（ADR 0002）、全域的有無、重複、資料狀態與型別。`--only` 只比函式。測試 130 項全過（含以 Ghidra 快照、獨立 src/ 掃描、`globals.h` 位址註解、`types.h` 位移註解交叉比對，以及 header 拆分的模擬）；兩軸 code review 意見已處理（測試不硬編碼 struct 大小與位移、文件與程式一致、同名 enum 常數報 `src-ambiguous`）。執行後重新匯出 Ghidra 快照與 HEAD 相同，Ghidra 與 src/ 未改動。
- 基準（現況執行一次；函式層級筆數與第 21 張相同）：src/ 型別 7 個、Ghidra 型別（`/_le` 以外）24 個、src/ `data_fd2_` 全域 388 個、Ghidra `data_fd2_` 標籤 561 個，有差異的名稱 395 個。

  | kind | 筆數 | 名稱數 |
  | --- | ---: | ---: |
  | `type-missing` | 4 | 4 |
  | `type-category` | 3 | 3 |
  | `field-name` | 31 | 2 |
  | `field-type` | 1 | 1 |
  | `define-int` | 46 | 46 |
  | `global-no-src` | 172 | 172 |
  | `global-undefined` | 18 | 18 |
  | `global-mid-data` | 3 | 3 |
  | `global-type` | 149 | 149 |

  `type-missing` 是 `item_effect`、`enemy_data`、`character_base`、`character_growth`（Ghidra 以 `item_entry` 等舊名存在）；`type-category` 是 Ghidra 放在 `/` 的 `runtime_char`、`spell_effect`、`glyph_blit_state`；`field-name` 是這兩個 struct 的匈牙利式欄位名，`field-type` 是 `runtime_char.inventory_slots`（Ghidra 為 `inventory_slot[8]`，src/ 為 `uint8[16]`）。`define-int` 全部在 `consts.h`。`global-type` 多數是 Ghidra 的 `undefinedN`（111 筆）、`string` 對 `char[N]`（13 筆）、未套型別的函式指標表與 src/ 以 `uint8[]` 表示的 struct 表；`global-mid-data` 中 `data_fd2_battle_damage_number_format_buffer` 在 src/ 是 5 byte、Ghidra 是 8 byte，`data_fd2_battle_miss_indicator_sprite_ids` 落在它中段。
- 交接寫進第 26、29、32 張。
