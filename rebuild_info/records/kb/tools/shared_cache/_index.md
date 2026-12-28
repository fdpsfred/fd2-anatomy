# tools/shared_cache/_index.md

判斷者：agent
commit：10bb091b7

## L3-3 1:3547ffcd5285

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 所有 worktree 共用、在 repo 外的快取 | repo tools/shared_cache/shared_cache.py:71-74；run `python tools/shared_cache/shared_cache.py where`，印出 repo 外的 `Documents\fd2-anatomy-cache` | 保留 | |
| 真實遊戲檔位置的唯一出處，其他工具不自己組路徑 | repo tools/shared_cache/shared_cache.py:104-108；run 以測試的 `path_uses()` 掃描 `tools/`、`tests/` 全部 `.py`，並掃描批次檔、設定檔與 Ghidra script，違規 0 處 | 修改 | import 的寫法移到 usage.md；補上什麼時候要用它 |

## L5-9 5:a3d978e22e78

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| usage.md 的內容 | repo tools/shared_cache/shared_cache.py:51-387 | 修改 | 函式說明與位置、指紋、寫入、主線建置、清理的規則原來都寫在 _index.md；依「_index.md 只寫用途與指引」移到新增的 usage.md |
| shared_cache.py 是模組與命令列 | repo tools/shared_cache/shared_cache.py:390-414 | 修改 | 函式清單移到 usage.md，指令只在「跑法」列一次 |
| test_shared_cache.py 是測試 | repo tools/shared_cache/test_shared_cache.py:1-12 | 修改 | 原來在表格裡寫測試怎麼做；執行條件移到「跑法」 |

## L13-20 8:e9c007029aa2

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| where（第 14 行） | repo tools/shared_cache/shared_cache.py:401-402；run `python tools/shared_cache/shared_cache.py where`，exit 0，印出快取的絕對路徑 | 保留 | |
| game-dir（第 15 行） | repo tools/shared_cache/shared_cache.py:403-404；run `python tools/shared_cache/shared_cache.py game-dir`，exit 0，印出主工作目錄的 `fd2_game_files` | 保留 | |
| mainline-build 印出資料夾，不給 commit 就是 HEAD（第 16 行） | repo tools/shared_cache/shared_cache.py:395-396,405-406；run `python tools/shared_cache/shared_cache.py mainline-build HEAD`（`e11defbd7`，快取沒有），68 秒，exit 0，印出的資料夾有 `FD2.EXE`（sha256 與 baseline 相同）與 `fd2.map`；run `python tools/shared_cache/shared_cache.py mainline-build 57c44b3fd`（快取已有），exit 0，印出它的資料夾 | 修改 | 補上印出什麼與預設的 commit |
| prune 與 --mainline（第 17 行） | repo tools/shared_cache/shared_cache.py:397-399,407-409；run `python tools/shared_cache/shared_cache.py prune`（`FD2_CACHE` 指到暫存目錄，內有主線最新與不存在的 commit 各一份建置，以及剛存入與 31 天沒被取用的結果各一份），只刪掉不存在的 commit 與 31 天的那一份，加 `--mainline main` 再跑一次，exit 0、沒有東西可刪 | 修改 | 補上 `--mainline` 的用途 |
| 單元測試約半分鐘，不需要 DOSBox-X（第 18 行） | run `python tools/shared_cache/test_shared_cache.py -k Unit`，41 項 OK，29 秒 | 修改 | 補上時間 |
| 全部約 17 分鐘（第 19 行） | run `python tools/shared_cache/test_shared_cache.py`，46 項 OK（單元測試 41 項、整合測試 5 項），1019 秒，exit 0 | 修改 | 補上時間 |

## L22-22 1:26e78778d074

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| mainline-build 只在快取沒有時需要 DOSBox-X 與 Watcom | repo tools/shared_cache/shared_cache.py:252-259,294-299 | 修改 | 原來沒有寫 |
| 單元測試用暫存的快取目錄與 git repo，但需要真實遊戲檔 | repo tools/shared_cache/test_shared_cache.py:54-64,290-314,353-358 | 修改 | 原來沒有寫需要遊戲檔；`UnitGameDir.test_this_repository` 檢查 `FD2.EXE` 與 `FDFIELD.DAT` 存在 |

## L24-28 4:4b58fc58d12c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 DOSBox-X、Watcom、LLVM 與 Ghidra | repo tools/shared_cache/test_shared_cache.py:550-607；repo tools/fd2_build/build_fd2.py:424-427；repo tools/fd2_play/build_replay.py:249-252；repo tools/asm_align/asm_align.py:279-303；repo tools/wgd/keyinj.py:125-133 | 修改 | 原來漏了 LLVM 與 Ghidra；整合測試會跑一個整局差分案例，組譯 `keyinj.S` 要用 LLVM；正式建置與 replay 建置都跑組語逐條比對關卡，連不上 Ghidra 就失敗 |
| 檢查已 commit 的 HEAD，有未 commit 的改動時直接報錯 | repo tools/shared_cache/test_shared_cache.py:520-527 | 修改 | 原寫「不執行」，像是略過；實際是 `setUpClass` 丟出例外，測試失敗。`git status --porcelain` 也列出未追蹤的檔案 |
| DOSBox-X 與 Ghidra 腳本的名額都放在暫存的快取目錄，不與其他工作一起計算 | repo tools/shared_cache/test_shared_cache.py:528-541；repo tools/dosbox_slots/dosbox_slots.py:74-77；repo tools/ghidra_slot/ghidra_slot.py:68-71 | 修改 | 原來沒有寫；各步驟都帶著暫存的 `FD2_CACHE`，看不到真正的名額 |
| 會覆寫主工作目錄的輸出 | repo tools/shared_cache/test_shared_cache.py:567-607；repo tools/wgd/cases.py:473-474；repo tools/code_emit/build_test.py:43-46；repo tools/fd2_play/run_all.py:130-133；repo tools/fd2_play/run_play.py:37-38 | 修改 | 原來沒有寫 |
