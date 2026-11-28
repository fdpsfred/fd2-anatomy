# 77: `test_data_design.py`、`test_ghidra_apply.py` 隨第 2 階段完成過時的測試

Status: ready-for-agent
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

- [ ] 上列每一項都找到讓前提失效的 commit，改寫後的測試不寫死會隨進度改變的名稱或數量
- [ ] `python tools/data_design/test_data_design.py` 與 `python tools/data_design/test_ghidra_apply.py` 全過（Ghidra 開著 FD2.LE、與 HEAD 的快照一致；以 WMI 開獨立的 process 執行）
- [ ] `tools/data_design/_index.md` 的測試說明同步

依據：[spec](../spec.md)；來源：[第 33 張](33-phase2-transcription-and-close.md)收尾時的測試結果。

## Comments
