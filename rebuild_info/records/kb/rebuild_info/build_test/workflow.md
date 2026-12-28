# rebuild_info/build_test/workflow.md

判斷者：agent
commit：f9e18c141

## L3-4 2:59a02e63067b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 本檔的範圍：建置、實跑、定位 | repo rebuild_info/build_test/workflow.md | 修改 | 原寫「記錄方法論與實測得到的結論」並以反引號列出來源；改成直接說明內容，連結改成 Markdown |
| 解過的問題在另一份文件 | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原在文末的交叉引用 |

## L8-14 6:ff212a73d02e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一份 src/ 主要有三種建置，編譯器與基本的編譯旗標相同 | repo tools/fd2_play/build_replay.py:46-67；repo tools/code_emit/build_test.py；repo tests/dosbox.conf:20-21；repo tools/fd2_build/build_fd2.py:91-118 | 修改 | 原寫「兩種連結」，漏了 replay 建置；計時與函式比對另有可攜 C 版的建置，所以寫「主要」。replay 與測試建置在相同的旗標之後另加自己的標頭路徑 |
| 編譯旗標的正本 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來沒有指出旗標在哪裡說明 |
| 正式建置只有 src/ 與程式庫，進入點是 src/life/main.c 的 main | repo tools/fd2_build/build_fd2.py:203-240；src src/life/main.c:55-60 main | 修改 | 原寫用途是「放進 fd2_game_files/ 實機跑」，這會蓋掉未修改的原版，見實跑一節 |
| replay 建置另加 tests/play/、定義 FD2_REPLAY，保留 main | repo tools/fd2_play/build_replay.py:4-11 | 修改 | 原來沒有這一列 |
| 測試建置另加 tests/，進入點是 testmain.c 的 main，測亂數、存檔加解密與查表 | repo tests/testmain.c:18-37；repo tests/build.bat；repo tests/test.lnk | 修改 | 原寫測 table / audio / battle / save 等；現在的套件只有 battle/btlrng、save/savecsum、table/table |

## L18-20 3:2233c6c61fc6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| main 由 __CMain 呼叫 | ghidra 0x45D8C __CMain；ghidra 0x25BF4 main | 修改 | 原寫「CRT cmain386 契約」與「cstart 的 __CMain」；改寫成呼叫者與位址 |
| 名稱必須是 main，是唯一沒有 fd2_ 前綴的遊戲函式 | src src/life/main.c:55-60 main；repo CLAUDE.md | 保留 | |
| 測試建置以 -Dmain=fd2_main 編 life/main.c | repo tests/build.bat；repo tests/genbuild.py:130-143 | 保留 | |
| 正式建置與 replay 建置不加這個選項 | repo tools/fd2_build/build_fd2.py:227-240；repo tools/fd2_play/build_replay.py:10-11；run 讀正式建置的 build.bat，life\main.c 那一行沒有 -Dmain | 修改 | 補上 replay 建置 |

## L24-35 9:eeeab1476d00

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| build_fd2.py 編譯 src/ 並連結，輸出到 workspace/fd2_build/exe/out/FD2.EXE | repo tools/fd2_build/build_fd2.py:330-416；run `python tools/fd2_build/build_fd2.py`，exit 0，FD2.EXE 354631 byte，與 baseline 相同 | 修改 | 原註解沒有寫輸出位置 |
| analyze_undefined.py 分類 undefined symbol | repo tools/fd2_build/analyze_undefined.py:49-105；run 以目前的建置輸出執行 analyze_undefined 的 main()（輸出檔改到別處），0 個符號，另以編造的輸出執行，依五類分開 | 保留 | |
| 編譯與連結不使用 tests/，連結後的關卡讀 tests/asm_align/ | repo tools/fd2_build/build_fd2.py:4-21,412-415 | 修改 | 原寫「零 tests/ 依賴」；組語逐條比對關卡會讀判斷者紀錄 |
| 結束碼 0 的條件 | repo tools/fd2_build/build_fd2.py:385-416 | 修改 | 原來沒有寫 |
| 引用了卻沒有定義的符號回報成 undefined，沒有被引用的缺漏不會出現 | repo tools/fd2_build/build_fd2.py:274-281；repo tools/fd2_build/test_build_fd2.py:210-214 | 修改 | 原寫這份清單是「還缺哪些東西」的權威名單；連結器只看得到有被引用的符號 |
| 分類與引用它的檔案 | repo tools/fd2_build/analyze_undefined.py:49-105 | 修改 | 原寫每一類都帶「誰引用」；程式庫函式只印數量，其餘各類的引用者寫在 game_worklist.tsv |
| 連結設定、三個程式庫、ailv3.lib 的外部符號 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來重述 system dos4g 不會自動帶進程式庫、不下 FAR_DATA 等內容 |

## L39-42 3:77b3f5bce360

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 複製整個遊戲資料夾，在複本中換上建置的 FD2.EXE | repo tools/wgd/dosrun.py:35-46；repo tools/fd2_play/run_play.py:49-69 | 修改 | 原寫把產出的 FD2.EXE 複製到 fd2_game_files/FD2.EXE。那裡必須是未修改的原版，照做會讓差分測試的正解變成重建版 |
| fd2_game_files/FD2.EXE 是差分測試的正解 | repo tools/wgd/dosrun.py:28-29；run `sha256sum`，fd2_game_files/FD2.EXE（357074 byte）與建置的 FD2.EXE 不同 | 修改 | 新增的警告，理由同上 |
| 遊戲執行時在所在的資料夾寫入存檔與暫存檔 | repo tools/wgd/dosrun.py:31-32；repo tools/fd2_play/run_play.py:55-58 | 修改 | 新增；說明為什麼要用複本 |
| 音效需要的模擬音效卡設定 | repo rebuild_info/ail/build_quirks.md；run python tools/snd_kbd_diag/run_sfxdiag.py 5 與 7，BLASTER 的 I 是 5 或 7 都有聲音 | 修改 | 原寫 `BLASTER` 要與音效卡設定一致，不成立 |

