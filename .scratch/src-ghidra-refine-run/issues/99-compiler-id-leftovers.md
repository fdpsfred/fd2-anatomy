# 99: `tools/compiler_id` 依控制流程分段之後留下的事項

Status: resolved

## What to build

第 36 張第七批期間，`tools/compiler_id` 改成依控制流程決定每段程式碼屬於哪個函式（主線 `8a1f29b8`）。做這個修正的 agent 回報了四個沒有解決的事項，都只關係到 `tools/compiler_id` 的研究數字，不影響第 3 階段的任何關卡。下列內容是 agent 的回報，處理前要自己依證據確認：

1. `tools/compiler_id/data/asm_decl.tsv` 的 `fd2_update_palette_cycle_anim` 一列，以及 `rebuild_info/original_compiler.md` 手寫組語宣告實驗表的 274 組距離總和，數字沒有改：它們含 `fd2_composite_battle_frame` 之後跳躍表的 12 條指令。WCC386 兩欄以寫下時的 src/（`26981e16`）重量，舊切法與紀錄相符、新切法每格少 12；WPP386 兩欄無法重現，因為那份 src/ 以現在的工具用 WPP386 有 17 個檔編不過。tsv 開頭已加註記，文件那張表沒有加註。
2. `original_compiler.md` 的 CRT 呼叫點那一格原本寫 1474，舊工具在目前的快照上給 1475，差 1 的成因沒有查；現在寫入的是新工具的輸出。
3. 原版與目的檔對「不帶 `RET`／`JMP` 接進下一個函式」的處理不對稱：`Original.extent` 把接進下一個函式的那一段併進來，目的檔那一邊在符號處結束。這種函式兩個編譯器的距離相同，不影響哪一邊近，但距離本身不是 0。
4. `fd2_check_battle_end_condition` 的迴圈在重建版排在入口之前、在原版排在入口之後（隔一個函式），兩邊指令序列相同；成因沒有查。

## Acceptance criteria

- [x] 四項各自確認成立與否；成立的從根本修正或在 `tools/compiler_id/_index.md`、`rebuild_info/original_compiler.md` 寫明限制，不成立的說明依據
- [x] `python tools/compiler_id/test_compiler_id.py` 整套通過

## Comments

四項的結論（正文在 `rebuild_info/original_compiler.md`，做法在 `tools/compiler_id/_index.md`）：

1. **數字含跳躍表：成立；WPP386 無法重現：不成立。** `26981e16` 的 src/ 確實有 17 個檔以 WPP386 編不過，但套用 `4455108f` 的 `cpp_fixes.json` 就能編，舊工具重跑得到與紀錄完全相同的四欄。實際多算的是每格 13 條：跳躍表 12 條，加上它前面的對齊填充 1 條（`MOV EAX,EAX`）。`omf.pieces` 改成不把這種填充算成指令，tsv 那一列與文件的總和都改成新值，宣告的判定不變。
2. **差 1：成立，成因已查出。** 1474 變 1475 是因為第 84 張把 `0x25A0E` 呼叫的函式改名成 `VMM_lock`，從遊戲函式變成被算進 CRT 那一格；再變 1476 是因為新的切法納入 `0x1F515` 所在的迴圈。那一格另有兩個錯：`0x1F887`、`0x205C3` 各算兩次，而且含 541 處堆疊探測的 `CALL __CHK`。改正後 CRT 是 932 處、267 處留在 `EBX`（29%），結論不變。
3. **兩邊不對稱：成立，已修正。** `Original.extent` 遇到以堆疊探測開頭的下一個函式就停，與目的檔在符號處結束一致。受影響的是 `fd2_check_battle_end_default_handler`（距離 6 變 0）與 `fd2_load_and_fade_in_cinematic_image`（4 變 1，剩下的是重建版分檔造成的一條 `JMP`），文件中的距離總和與相同數跟著更新。
4. **迴圈位置不同：成立，成因是函式定義的先後。** 只移動 `fd2_check_battle_end_condition` 的定義位置，編出來的排列就與原版相同，距離仍是 0。src/ 沒有改。

給後續票：
- 目前的 src/ 以 WPP386 只有 `ail/dllload.c` 編不過（本來就交給 WCC386）；以 WCC386 有 `field/chend2.c` 編不過（區塊中間的宣告），所以 `asmdecl.py --each` 對目前的 src/ 會停下。兩個編譯器的比較以 `c7ec6828` 的 src/ 進行。
- `original_compiler.md` 屬於第 47 張，逐句核對時要知道「證據」等節的數字是 `c7ec6828` 的，不是現況。
