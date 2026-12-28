# tools/code_emit/build_test.md

判斷者：agent
commit：4dfd5c7a1

## L3-3 1:0cd613ff294c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩支工具的用途 | repo tools/code_emit/build_test.py:198-460；repo tools/code_emit/unit_scope.py:147-218 | 保留 | |
| 什麼時候要跑、怎樣算通過 | repo rebuild_info/verification.md | 改成連結 | 原來在這裡另寫一套 merge gate 規則，與 verification.md 不一致（見「刪除」） |
| 有哪些測試、建置設定由哪支腳本產生 | repo tests/_index.md | 改成連結 | 原來在這裡重述測試架構、where.py 與 genbuild.py 的用法 |

## L7-13 5:3718c5a7b499

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指令與旗標 | repo tools/code_emit/build_test.py:199-213；run `python tools/code_emit/build_test.py`，exit 0，gate_pass 為 true，30 項通過、0 項失敗；run `python tools/code_emit/build_test.py --help`，旗標與文件相同 | 修改 | 原來沒有完整的指令，也沒有寫 --poll 與 --changed |
| 編譯整個 src/ 與全部測試檔、連結、執行，結果印成 JSON 並寫到 last_build.json | repo tools/code_emit/build_test.py:435-460；repo tests/genbuild.py:122-165 | 修改 | 補上 last_build.json |
| 每次從頭編譯，開始時刪掉 tests/OUT 中遊戲檔以外的檔案，所以不能同時跑兩份 | repo tools/code_emit/build_test.py:249-264 | 修改 | 新增不能同時跑的限制；兩份會互相刪掉對方的輸出 |
| 需要 DOSBox-X 與 Watcom，後者的位置可用 WATCOM 指定 | repo tools/code_emit/build_test.py:67-76,310 | 修改 | 新增 |

## L15-17 3:b5a4a4761c04

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --only 只執行名稱或路徑含這個字串的套件，仍編譯全部檔案，沒有符合時不啟動 | repo tools/code_emit/build_test.py:206-212,229-245；run `python tools/code_emit/build_test.py --only table/table`，exit 0，only_runners 只有 run_table_table_tests，19 項通過、0 項失敗，gate_pass 為 true，跑完 tests/testmain.c 與進版控的內容相同 | 修改 | 補上區分大小寫與例子；原來寫成某個修復階段用的功能 |

## L18-23 5:c9008e65bab6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| --timeout 預設 300，從取得名額後起算 | repo tools/code_emit/build_test.py:202,281,300,322 | 保留 | |
| --poll 預設 2；--hang-stall 預設 20；--changed 只寫進 JSON | repo tools/code_emit/build_test.py:200-205,345,444 | 修改 | 補上 --poll 與 --changed |
| --only 暫時改寫 testmain.c，結束時還原 | repo tools/code_emit/build_test.py:229-245,273-289 | 保留 | |
| 來不及還原時用 genbuild.py --apply 重新產生 | repo tests/genbuild.py:207-214,238-246；run 在記憶體中把 testmain.c 濾成只剩一個 runner 後交給 gen_testmain()，結果與完整的檔案相同，gen_all() 產生的四個檔也與現況相同 | 保留 | |

## L27-32 4:bc4d0ccf6267

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器與旗標取自 build_fd2.py | repo tools/code_emit/build_test.py:47-60,132-161；repo tools/fd2_build/build_fd2.py:97-119,148-154 | 保留 | |
| build.bat 的編譯器不同、少了旗標或多了旗標時不啟動 | repo tools/code_emit/build_test.py:165-186,217-219；run 把 build.bat 的內容在記憶體中改成錯的編譯器與缺少 -4s 後呼叫 build_bat_problems()，三處都列出，現況的 build.bat 沒有問題；run `python tools/fd2_build/test_build_fd2.py`，19 項通過，其中 test_unit_test_bat_with_an_option_too_many_is_reported 加入多餘的旗標 | 保留 | |
| dosbox.conf 少了任何一支編譯器的標記行時不啟動 | repo tools/code_emit/build_test.py:148-160；run 對刪掉 WCC386 那一行的副本呼叫 gen_run_conf()，拒絕並指出 WCC386 | 保留 | |
| dosbox.conf 是模板，實際用 run.conf，掛載路徑指向這個 checkout | repo tools/code_emit/build_test.py:116-162；run gen_run_conf() 產生的內容中 C、E、F 磁碟是這個 checkout 的 src、tests、libs | 保留 | |

