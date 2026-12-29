# tools/fd2_build/usage.md

判斷者：agent
commit：2bd9a0c0d

## L3-7 3:21c36455d45d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 檔案清單與指令 | repo tools/fd2_build/_index.md | 改成連結 | 本檔的內容原來都在 `_index.md`，拆開後互相連結 |
| 編譯來源樹的每個 .c，與 ailv3.lib 和 Watcom 程式庫連結，再檢查 | repo tools/fd2_build/build_fd2.py:155-160,180-240,420-428 | 保留 | |
| DOSBox-X silent 模式；Watcom 的位置取自 WATCOM，否則家目錄的預設位置 | repo tools/fd2_build/build_fd2.py:53,388-389 | 修改 | 原來沒有寫環境變數 |
| 每次都重新編譯；同樣的輸入產生相同的 EXE | repo tools/fd2_build/build_fd2.py:375-384；run 重新執行正式建置，`FD2.EXE` 的 sha256 與 baseline 相同 | 保留 | |

## L9-15 7:661a5dc51089

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各選項的作用與預設值，逾時從取得名額後起算，工具名 build_fd2 | repo tools/fd2_build/build_fd2.py:54,386-396,431-448；run `python tools/fd2_build/build_fd2.py --help`，選項相同 | 保留 | |
| 哪些建置可以不跑關卡 | repo tools/asm_align/_index.md | 改成連結 | 原來只寫「程式碼本來就不是比對對象的建置」，名單的正本在那裡 |

## L17-17 1:7b31a808d820

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四個選項是跨 commit 的約定 | repo tools/shared_cache/shared_cache.py:62-63,274-299 | 保留 | |

## L19-29 9:5b260ac92a5e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 建置資料夾的檔案 | repo tools/fd2_build/build_fd2.py:360-374；run 列出正式建置的資料夾，這些檔案都在 | 修改 | 原來只寫 EXE 與 map |
| 目的檔的命名規則 | repo rebuild_info/src_map.md | 改成連結 | 原來只寫「去底線取 8」，沒有寫重複時加數字 |
| 四個磁碟的掛載 | repo tools/fd2_build/build_fd2.py:257-262；run 讀正式建置的 `fd2build.conf`，相同 | 修改 | 原來只寫 `D:` 與 `F:` |

## L31-41 8:06d9888a1b7c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 有 EXE、沒有未定義的符號、錯誤與警告 | repo tools/fd2_build/build_fd2.py:274-312,398-421 | 保留 | |
| 編譯器報錯時仍可能寫出目的檔 | repo tools/fd2_build/test_build_fd2.py:239-250；commit d6fc72239 | 保留 | |
| 公開符號以 C++ 寫法出現就失敗 | repo tools/fd2_build/build_fd2.py:315-325,422-423；repo tools/fd2_build/wlink_map.py:115-121 | 保留 | |
| 程式碼物件中由來源樹編譯的模組只有函式，vendor 檔不檢查 | repo tools/fd2_build/build_fd2.py:328-339；repo tools/fd2_build/wlink_map.py:128-151；run 對正式建置的 map 執行檢查得 0 筆，不給 vendor 名單時得 18 筆，都屬於 vendor 模組 | 保留 | |
| const 的寫法 | repo rebuild_info/src_conventions.md | 改成連結 | 原來重述 WPP386 把這種全域放進程式碼段的原因，正本在那裡 |
| 關卡通過才是 0；--no-gate 只略過關卡；前面不過時後面不執行 | repo tools/fd2_build/build_fd2.py:420-428,447 | 修改 | 補上各項檢查的先後 |

## L45-54 8:0bcc8272a281

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器與旗標的表 | repo rebuild_info/link/wlink_settings.md | 改成連結 | 原來重複列出表的內容與依據 |
| 四列函式的傳回值，不在 src/ 的檔用預設編譯器 | repo tools/fd2_build/build_fd2.py:97-132,147-153 | 保留 | |
| 編譯 src/ 的工具由此取用 | repo tools/fd2_play/build_replay.py:130-131；repo tools/compiler_id/compile.py:150,170；repo tools/ail_extract/src_pool.py:57；repo tests/genbuild.py:140-142 | 保留 | |
| 改表後以 genbuild.py --apply 重新產生 build.bat；用錯編譯器、少了旗標或多了旗標時 build_test.py 停下 | repo tests/genbuild.py:140-142,249-262；repo tools/code_emit/build_test.py；run `python tools/fd2_build/test_build_fd2.py`，19 項通過，其中 test_unit_test_bat_with_an_option_too_many_is_reported 加入多餘的旗標 | 修改 | 原來只寫 `build_test.py` 會再核對，沒有寫改表後要做什麼，也沒有寫 `build_bat_problems()` 檢查什麼 |

## L56-66 10:6b7ce98953a4

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| build() 的參數 | repo tools/fd2_build/build_fd2.py:342-370,422-427 | 保留 | |
| extra_cf、extra_objs 的例子 | repo tools/timing/timing.py:102-115；repo tools/wgd/blockcov.py:571-573 | 保留 | |
| gate 可以給的值 | repo tools/asm_align/_index.md | 改成連結 | 原寫只能給（函式名單, 例外紀錄）；也可以再加不會返回名單 |

## L70-73 3:d8c6a26b11af

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 四種旗標的意思 | run 讀正式建置的 map 開頭的圖例：`* = unreferenced symbol`、`+ = symbol only referenced locally`、`s = symbol is static` | 修改 | 原來沒有寫 `+` 的意思 |
| 兩種寫法與例子 | repo tools/fd2_build/wlink_map.py:1-28；repo tools/fd2_build/test_wlink_map.py:23-73；run 讀正式建置的 map，唯一的 C++ 寫法是 static 的 `cutscene_event_script_data[]` | 修改 | 原文的例子 `g_ani_cursor` 現在不是這種寫法，換成現有的符號 |

## L75-86 9:dd36e46edd37

commit：0fe6adac5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 各函式的作用，讀不懂的行丟出 MapError | repo tools/fd2_build/wlink_map.py；run `python tools/fd2_build/test_wlink_map.py`，16 項通過 | 修改 | 補上 `identifier()` |
| 程式碼物件的檢查怎樣認定模組與函式 | repo tools/fd2_build/wlink_map.py | 修改 | 函式名稱的樣式刪去 `crt_equivalent_*` |
| 兩個不用它的工具只讀 C 寫法的公開符號 | repo tools/emu/symbols.py:110,113-126；repo tools/wgd/snapshot.py | 保留 | |
| 必須留在這個資料夾 | repo tools/shared_cache/shared_cache.py:62,262-271 | 保留 | |

## L90-90 1:163f66da4ab7

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸入、五類、畫面與檔案的輸出 | repo tools/fd2_build/analyze_undefined.py:20-80；repo tools/fd2_build/test_build_fd2.py:220-237；run 對目前的正式建置執行，各類都是 0，輸出檔只有表頭 | 修改 | 原寫輸出「為空」，其實有表頭；刪掉已不存在的對帳 |

## L94-94 1:d797ce0c7f10

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩邊的來源、可以給另一份 map、結束碼都是 0 | repo tools/fd2_build/crt_modules.py:23-57；run 給一份較舊建置的 map，列出 7 個模組與它們的函式，結束碼 0 | 修改 | 補上參數、輸出與結束碼 |
| 只含資料的模組看不到 | repo tools/fd2_build/crt_modules.py:4-8 | 保留 | |
| 只靠編譯器引用帶進來的模組 | repo rebuild_info/crt/symbol_inventory.md | 改成連結 | 原來就是一句指向；改成可以點的連結 |
