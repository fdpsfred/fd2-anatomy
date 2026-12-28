# tools/shared_cache/usage.md

判斷者：agent
commit：10bb091b7

## L3-3 1:c023e2e049ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令在 _index.md | repo tools/shared_cache/_index.md | 保留 | |

## L7-19 12:6da6960db101

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 加進 sys.path 後 import，不自己組路徑 | repo tools/ail_extract/run_test.py:30-40 | 保留 | |
| cache_root、game_dir、repo_file | repo tools/shared_cache/shared_cache.py:71-74,104-118 | 保留 | |
| lookup、store 的參數與回傳值 | repo tools/shared_cache/shared_cache.py:184-216 | 保留 | |
| discard 刪除 key 底下所有指紋；有程序開著檔案時不刪、回傳 False | repo tools/shared_cache/shared_cache.py:219-223,350-358；run 在暫存的快取目錄開著結果檔呼叫 `discard`，回傳 False、結果還在 | 保留 | |
| fingerprint 由 lookup 與 store 自己呼叫 | repo tools/shared_cache/shared_cache.py:142-146,186,200 | 修改 | 原來與 lookup、store 並列，看不出不必自己呼叫 |
| mainline_build、prune_mainline、prune_unused | repo tools/shared_cache/shared_cache.py:252-259,324-387 | 保留 | |

## L23-27 5:157e5e681563

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 快取的預設位置、FD2_CACHE、一律絕對路徑 | repo tools/shared_cache/shared_cache.py:71-74；run `python tools/shared_cache/shared_cache.py where`，印出預設位置 | 修改 | 刪掉理由「因為 DOSBox-X 不展開 `%USERPROFILE%`」，見「刪除」 |
| 遊戲檔是主工作目錄的資料夾，由 git worktree list 的第一筆決定；FD2_GAME_DIR | repo tools/shared_cache/shared_cache.py:85-108；repo .gitignore:3 | 保留 | |
| 模組所在的資料夾不屬於 git 工作目錄、又沒有設 `FD2_GAME_DIR` 時會報錯 | repo tools/shared_cache/shared_cache.py:77-108；repo tools/shared_cache/test_shared_cache.py:345-351 | 修改 | 原來沒有寫。查詢用的是 `shared_cache.py` 所在的 repo，與執行時的目前目錄無關 |
| 哪些檔案不能自己組遊戲檔路徑 | repo tools/shared_cache/test_shared_cache.py:455-518；run 以同樣的規則掃描目前的 repo，兩類違規都是 0 處 | 修改 | 原文只列批次檔、DOSBox-X 設定與 Ghidra script；測試也檢查 `.cmd`、`.ps1`、`.sh` |
| 結果的資料夾與名稱可用的字元 | repo tools/shared_cache/shared_cache.py:64,155-163,202 | 保留 | |
| dosbox_slots、ghidra_slot、rewrite_run 也放在快取位置 | repo tools/dosbox_slots/dosbox_slots.py:74-77；repo tools/ghidra_slot/ghidra_slot.py:68-71；repo tools/rewrite_run/rewrite_common.py:197,238 | 修改 | 原來沒有寫 |

## L31-34 4:f07eb79924bb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入的寫法、至少一項、其他型別報錯、指紋編號的算法 | repo tools/shared_cache/shared_cache.py:131-150；run 在暫存的快取目錄存入結果，資料夾名等於 `fingerprint_id(fingerprint(inputs))` | 修改 | 補上至少一項與型別限制；檔案路徑要給 `Path`，字串會當成內容 |
| 輸入改變、增加或減少就等於沒有結果 | repo tools/shared_cache/shared_cache.py:142-150,186-189 | 保留 | |
| entry.json 的內容與讀取時的比對 | repo tools/shared_cache/shared_cache.py:166-181,209-211；run 讀回 `entry.json`，有 `inputs` 與 `files` 兩項，改動結果檔後 `lookup` 回傳 None | 保留 | |
| 不同指紋的結果並存 | repo tools/shared_cache/shared_cache.py:200-202 | 保留 | |

## L38-40 3:4c31babae2b1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先寫暫存資料夾再改名 | repo tools/shared_cache/shared_cache.py:203-212 | 保留 | |
| fill 丟出例外時刪掉暫存資料夾，程序被中止時留下 | repo tools/shared_cache/shared_cache.py:205-215；run 以丟出例外的 `fill` 呼叫 `store`，key 資料夾是空的 | 修改 | 原寫兩種情形都會留下暫存資料夾；例外時 `finally` 會刪掉它 |
| 同時寫入時先改名的留下 | repo tools/shared_cache/shared_cache.py:226-234 | 保留 | |
| 損毀的結果在下一次 store 時換掉 | repo tools/shared_cache/shared_cache.py:235-243；run 改壞結果檔後再 `store`，`lookup` 又找得到 | 保留 | |

