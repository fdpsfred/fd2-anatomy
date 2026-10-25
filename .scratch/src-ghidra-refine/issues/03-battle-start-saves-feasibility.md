# 30 章戰場起點存檔的產生與驗證

Type: task
Status: resolved
Blocked by: (none)

## Question

整局差分要從「戰場開始時」的存檔出發。實際做一遍以確認全部可行：

- 用 replay build 的 `INITCH` 跳進每一章的戰場，再以固定按鍵開系統選單於戰場上存檔，得到 30 章各一個戰場存檔。
- 第 7、22 章 `INITCH` 的已知問題（見 `open_issues.md`）追到根因並解決。
- 原版執行檔載入每個存檔：能正常讀取，且載入後的畫面與狀態跟重建版載入同一存檔一致。
- 收下使用者提供的各章城鎮存檔，放進 `tests/saves/`（命名規則一併定下）。

答案記錄：哪些章成功、失敗原因與修正、存檔放置位置與命名、原版／重建版載入比對的結果。

## Answer

**30 章全部可行，已產生並經原版／重建版雙邊驗證。** 存檔與說明在 `tests/saves/`（`tests/saves/_index.md`）。

**產生路線（與原計畫不同）**：不用 `INITCH`，改走遊戲本身的流程，讓遊戲自己寫出存檔。`INITCH` 會在沒有隊伍
roster 的情況下直接跑章節 init，第 1 章以後的我方角色不正確；改用使用者的城鎮存檔後，每章都有真實隊伍。

- 第 0 章：標題 → START → 開場劇情 → 戰場。第 1..29 章：標題 → LOAD → 該章 slot → 劇情章城鎮選單「出口」／
  戰鬥章（0-based 22、23、24、27、28、29，分類即時讀自原版的 `data_fd2_chapter_per_chapter_category_table`）
  在存檔提示按 Esc → 出戰編成 → 開場劇情 → 戰場第 1 回合 → 系統選單存檔。
- replay harness 新增 `UNTILMAIN`（連按 Enter 直到戰場等待指令）、`TOEMPTY`（游標移到空地）、`DUMPMEM`
  （輸出戰鬥載入的堆積區塊），並把注入的按鍵記到 `KEYLOG.TXT`、對話參數變化記到 `PARAM.TXT`。
- 出戰編成的必帶角色不寫死：遭拒絕時從 `PARAM.TXT` 學到角色（char_id+1），改從該角色位置起勾後重跑；學到的
  結果（16→0x12、18→0x10、20→0x15、21→0x18、25→0x1D）與 `promote.c` 的規則一致。
- 工具：`tools/fd2_play/gen_battle_saves.py`。

**存放與命名**：`tests/saves/town/chAA-BB.sav`（使用者城鎮存檔，檔名為 0-based 章節範圍，工具一律讀 slot 自己的
chapter byte）；`tests/saves/battle/chNN.sav` + `chNN.keys.txt`（戰場起點存檔與產生它的完整按鍵序列）。

**原版／重建版載入比對**（`tools/fd2_diff/verify_battle_saves.py`，新增 `tools/fd2_diff/run_original.py`）：
30/30 章 14 個狀態全域（不含 RNG 種子）與五個堆積區塊（TILEEVT、ROSTER、RUNCHAR、CONSUMED、TILEMAP）逐 byte
相同，原版的前四區塊也與存檔內容相同，原版快照已穩定；畫面因閒置動畫只做場景確認，30 章場景一致。過程中確立的
原版定址方法（堆積指標 = 實體位址 + `Memory` 元件標頭、`Vga` 元件還原畫面、片頭中按 Enter 跳到選單）已寫進
`rebuild_info/verification.md`。

**第 7、22 章的舊問題（根因已解，移出 `open_issues.md`）**：舊跳章存檔只改章節 byte，第 N 章地圖配上第 0 章的
圖塊集（`scene_id` 取自存檔地形事件表）；第 7、22 章在初始視窗內有越界圖塊編號，`fd2_composite_battle_tile_map`
卡住（重建版以心跳點二分定位）。原版吃同一批跳章存檔，第 7、22 章同樣停在黑畫面、第 6 章同樣能進戰場。結論寫在
`tests/play/_index.md`「跳章存檔的限制」。

**附帶修正**：`program_info/town_menu.md` 戰鬥章存檔提示的描述（選「是」會進入直到 Esc 才離開的 slot 選擇迴圈）、
補上必帶角色拒絕行為；`src/field/chtrans.c` 註解把游標 2 誤標成「存檔」，改為「出口」（eqcheck STRICT 通過，
執行檔不變）。

**對後續 ticket 的事實**：
- 整局差分試做可直接用 `tests/saves/battle/chNN.sav` 當起點；原版那側載入戰鬥存檔的按鍵為 autotype
  `enter down down enter`（wait 15、pace 3），約 30 秒到達戰場。
- 重建版 replay 的 RNG 暖機固定為 0、原版用 `rand()`，兩邊 RNG 種子在載入後不同；整局差分要先解決這點。
- 函式級模擬差分可用 `extract_state.heap_blocks()` 從原版快照取真實的 runtime_char 等區塊當初始記憶體。