## L46-62 12:09f963208dac

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 主要的定位方法是反組譯目的檔與原版比對，不在主機上執行 Watcom | repo tools/compiler_id/cid.py:289-303；commit a9b772ea1；commit a1956966e | 保留 | |
| fndiff.py 列出指名函式與原版不同的指令 | repo tools/compiler_id/fndiff.py:1-25；run `python tools/compiler_id/fndiff.py fd2_cursor_move_down`，兩邊 23 條、不同 0，`fndiff.py fd2_pan_cursor_to_char` 印出不同的段落與原版位址 | 修改 | 原寫用 survey.py、explain.py。survey.py 給的是距離與特徵計數，explain.py 比的是兩次建置，都不是列出一個函式與原版的差別 |
| 不比較跳躍、呼叫的目的地與 fixup 指向的符號 | repo tools/compiler_id/cid.py:98-108；repo tools/compiler_id/fndiff.py:20-24 | 修改 | 原來沒有寫這個限制；位址歸錯符號的問題因此要用 WDISASM |
| 其他比對工具 | repo tools/compiler_id/_index.md | 改成連結 | 原是反引號檔名 |
| WDISASM 在 DOSBox-X 內執行，印到標準輸出，呼叫與全域以符號名稱顯示 | repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py:531-545,581-611；ext Watcom 9.5a 的 BINB\WDISASM.EXE；run 讀 WDISASM 產生的列表，`call __CHK` 與 `mov eax,g_u7` 都是名稱 | 修改 | 補上看得到符號名稱，這是它與 fndiff.py 的差別 |
| 先切換到 src/ 以外的磁碟 | repo tools/src_ghidra_refine/proto_asmalign_tailmerge_probe.py:607-610 | 修改 | 新增；WDISASM 會在目前的資料夾留下工作檔 |
| 哪些問題能這樣看出來 | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原來重述音效、開場與商店三個案例 |
| 每次建置都輸出 map，可看全域的次序與相鄰 | repo tools/fd2_build/build_fd2.py:203-224,436；run 讀正式建置的 fd2.map，列出每個符號的位址 | 保留 | |
| 靠 map 驗證過的實例 | commit 329ca2abb；commit 4ca8ad0e4；repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原寫「炙焰刀 array 反序、union REGS 相鄰」；法術的正名是熾炎刀 |

## L66-73 7:541a56b943a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| build_test.py 的旗標、欄位與判定 | repo tools/code_emit/build_test.md | 改成連結 | 原來重述紀錄檔的注入方式、掃描的字串與三種訊號的細節 |
| 編譯、連結並執行，結果以 JSON 印出 | repo tools/code_emit/build_test.py:189-204,433-458 | 保留 | |
| 三種結束訊號，都沒有時到 --timeout | repo tools/code_emit/build_test.py:308-344；commit 9a9e2e71c | 修改 | 原來沒有寫逾時 |
| 不要加等待、重試或分段執行 | repo tools/code_emit/build_test.py:8-13 | 修改 | 原寫「無 stale-cache / DPMI-OOM 問題，不要加 copy→rename / sleep / 兩段式 session」；改成一般的說法 |
| 存取錯誤可能讓 DOSBox-X 跳出視窗而停住，dosbox_fault 取自紀錄檔 | repo tools/code_emit/build_test.py:122-127,389-410；commit b6d7f1308 | 修改 | 原以已退役的 cinematic 測試說明；改成一般的說法 |
| 遊戲檔從 fd2_game_files/ 複製到 tests/OUT/ | repo tools/code_emit/build_test.py:79-102,257-258 | 修改 | 原來列出 11 個檔名並寫「reviewer checklist 強制」；檔名以工具為準，那份 checklist 屬於已完成、不再執行的 workflow |
| 必須讀真檔，不能造假檔或刪除真檔 | repo tools/code_emit/build_test.py:79-91 | 保留 | |

## L77-79 3:b7de21077b20

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| snd_kbd_diag 是音效的診斷工具 | repo tools/snd_kbd_diag/_index.md | 改成連結 | 原來以表格逐支重述用途，其中「用 FD2 編譯參數」不正確：run_sfxdiag.py 另加 -s、-ms、-d0，也不用 -fp5 |
| stkdiag 找出觸發堆疊探測的函式 | repo tools/stkdiag/_index.md | 改成連結 | 原寫「重現 stack-probe 誤判」；它印出觸發的函式位址，不重現問題 |
| 堆疊探測的背景 | repo rebuild_info/build_test/playtest_bugs.md | 改成連結 | 原寫「見 G 類 bug」 |
| 共通陷阱 | repo rebuild_info/build_test/toolchain_quirks.md | 改成連結 | 原在文末的交叉引用 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 「補齊後即最終建置」 | run `python tools/fd2_build/build_fd2.py`，0 undefined | 刪除 | 已經補齊，是過程的敘述 |
| 會交回批次檔的當機約 2 秒內偵測到、heartbeat 要關檔才會寫到主機 | commit 9a9e2e71c | 刪除 | build_test.py 的內部機制，寫在工具自己的文件與註解 |
| 文末的交叉引用清單 | repo rebuild_info/build_test/_index.md；repo tools/_index.md | 刪除 | 與正文的連結重複；其餘是與本流程無關的索引 |