## L44-49 6:33fe88ba740a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 回傳的資料夾、namespace、key，快取沒有才建置 | repo tools/shared_cache/shared_cache.py:59-60,248-259 | 保留 | |
| 匯出三個資料夾，執行匯出的 build_fd2.py；暫存資料夾建置後刪除 | repo tools/shared_cache/shared_cache.py:62-63,262-304；repo tools/fd2_build/build_fd2.py:65-92 | 保留 | |
| 四個選項是跨 commit 的約定，舊 commit 直接報錯 | repo tools/fd2_build/build_fd2.py:33-36；repo tools/shared_cache/shared_cache.py:278-282；run 對 `c28ae7fba` 的前一個 commit 呼叫 `_build_commit`，丟出「older than the build script」 | 保留 | |
| 持有一個 DOSBox-X 名額，匯出的 script 沿用 | repo tools/dosbox_slots/usage.md | 改成連結 | 名額怎麼沿用與 `PYTHONPATH` 的做法，`tools/dosbox_slots/usage.md` 的「規則」已有，這裡只留一句 |
| 不跑手寫組語關卡，因為進主線時已通過；其他 commit 要另外跑 | repo tools/shared_cache/shared_cache.py:295-297；repo tools/fd2_build/build_fd2.py:444-447；repo tools/rewrite_run/merge_queue.py:17-19 | 修改 | 補上非主線 commit 的限制；`mainline_build` 接受任何 commit，不檢查它在不在主線上 |
| FD2.EXE 逐 byte 相同，fd2.map 只差第 3 行 | run 以 `sha256sum` 與 `diff` 比對：`57c44b3fd` 的主線建置與目前的正式建置（其間 `src/`、`libs/` 沒有改動），以及 `b2aec845a` 與 `b8091d5ac`、`cee2ca3ca` 與 `f36ef882d`、`63cdf559e` 與 `d4a8cede9`、`160bcf878` 與 `fea1328e9` 四組 EXE 相同的主線建置，每一組的 map 都只有第 3 行 `Created on` 不同；run `python tools/shared_cache/shared_cache.py mainline-build HEAD`（`e11defbd7`）建置出的 FD2.EXE 與 baseline、目前的正式建置 sha256 相同，map 只有第 3 行不同 | 修改 | 原寫「同一個 commit」；`src/`、`libs/` 相同的不同 commit 也是如此 |

## L53-58 5:f5f93745d87f

commit：79f181aab

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| prune 兩種清理都做；合併佇列也會執行 | repo tools/shared_cache/shared_cache.py:411-413；repo tools/rewrite_run/merge_queue.py:671-680 | 修改 | 補上合併佇列會執行 |
| 主線建置保留哪些 commit | repo tools/shared_cache/shared_cache.py:307-321,331,343-346；run 在暫存的快取目錄放主線最新與兩個不存在的 commit，清理後只剩主線最新 | 保留 | |
| 其他結果 30 天沒被取用就刪除，lookup 更新時間 | repo tools/shared_cache/shared_cache.py:58,190-191,361-391；run 把 `entry.json` 的時間改成 40 天前，`lookup` 後變成當下，沒有 `lookup` 時 `prune_unused` 刪掉它與變空的 key 資料夾；run `python tools/shared_cache/test_shared_cache.py -k Unit`，41 項 OK，其中 `test_prune_unused_leaves_directories_of_other_uses` 檢查原本就空的 `ghidra_slot/queue/` 不會被刪 | 修改 | 原寫「清空的 key 資料夾一併移除」；補上原本就空的資料夾不動 |
| 超過一天的暫存資料夾刪除；主線建置底下有不到一天的就留到下次 | repo tools/shared_cache/shared_cache.py:335-344,374-378；run 在一個不保留的 commit 底下放 `.trash-` 資料夾，不到一天時整份留著，改成 40 天前後整份刪除 | 修改 | 原寫只有 `.tmp-` 會讓這一份留下；`.trash-` 也會 |
| 刪除前先改名，檔案開著時留到下次 | repo tools/shared_cache/shared_cache.py:350-358；run 開著結果檔時 `prune_unused` 與 `prune_mainline` 都沒有刪它，關閉後才刪 | 修改 | 原文只寫在主線建置；其他 namespace 也是同樣的做法 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 交給 DOSBox-X 的路徑要用 cache_root()，因為 DOSBox-X 不展開 `%USERPROFILE%` | repo tools/shared_cache/shared_cache.py:71-74 | 刪除 | 找不到實測或文件支持「不展開」；回傳絕對路徑這件事不靠這個理由也成立，所以只留結論 |
