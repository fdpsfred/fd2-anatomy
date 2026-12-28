# tools/wgd/blockcov.md

判斷者：agent
commit：631082835

## L5-5 1:a6c03b0576d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 同一份 src/、同一套旗標的正式建置，連結時多加產生的 `fd2bb.obj` | repo tools/wgd/blockcov.py；repo tools/fd2_build/build_fd2.py；run 比較兩支建置的 `fd2.lnk` 與 map，只多 `fd2bb.obj` 的 `COVT` 與 `XI` 一筆 | 保留 | |
| 在 `main` 之前把 `fd2_*` 與 `main` 每個基本區塊的第一個 byte 換成 `INT 3`，第一次執行時記下、寫回並繼續 | repo tools/wgd/blockcov.py；ghidra 0x45D9A __InitRtns | 保留 | |
| 位元圖在執行中的映像裡，從快照讀出 | run `python tools/wgd/blockcov.py read workspace/wgd/ch01_new_game/time_blockcov`，1436 個區塊、108 個函式，exit 0 | 保留 | |

## L7-14 7:a05c0a3f426d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 平常經由 `cases.py run --cov` 或 `select --run` 使用 | repo tools/wgd/cases.py | 保留 | |
| `build` | run `python tools/wgd/blockcov.py build`，兩支建置與全部檢查通過，exit 0 | 保留 | |
| `read RUN_DIR` | run `python tools/wgd/blockcov.py read workspace/wgd/ch01_new_game/time_blockcov`，寫出 `blocks.json`，exit 0 | 保留 | |
| `verify 案例 ... [--jobs 3]` | repo tools/wgd/blockcov.py；run `python tools/wgd/blockcov.py verify ch01_new_game --jobs 3`，3/3 一致、名單相同，exit 0 | 修改 | 原來沒說它會先重新建置；程式先呼叫 `build` |
| `timing 案例 [--rounds 2]` | repo tools/wgd/blockcov.py；run `python tools/wgd/blockcov.py timing ch01_new_game --rounds 2`，兩輪各印出兩邊的牆鐘與 tick，exit 0 | 修改 | 原來沒說它會先重新建置 |

## L16-19 4:5e8afc138a91

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 參考建置是同一份 src/ 的正式建置，區塊起點從它求出 | repo tools/wgd/blockcov.py；run 它的 `FD2.EXE` 與正式建置的 sha256 相同 | 保留 | |
| 輸出位置與 `blockcov.json` 的內容 | repo tools/wgd/blockcov.py；run 讀 `blockcov.json`，兩個 sha256 與兩支 EXE 相符，有區塊起點與指紋 | 修改 | 原寫「輸出在 ref/out/ 與 cov/out/」，沒說哪一個是哪一支，也沒說 `blockcov.json` 在哪裡 |
| `RUN_DIR` 是 `workspace/wgd/<案例>/<tag>`，跑的必須是上一次 `build` 的 EXE | repo tools/wgd/blockcov.py | 保留 | |
| 要在比對之前讀，比對通常會刪掉 `last.sav` | repo tools/wgd/wgd.py | 修改 | 原寫比對一定會刪；不一致而且該邊沒有那個檢查點的快照時會留下，`wgd.py compare --keep-snapshots` 也不刪 |
| `functions`、`partial`、`hits` 的意思 | repo tools/wgd/blockcov.py | 修改 | 補上「進入過」指入口區塊執行過 |
| `verify` 的結束碼、`verify.json` 與 `timing_<案例>.json` | repo tools/wgd/blockcov.py | 修改 | 原來沒寫輸出與結束碼 |
| `timing` 量測時不要有其他重負載 | run `python tools/wgd/blockcov.py timing ch01_new_game --rounds 2` 在有其他工作時執行，區塊涵蓋率版兩輪是 40.5 與 74.8 秒 | 修改 | 新增的注意事項 |

## L21-21 1:1e277a89a629

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 程式碼逐 byte 相同，只有指向資料的 fixup 不同 | run 對兩支建置呼叫 `check_text`，7532 個 fixup 位置相同，移動的只指向 `YI` 與 `_BSS` | 保留 | |
| `XI` 多 6 byte，`YI` 與 `_BSS` 後移，`STACK` 不一定 | run 比較兩份 map：`XI` 48 變 54 byte，`YI` 後移 6，`_BSS` 後移 8，`STACK` 都在 0x7B40；commit 3bb0199de | 修改 | 原寫 `STACK` 也後移；目前的建置沒有移動，因為對齊的空隙吸收了多出的 byte |
| 程式碼物件可能高一個分頁，資料物件在它之後時跟著後移 | repo tools/wgd/blockcov.py；run 兩支 EXE 的表長 0xE33D 與 0xE466，差 0x129 byte | 保留 | |
| 遊戲時間相同，或相差一兩個 tick | run 同一份 src/ 的 12 個案例比較兩邊的 `done_tick`，7 個相同、5 個多 1；commit 3bb0199de | 修改 | 原寫「可能多 1 tick 左右」；紀錄中 `ch10_macro_1` 少 2 tick，所以寫成「相差一兩個」 |
| 牆鐘約慢兩成 | commit 71c651e6b | 保留 | |
| 里程碑另以正式建置跑一次完整案例集 | repo rebuild_info/verification.md | 改成連結 | 補上理由（只在這些差異下才顯現的錯誤）與正本的連結 |

