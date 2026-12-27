# 99: `tools/compiler_id` 依控制流程分段之後留下的事項

Status: ready-for-agent

## What to build

第 36 張第七批期間，`tools/compiler_id` 改成依控制流程決定每段程式碼屬於哪個函式（主線 `8a1f29b8`）。做這個修正的 agent 回報了四個沒有解決的事項，都只關係到 `tools/compiler_id` 的研究數字，不影響第 3 階段的任何關卡。下列內容是 agent 的回報，處理前要自己依證據確認：

1. `tools/compiler_id/data/asm_decl.tsv` 的 `fd2_update_palette_cycle_anim` 一列，以及 `rebuild_info/original_compiler.md` 手寫組語宣告實驗表的 274 組距離總和，數字沒有改：它們含 `fd2_composite_battle_frame` 之後跳躍表的 12 條指令。WCC386 兩欄以寫下時的 src/（`26981e16`）重量，舊切法與紀錄相符、新切法每格少 12；WPP386 兩欄無法重現，因為那份 src/ 以現在的工具用 WPP386 有 17 個檔編不過。tsv 開頭已加註記，文件那張表沒有加註。
2. `original_compiler.md` 的 CRT 呼叫點那一格原本寫 1474，舊工具在目前的快照上給 1475，差 1 的成因沒有查；現在寫入的是新工具的輸出。
3. 原版與目的檔對「不帶 `RET`／`JMP` 接進下一個函式」的處理不對稱：`Original.extent` 把接進下一個函式的那一段併進來，目的檔那一邊在符號處結束。這種函式兩個編譯器的距離相同，不影響哪一邊近，但距離本身不是 0。
4. `fd2_check_battle_end_condition` 的迴圈在重建版排在入口之前、在原版排在入口之後（隔一個函式），兩邊指令序列相同；成因沒有查。

## Acceptance criteria

- [ ] 四項各自確認成立與否；成立的從根本修正或在 `tools/compiler_id/_index.md`、`rebuild_info/original_compiler.md` 寫明限制，不成立的說明依據
- [ ] `python tools/compiler_id/test_compiler_id.py` 整套通過

## Comments
- 主 session 沒有自己重跑 `tools/compiler_id` 的整套測試；agent 回報在它的分支上整套 70 個通過。接進主線時是 cherry-pick、沒有衝突，之後只跑過 `compile.py build` 與 `survey.py BAS BAS`（結束碼 0）。
