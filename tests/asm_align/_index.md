# tests/asm_align — 組語逐條比對關卡的判斷者紀錄

`tools/asm_align/` 每次建置都讀這三份檔（判定方式見 [`tools/asm_align/_index.md`](../../tools/asm_align/_index.md)）。內容是判斷者讀 asm 後的決定，工具不會自己新增或修改。三份都是 UTF-8、TAB 分隔；`#` 開頭的行與空行忽略，第一個其他行是表頭；任何一列不合格式，整份拒絕、建置失敗。

| 檔案 | 內容 |
| --- | --- |
| `functions.tsv` | 函式名單：哪些函式是要逐條比對原版的組語版，以及重建版刻意不帶堆疊探測、但不是組語版的函式 |
| `flow_exceptions.tsv` | 版面差異例外紀錄：組語版執行序列與原版相同、但版面不同的每一處 |
| `noreturn.tsv` | 不會返回名單：永遠不會返回呼叫者的函式，走訪在呼叫它們的 `CALL` 結束 |

## functions.tsv

欄位：`func`、`kind`、`reason`。

- `kind` 是 `asm`（src/ 的預設編譯是整個本體內嵌組語，走訪比對原版）或 `not_asm`（重建版沒有堆疊探測，但不是組語版，不走訪）。
- `reason` 必填：`asm` 寫組語版在 src/ 的位置；`not_asm` 寫重建版為什麼不帶探測。
- 同一函式只能出現一次。

名單目前只有 `asm` 列，是 src/ 中預設編譯組語版的函式；沒有 `not_asm` 列。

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
- `tailmerge` 列也是逐次呼叫計數關卡的紀錄：計數規格以 `tailmerge <函式>` 套用，那條 `JMP` 不計入計數（`tools/timing/_index.md`「組語版的尾段合併」）。
- 走訪的範圍到 map 中的下一個符號為止，所以模組最後一個函式之後、下一個模組第一個符號之前的 bytes 會被算進它的範圍，要以 `unreached` 記錄（例如 `fd2_pathfind_check_destination_save_path` 之後的 CRT 模組 `stk` 開頭）。寫法範例另見 `tools/asm_align/testdata/`（試做組語版建置的兩份紀錄）。

## noreturn.tsv

欄位：`func`、`reason`。

- `func` 是原版與重建版共同的函式名稱（兩邊 `CALL` 的目標必須同名才會套用）；必須在重建版 map 裡，有函式要走訪時也必須是原版的函式，否則點名報 `NORETURN-MISSING`。
- `reason` 必填：讀 asm 確認每條路徑都不會回到呼叫者的理由（例如結尾是 DOS 結束程式 `MOV AH,4Ch; INT 21h`、沒有 `RET`）。列錯會讓 `CALL` 之後的差異不被比對，所以只列讀過 asm 的函式，不取 Ghidra 的 no-return 屬性。
- 同一函式只能出現一次。目前沒有任何組語版呼叫不會返回的函式，名單是空的；寫法範例見 `tools/asm_align/testdata/noreturn_crt.tsv`。
