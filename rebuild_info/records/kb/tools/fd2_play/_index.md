# tools/fd2_play/_index.md

判斷者：agent
commit：10bb091b7

## L3-3 1:5222834d20ac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置 replay 版、跑場景、與 golden 或傷害公式比對、產生戰場起點存檔 | repo tools/fd2_play/build_replay.py:184-253；repo tools/fd2_play/run_play.py:136-262；repo tools/fd2_play/compare.py:55-118；repo tools/fd2_play/expect.py:256-307；repo tools/fd2_play/gen_battle_saves.py | 保留 | |

## L5-10 6:064ebb78feb5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 用法細節在 `usage.md` | repo tools/fd2_play/run_all.py | 修改 | 原文把旗標、輸出與內部步驟都寫在這份索引的表格中；搬到新增的 `usage.md` |
| 場景清單、腳本指令、關卡的定位在另外三份文件 | repo tests/play/_index.md；repo tests/play/harness.md；repo rebuild_info/verification.md | 修改 | 原文自己寫了一段「決定論關鍵」，與這些文件重複，改成指引 |

## L14-28 15:c37f0dcee13d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與資料夾現況相同 | run 列出資料夾：12 支 `.py` 與 `usage.md`，每一個都在表中 | 修改 | 加上 `usage.md`；各列只留用途 |
| `build_replay.py` | repo tools/fd2_play/build_replay.py:184-265 | 修改 | 原列整段寫旗標與檢查；搬到 `usage.md` |
| `run_play.py` | repo tools/fd2_play/run_play.py:136-262 | 修改 | 細節搬到 `usage.md` |
| `compare.py` | repo tools/fd2_play/compare.py:55-118 | 修改 | 細節搬到 `usage.md` |
| `expect.py` | repo tools/fd2_play/expect.py:221-307 | 修改 | 細節搬到 `usage.md` |
| `run_all.py` | repo tools/fd2_play/run_all.py:87-161 | 修改 | 細節搬到 `usage.md` |
| `golden_cov.py` | repo tools/fd2_play/golden_cov.py:314-357 | 修改 | 細節搬到 `usage.md` |
| `fb2png.py` | repo tools/fd2_play/fb2png.py:44-88 | 保留 | |
| `st_dump.py` | repo tools/fd2_play/st_dump.py:46-81 | 修改 | 欄位清單搬到 `usage.md` |
| `gen_scenario.py`，其他工具也匯入它 | repo tools/fd2_play/gen_scenario.py:49-88；repo tools/wgd/deadsave.py:35；repo tools/dialog_speakers/evidence.py:22 | 修改 | 補上其他工具也使用它；細節搬到 `usage.md` |
| `gen_battle_saves.py` 產生 30 章的戰場起點存檔 | repo tools/fd2_play/gen_battle_saves.py | 修改 | 細節搬到 `usage.md` |
| `sweep_chapters.py` 逐章載入跳章存檔 | repo tools/fd2_play/sweep_chapters.py:41-83；src src/life/main.c:377-377 fd2_load_save_and_init_engine | 修改 | 原寫「章節 init smoke sweep」；它走 CONTINUE，不執行各章的 init handler |
| `test_golden_cov.py` | repo tools/fd2_play/test_golden_cov.py:33-35,276-315 | 保留 | |

## L32-38 7:86adebd4fcce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `build_replay.py` | run `python tools/fd2_play/build_replay.py`，exit 0，組語關卡通過 | 保留 | |
| `run_play.py --scenario boot` | run 同一行指令，exit 0，`failure_mode` 為 completed | 保留 | |
| `fb2png.py --scenario boot` | run 同一行指令，exit 0，寫出 PNG00.png | 保留 | |
| `st_dump.py` | run 同一行指令，exit 0，印出 16 個狀態全域，另對 combat_attack 的 golden 執行，印出 23 個單位 | 保留 | |
| `compare.py --bless` | run 在隔離的資料夾執行 `--scenario boot --bless` 與之後的比對，都是 exit 0 | 修改 | 註解原寫「首次凍結」；重新凍結也用同一個指令 |
| `expect.py --scenario combat_attack` | run 同一行指令，exit 0，預算與實際都是 12 | 保留 | |

## L39-39 1:5ab5c0e14315

commit：3d005be57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 跑全部 golden 場景 | run `python tools/fd2_play/run_all.py`，5/5 passed，exit 0 | 保留 | |

## L40-40 1:b168f98b2230

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 只跑指定的場景 | run `python tools/fd2_play/run_all.py boot combat_move`，2/2 passed，exit 0 | 保留 | |

## L41-41 1:9a5e1b0b4f63

commit：3d005be57

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 依改動挑場景，先重建再跑 | run `python tools/fd2_play/run_all.py --changes <compare.json> --build`，比對結果有兩個受影響函式，一個沒有場景進入，只建置並執行 ch01_intro 與 combat_attack，2/2 passed，exit 0 | 保留 | |

## L42-43 2:a9bd694d58cd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 查函式被哪些場景進入 | run 同一行指令，exit 0，列出 combat_attack | 保留 | |

## L45-45 1:55e323ca5666

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置與執行的輸出在 `workspace/fd2_play/` | repo tools/fd2_play/build_replay.py:41-43；repo tools/fd2_play/run_play.py:37-38；repo tools/fd2_play/golden_cov.py:56-58；repo tools/fd2_play/gen_battle_saves.py | 保留 | |

## L49-50 2:f1f38f3d03c0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名單的位置與用途 | repo tools/fd2_play/golden_cov.py:55-59,234-253；run 讀出 5 份名單，與有 golden 的 5 個場景一一對應 | 修改 | 規則全部搬到 `usage.md`，這裡只留用途與連結 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `continue_load` 的 `--cov` replay 與 golden 全部一致，涵蓋的函式含讀檔的兩個函式 | repo tests/play/functions/continue_load.txt | 刪除 | 原在 `build_replay.py` 一列；單次執行的結果 |
| 確認鍵看 ASCII，只送 scancode 無效 | repo tests/play/harness.md；src src/anim/aniend.c:296-300 fd2_title_attract_and_main_menu；src src/dialog/dialog.c:1080-1083 | 刪除 | 原在「決定論關鍵」，而且說成選單與對話都這樣；Enter 只有標題選單以 ASCII 判斷，對話看的是 scancode，送鍵的寫法由 `harness.md` 說明 |
| 虛擬時鐘讓動畫的相位固定 | repo rebuild_info/verification.md | 刪除 | 原在「決定論關鍵」；與 `verification.md` 重複 |
| 測試各組驗證了什麼 | repo tools/fd2_play/test_golden_cov.py:1-16 | 刪除 | 原在「golden 函式名單」的測試一項；內容在該程式的開頭 |
| `sweep_chapters.py` 是「P2」的檢查 | repo tools/fd2_play/sweep_chapters.py | 刪除 | 舊的階段代號 |
