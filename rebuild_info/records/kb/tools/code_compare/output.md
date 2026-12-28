# tools/code_compare/output.md

判斷者：agent
commit：e2ce94915

## L5-5 1:5cd702e00881

commit：7332c09ad

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| map 中每個有位址的符號是一個單位，物件 1 是函式，其他物件是資料區段 | repo tools/code_compare/code_compare.py；run 讀 `_read_map` | 修改 | 原寫「每個符號」；區段 0 的絕對符號沒有位址，會略過 |
| 程式碼物件中有名稱的位址表算資料區段，依據是符號的第一個 byte 就是 fixup 欄位 | repo tools/code_compare/code_compare.py；repo tools/code_compare/test_code_compare.py；run 列出目前建置：符合的符號是 8 個 AIL 跳躍表的標籤，其餘 1323 個函式的比對內容與改動前完全相同 | 修改 | 新增；工具原來把這些表當成函式解碼，程式碼一搬動就誤報，已修正 |
| 函式只比走得到的指令，包括只經由指標或跳躍表進入的位置；後面的對齊填充不影響 | repo tools/code_compare/code_compare.py；run 讀 `walk`、`walk_from`、`_index_fixups` | 修改 | 原寫只有「從入口沿控制流」；fixup 指進函式範圍內的位置也是走訪的起點，`switch` 的 case 就靠它走到 |
| 資料區段到下一個符號，或所在模組那一塊的結尾（中間只有 0 時） | repo tools/code_compare/code_compare.py；run 讀 `_read_map`、`_clip` | 修改 | 補上條件：模組那一塊之後到下一個符號之間有非 0 的 byte 或 fixup 時不切 |
| 程式碼物件中的資料區段結束的位置 | repo tools/code_compare/code_compare.py；run 讀 `_place_code_data`；run 目前建置的 8 個表標籤長度是 16～512 byte，都在下一個函式或下一張表之前結束 | 修改 | 新增；原文只有資料物件的規則 |
| 一邊在程式碼物件、另一邊不是時判定不同 | repo tools/code_compare/code_compare.py；repo tools/code_compare/test_code_compare.py | 修改 | 新增；這種搬移原來因為一邊算函式、一邊算資料而會列出，改動後要明確判定 |
| BSS 照全 0 比 | repo tools/asm_align/asm_align.py；repo tools/code_compare/code_compare.py；run 讀 `Image` 與 `data_token` | 保留 |  |

## L7-11 4:ad2d56324b21

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| fixup 與相對跳躍（包括 `CALL`）比指向哪裡，不比數值 | repo tools/code_compare/code_compare.py:587-589,653-689 | 修改 | 補明包括 `CALL`；原文只寫相對跳躍 |
| 函式範圍內的目標寫成相對入口的位移，夾在其中的資料除外 | repo tools/code_compare/code_compare.py:376-379,660-667 | 修改 | 補上範圍的定義與例外：程式碼物件中的資料用符號寫法 |
| 三種寫法，任一種兩邊相同就算同一目標 | repo tools/code_compare/code_compare.py:185-212,724-740 | 保留 |  |
| 上方最近符號－位移用於折疊基底 | repo tools/code_compare/code_compare.py:185-212,724-740；run `python -c` 以 `same_form` 比對：下方符號與位移都不同、上方符號與位移相同時判定相同 | 修改 | 原寫「全域搬動時至少一種寫法不變」，這不是任何搬動都成立；改成說明這種寫法實際的用途 |
| 所在資料區段的起點＋位移，只有目標在沒有名稱的模組資料中時才與第一種不同 | repo tools/code_compare/code_compare.py:207-212,354-360 | 修改 | 補明其他情形它等於第一種寫法 |

## L13-15 2:f4ad2c0de57a

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 引用到的資料區段取第三種寫法與上方最近符號的名稱 | repo tools/code_compare/code_compare.py:814-823,979-992 | 保留 |  |
| 函式與資料區段分開配改名 | repo tools/code_compare/code_compare.py:935-943 | 修改 | 新增；原文沒有說明 |
| 內容不含符號名稱、在兩邊的單邊名稱中唯一而且相同時配成改名對，不算不同；其餘算新增或刪除 | repo tools/code_compare/code_compare.py:789-834,949-954；run 以快取中已建好的兩次建置比對 `d2cdd6f8` 與它的前一個 commit：列出一筆資料改名，判定 `ALL SAME` | 修改 | 補上「相同」與「改名本身」：配成改名對之後，引用它的地方仍照常比對 |

