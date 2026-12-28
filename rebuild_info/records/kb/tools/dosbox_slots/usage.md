# tools/dosbox_slots/usage.md

判斷者：agent
commit：ba4f583b5

## L3-3 1:c023e2e049ce

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令在 _index.md | repo tools/dosbox_slots/_index.md | 保留 | |

## L7-16 9:4e2ca2b3307a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 範例（第 7-11 行）：取得名額、啟動、逾時起算 | repo tools/dosbox_slots/dosbox_slots.py:4-9,414-423 | 保留 | |
| slot 與 with 的行為；工具名的字元 | repo tools/dosbox_slots/dosbox_slots.py:58,337-340,414-423 | 修改 | 補上工具名可用的字元，其他字元會丟出例外 |
| popen 自動加上執行檔，PATH 優先，其次 C:\DOSBox-X\dosbox-x.exe | repo tools/dosbox_slots/dosbox_slots.py:59,109-115,379-381 | 保留 | |
| spawn 讓子程序沿用名額 | repo tools/dosbox_slots/dosbox_slots.py:351-353,383-388 | 保留 | |
| 不能自己寫執行檔名稱，也不能從別的模組取得 | repo tools/dosbox_slots/test_dosbox_slots.py:384-395 | 保留 | |

## L18-18 1:bf039f36a9fd

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| limit、set_limit、held_slots、read_waits、summarize | repo tools/dosbox_slots/dosbox_slots.py:80-106,155-167,310-329 | 保留 | |
| executable_digest 是 popen 會啟動的執行檔的 sha256，origcache.py 用它 | repo tools/dosbox_slots/dosbox_slots.py:118-125；repo tools/wgd/origcache.py:158 | 保留 | |

## L22-33 12:c013849ad412

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 表列的啟動點就是全部經名額啟動的檔案，工具名相符 | run 掃描 repo 全部 script 中 `dosbox_slots.slot("...")` 的呼叫，除了這支模組與它的測試，正好是表列的 11 個檔案與工具名 | 修改 | 原表漏了 `tools/ail_extract/sound_run.py`（工具名 `ail`），已補上 |
| dosrun.py（wgd）的使用者 | repo tools/wgd/dosrun.py:82；repo tools/wgd/decode.py:186；repo tools/emu/battlesnap.py:161；repo tools/timing/timing.py:60；repo tools/func_io/func_io.py:836；repo tools/state_snap/state_snap.py:252；repo tools/fd2_diff/run_original.py:40 | 修改 | 原來沒有列出 `tools/state_snap/` |
| key_timing | repo tools/key_timing/key_timing.py:166 | 保留 | |
| build_fd2 與它的使用者 | repo tools/fd2_build/build_fd2.py:388；repo tools/wgd/blockcov.py:560,573；repo tools/timing/timing.py:102-115；repo tools/emu/emu.py:185；repo tools/header_split/hsplit.py:230 | 修改 | 原來列舉 `func_io`、`asm_align`、`code_compare` 等的建置，但 `func_io` 是透過 `tools/timing/` 建置，後兩者只有測試會建置，而且還有很多沒列到的使用者；改成概括的說法加例子 |
| build_replay、run_play、build_test | repo tools/fd2_play/build_replay.py:217；repo tools/fd2_play/run_play.py:176；repo tools/code_emit/build_test.py:272 | 保留 | |
| mainline_build 持有名額，以 spawn 執行匯出的 commit 的 build_fd2.py | repo tools/shared_cache/shared_cache.py:294-299 | 保留 | |
| compiler_id 的用途與使用者 | repo tools/compiler_id/compile.py:86-150；repo tools/header_split/assert_probe.py:37；repo tools/fd2_build/test_build_fd2.py:21 | 修改 | 原來只寫原版編譯器的驗證；`assert_probe.py` 與 `test_build_fd2.py` 也用它 |
| t108_86box | repo tools/t108_86box/build.py:54,92；repo tools/t108_86box/test_build.py:50 | 保留 | |

## L37-37 1:873ceb16e17b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 鎖檔的位置與編號、每 0.25 秒再試、所有 worktree 看到同一組 | repo tools/dosbox_slots/dosbox_slots.py:56,74-77,130-138,357-365；repo tools/shared_cache/shared_cache.py:71-74 | 保留 | |
| 不保證先到先得 | repo tools/dosbox_slots/dosbox_slots.py:357-365 | 修改 | 原來沒有說明；等待者各自輪詢，沒有排隊順序 |

