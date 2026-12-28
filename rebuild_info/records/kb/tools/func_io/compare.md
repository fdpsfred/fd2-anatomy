# tools/func_io/compare.md

判斷者：agent
commit：2bd9a0c0d

## L5-16 11:085f05cd66cb

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 以原版為基準，與其他每一邊逐案比對 | repo tools/func_io/func_io.py:748-749,778-796 | 保留 | |
| 呼叫數與狀態相等，狀態都要是 `ok` | repo tools/func_io/func_io.py:628-632,695-702,735 | 修改 | 原來只寫相等；兩邊同樣停在 `maxsteps` 也算失敗，補上狀態都要是 `ok` |
| `EAX` 依 `returns` | repo tools/func_io/func_io.py:75-82,633-637；repo tools/emu/emu.py:107 | 保留 | |
| 四個暫存器相等，等於呼叫前的值時記為 `kept` | repo tools/func_io/func_io.py:71-72,638-639 | 保留 | |
| `ESP` 變化相等 | repo tools/func_io/FuncIo.java:328；repo tools/func_io/func_io.py:640 | 保留 | |
| 緩衝區以雜湊比，位址不換成記號 | repo tools/func_io/FuncIo.java:126-149,329-331；repo tools/func_io/func_io.py:518-522,641-642 | 修改 | 補上只比案例宣告的緩衝區，而且每次呼叫後都比 |
| 遊戲資料與沒有名稱的位址的寫入，位置與最終值相等 | repo tools/func_io/FuncIo.java:102-109；repo tools/func_io/func_io.py:443-479,709-714 | 保留 | |
| `OUT` 的次數、埠、寬度與值相等 | repo tools/func_io/FuncIo.java:249-261；repo tools/func_io/func_io.py:645-648 | 保留 | |
| `global` 指定的全域相等 | repo tools/func_io/func_io.py:516,535-536,643-644 | 保留 | |

## L18-18 1:b9e356dcd21e

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| C 編譯的函式，`modify` 列出的暫存器不比，取自 `src/include/*.h` | repo tools/func_io/func_io.py:652-677,715-717 | 保留 | |
| 包括 `c` 邊的每個函式與 `rebuild` 邊沒有組語版的函式 | repo tools/func_io/func_io.py:680-692；repo tools/asm_align/asm_align.py:687-689 | 修改 | 補上組語版的名單在哪個檔 |
| 組語版與以 `名稱=EXE,MAP` 拍的邊全部比對 | repo tools/func_io/func_io.py:686-692；repo tools/func_io/test_func_io.py:670-708 | 修改 | 原來只寫組語版；另外命名的邊不論函式是不是組語版都不套用例外 |

## L19-19 1:dcf090fd061b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 指標換成名稱、函式或緩衝區加位移，沒有名稱的是 `lin:位址` | repo tools/timing/timing.py:509-520；repo tools/func_io/func_io.py:472-478,634-635 | 保留 | |
| `same` 資料的記號、小於 0x1000 的值照原數值、數字是十六進位 | repo tools/func_io/func_io.py:435-441；repo tools/timing/timing.py:511-520 | 修改 | 原來沒寫這三項，補上 |

## L20-20 1:50dec7500417

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| CRT 全域與檔案層級的 static 只計數，不比對 | repo tools/func_io/func_io.py:385-406,451-467,737 | 修改 | 原寫「報告的」，但印出的報告沒有這兩欄，改成寫明在 `report.json` |

## L21-21 1:1b593978d66d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 堆疊與程式碼區的讀寫不記錄 | repo tools/func_io/func_io.py:497-514；repo tools/func_io/FuncIo.java:78-81,97,107 | 修改 | 原來沒寫，補上比對不到的範圍 |
| 寫到 RAM 之後而不在宣告的緩衝區內不會被發現 | repo tools/func_io/FuncIo.java:107,129-133；repo tools/func_io/func_io.py:519-522 | 修改 | 原來沒寫；這種寫入既不進寫入清單，也不在任何雜湊範圍內 |

