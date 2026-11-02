# 07: 證據工作清單

Status: resolved
Blocked by: 05, 06

## What to build

任一個函式（或一組）都能產生判斷者逐筆走過的工作清單（[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 4 節）。

前置票：[05：框架位移](05-frame-offsets.md)、[06：立即數與位址來源證據](06-immediate-and-address-evidence.md)

## Acceptance criteria

- [x] 列出該函式在全集中的每個 key 與指令文字，附框架位移、片段的進入者位移、立即數使用點、位址來源證據
- [x] 一組函式（遞迴圈、片段與其進入者、ANI 解碼）能合併成一份清單
- [x] 間接呼叫的可能目標從 fixup 列出，當排序證據；能依呼叫圖產生由葉往根的處理順序
- [x] 清單只列舉，不含任何預填的歸類
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 來自實作票 06：立即數使用點與位址來源的證據由 `tools/evidence/evidence.py` 產生，每個 `I:` key 一列在 `imm.tsv`（封閉事實、使用點、主體、方法、與反編譯器的交叉比對、閱讀順序的組號），每個非堆疊 `M:`／`D:` key 一列在 `addr.tsv`（位址形式與拆解、`G`／`A` 項的描述、直接位址的標籤、範圍內符號、動態符號、資料項目）；分組在 `groups.tsv`、延伸路徑在 `links.tsv`（以主體為鍵）。欄位意義見 `tools/evidence/_index.md`。
- 完成。工具在 `tools/worklist/`：`worklist.py` 每次重新收集 `tools/frame/` 與 `tools/evidence/`（各自重新列舉全集）並要求兩者通過自己的檢查、列舉的全集逐 byte 相同，把每個 key 的指令文字、框架位移（含片段從進入者看的 `other_walks`）、立即數使用點、位址來源證據接成每個處理單位一份清單 `units/<unit>.tsv`，另寫單位的上下文 `units/<unit>.txt`（等待與被等待的單位與每條邊、間接呼叫的全部 fixup 候選、片段的進入者與 ESP、跳出與跳進成員本體的邊、延伸路徑）；清單只列舉，沒有任何歸類欄位。`--group` 讓編排者另外併組（例如第 08 張判定要併組的共用結尾），`--func` 只寫出指定函式的單位。`test_worklist.py` 對執行中的 Ghidra 實跑 39 項全過：兩次執行逐 byte 相同；以 capstone 反組譯 `fd2_game_files/FD2.LE`（本體範圍由只讀的 `BodyRanges.java` 取得）比對直接呼叫、間接呼叫與跳到函式入口的邊，以獨立 LE 解析器比對間接呼叫候選；只從寫出的檔案重新推算順序、層級與強制併組；注入 26 種錯誤各被對應的檢查擋下。`test_universe.py`、`test_coverage.py`、`test_frame.py`、`test_evidence.py` 照樣全過；重新匯出的 Ghidra 快照與 HEAD 相同。
- 結果：641 個函式、29307 個 key 分成 588 個單位、24 層。排序邊是直接呼叫 3788、間接呼叫候選 2064、跳到或落入其他函式入口 50。多個函式的單位 13 個：ANI 解碼 11 個函式一組、13 個片段與進入者（`fd2_noop_stub_b43`／`_c49`、`fd2_wrapper_clear_keyboard_buffer` 的三組因呼叫成環併成一個 12 函式的單位，`fd2_noop_stub_1452` 那組因成環再併入 `fd2_display_dialog_scene`、`fd2_play_dialog_open_animation`，其餘 10 組各自一個單位）、`fd2_process_battle_drop_entries` 與 4 個章節事件處理函式的環；自我遞迴 3 個。
- 跳進其他函式中段的邊（共用尾段與共用結尾）不當排序邊，只列在上下文與報告：實測若把它們當成「進入者在擁有者之後」，會把 134 個函式串成一個環。
- 發現並修正 `tools/frame/FrameFacts.java` 的錯誤：呼叫是否間接原本看 Ghidra 存的流程參考，`fd2_main_menu_dispatcher` 0x25F10 的 `CALL dword ptr [EAX*0x4 + 0x51d71]` 因 Ghidra 存了指向 `fd2_chapter_01_init` 的參考而被當成直接呼叫，漏掉同段 fixup 的其他候選；改為依指令本身的流程型態判定，遊戲函式的間接呼叫由 33 個改為 34 個（另有走訪跳進 CRT `exit`／`_exit` 後走到的 4 個）。框架位移的統計與檢查結果不變；`test_frame.py` 新增呼叫種類與反組譯文字一致的交叉比對，`watcom_abi.md`、`code_coverage.md`、`tools/frame/_index.md` 已更新。遊戲函式中沒有 computed `JMP`，走訪採用 Ghidra 跳躍表目標的部分不受影響。
- review（標準面與規格面各一個 agent）指出的問題都已修正：`watcom_abi.md` 修改時把 `fd2_delay_ms` 那句接錯段落、`code_coverage.md` 與 `watcom_abi.md` 重複說明同一事實（改為連結）；單位不能再拆的檢查改用 union-find（原寫法遇到重疊或反向列出的群組會誤判或無窮迴圈，加了測試）；`--func` 給錯名稱時改為檢查 2 失敗且不寫出任何清單（加了測試）；ANI 群組與排序邊一樣只取指向函式入口的候選；`_index.md` 補上 `BodyRanges.java`、寫明片段只併走到入口的函式與環可能只由間接呼叫候選構成；共用的表查找與 union-find 抽成函式。
