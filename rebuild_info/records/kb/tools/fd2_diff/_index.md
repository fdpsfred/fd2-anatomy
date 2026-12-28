# tools/fd2_diff/_index.md

判斷者：agent
commit：fd166e868

## L3-3 1:1d9ac94fd055

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 執行未修改的原版、保留快照、讀出狀態 | repo tools/fd2_diff/run_original.py；repo tools/fd2_diff/extract_state.py；repo tools/wgd/dosrun.py | 保留 |  |
| 逐檢查點比對用 wgd/，原理見 verification.md | repo tools/wgd/_index.md；repo rebuild_info/verification.md | 保留 |  |


## L5-11 7:e6ef4dc59577

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| run_original.py 保留全部快照與畫面 | repo tools/fd2_diff/run_original.py | 保留 |  |
| extract_state.py 讀狀態全域，可與 golden 並排，模組讀得出堆積區塊 | repo tools/fd2_diff/extract_state.py；run 對第 8 章的原版快照執行，印出 chapter_id 7、29 個單位，加 `--golden boot` 多出重建版與比對欄 | 保留 |  |
| verify_battle_saves.py 雙邊載入同一份存檔 | repo tools/fd2_diff/verify_battle_saves.py；run `python tools/fd2_diff/verify_battle_saves.py --only 8,23`，兩章都 OK，exit 0 | 保留 |  |
| make_pro_obj.py 供涵蓋率版建置使用 | repo tools/fd2_diff/make_pro_obj.py；repo tools/fd2_play/build_replay.py；run `python tools/fd2_diff/make_pro_obj.py`，exit 0，產生 168 bytes 的 OBJ | 保留 |  |
| 測試的範圍，不需要 DOSBox-X | repo tools/fd2_diff/test_run_original.py；run `python tools/fd2_diff/test_run_original.py`，5 項通過 | 保留 |  |


## L15-20 6:fa046b56914e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| run_original.py 的指令 | repo tools/fd2_diff/run_original.py；run `test_dosbox_slots.py` 的 `test_whole_game_run` 以命令列執行它並讀完排程，通過 | 保留 |  |
| extract_state.py 的指令 | repo tools/fd2_diff/extract_state.py；run 對既有的快照執行，exit 0 | 保留 |  |
| verify_battle_saves.py 的指令 | repo tools/fd2_diff/verify_battle_saves.py；run `python tools/fd2_diff/verify_battle_saves.py --only 8,23`，兩章都 OK，exit 0 | 保留 |  |
| 測試的指令 | run `python tools/fd2_diff/test_run_original.py`，5 項通過 | 保留 |  |


## L22-22 1:afc863398509

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出、旗標與預設值 | repo tools/fd2_diff/run_original.py；repo tools/wgd/dosrun.py；run `python tools/fd2_diff/run_original.py --help`，旗標相符 | 保留 |  |
| 排程語法的出處 | repo tools/wgd/schedules.md；repo tools/wgd/keyinj.py | 保留 |  |
| 結束碼 0、2、3 與 --keep | repo tools/fd2_diff/run_original.py；repo tools/fd2_diff/test_run_original.py；repo tools/wgd/dosrun.py | 修改 | 原寫加了 `--keep` 時一律執行到時間上限；結束條件不看 `--keep`，按鍵讀完再過 500 tick 就結束。結束碼 0 也包括 DOSBox-X 提早自己結束的情形 |


## L23-23 1:d52dfdfac469

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 亂數種子顯示 n/a | repo tools/fd2_diff/extract_state.py；run 對既有的快照執行，shared_rng_seed 是 n/a | 保留 |  |
| 找不到遊戲資料時印出訊息並以 1 結束 | repo tools/fd2_diff/extract_state.py；run 對 Memory 全是 0 的檔案執行，印出 DGROUP CONST anchor not found，exit 1 | 保留 |  |


## L24-24 1:1562eb94aa91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --only、輸出位置與結束碼 | repo tools/fd2_diff/verify_battle_saves.py；run `python tools/fd2_diff/verify_battle_saves.py --only 8,23`，兩章都 OK，exit 0 | 保留 |  |
| 重建版用 replay 建置，執行前要先建置 | repo tools/fd2_diff/verify_battle_saves.py；repo tools/fd2_play/run_play.py | 保留 |  |


## L25-25 1:549f47a9f073

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 需要 DOSBox-X 與 LLVM | repo tools/wgd/dosrun.py；repo tools/wgd/keyinj.py | 保留 |  |

