# 現行關卡每一項的實際耗時

Type: task
Status: resolved
Blocked by: (none)

## Question

照現行 `rebuild_info/verification.md`「改動 src/ 後的驗證關卡」第三級，加上第 3 階段每個函式額外要跑的檢查（實作票 35、36 的 Comments：`rollcall.py`、`ghidra_align.py --only`、`english_check.py`、`proper_noun_occurrences.py`），處理一個函式時每一項各要多少牆鐘時間？其中哪些是固定成本（與改了哪個函式無關），哪些會隨函式變動（例如 `cases.py select --run` 選中的案例數與長度）？

要量的項目：
- 建置（`build_fd2.py`，含組語逐條比對）、`hash_check.py`、`eqcheck.py`；
- `build_test.py`、`build_replay.py`、`run_all.py`；
- `cases.py select <函式> --run`：取幾個在不同位置的函式（戰場、城鎮、標題、只在某章走到的），記下選中的案例、長度與每邊的耗時；
- `emu.py snap`／`run`、`timing.py snap`／`count`、`func_io.py snap`／`run`；
- 需要 Ghidra 的四支檢查；
- 合併前重跑的部分。

產出：每一項的耗時表、原版與重建版兩邊各自的耗時（供原版結果快取估算節省量），以及「一個一般函式」與「一個計算類或時序敏感函式」走完全部關卡的總時間。數字只用來做決定，不寫進知識庫。

## Comments

- 開圖時的初步量測（2026-11-06，主線 30e8037b，依序單獨執行、沒有其他負載；只是證據，這張票仍要補齊其餘項目）：建置 `build_fd2.py` 29 秒；`hash_check.py` 不到 1 秒；`eqcheck.py` 1 秒；`build_test.py` 32 秒；`build_replay.py` 29 秒；`run_all.py` 38 秒（5 個場景）；`cases.py select fd2_calc_magic_damage --run` 205 秒（選出 ch01_macro_2，2047 鍵，兩邊都跑）；`emu.py snap` 1476 秒（30 章兩邊）；`timing.py snap` 2710 秒（30 章兩邊、兩種狀態共 60 張）。兩種快照占了絕大部分，而它們在 EXE 一換就要重拍重建版那一半。

## Answer

量測環境：2026-11-07，主線 30e8037b（src/ 未改動），8 核，35 項依序單獨執行、沒有其他負載；各工具用預設的同時執行數。原始紀錄與每項完整輸出在量測當時的 scratchpad，不進 repo。結束碼 1 的項目都是預期中的「目前狀態不符」，不影響耗時：`ghidra_align`、`english_check` 是 Ghidra 與 src/ 尚未對齊；`timing.py count` 是四份規格涵蓋的手寫組語函式在重建版仍是可攜 C。

### 每一項的耗時（秒）

| 項目 | 耗時 | 性質 |
| --- | --- | --- |
| `build_fd2.py`（含組語逐條比對） | 27 | 固定 |
| `hash_check.py`、`eqcheck.py` | 各 0.1 | 固定 |
| `rollcall.py` | 32 | 固定（整個程式） |
| `ghidra_align.py --only <1 個函式>`／完整 | 3.6／14.5 | 幾乎固定 |
| `english_check.py` | 6.4 | 固定（整個程式） |
| `proper_noun_occurrences.py` | 35 | 固定（整個程式） |
| `build_test.py` | 30 | 固定（整套） |
| `build_replay.py` | 31 | 固定（又一次完整建置） |
| `run_all.py`（5 個場景） | 40 | 固定（整套） |
| `timing.py loops <函式>` | 3.6 | 可忽略 |

整局差分 `cases.py select <函式> --run`（含它自己開頭的一次建置約 27 秒；兩邊同時跑，總時間由較慢一邊加解碼與比對決定）：

| 函式（位置） | 選中案例（tick） | 總計 | 原版 | 重建版 |
| --- | --- | --- | --- | --- |
| `fd2_calc_magic_damage`（戰場） | ch01_macro_2（24291） | 207 | 167 | 133 |
| `fd2_animate_shop_transaction_feedback`（城鎮選單） | ch04_town_menu（11321） | 131 | 91 | 96 |
| `fd2_title_attract_and_main_menu`（標題） | ch13_town（1306） | 50 | 18 | 15 |
| `fd2_revive_member_select_loop`（只在 CH07） | ch07_town_menu（11656） | 130 | 91 | 95 |