## L25-32 7:edfdf8fc23c5

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 這些情形讓案例失敗，印出時以 `!` 開頭 | repo tools/func_io/func_io.py:718-735,811-812 | 修改 | 原寫都是因為輸入不同或不明；第一列是呼叫沒有執行完，不是輸入的問題 |
| `ran N/M calls`：各狀態的意思，後面的呼叫不執行 | repo tools/func_io/FuncIo.java:242-248,304-323,332；repo tools/func_io/func_io.py:698-701；repo tools/func_io/test_func_io.py:277-303 | 修改 | 原寫「有 `IN` 的函式」無法驗收；只有執行到才會停，而且 `INT` 也一樣 |
| `read N buffer bytes` 的原因 | repo tools/func_io/FuncIo.java:92-96；repo tools/func_io/func_io.py:349-357,518-522,702-703；repo tools/func_io/test_func_io.py:255-259 | 修改 | 補上 `file` 的檔案不夠長，以及讀到 RAM 之後、不屬於任何宣告緩衝區的位址也會發生 |
| `read RAM no name covers`：BIOS 資料區以 `bda` 提供，堆積改用緩衝區 | repo tools/func_io/func_io.py:366-369,443-457,722-724；repo tools/func_io/test_func_io.py:224-239 | 修改 | 補上訊息最多列出 6 個位址 |
| `input`：兩邊的遊戲資料不同，以 `set` 寫入或宣告 `pointer` | repo tools/func_io/func_io.py:481-494,725-734；repo tools/func_io/test_func_io.py:731-758 | 修改 | 補上只有一邊讀時與另一邊快照中的值比 |

## L34-34 1:3fd9ffd34416

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 另一邊沒有同名位置的只計數，是盲點 | repo tools/func_io/func_io.py:481-491,725-732,738 | 修改 | 寫明計數在 `report.json`，印出的報告沒有 |

## L38-38 1:d681e225aac0

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 暫存器與 `DF` 的初值，每次呼叫都重設 | repo tools/func_io/FuncIo.java:64-65,295-299 | 修改 | 原寫 `0x11111111`～`0x44444444`，改成逐一列出，並寫明是每次呼叫 |
| `ESP` 在堆疊上限下 0x100，對齊到 16 bytes | repo tools/func_io/func_io.py:507-508；repo tools/emu/emu.py:95-97 | 修改 | 補上向下對齊 |
| 參數依 cdecl 放置 | repo tools/func_io/FuncIo.java:286-294 | 保留 | |
| `OUT` 只記錄 | repo tools/func_io/FuncIo.java:249-261 | 保留 | |

## L42-42 1:52206332ae38

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 逐案印出結果、步數與不同的欄位，再印各函式的小計與 `OK` 或 `FAIL` | repo tools/func_io/func_io.py:802-817 | 修改 | 補上每個函式一行的小計與最後一行 |

## L44-44 1:0f9a887e41b3

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 步數不影響判定 | repo tools/func_io/func_io.py:716-717,735-736 | 保留 | |
| 組語版的步數等於原版，合併尾段的函式每次執行到 `JMP` 多一步 | run `python tools/func_io/test_func_io.py`，35 項全部通過，統計它產生的各份 `report.json`，`rebuild` 邊只有 ANI 解碼的案例多 1 步以上，其餘案例都相等；repo tests/asm_align/flow_exceptions.tsv:4 | 修改 | 原寫一律等於原版；`fd2_ani_decoder_chunk_pixels_decode_rle` 的尾段被編譯器換成一條 `JMP`，那幾次呼叫多一步 |
| C 版的步數不同，通常較多，也有較少的 | run `python tools/func_io/test_func_io.py`，統計各份 `report.json`：`c` 邊是原版的 0.78～6.87 倍，較少的是 `fd2_battle_reset_tile_transient_state` | 修改 | 原寫是原版的數倍；多數案例是 1.4～3 倍，還有一個函式比原版少 |

## L46-46 1:228d98749d92

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置、先清空、各檔案的內容 | repo tools/func_io/func_io.py:287-289,750-753,765-766,798,844；repo tools/timing/timing.py:152-157 | 修改 | 補上 `orig_symbols.tsv`，並寫明 `log.*` 只有規格用到 `log` 時才有 |
