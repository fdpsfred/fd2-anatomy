# tests/asm_align — 組語逐條比對關卡的判斷者紀錄

`tools/asm_align/` 每次建置都讀這兩份檔（判定方式見 [`tools/asm_align/_index.md`](../../tools/asm_align/_index.md)）。內容是判斷者讀 asm 後的決定，工具不會自己新增或修改。兩份都是 UTF-8、TAB 分隔；`#` 開頭的行與空行忽略，第一個其他行是表頭；任何一列不合格式，整份拒絕、建置失敗。

| 檔案 | 內容 |
| --- | --- |
| `functions.tsv` | 函式名單：哪些函式是要逐條比對原版的組語版，以及重建版刻意不帶堆疊探測、但不是組語版的函式 |
| `flow_exceptions.tsv` | 版面差異例外紀錄：組語版執行序列與原版相同、但版面不同的每一處 |

## functions.tsv

欄位：`func`、`kind`、`reason`。

- `kind` 是 `asm`（src/ 的預設編譯是整個本體內嵌組語，走訪比對原版）或 `not_asm`（重建版沒有堆疊探測，但不是組語版，不走訪）。
- `reason` 必填：`asm` 寫組語版在 src/ 的位置；`not_asm` 寫重建版為什麼不帶探測。
- 同一函式只能出現一次。

目前 src/ 還沒有預設編譯的組語版，名單只有 `src/util/dpmi.c` 的 6 個 `not_asm` 函式（整檔 `#pragma off (check_stack)`，與原版 DPMI 支援單元一樣沒有探測）。

## flow_exceptions.tsv

欄位：`func`、`kind`、`side`、`offset`、`length`、`detail`、`reason`。

| 欄位 | `tailmerge`（一邊是無條件 `JMP`、另一邊不是） | `unreached`（函式範圍內沒有被執行到的 bytes） |
| --- | --- | --- |
| `func` | 走訪的函式（原版名稱 = map 名稱） | 同左 |
| `side` | `JMP` 在哪一邊：`rebuild` 或 `orig` | bytes 在哪一邊 |
| `offset` | `JMP` 位址減該邊函式入口，帶正負號的小寫十六進位（`+12`、`-4`） | 第一個 byte 減入口，同左格式 |
| `length` | `JMP` 的長度（十進位） | byte 數（十進位） |
| `detail` | `JMP` 目標，寫成該邊符號表的 `<符號>+<十六進位位移>` | 那些 bytes 的十六進位 |
| `reason` | 必填：讀 asm 確認執行序列與行為相同的理由 | 同左 |

- 關卡報告的 `UNRECORDED` 行，前六欄就是要寫進來的值。
- 一列對不上這次建置的任何差異就是過期，建置失敗；改動 src/ 讓差異消失時要一併刪掉那一列。
- 目前沒有任何紀錄。寫法範例見 `tools/asm_align/testdata/`（試做組語版建置的兩份紀錄）。