每邊執行時間約與案例 tick 數成正比（戰場約 5.5～7 ms／tick，城鎮選單約 8 ms／tick）。

快照（`--sides` 分開拍；重建版與 C 版的時間含自己開頭的一次建置）：

| 快照 | 原版 | 重建版 |
| --- | --- | --- |
| `emu.py snap` 30 章 | 774 | 781 |
| `emu.py snap --chapters 2` | － | 61 |
| `timing.py snap` 30 章 × 2 狀態 | 1380 | 1390 |
| `timing.py snap --chapters 1` | － | 88 |
| `func_io.py snap --chapters 2`（orig／c） | 64 | 88（c） |

規格驅動的執行（耗時取決於規格的工作量：執行次數 × 每次的指令數，不取決於章數）：

| 項目 | 耗時 | 工作量 |
| --- | --- | --- |
| `emu.py run fd2_calc_magic_damage` | 135 | 48384 次 × 約 100～250 步 |
| `emu.py run fd2_calculate_combat_hit_outcome` | 222 | 28224 次 × 約 400～530 步 |
| `emu.py run fd2_ai_score_physical_attack` | 248 | 63 次，最多 約 137 萬步 |
| `timing.py count` ani_decode／save_compute_checksum／apply_palette_remap_run／composite_battle_frame | 395／41／28／349 | |
| `func_io.py run` ani_decode／save_compute_checksum／apply_palette_remap_run／battle_frame_blits | 398／42／4／12 | |

`emu.py run` 只印總時間，沒有分邊；兩邊每次的步數相近（輸出的 steps 範圍），推論各占約一半，未分開量。

### 走完現行關卡的總時間

- **合併前重跑**：執行規格把它定成「接上主線最新進度後重跑關卡」，指令與上面相同，成本等於再走一次同一函式的關卡（不含靜態 review）。
- **一般函式**（第三級 1～6 項；不含寫紀錄的人工時間）：建置 27 ＋ 四支 Ghidra 檢查 77 ＋ 自我回歸 101 ＋ 整局差分 50～207 ≈ **255～412 秒（4～7 分鐘）**，合併前再一次。其中與函式無關的固定成本約 205 秒；隨函式變動的只有整局差分。
- **計算類函式**：照現行文件「建置換了 EXE 就重拍」，兩邊 30 章重拍 1555 ＋ 模擬 135～248 → 約 **36～37 分鐘**。只重拍重建版、只拍規格用到的章（61 秒），同一函式約 **7～12 分鐘**。
- **手寫組語或時序敏感函式**：時序快照兩邊 30 章 2770 ＋ 計數 28～395 ＋ 輸入輸出快照 152 ＋ 輸入輸出差分 4～398 → 最多約 **69 分鐘**。只重拍重建版且只拍用到的章時，規格只用 1 章時約 **9～23 分鐘**；用到 30 章的規格（composite_battle_frame、apply_palette_remap_run）重建版那一邊仍要 1390 秒。

### 量測中看到、交給後續票的事實

- **快照占絕大部分**：30 章兩邊的 `emu` 快照與 `timing` 快照合計約 72 分鐘，其中原版各占一半、每次都相同 → [原版結果只產生一次](04-original-result-cache.md)。
- **重複建置**：`cases.py --run`、`emu.py snap`、`timing.py snap`（重建版）、`func_io.py snap`（c）各自從 src/ 再建置一次，`build_replay.py` 也是一次完整建置；一個函式走完關卡最多建置 5～6 次，每次約 27 秒。
- **整局差分的涵蓋名單不完整**：`tests/wgd/coverage/` 只有 CH01 的 4 個戰場案例與城鎮案例有名單，CH02～CH30 的 87 個戰場案例沒有，`cases.py select` 不會考慮它們；只在這些章的戰場走到的函式會落到「沒有任何案例進入」。補名單要跑一次 `cases.py run --all --cov`，與票 34 的完整案例集合併處理（見地圖「Not yet specified」）。
- **Ghidra 記憶體**：Ghidra script 連續執行時 javaw 會長大；第一次量測在約 3 GB 時中止並重開 Ghidra，之後完整跑完，期間最高約 2.6 GB。Java、Windows、Ghidra 的紀錄都沒有記憶體不足，那次 Ghidra 是正常關閉；成長的原因見 [Ghidra 連續執行時的記憶體成長](09-ghidra-memory-growth.md)。長時間批次執行需要考慮 → 交 [差分的執行粒度與重建版快照的重拍時機](06-per-function-vs-batch.md)。