## L17-17 1:266eb05d5004

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 編譯器在模組內前一個符號後面補 0，map 分不出來 | run 以快取中已建好的兩次建置比對 `160bcf878` 與在同一份檔案中間多加 1 byte 的建置：後面符號的內容不變，`data_fd2_battle_job_crit_rate_table` 的長度只差結尾的 0；run 讀目前建置的 `fd2.map`：符號列只有位址與名稱 | 修改 | 補明原因是 map 沒有符號的大小 |
| 算成只差對齊填充的各項條件 | repo tools/code_compare/code_compare.py:756-779,958-964；run 以快取中已建好的兩次建置比對 `160bcf878` 與多加 1 byte 的建置：該表列在 `padding_only`，不在 `different` | 保留 |  |

## L19-21 2:5767865c421d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 資料依 Module Segments 一節再切一次，沒有名稱的資料屬於自己的模組 | repo tools/code_compare/code_compare.py:243-265,398-429；repo tools/fd2_build/build_fd2.py:208-223；run 以快取中已建好的兩次建置比對 `c0d8f3c1` 與它的前一個 commit：由全域表改成區域陣列初值的資料列為 `spell/spellsel.c:_DATA` | 保留 |  |
| 任一邊沒有這一節時只依符號切、不判定填充、`module_segments` 是 `false` | repo tools/code_compare/code_compare.py:917-928,958-964 | 保留 |  |
| LE 標頭比哪些欄位、不比哪些欄位 | repo tools/code_compare/code_compare.py:139-151,701-720 | 修改 | 補列固定欄位有哪些；原文只寫「固定欄位」，看不出 heap 大小也要相同 |

## L25-30 6:d9e34ba99301

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `名稱@模組` 是 static 符號，模組的寫法 | repo tools/code_compare/code_compare.py:223-234,341-347；run 列出目前建置的符號：`DLL_read@ail/dllload.c`；run `module_key` 對程式庫模組得到 `CLIB3S.LIB(cstart)` | 保留 |  |
| `IF@COS` 這類名稱中的 `@` 不是模組 | run 讀目前建置的 `fd2.map`：`IF@COS` 的旗標是 `*`，不是 static 的 `s` | 修改 | 新增；輸出中兩種名稱都有 `@`，不說明會誤認 |
| `obj<N>.head` 與 `obj<N>.end` | repo tools/code_compare/code_compare.py:163-166,185-206,382-388 | 修改 | 補明 head 也可能結束在沒有名稱的模組資料，end 只用來寫目標、不是一段資料 |
| `<模組>:<區段名>` 與 `#2` | repo tools/code_compare/code_compare.py:268-272,398-429；run 列出目前建置的區段：有 `anim/anicombt.c:_DATA` 與 `cstart:STACK` | 修改 | 補上程式庫模組只寫模組名稱，與上一種寫法的 `CLIB3S.LIB(cstart)` 不同 |
| `<符號>.pre-<距離>` 是程式碼物件中沒有名稱的資料（有名稱的表用自己的名稱） | repo tools/code_compare/code_compare.py:486-527；run 列出目前建置的區段：`DLL_read@ail/dllload.c.pre-8`、`.pre-4` 各 4 byte，其餘在程式庫函式之前 | 修改 | 補上另一個來源：這類區段大多是程式庫自己的資料，原文只提區域陣列的初值 |
| WCC386 以 flat 模型把區域陣列初值放在第一個函式之前 | repo tools/fd2_build/build_fd2.py:106-147；src src/ail/dllload.c:339,432；run 讀目前建置：兩段的內容都是 `20 20 00 00`，與兩個 `char cword[]` 的初值相同 | 修改 | 補明是 C 編譯器（WCC386）；遊戲檔用 WPP386 編譯，初值在資料物件 |

## L34-34 1:cddd3fa2c364

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 輸出位置、檔名、`.txt` 摘要、`<tag>` 預設值 | repo tools/code_compare/code_compare.py:1202-1254；run 對目前建置執行 `compare`（與自己比）、`coverage`、`vs-original`：各產生同名的 `.json` 與 `.txt` | 修改 | 補上檔名與 `--tag`；原文只列三個預設值 |
| 無法判斷時不寫輸出 | repo tools/code_compare/code_compare.py:1227-1258 | 修改 | 新增；避免把先前留下的檔案當成這次的結果 |