## L36-41 4:4f1b5eaccae4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 遊戲檔複製到 tests/OUT，清單是 GAME_FILES，來源是 game_dir() | repo tools/code_emit/build_test.py:64,79-102,266-267；repo tools/shared_cache/shared_cache.py:104-108 | 修改 | 原寫「8 個遊戲檔」，GAME_FILES 有 11 個；改成指向清單，不寫個數 |
| 只有不存在或大小不同才複製，內容改了而大小不變時不會換回來 | repo tools/code_emit/build_test.py:98-100 | 修改 | 補上只看大小的後果 |
| 來源缺檔時不停下，只列在 missing_game_files | repo tools/code_emit/build_test.py:95-97,442 | 修改 | 新增 |
| 讀檔的函式怎樣測試 | repo rebuild_info/build_test/workflow.md | 改成連結 | 原來重述必須讀真檔、禁止假檔的規則，並引用已不執行的 reviewer checklist 與 repo 以外的筆記 |

## L45-50 5:8b06bae44e21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DONE.TXT 出現、DOSBox-X 結束、HB.TXT 停止更新、到了 --timeout，四者之一 | repo tools/code_emit/build_test.py:322-345；repo tests/genbuild.py:157-165 | 修改 | 原寫三種訊號，漏了逾時 |
| 每個測試開始時把名稱寫進 HB.TXT 再關閉 | repo tests/include/testharn.h:13-16,65-69；repo tests/testglob.c:17-25；commit 9a9e2e71c | 修改 | 原來另以很長的篇幅說明檔案快取，縮成結論 |
| 編譯階段沒有 HB.TXT，卡住時只能等到逾時 | repo tools/code_emit/build_test.py:249-264,329-344 | 修改 | 新增 |

## L54-72 17:6d20c4e6444e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 通過的條件是 gate_pass 為 true | repo tools/code_emit/build_test.py:414-415；repo rebuild_info/verification.md:522 | 修改 | 原寫合併時只看 error_count 與 warning_count 是 0、忽略執行階段的失敗；現行規則是 gate_pass 為 true 且 tests_failed 為 0，gate_pass 已包含後者 |
| 結束碼 0、2、1 | repo tools/code_emit/build_test.py:215-219,238,460 | 修改 | 新增；原來沒有寫結束碼 |
| gate_pass、build_ok（沒有編譯與連結錯誤）、done、failure_mode、hung_test | repo tools/code_emit/build_test.py:323-353,414-440；commit 9a9e2e71c | 修改 | 補上 build_ok、done 與各個 failure_mode 的條件 |
| errors 收編譯器的 Error! 與連結器的 Error(編號)，warnings 只收編譯器的 Warning!，Warning(1027) 不算 | repo tools/code_emit/build_test.py:189-195,365-370；repo tools/code_emit/test_build_test.py；run 對自編的五行訊息與實際的 BUILD.OUT 呼叫 diagnostics()，前者收到兩個錯誤、一個警告，後者有 70 個 Warning(1027) 而錯誤與警告都是 0 | 修改 | 原來只說連結器的重複定義警告不算；補上連結器的錯誤也算進 errors |
| 重複定義的警告 | repo rebuild_info/build_test/toolchain_quirks.md | 改成連結 | 原來只說是 testglob.c 的替身造成的；為什麼照樣能連結、哪一個定義生效由那一節說明 |
| tests_passed、tests_failed、crash_dump、兩個 tail | repo tools/code_emit/build_test.py:370-389 | 保留 | |
| dosbox_fault 有內容時 hang 可能其實是存取錯誤 | repo tools/code_emit/build_test.py:391-412；commit b6d7f1308 | 修改 | 原以已退役的 cinematic 測試為例；改成一般的說法 |
| staged_game_files、missing_game_files、only_runners、elapsed_sec | repo tools/code_emit/build_test.py:300,349,441-445 | 修改 | 原來只提到 only_runners |
| 完整輸出在 tests/OUT，目的檔在 obj | repo tests/genbuild.py:122-165；repo tools/code_emit/build_test.py:131,304；run `ls tests/OUT`，列出的檔都在 | 保留 | |

## L76-76 1:e9fd715d2bec

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 單元測試整個跑或整個不跑 | repo tools/code_emit/build_test.py:224-245；repo tools/code_emit/unit_scope.py:203-218 | 保留 | |

## L78-83 5:f5c4475cf974

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| check 與 scope 的指令和旗標 | repo tools/code_emit/unit_scope.py:168-178；run `python tools/code_emit/unit_scope.py check --help`，旗標與文件相同 | 保留 | |
| check 讀 compare.json 與原始碼改動，印出判定與理由並寫檔，--run 在 RUN 時接著執行 build_test.py | repo tools/code_emit/unit_scope.py:187-218；run `python tools/code_emit/unit_scope.py check <compare.json> --run`，用改了道具效果表的比對結果，印出 RUN、受影響的函式與表，接著印出 build_test.py: PASS, 30 passed, 0 failed，exit 0 | 保留 | |

