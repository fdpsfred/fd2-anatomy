# rebuild_info/build_test/_index.md

判斷者：agent
commit：440efce3d

## L3-3 1:e3c85256ecfa

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本資料夾是建置、放進遊戲環境對照遊玩的流程，以及解過的問題與工具陷阱 | repo rebuild_info/build_test/workflow.md；repo rebuild_info/build_test/playtest_bugs.md；repo rebuild_info/build_test/toolchain_quirks.md | 修改 | 原來稱 `src/` 是「emit 出來的 C source」；`src/` 現在由人與 agent 直接維護，不是產生出來的檔案。其餘只改寫得較好讀 |

## L5-9 5:e47e0e4640c6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料夾中的文件只有這三份 | run `ls rebuild_info/build_test`，除 `_index.md` 外是 `playtest_bugs.md`、`toolchain_quirks.md`、`workflow.md` | 保留 | |
| `workflow.md` 的內容：三種建置、兩個 `main`、建置與實跑、目的檔反組譯比對、單元測試的判讀、診斷工具 | repo rebuild_info/build_test/workflow.md；repo tools/fd2_build/build_fd2.py；repo tests/testmain.c | 修改 | 原寫「兩個建置目標」與「undefined symbol worklist 神諭」；建置有正式、replay、測試三種，未定義的符號現在只是建置失敗時的分類工具。紀錄檔、結束偵測等細節刪掉，由文件本身提供 |
| `playtest_bugs.md` 的內容：A～H 八類，每類的症狀、根因、修法、教訓與 commit | repo rebuild_info/build_test/playtest_bugs.md | 修改 | 原來列出八個類別的名稱，並寫每筆有「排障經驗」；只有部分類別有定位法，類別名稱由文件的總覽表提供 |
| `playtest_bugs.md` 的症狀與根因描述的是修正前的程式 | repo rebuild_info/build_test/playtest_bugs.md；src src/include/ui_menu.h:321 data_fd2_battle_cursor_screen_y | 修改 | 原來是另一段「允許受控的歷史敘述」；例如 C 類的游標座標在 `src/` 已經是有號整數。改成告訴讀者不能把它當成 `src/` 的現況 |
| `toolchain_quirks.md` 的內容與適用範圍，AIL 專屬的另見 `build_quirks.md` | repo rebuild_info/build_test/toolchain_quirks.md；repo rebuild_info/ail/build_quirks.md；repo tools/compiler_id/quirks.py | 修改 | 原寫「每一條都以正式建置的工具實測」；關檔失敗的原因來自 DOSBox-X 原始碼與推論，不是實測，126 個字元等細節也由文件本身提供 |

## L11-17 6:d3e762fa9355

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 正式建置見 `tools/fd2_build/` | repo tools/fd2_build/_index.md；repo tools/fd2_build/build_fd2.py | 修改 | 原寫「src-only 神諭與最終建置」；它就是正式建置 |
| 驗證關卡的正本是 `verification.md` | repo rebuild_info/verification.md | 修改 | 原來沒有這個連結；建置之後要過哪些關卡是使用者接著需要的資訊 |
| 單元測試的建置與執行見 `build_test.md` | repo tools/code_emit/build_test.md；repo tools/code_emit/build_test.py | 修改 | 原寫「build_test gate」並連到 `_index.md`；用法在 `build_test.md` |
| `snd_kbd_diag` 診斷音效的初始化與播放 | repo tools/snd_kbd_diag/run_sfxdiag.py；repo tools/snd_kbd_diag/sfxdiag.c | 修改 | 原寫「實機 playtest 診斷腳本」；它在 DOSBox-X 中跑獨立的小程式，不執行遊戲 |
| `stkdiag` 找出觸發 "Stack Overflow!" 的函式 | repo tools/stkdiag/gen_stkdiag.py | 修改 | 原來與上一項合稱「實機 playtest 診斷腳本」，看不出用途 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `ail/`、`crt/`、`equivalence/`、`link/` 是「重建需要哪些東西」的靜態解析，本資料夾是實作經驗 | repo rebuild_info/equivalence/rules.md；repo rebuild_info/link/wlink_settings.md；repo rebuild_info/ail/build_quirks.md | 刪除 | 不成立：這幾個資料夾也收錄維護規則、重建版的連結設定與建置陷阱，不只是靜態解析 |
