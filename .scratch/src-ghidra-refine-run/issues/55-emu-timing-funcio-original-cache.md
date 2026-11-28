# 55: 模擬類工具的原版快照與輸出快取

Status: ready-for-agent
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

- [ ] 三個工具的 `snap` 原版那一邊改從共用快取取得，缺少或過期時才拍並存入；三個工具共用同一組原版快照
- [ ] `emu.py run`、`timing.py count`、`func_io.py run` 的原版輸出從快取取得；「兩邊都跑」與「原版取快取」的結果，在 `tests/emu/`、`tests/timing/`、`tests/func_io/` 現有的每份規格上都相同
- [ ] `timing` 的保存結果在函式名稱改變後仍有效、讀出時顯示新名稱；測試以改過名稱的命名來源驗證，不實際改 Ghidra
- [ ] 快照、工作檔、Ghidra script 或 Ghidra 版本任一項改變，對應的原版輸出都失效；有測試
- [ ] `tests/emu/`、`tests/timing/`、`tests/func_io/` 現有的 13 份規格全部量過「原版取快取」後的牆鐘並記在 Comments
- [ ] `tools/emu/_index.md`、`tools/timing/_index.md`、`tools/func_io/_index.md` 寫明快取的內容、保存鍵與失效處理

依據：[spec](../spec.md)。

## Comments

- 來自[第 49 張](49-shared-cache.md)：共用快取的結果放在 `<快取>/<namespace>/<key>/<指紋編號>/`，同一個 key 在不同指紋下的結果並存、不會互相覆蓋（不同 worktree 的工具版本不同時各用各的）。`tools/shared_cache/` 只清理主線建置；這張票的 namespace 底下，輸入或工具版本改變後留下的舊指紋結果什麼時候刪，要在這張票決定並實作。
