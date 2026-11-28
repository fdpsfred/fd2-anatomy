# 75: `test_ghidra_align.py`、`test_data_rollcall.py` 隨第 2 階段過時的測試

Status: resolved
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

- [x] 1～4 類 7 項與 5～7 的每一項都找到讓前提失效的 commit，改寫後的測試不寫死會隨進度改變的名稱或數量
- [x] `python tools/ghidra_align/test_ghidra_align.py` 與 `python tools/data_rollcall/test_data_rollcall.py` 全過（Ghidra 開著 FD2.LE，沒有套用者在用；以 WMI 開獨立的 process 執行）
- [x] `tools/ghidra_align/_index.md`、`tools/data_rollcall/_index.md` 的測試說明同步

## Comments
- 第 60 張第六批：`tools/ghidra_align/test_ghidra_align.py` 還引用舊名 `data_fd2_battle_party_member_count`（`object2_00053a81` 改名為 `data_fd2_battle_runtime_char_count`），改寫測試時一併處理。
- 結案（各項前提失效的 commit 與改法）：
  - 1：`bc79f2c7`（runtime_char 單位）替 `team` 欄位加了 `/* enum team */`。改成即時從 `runtime_char` 找一個還沒有 enum 註明、1 byte 整數、所在行在 header 中唯一的欄位注入。
  - 2：`bc79f2c7` 讓 src/ 第一次有 enum 型別，同時在 Ghidra 建了同名 enum；`SrcTypes.types` 本來就含 enum，兩個版面測試沒有篩種類。改成只取 struct 與 union。篩掉 enum 後浮現第二個問題：`4542c603` 的標頭「`spell_learning_entry  (12 bytes) = 6 x spell_learning_pair (2 bytes)`」讓「前 8 行第一個 `(N bytes`」取到別的型別的大小，改成只認緊接型別名稱的大小。
  - 3：`9934f909`（bgm_track）是第一個帶描述的 enum，快照匯出器在型別後寫 `    # <描述>`（`ExportGhidraSnapshot.java`）。改成略過描述行。同一個 commit 也第一次有負的 enum 值，匯出器以 Java `long` 的 `%x` 寫成 64 位元二補數，改成照二補數還原。
  - 4：`bc79f2c7` 讓本體只有一個整數字面值的 `#define` 從 46 個降到 35 個（門檻 40），HEAD 是 0 個（`a6792db0` 降到 1、`4a4288b3` 降到 0）。改成與獨立掃描比對：報出的 `define-int` 都是 object-like `#define`，本體是純整數運算的都以 Python 算出的值報出。
  - `test_enum_global`：`8da88353` 把 `data_fd2_battle_party_member_count` 改名。改成即時找出在 header 與 `.c` 各宣告、定義一次的 `uint32` 全域。
  - 5：`c6c23174` 以 `exceptions/data_object2_000539a0.md` 例外了 `long:M:000128ef:R`。完整紀錄改成只替還沒被例外的缺陷產生例外；缺陷沒有例外的測試改用合成的新 `mid` 缺陷，加上每個真實缺陷拿掉它已 commit 的例外。
  - 6：`cabf1299` 起各單位 commit 自己的 `data/` 紀錄，`d4468841` 開始有標籤列（取樣的第一個標籤 `data_crt_obj1_head_int3_trap_nop_pad` 的列在 `_unowned_object1.md`），所以標籤列不再只在測試產生的 `_unowned.md`。改成從真實點名歸宿的 `record` 欄找到真實紀錄中的那一列再改。最後一次改動 `DAT_` 列的是 `9ffba2cc`，現在真實狀態沒有 `DAT_` 位址，改成在事實複本上把一個標籤還原成取名前的狀態。
  - 7：真實點名在第 2 階段完成後零失敗，「真實狀態會失敗」的前提不再成立：結束碼改成依有無失敗判斷，空的 `failures.txt` 允許沒有結尾換行；「真實狀態只剩 Ghidra 尚未照做的失敗」改成依現況算預期（現在是零失敗）。`8da88353` 拆掉最後一個落在資料中段的標籤（快照中資料中段的標籤數從 1 變 0），拆開測試改成合成標籤在 +0x1 的狀態。詞彙類別紀錄全部已被認領（第 60 張結案），認領測試改成先拿掉真實紀錄對同一 key 的認領。`4542c603` 第一次替封閉清單外的全域決定型別（HEAD 有 272 列在清單外），「`--complete` 報的數量 = 清單數 − 已決定型別數」改成數清單中沒有型別列的全域，型別測試注入前先拿掉真實紀錄中同一位址的列。重疊測試改成比對注入前後的差：真實紀錄已有 5 筆與封閉事實重疊的逐筆歸類紀錄（第 1 階段寫出，例如 `9e67d349`；第 2 階段的資料定義使它們的 key 成為封閉事實，可從快照確認的是 `8c9ab819` 定義 0x5204A、`c6c23174` 刪除 0x53A05 的標籤並把 0x539F0 改成 word）。拿掉逐筆歸類紀錄的測試連同資料紀錄對它的認領一起拿掉。
  - 測試開始時檢查 `rebuild_info/records/` 等於 HEAD，有未 commit 的紀錄就列出檔案並停止。