## L84-92 7:a97fbeb6d85b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| scope 列出受測範圍，BUILD 可用資料夾、commit、base | repo tools/code_compare/code_compare.py:1174-1197；run `python tools/code_emit/unit_scope.py scope workspace/fd2_build/exe`，exit 0，列出受測函式 16 個、表 23 個 | 修改 | 補上 BUILD 的寫法 |
| 結束碼 0、1、2 的意義 | repo tools/code_emit/unit_scope.py:138-144,179-200,203-218；run `python tools/code_emit/unit_scope.py check nosuch.json`，exit 2；run check 加上 --base nosuch，exit 2 | 修改 | 補上 RUN 而沒有加 --run 時也是 0、沒有產生結果時是 1 |

## L96-99 3:539f2bb70a61

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 每次從測試原始碼與新建置求出，註解與字串不算 | repo tools/code_emit/unit_scope.py:57,65-71,82-103；repo tests/genbuild.py:60-69 | 保留 | |
| 受測函式 | repo tools/code_emit/unit_scope.py:86,90-102；repo tools/asm_align/asm_align.py:731-732 | 保留 | |
| 表包含下方與上方最近的資料符號，會多列相鄰的資料 | repo tools/code_emit/unit_scope.py:87,97-98；run `python tools/code_emit/unit_scope.py scope workspace/fd2_build/exe`，表中有測試沒有用到的 data_fd2_audio_bgm_last_set_track_id 等 | 修改 | 原寫這個做法與 code_compare 判定受資料影響的規則一致；那邊取的是「所在資料區段的起點」與上方最近符號，不完全相同，所以刪掉這個說法 |

## L103-112 7:d14c8ab8d420

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種 RUN 的情形，其餘 SKIP | repo tools/code_emit/unit_scope.py:147-156；run 對三份 compare.json 執行 check，受測函式、表與測試建置的輸入都各自列出 | 保留 | |
| 受影響函式的定義 | repo tools/code_compare/code_compare.py:1200-1205 | 保留 | |
| 內容不同或新增的資料區段中有表 | repo tools/code_emit/unit_scope.py:82-103,150-153 | 修改 | 原寫也包括刪除的資料區段；表的名稱取自新建置，被刪除的名稱不會在裡面，那種情形由下一項「名稱在新建置中不存在」列出 |
| 套件檔提到的名稱在新建置中不存在 | repo tools/code_emit/unit_scope.py:88-89,154 | 保留 | |
| 哪些檔案是測試建置的輸入，只改註解也算 | repo tools/code_emit/unit_scope.py:106-107,129-135；commit 9bfbfc76c；run 套件檔只有這個 commit 的註解改動時執行 check，結果是 RUN | 修改 | 補上只改註解也算 |
| 只改原型的回傳型別時機器碼不變而替身編譯不過 | repo tools/code_emit/unit_scope.py:23-29；repo tools/code_emit/test_unit_scope.py:88-90；repo tests/testglob.c:27-41 | 保留 | |
| 改動的範圍與 base 的預設 | repo tools/code_emit/unit_scope.py:111-126；run 在暫存的 git repo 把 src/include/x.h 移到 src/x.h 後呼叫 changed_paths()，新舊兩個路徑都列出，前者算測試建置的輸入 | 保留 | |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 合併時只看編譯錯誤與警告，執行階段的卡住與失敗忽略 | repo rebuild_info/verification.md:522 | 刪除 | 已過時；現在單元測試必須全部通過 |
| 不存在 stale-cache 與 DPMI-OOM 問題，舊文件誤判 | repo rebuild_info/build_test/workflow.md:66-71 | 刪除 | 是過去判斷的經過，不是結論；不要加等待或重試的規則在 workflow.md |
| DOSBox-X 結束約 2 秒內就偵測到 | repo tools/code_emit/build_test.py:203,345 | 刪除 | 由輪詢間隔決定，已寫 --poll 的預設值 |
| 嚴禁手改 build.bat、test.lnk、testmain.c；路徑佈局 | repo tests/_index.md；repo tests/genbuild.py:122-165 | 刪除 | 不能手改的規則在 tests/_index.md；輸出位置併入「結果」一節 |
| 「single source of truth」、逐套件修復的階段說明 | repo tools/code_emit/build_test.py:198-213 | 刪除 | 流水帳 |