## L36-51 14:f09069af072d

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `old`／`new` 的內容 | repo tools/code_compare/code_compare.py:874-878 | 保留 |  |
| `identical` 不受改名與對齊填充影響 | repo tools/code_compare/code_compare.py:999-1001；run 以快取中已建好的兩次建置比對 `d2cdd6f8` 與它的前一個 commit：有一筆改名，判定 `ALL SAME` | 修改 | 原文沒有說明只有改名或填充差別時仍是 `true` |
| `module_segments` | repo tools/code_compare/code_compare.py:871,923-928 | 保留 |  |
| `functions` 的 `different`、`only_old`、`only_new`、`renamed` | repo tools/code_compare/code_compare.py:949-978 | 修改 | 補明用新建置的名稱列出，改名對的順序是舊名、新名 |
| `functions.affected_by_data` | repo tools/code_compare/code_compare.py:979-992；run 以快取中已建好的兩次建置比對 `12b906f0` 與它的前一個 commit：`fd2_play_game_ending_cinematic` 只列在這裡 | 保留 |  |
| `data` 的各項，`padding_only` 不算不同 | repo tools/code_compare/code_compare.py:950-967,999-1001 | 保留 |  |
| `header` | repo tools/code_compare/code_compare.py:993-998 | 保留 |  |
| 指紋相同就表示機器碼判定相同，反之不成立 | repo tools/code_compare/code_compare.py:782-801；run 以快取中已建好的兩次建置比對七對：機器碼判定不同的函式指紋都不同；run `d2cdd6f8` 那一對有 4 個函式指紋不同但判定相同 | 修改 | 補明只保證機器碼；引用的資料改變不影響指紋 |
| `changed_instructions` 的位址與種類 | repo tools/code_compare/code_compare.py:837-858,882-884；run `changed_addresses` 對小例子：刪除中間一條得 `delete` 與後一條的位址，刪除最後一條得 `delete-at-end` 與最後一條的位址 | 修改 | 補上欄位名稱 `addr`、`kind`，並說明「之後」與「最後」是依走訪的順序，不是位址順序 |
| `seconds` | repo tools/code_compare/code_compare.py:885 | 修改 | 新增；原表漏列這個欄位 |
| 受影響的函式是三者的聯集 | repo tools/code_compare/code_compare.py:1194-1199 | 保留 |  |

## L53-62 8:d4b952f2ec8f

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `coverage.json` 的欄位與範圍 | repo tools/code_compare/code_compare.py:1007-1038,1247-1255；run `code_compare.py coverage workspace/fd2_build/exe`，exit 0，每筆有 `addr`、`len`、`where`、`bytes` | 修改 | 補上欄位名稱，並把「所在符號」改成下方最近符號＋位移，因為那段 byte 不一定屬於該符號 |
| `vs_original.json` 的欄位與比對長度 | repo tools/code_compare/code_compare.py:1139-1142,1235-1236；run `code_compare.py vs-original workspace/fd2_build/exe data_fd2_battle_item_effect_table`，exit 0，`same`、4945 bytes | 修改 | 補上欄位名稱與比對長度；重建版較長的部分不比，原文沒有寫 |
| `same` | repo tools/code_compare/code_compare.py:1143-1164 | 修改 | 補明位移也要相同 |
| `different` | repo tools/code_compare/code_compare.py:1139-1163 | 修改 | 原寫「長度不同」與「附第一個不同處」；只有重建版較短才算不同，指標則是全部列出 |
| `missing` | repo tools/code_compare/code_compare.py:1078-1080,1129-1134 | 保留 |  |
| `no-item` | repo tools/code_compare/code_compare.py:1135-1138 | 保留 |  |

## 引用例外

| 引用 | 理由 |
| --- | --- |
| coverage.json | `coverage` 指令執行時才產生的輸出檔，檔名由 `write_report` 的名稱加 `.json` 組成 |
| vs_original.json | `vs-original` 指令執行時才產生的輸出檔，檔名由 `write_report` 的名稱加 `.json` 組成 |