## L25-28 3:a51f18accb29

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 任何一項檢查不成立就以錯誤結束並指出原因 | repo tools/wgd/blockcov.py | 修改 | 原寫一律指出位址；`XI` 段的檢查等訊息沒有位址 |
| 走訪沒走到卻被引用的位址只允許兩種，其他都拒絕 | repo tools/wgd/blockcov.py | 修改 | 補「其他」：初始化表本身就是資料中的指標，屬於允許的第一種 |
| WCC386 把區域陣列的初值放在模組第一個函式之前，例如 `ail/dllload.c` | src src/ail/dllload.c:339 DLL_size；src src/ail/dllload.c:432 DLL_load；run 讀 `blockcov.json` 的 `unreached`，正是這兩個 `cword` 的初值（各 4 byte，內容 20 20 00 00），排在模組第一個函式 `DLL_read` 之前，各被一條指令讀取 | 修改 | 補上編譯器名稱與實例 |
| `_TEXT` 或區塊起點不同時的處理 | repo tools/wgd/blockcov.py；repo tools/fd2_build/build_fd2.py | 修改 | 原來只提 src/；建置也讀 `libs/`，建置期間改動它同樣會不同 |

## L32-38 6:10c53ce96da1

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 組成見 `blockcov.py` 開頭 | repo tools/wgd/blockcov.py | 保留 | |
| 只能用 DPMI 0203h，0205h 收不到 `INT 3` | commit 3bb0199de；repo tools/wgd/blockcov.py | 保留 | |
| 三個段的宣告次序 | ghidra 0x45D9A-0x45DDC __InitRtns；repo tools/wgd/blockcov.py；commit 3bb0199de；ext Watcom 9.5a `SRC/STARTUP/386/CSTART3S.ASM` 宣告這三個段 | 修改 | 補上原因：wlink 依第一次看到的次序排段，`__InitRtns` 只掃兩個邊界之間 |
| 位元圖與備份區不能放進 `DGROUP` | commit 3bb0199de；repo rebuild_info/link/le_layout.md；run 讀參考建置的快照，資料物件在 0x199000、程式碼物件在 0x1C6000 | 保留 | |
| wlink 不接受第二個起始位址（Error 2030） | commit 3bb0199de；ext Watcom 9.5a `BIN/WLINK.EXE` 的訊息 `multiple starting addresses found` | 保留 | |
| `XI` 的那一筆不能有自己的符號名稱 | repo tools/wgd/blockcov.py；repo tools/code_compare/code_compare.py | 保留 | |

## L42-50 6:f48751d4f8d8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| DOS/4GW 把各物件載入到哪裡 | repo rebuild_info/link/le_layout.md；run 讀 `ch01_new_game` 的快照：參考建置的表結束在 0x1C5245、區塊涵蓋率版在 0x1C536E，程式碼物件都在 0x1C6000 | 改成連結 | 原來重述載入規則，正本在 `le_layout.md` |
| 區塊涵蓋率版的表較長，跨過分頁邊界時程式碼物件高一個分頁 | run 兩支 EXE 的表長差 0x129 byte；repo rebuild_info/link/le_layout.md | 保留 | |
| 三項檢查 | repo tools/wgd/blockcov.py | 修改 | 第三項補上 `COVT` 是什麼；「位址因此不同」改成「可能不同」 |
| 不成立就報錯；結束在分頁邊界的情形沒有實測過，也被拒 | repo tools/wgd/blockcov.py | 保留 | |
| 參考建置的位置由短執行量得，存在 `wgd_blockcov_bases`，輸入改變時重新量測 | repo tools/wgd/blockcov.py；run 呼叫 `reference_placement()`，由快取取得 | 修改 | 原寫只有參考建置改變時；DOSBox-X、遊戲檔、存檔與執行用到的程式也在快取的指紋內 |

## L54-64 9:42590ec155ae

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `--changes` 對到區塊、看這次的位元圖、寫到 `changed_blocks.json` | repo tools/wgd/cases.py；repo tools/wgd/blockcov.py | 保留 | |
| `all`、`partial`、`not entered` | repo tools/wgd/blockcov.py | 修改 | `partial` 原寫「有些沒執行到」；進入過函式但改變的區塊全部沒執行到時也是 `partial` |
| 各種改變取哪些區塊 | repo tools/wgd/blockcov.py | 修改 | 刪除的指令補上「後一條」；補上只有資料改變而找不到引用指令時取全部區塊 |
| 不一致的案例仍算執行到，失敗的另列 | repo tools/wgd/cases.py | 修改 | 補上讀不出位元圖的案例也列為失敗 |
| `static review` 的項目與理由 | repo tools/wgd/blockcov.py | 保留 | |
