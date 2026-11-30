# 55: 模擬類工具的原版快照與輸出快取

Status: resolved
Blocked by: 49

## What to build

`emu`、`timing`、`func_io` 三個工具的原版那一邊只產生一次並存進共用快取（實作票 49），之後每次只跑重建版（或 C 版）那一邊。依據 [測試策略票 04](../../phase3-test-efficiency/issues/04-original-result-cache.md)「emu／timing／func_io 的原版快照與原版輸出」。

- **原版快照**：三個工具的原版快照都只依賴原版 EXE、戰場起點存檔與讀檔按鍵序列，與重建版無關。30 章 × 「待命」與「顯示移動範圍」共 60 張，`emu` 的快照與 `timing` 的待命快照是同一個檢查點，三個工具共用同一組。重拍不會逐 byte 相同（BIOS tick、堆疊、畫面緩衝、動畫計數不同），遊戲狀態相同，所以保存的是固定的一份；重新產生時得到的是等效但不同的一份，之後就用新的那份。快照仍要先過各工具現有的狀態檢查才存入。
- **原版輸出**：在同一份快照上，`emu`（`EmuRun.java`）與 `func_io`（`FuncIo.java`）的輸出逐 byte 相同，`timing`（`CallCount.java`）除了牆鐘毫秒欄以外逐字相同。輸出完全由「快照 RAM ＋ 工作檔 ＋ Ghidra script」決定，以這三者的指紋當保存鍵。
- **`timing` 以位址保存**：`timing` 的工作檔帶有原版每個函式的 Ghidra 名稱（`fn 位址 名稱`），第 3 階段在 Ghidra 改名會讓保存的結果失效。保存時只用位址、讀出時再依目前的 Ghidra 命名，才能跨改名重複使用。`emu` 與 `func_io` 的工作檔本來就只有位址。
- **重建版那一邊不變**：每次照常以改寫後的建置重拍，只拍規格用到的章（各工具已有 `--chapters`）。
- 牆鐘毫秒欄不參與比對，也不列入保存鍵。
- `emu` 與 `timing` 現在各有自己的拍快照程式（`emu.py`、`timing.py` 的 `snap_one`），寫出的欄位不同；共用同一組原版快照前要先統一成一份。
- 保存鍵另外列入 Ghidra 的版本：輸出是在 Ghidra 的模擬器裡算出來的。
- 這張票的驗收要連 Ghidra，約 1.5～2 小時；與正在改 Ghidra 的票（第 60 張的套用）同時進行時，原版輸出只在 Ghidra 沒有未存修改時產生。

## Acceptance criteria

- [x] 三個工具的 `snap` 原版那一邊改從共用快取取得，缺少或過期時才拍並存入；三個工具共用同一組原版快照
- [x] `emu.py run`、`timing.py count`、`func_io.py run` 的原版輸出從快取取得；「兩邊都跑」與「原版取快取」的結果，在 `tests/emu/`、`tests/timing/`、`tests/func_io/` 現有的每份規格上都相同
- [x] `timing` 的保存結果在函式名稱改變後仍有效、讀出時顯示新名稱；測試以改過名稱的命名來源驗證，不實際改 Ghidra
- [x] 快照、工作檔、Ghidra script 或 Ghidra 版本任一項改變，對應的原版輸出都失效；有測試
- [x] `tests/emu/`、`tests/timing/`、`tests/func_io/` 現有的 13 份規格全部量過「原版取快取」後的牆鐘並記在 Comments
- [x] `tools/emu/_index.md`、`tools/timing/_index.md`、`tools/func_io/_index.md` 寫明快取的內容、保存鍵與失效處理

依據：[spec](../spec.md)。

## Comments

- 實作：`tools/emu/battlesnap.py`（三個工具共用的戰場起點快照與原版快照的共用快取，namespace `battle_snap_original`）、`tools/emu/origout.py`（原版模擬輸出的共用快取，namespace `emu_original`、`timing_original`、`funcio_original`）；三個工具的 `run`／`count` 加 `--both`。`timing` 以位址保存：`fn`、`stub`、`track` 的名稱換成種類加位址的記號，`fn` 行在實際執行的工作檔中依位址排列（`write_job` 依名稱排列，改名會改變順序），讀出時換回這次的名稱並依名稱重排 `F`、`S` 行。`func_io` 的案例名稱換成順序、指定全域換成位址記號、輸入檔以內容 sha256 列入指紋。
- 測試（2026-11-30～12-01，主線 f2704e48 加本票改動）：`test_original_cache.py`（12 項）、`test_emu.py`（17 項）、`test_timing.py`（26 項）、`test_func_io.py` 全部通過。
- 驗收：13 份規格以 CLI 各跑三次（預設、預設再一次＝原版取快取、`--both`），報告（`original` 欄以外）與原版輸出（`timing` 去掉牆鐘毫秒欄）三次全部相同。emu、timing 是原版對重建版，func_io 是原版對 C 版；timing 的 `ani_decode`、`composite_battle_frame` 結束碼 1 是正式建置仍為可攜 C 版的既有不一致（`tools/timing/_index.md` 已記載），與快取無關。牆鐘（秒）：

| 工具 | 規格 | 第一次 | 原版取快取 | 兩邊都跑 |
| --- | --- | --- | --- | --- |
| emu | `fd2_ai_score_physical_attack` | 125.3 | 126.4 | 248.3 |
| emu | `fd2_calc_magic_damage` | 81.9 | 81.0 | 133.5 |
| emu | `fd2_calculate_combat_hit_outcome` | 118.4 | 119.1 | 220.5 |
| timing | `ani_decode`（CH01） | 402.3 | 314.5 | 397.9 |
| timing | `apply_palette_remap_run`（30 章） | 140.6 | 17.7 | 26.7 |
| timing | `composite_battle_frame`（60 張） | 590.5 | 238.2 | 351.4 |
| timing | `save_compute_checksum` | 30.3 | 15.0 | 27.1 |
| timing | `save_crypt_buffer` | 116.7 | 57.9 | 112.1 |
| func_io | `ani_decode` | 320.9 | 317.8 | 407.7 |
| func_io | `apply_palette_remap_run` | 3.4 | 3.3 | 3.9 |
| func_io | `battle_frame_blits` | 7.2 | 7.3 | 11.9 |
| func_io | `save_compute_checksum` | 29.3 | 29.2 | 41.8 |
| func_io | `save_crypt_buffer` | 156.8 | 156.9 | 213.0 |

  「第一次」與「原版取快取」相同的列，原版輸出在先前的測試中已存入。原版 30 章快照第一次拍並存入時，`timing.py snap --sides orig,rebuild --chapters 1-30` 用了 2809 秒（兩邊各 30 章）；之後原版那一半是 0。- 統一快照的連帶影響：`emu` 的重建版那一邊也改跑 `LOAD`、`Esc`、`Enter` 的排程（原本只到 `LOAD`），留下兩種狀態，所以重建版也要通過「顯示移動範圍」的狀態檢查。emu 只用待命那張。
- 審查後的修正（之後以 CH02／CH01～02 的實跑重新確認）：
  - 拍快照的分派集中到 `battlesnap.snap_side`。
  - DOSBox-X 名額檢查抽成 `origcache.check_cap`。
  - `origcache.schedule` 改成接受路徑或已解析的排程，不接受字串，避免和路徑混淆。
  - Ghidra 版本每次查詢，不再整個程序只查一次。
  - 指紋中的 Ghidra script 把 CRLF 視同 LF。
  - func_io 的全域記號改成依第一次出現的順序編號（同一位址的兩個全域各自還原）。
