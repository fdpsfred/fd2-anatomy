# 77: `test_data_design.py`、`test_ghidra_apply.py` 隨第 2 階段完成過時的測試

Status: resolved
Blocked by: (none)

## What to build

`tools/data_design/` 的兩份測試有 14 項在第 2 階段完成後失敗。它們的前提是「詞彙設計還在進行」的狀態，被之後的 commit 改掉了；工具本身沒有已知的錯誤。第 2 階段的派工已經結束，但 `ghidra_apply.py`、`unit.py`、`plan.py` 之後仍可能被重看或被第 3 階段的工具沿用，所以測試要回到能檢查真實資料的狀態。做法比照[第 75 張](75-phase2-stale-tool-tests.md)：每一項先找出讓前提失效的 commit，再改寫成從真實資料即時取樣或自建前提，不寫死會隨進度改變的名稱與數量。

`python tools/data_design/test_data_design.py`（53 項中 13 項，2026-11-28 在第 33 張收尾時的結果）：

1. **前提「還有沒被認領的詞彙類別紀錄」**（第 60 張結案後全部已認領）：
   - `Candidates.test_rest_seed`（第 269 行，`most_common(1)[0]` 取不到）；
   - `Plan.test_plan_files`（第 331 行，找不到沒被認領的 `named_const`）；
   - `UnitCheckAndCommit.test_1_checks`、`test_1_decision_tables`、`test_1_release_destinations`（6 個子案例）、`test_2_commit`、`test_3_also`（`self.keys` 取不到兩筆可用的 key）；
   - `DraftUnits.test_real_draft`（第 1151 行，`per` 是空的：沒有待認領的參數常數）。
   做法的方向：像 `test_transcribe.py` 一樣以固定 commit 的紀錄加上拿掉部分單位的認領當測試資料，或在複本上拿掉真實紀錄對取樣 key 的認領（第 75 張對 `test_data_rollcall.py` 的做法）。
2. 第 33 張已處理的一項：`Candidates.test_fields_aid` 讀的是中性寫法的 `target`，轉錄後改成讀 `note` 中保留的中性寫法。`plan.py` 的 `struct_fields`、以 `target` 找候選的 `struct:`／`name:` 種子在轉錄後讀到的是正式寫法；重寫上述測試時一併確認這些種子在轉錄後的紀錄上是否仍找得到該找的候選，找不到的要決定改工具（改讀 `note` 的中性寫法）或寫明限制。

`python tools/data_design/test_ghidra_apply.py`（23 項中 1 項）：

3. **`Pure.test_committed_records_need_no_label_operation`**：`object3_00060000` 在它自己的 commit（`1d06e4d2`）的紀錄把 `data_fd2_orphan_packed3_table` 寫成 `const uint8[299]`，第 73 張（`ed92c5f9`）把 src/ 與紀錄都改成 300；測試拿「單位 commit 當時的紀錄」對「現在的 src/」，所以報型別不符。改成對同一個 commit 的 src/，或改讀 HEAD 的紀錄。

## Acceptance criteria

- [x] 上列每一項都找到讓前提失效的 commit，改寫後的測試不寫死會隨進度改變的名稱或數量
- [x] `python tools/data_design/test_data_design.py` 與 `python tools/data_design/test_ghidra_apply.py` 全過（Ghidra 開著 FD2.LE、與 HEAD 的快照一致；以 WMI 開獨立的 process 執行）
- [x] `tools/data_design/_index.md` 的測試說明同步

依據：[spec](../spec.md)；來源：[第 33 張](33-phase2-transcription-and-close.md)收尾時的測試結果。

## Comments
- 結案（各項前提失效的 commit 與改法；commit 是以目前的事實對各 commit 的紀錄跑資料點名找出的）：
  - 1：三種前提各在不同的 commit 失效。待認領的詞彙類別紀錄在 `ca45fa4f`（`object2_00053a81` 重看，補認領 0x53A8E 的 51 筆）歸零，影響 `Candidates.test_rest_seed`；待認領的 `named_const` 在 `3db960b1`（`rest_ui_menu_menufld`）歸零，影響 `Plan.test_plan_files` 與 `UnitCheckAndCommit` 的取樣 key；待認領而且用作參數的紀錄最晚在 `9c369cc9`（`consts_ui_sprite_index`）歸零，影響 `DraftUnits.test_real_draft` 的 `per`。改法：測試從 HEAD 的認領即時取一組 key，在 HEAD 紀錄的複本上拿掉它們的認領（`## 紀錄對應` 的認領列刪掉、退回列保留，逐筆歸類紀錄的 `target` 還原成 `note` 保留的中性寫法），`plan.py`、`draft_units.py` 執行時讀這份複本；取哪些 key 寫在 `_index.md` 的測試段。
  - 1 的重寫浮現 `draft_units.py` 的缺陷：已 commit 的清單已有 `params_battle_btl_turn`，同一個檔的函式又有待認領的參數常數時，草稿提出同名單位後自己停下。改成名稱已被清單中的單位用掉時加上第一個沒被用掉的 `_2`、`_3`…（`name_proposals`，另有自建情境的測試）；提案之間同名仍然停下。已 commit 的單位不能由草稿改動，新的參數常數要不要併進既有單位仍由編排者決定。
  - 2：轉錄後的 `target` 是正式寫法，以 HEAD 實測，中性寫法寫出 `runtime_char` 的轉錄紀錄有 1199 筆，正式寫法還寫出的只剩 877 筆，`struct:`／`name:` 種子會漏找。改工具：`plan.py` 新增 `neutral_target`（有標記就讀 `note` 中的中性寫法，否則讀 `target`），`struct:`／`name:` 種子、`struct_fields`、`groups.tsv` 的寫法，以及 `draft_units.py` 的 `name:` 權重與 `value_candidates.tsv` 的寫法數都改讀它。`test_struct_seed_finds_backticks_and_typed_fields` 另外確認找得到「正式寫法已不寫出型別、只有中性寫法寫出」的紀錄；`name:` 種子也以一個只在中性寫法寫出的 `data_fd2_` 全域確認；`test_fields_aid` 直接把真實紀錄交給 `struct_fields`。
  - 3：`ed92c5f9` 把 `data_fd2_orphan_packed3_table` 在 src/ 與 `object3_00060000` 的紀錄同時改成 `const uint8[300]`（`1d06e4d2` 的紀錄是 299）。改成讀每個已 commit 單位在 HEAD 的紀錄，對照 HEAD 的 src/。
  - `test_data_design.py` 53 項、`test_ghidra_apply.py` 23 項全過（Ghidra 開著 FD2.LE、與 HEAD 的快照一致，各以 WMI 開獨立的 process 執行）。
