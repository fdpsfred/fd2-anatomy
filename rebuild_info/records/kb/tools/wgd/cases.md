# tools/wgd/cases.md

判斷者：agent
commit：a94799b60

## L5-13 8:950e484dd641

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 五個子指令與參數 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py list`，143 個案例，exit 0；run `python tools/wgd/cases.py run --help`，旗標與文件相同；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，12 個案例，10 個一致，ch30_macro_1、ch30_macro_2 到牆鐘時限，exit 1；run `python tools/wgd/cases.py run ch01_new_game --cov --changes workspace/code_compare/compare/compare.json --cycles "fixed 20000"`，3/3 一致並留下涵蓋結果，exit 0；run `python tools/wgd/test_cases.py -k Macro -k EndTurn -k Selection -k BlockLists -k CaseTable`，19 項通過，含 `merge-lists` 與 `rename` 的寫入 | 保留 | |
| `list` 列出的內容 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py list`，每行是案例、存檔、排程、長度與函式數 | 修改 | 新增；原來只有指令，沒說印出什麼 |

## L17-25 8:3ec6cebc4f68

commit：611ec9ae1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 從目前 src/ 建置，每個案例跑一次並比對 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py run ch01_new_game --both`，先建置，3 個檢查點全部判定且一致，exit 0 | 保留 | |
| 案例名稱與 `--all` 擇一 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py run`，報錯 give case names or --all，exit 2；commit 57c44b3fd | 修改 | 補上限制。完整案例集 143 個一致的結果見該 commit |
| `--cov` 改跑區塊涵蓋率版並留下涵蓋結果 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，一致的 10 個案例印出 result block list | 保留 | |
| `--changes` 要與 `--cov` 一起用；新建置不是目前 src/ 的建置時開跑前報錯 | repo tools/wgd/cases.py；repo tools/wgd/blockcov.py；run `python tools/wgd/cases.py run ch01_town --changes x.json`，報錯 --changes needs --cov，exit 2；run `python tools/wgd/cases.py run ch01_new_game --cov --changes workspace/code_compare/compare/compare.json --cycles "fixed 20000"`，印出 changed blocks 並寫出 `changed_blocks.json`，exit 0；commit 902d16941 | 保留 | 建置後、執行案例前比對 EXE 的 sha256。這次比對沒有改變的函式，回報是空的；有改變時的實測（改寫 `fd2_check_party_has_char_id`，回報 partial）見該 commit |
| 原版預設取快取；`--both` 重跑而不讀寫快取 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py run ch01_new_game --both`，來源印出 run | 保留 | |
| `--jobs` 的計算方式、名額限制、`--cycles` 必須是 fixed | repo tools/wgd/cases.py；repo tools/wgd/dosrun.py | 修改 | 新增；原來只在指令列出旗標，沒有說明 |
| 結束碼；一個案例失敗不影響其他案例；不判定不算不一致 | repo tools/wgd/cases.py；repo tools/wgd/wgd.py | 修改 | 補上不判定的檢查點不影響結束碼，只看結束碼會漏看 |
| 牆鐘時限由鍵數決定、無法用選項改；到時限時判為不一致且不留涵蓋結果 | repo tools/wgd/dosrun.py；repo tools/wgd/cases.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，ch30_macro_1（2015 鍵）1307 秒、ch30_macro_2（2047 鍵）1323 秒中止，中止時分別讀到第 1963 與 1479 鍵、仍在前進，之前判定的檢查點都一致，兩個案例都沒有留下涵蓋結果；run `python tools/wgd/cases.py run ch30_macro_1 ch30_macro_2 --jobs 1`，正式建置 337 與 403 秒跑完，41/41、42/42 一致，exit 0；run `python tools/wgd/cases.py run ch30_macro_1 ch30_macro_2 --cov --jobs 1`，區塊涵蓋率版單獨跑 377 與 529 秒跑完，41/41、42/42 一致，都留下涵蓋結果，exit 0 | 修改 | 新增；原文沒有說明逾時也會判為不一致，容易誤判。逾時的那兩次與單獨跑的是同一份區塊涵蓋率版（EXE 的 sha256 相同），所以不是行為不同，也不是這個建置本身太慢。推論：逾時是當時機器上同時有其他工作造成的；沒有當時負載的紀錄，正文不寫這個原因 |
| 同時跑太多 DOSBox-X 會慢到時限；要單獨重跑再判斷 | commit c6e2983d9；repo tools/dosbox_slots/_index.md | 修改 | 新增；那次量測同時 8 個時有 2 個案例超過牆鐘上限 |
| 每個案例印的一行與兩個輸出檔 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py run ch01_new_game --both`，印出 original run、ticks 2605、agree 3/3 | 修改 | 補上長度的單位、判定的檢查點數，以及 `--cov` 時另外印的三項 |

