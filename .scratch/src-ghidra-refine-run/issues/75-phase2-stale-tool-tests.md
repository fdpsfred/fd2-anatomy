# 75: `test_ghidra_align.py`、`test_data_rollcall.py` 隨第 2 階段過時的測試

Status: ready-for-agent
Blocked by: 60

## What to build

`tools/ghidra_align/test_ghidra_align.py` 有 7 項測試在第 2 階段的單位陸續 commit 後失敗（在 `3319f3d4` 之前的 HEAD 就已失敗，與 enum 求值的修正無關）。它們的前提是當時 src/ 與 Ghidra 的狀態，被第 2 階段改掉了，工具本身沒有已知的錯誤。`ghidra_apply.py` 依賴這個工具，所以測試要回到能檢查真實資料的狀態。每一項先找出前提是哪個 commit 讓它不成立，再改寫成從真實資料即時取樣、不寫死名稱與數量：

1. **`InjectedTypes.test_enum_aligned`、`test_enum_field_size_and_plain_integer`、`test_enum_members`**：`enum_setup` 在 `runtime_char` 的欄位上注入 `/* enum X */` 註明，現在這些欄位已有註明（`src/include/common.h` 第 338 行一帶），注入後變成兩個註明而報 `unparsed:two enum comments`。改成即時找一個還沒有 enum 註明的欄位，或改用自建的 header。
2. **`RealTypeFacts.test_layout_matches_ghidra_where_both_exist`、`test_layout_matches_offset_comments`**：把 `figani_sheet_slot`（`src/include/anim.h` 的 enum，`6be6d8a8` 新增）當成 struct 求版面。查出名稱清單從哪裡來、為什麼把 enum 算進去。
3. **`RealTypeFacts.test_types_match_snapshot`**：`snapshot_types()` 解析 `ghidra_snapshot/data_types.txt` 的某一行時找不到 ` = `。對照 `tools/ghidra_snapshot/` 現在的格式修正解析。
4. **`RealTypeFacts.test_real_report`**：要求字面值欄位（`literal`）多於 40 個，現在只剩 1 個。第 2 階段把欄位改成具名型別後，這個門檻已不是測試的前提；改成由獨立掃描算出應有的集合來比對，而不是固定門檻。

`tools/data_rollcall/test_data_rollcall.py` 在工作目錄的紀錄等於 HEAD 時（`3319f3d4` 之後的 HEAD 加上 `header_identifiers()` 的修正）52 項中 32 項失敗、15 項錯誤，同樣是前提過時，與該修正無關（注入的 `NO_SUCH_NAME_XYZ` 照樣被擋下）：

5. **注入的 `exceptions/test_data_defects.md` 第 23 行例外 `long:M:000128ef:R`**，這個缺陷已由已 commit 的 `exceptions/data_object2_000539a0.md` 例外，於是每個斷言「沒有其他失敗」的測試都多出檢查 7 的失敗。改成即時挑一個還沒被例外的缺陷。
6. **`Labels`、`RecordFormat`、`UnnamedAndReferences` 的 15 個錯誤**：`row_line()` 在真實紀錄中找標籤列時 `StopIteration`（取樣的標籤已被各單位處置、改名或刪除）。改成即時從真實紀錄取一個符合條件的列。
7. 其餘失敗（例如檢查 11 點名 `data_fd2_ui_anim_sprite_sheet_ptr`、`'2' unexpectedly found`、`Items in the first set but not the second`）逐項找原因。注意：這份測試讀工作目錄的 `rebuild_info/records/`，workflow 留下的未 commit 紀錄會讓它失敗；要在紀錄等於 HEAD 時跑（必要時以 `git stash push -u -- rebuild_info/records/data` 暫存、跑完 `pop`），或改成像 `tools/data_design/` 的測試一樣只讀 HEAD。

## Acceptance criteria

- [ ] 1～4 類 7 項與 5～7 的每一項都找到讓前提失效的 commit，改寫後的測試不寫死會隨進度改變的名稱或數量
- [ ] `python tools/ghidra_align/test_ghidra_align.py` 與 `python tools/data_rollcall/test_data_rollcall.py` 全過（Ghidra 開著 FD2.LE，沒有套用者在用；以 WMI 開獨立的 process 執行）
- [ ] `tools/ghidra_align/_index.md`、`tools/data_rollcall/_index.md` 的測試說明同步

## Comments
- 第 60 張第六批：`tools/ghidra_align/test_ghidra_align.py` 還引用舊名 `data_fd2_battle_party_member_count`（`object2_00053a81` 改名為 `data_fd2_battle_runtime_char_count`），改寫測試時一併處理。