## L38-38 1:c8e84e08e374

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| limit.txt 的內容與預設，不是正整數時報錯 | repo tools/dosbox_slots/dosbox_slots.py:80-87；run `python tools/dosbox_slots/dosbox_slots.py limit`（空的暫存快取），印出 4 | 修改 | 補上格式錯誤時報錯 |
| 以 limit N 改，工具不自行更改 | repo tools/dosbox_slots/dosbox_slots.py:90-106,467-470；run `git grep set_limit`，只有命令列與用暫存快取的測試呼叫 | 保留 | |
| 每次再試都重新讀；調低時執行中的不受影響 | repo tools/dosbox_slots/dosbox_slots.py:357-365 | 保留 | |
| 上限大於 4 時保存原版結果的工具拒絕產生 | repo tools/wgd/origcache.py:49,143-149,190；repo tools/emu/battlesnap.py:242；repo tools/state_snap/state_snap.py:335 | 修改 | 原來沒有寫，但這是改上限的人會碰到的限制 |

## L39-39 1:326689ace8b9

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 前一個程序（含子程序）還在時被拒 | repo tools/dosbox_slots/dosbox_slots.py:266-271,390-395 | 保留 | |

## L40-40 1:f499a21734c3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 先結束程序並等它們結束，再解除鎖 | repo tools/dosbox_slots/dosbox_slots.py:273-285,397-412 | 保留 | |
| 30 秒還沒結束就丟出例外，鎖仍解除 | repo tools/dosbox_slots/dosbox_slots.py:57,276-285,399-409 | 修改 | 原寫「一定已經不在」；補上逾時的例外情形 |

## L41-41 1:dc8e5fc2345c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 鎖由作業系統解除；job 的 handle 關閉時程序全部結束；暫停建立後才放進 job | repo tools/dosbox_slots/dosbox_slots.py:130-138,220-264 | 修改 | 原來多一句「所以名額釋放後不會有 DOSBox-X 留著」；持有者被強制結束時沒有等待子程序結束的步驟，不能保證這個先後，刪去 |

## L42-42 1:820425373e56

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各啟動點的逾時從取得名額後起算 | repo tools/wgd/dosrun.py:82-90；repo tools/key_timing/key_timing.py:166-170；repo tools/fd2_build/build_fd2.py:388-394；repo tools/fd2_play/build_replay.py:217-223；repo tools/fd2_play/run_play.py:176-181；repo tools/code_emit/build_test.py:272-317；repo tools/shared_cache/shared_cache.py:294-299；repo tools/compiler_id/compile.py:117-122；repo tools/ail_extract/sound_run.py:121-128；repo tools/t108_86box/build.py:54,92-95 | 修改 | 刪去逐一列舉與 `build_test.py` 寫出 `testmain.c` 的時機，後者寫在 `tools/code_emit/build_test.md` |

## L43-43 1:7694471b2ff3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 環境變數、不另取名額、不寫紀錄、輪流使用 | repo tools/dosbox_slots/dosbox_slots.py:55,61-62,351-353,369-373,383-388 | 保留 | |
| 主線建置的用法 | repo tools/shared_cache/shared_cache.py:62,284-299；repo tools/fd2_build/build_fd2.py:56-59 | 保留 | |

## L47-57 10:77d1cd406919

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 紀錄檔、分隔、欄名列與 waits.lock | repo tools/dosbox_slots/dosbox_slots.py:52-54,295-307 | 保留 | |
| 各欄的內容 | repo tools/dosbox_slots/dosbox_slots.py:54,355-373；run 讀真正的 waits.tsv 前 4 行，欄名與內容相符 | 保留 | |

## L59-59 1:76d13b2b66b0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| waits 的彙總、--by 與 --since | repo tools/dosbox_slots/dosbox_slots.py:310-329,456-459,471-479；run `python tools/dosbox_slots/dosbox_slots.py waits --by nope`，exit 2 並列出可用的欄 | 保留 | |
| 沿用名額的子程序不寫紀錄 | repo tools/dosbox_slots/dosbox_slots.py:351-353,369-373 | 保留 | |

## L61-61 1:1ee1bff5d7e1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| probe 的 --tool 與設定檔位置 | repo tools/dosbox_slots/dosbox_slots.py:60,428-445,460-462 | 修改 | 原來沒有寫，補上 |

## L65-73 6:8c14a073898a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 掃描的範圍與副檔名，結果必須正好等於豁免清單 | repo tools/dosbox_slots/test_dosbox_slots.py:38,99-118,384-389；run 以測試的 `direct_launchers()` 掃描，與 exempt.tsv 的 6 列相同 | 保留 | |
| 各種檔案的判斷規則 | repo tools/dosbox_slots/test_dosbox_slots.py:62-69,76-96,361-382 | 修改 | 原寫「以 `\dosbox-x.exe` 結尾的路徑」；規則也認 `/` 與沒有 `.exe` 的路徑 |
| 只提到 DOSBox-X 的訊息不算 | repo tools/dosbox_slots/test_dosbox_slots.py:66,370-373 | 保留 | |
| 不得取用的模組內部 | repo tools/dosbox_slots/test_dosbox_slots.py:70-73,391-395；run 以 `SLOT_INTERNALS` 掃描 repo，沒有其他 script 使用 | 保留 | |