## L29-34 5:b87dc2ffefa4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 挑出能進入全部指定函式、長度總和最短的集合 | repo tools/wgd/cases.py；repo tools/wgd/test_cases.py；run `python tools/wgd/cases.py select strlen fd2_calc_magic_damage`，挑出 ch18_end_turn（6857 tick），strlen 列在 entered by no case | 保留 | 以整數規劃求解，測試另以窮舉核對 |
| 函式的三種來源，檔案一行一個 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select --file 名單.txt`，兩個函式加一行註解，挑出 ch26_end_turn，exit 0；run `python tools/wgd/cases.py select --changes workspace/code_compare/compare/compare.json`，exit 0 | 修改 | 補上 `#` 開頭的行會略過 |
| CRT 與 vendor 函式不參與挑選 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select strlen fd2_calc_magic_damage`，strlen 仍列為沒有案例進入 | 修改 | 原寫一律不參與；只有 `--changes` 會先濾掉，自己寫在命令列的仍會列出 |
| `--fixed` 加最短的 12 個案例 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，挑出 12 個案例 | 修改 | 補上這些函式本身也算指定函式，不必再寫一次 |
| `--run` 以 `run --cov` 的方式跑；沒有案例但有 `--changes` 時照樣建置並回報 | repo tools/wgd/cases.py；run `python tools/wgd/cases.py select --changes workspace/code_compare/compare/compare.json --run`，挑出 0 個案例，仍建置並印出 changed blocks，exit 0；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，有兩個案例不一致時 exit 1 | 修改 | 補上結束碼 |
| 沒有案例進入的函式另列；沒有名單的案例印出名稱 | repo tools/wgd/cases.py | 保留 | |

## L38-38 1:53e757675ad8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名單的格式 | repo tools/wgd/cases.py；repo tests/wgd/blocks/ch01_end_turn.txt | 保留 | |
| 指紋與序號的意思 | repo tools/wgd/cases.py；repo tools/wgd/blockcov.py | 保留 | |

## L40-43 4:02c31bf75b3c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 涵蓋結果的位置與留下的條件 | repo tools/wgd/cases.py | 修改 | 補上不合格的執行不會刪除結果目錄中先前的結果；`write_result` 只在合格時覆寫 |
| `merge-lists` 的取代、刪除與整批拒絕 | repo tools/wgd/cases.py；run 在名單的暫存複本上呼叫 `cases.merge_results`，只取代同名名單並清掉結果，案例不存在、多一行雜訊、排程摘要不同時都拒絕，其他名單沒有寫入 | 保留 | |
| 結果只由合併佇列與里程碑寫進名單，worktree 不 commit | repo tools/rewrite_run/merge_queue.py；repo tools/wgd/cases.py；commit ad964e037 | 修改 | 原寫名單只由這兩者寫入；`rename` 也會改寫名單，所以限定為執行的結果 |
| `rename` 的用途 | repo tools/wgd/cases.py；repo tools/rewrite_run/rename.py；run 在兩份名單的暫存複本上呼叫 `cases.rename_in_block_lists`，兩份都改寫 | 修改 | 補上 `rename.py` 會自動執行它，以及新名稱已存在時拒絕 |
| 過期的記錄不採用序號，但照樣採用有沒有進入 | repo tools/wgd/cases.py | 保留 | |
| `fd2_portrait_blink_animation_step` 是唯一的例外 | commit 0b10d6e52；commit ad964e037；run 比較這兩次整份重新產生前後 143 份名單的函式，各有 25 個案例不同，全部只差這個函式 | 保留 | |
| 還沒看到鍵才呼叫它 | ghidra 0x16121-0x16139 fd2_display_dialog_scene；ghidra 0x16486-0x164A2 fd2_display_dialog_scene；src src/dialog/dialog.c:166-171 fd2_display_dialog_scene | 保留 | 只有這兩處呼叫 |
| 隨建置而變的原因 | infer 旗標由鍵盤緩衝區有沒有鍵決定，送鍵依 BIOS tick，建置不同時執行到檢查處的時間不同，沒有實測單一案例的時間差 | 修改 | 原寫「隨建置的執行時間而變」並附註推論；改成寫明推論的理由 |
| 它不寫比對的欄位 | ghidra 0x164E8-0x16558 fd2_portrait_blink_animation_step；ghidra 0x16559 fd2_paint_portrait_to_dialog_area；ghidra 0x25A96；ghidra 0x17AA9；repo tools/wgd/snapshot.py | 保留 | 寫入的全域是 0x53A10、0x53A14、0x53A2C，其餘是畫面與音效 |
| 改變的區塊看這次執行的位元圖 | repo tools/wgd/cases.py | 保留 | |

## L47-47 1:9f3b337287b8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每個案例的原版只跑一次，存兩個檔，namespace 與 key，worktree 共用 | repo tools/wgd/origcache.py；repo tools/shared_cache/shared_cache.py；run 以目前的輸入查 ch01_new_game 的快取，結果含 `checkpoints.json`、`run.json` 與 `entry.json` | 修改 | 補上「輸入不變時」 |
| 快照不保存，要看時用 `--both` | repo tools/wgd/origcache.py；run `python tools/wgd/cases.py select fd2_calc_magic_damage --fixed fd2_calc_magic_damage --run --jobs 3`，不一致時印出同樣的指令 | 保留 | |

## L49-52 4:fae4987ee6db

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指紋的項目 | repo tools/wgd/origcache.py；run 印出 `origcache.inputs` 的 13 個項目，與列出的相同 | 保留 | |
| 不影響快取的改動 | repo tools/wgd/origcache.py；repo tools/wgd/snapshot.py | 修改 | 原寫註解一律不影響；`keyinj.S` 整個檔案都算進指紋（只把 CRLF 視同 LF），src/ 宣告後面的位址註解則是符號位址的來源，這兩種會影響 |
| `NOT_RUN` 的內容與維護 | repo tools/wgd/origcache.py | 修改 | 補上不同步時計算指紋會報錯 |
| `srcsize.py` 的做法 | repo tools/wgd/srcsize.py；repo tools/wgd/origcache.py | 修改 | 補上是哪兩個堆積區塊，以及找不到長度或長度不一致時也報錯 |

## L53-55 3:846c41887fbb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 名額上限大於 4 時拒絕產生，附上指令 | repo tools/wgd/origcache.py；repo tools/wgd/cases.py | 修改 | 補上 `--both` 不受此限 |
| 同時跑太多會讓快照變稀疏；其他重負載由執行的人負責 | commit f5e4a905b；repo tools/wgd/origcache.py | 保留 | 工具只檢查名額上限 |
| 不存入的結果 | repo tools/wgd/origcache.py；repo tools/wgd/dosrun.py | 修改 | 原寫沒有讀完全部鍵；讀完後不到 500 tick 就結束的 `exited` 也不存入，條件是不是 `done` |
| 舊指紋的結果由 `prune` 清理 | repo tools/shared_cache/shared_cache.py；repo tools/shared_cache/usage.md | 修改 | 原來看起來像會直接清掉舊指紋；實際依 30 天沒有被取用判斷，細節連到正本 |
