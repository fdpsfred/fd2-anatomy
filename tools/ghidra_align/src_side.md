# src/ 怎麼被解析

掃描 `src/` 全部 `.c`、`.h` 的最上層，`#if` 的各分支都會讀到，不追蹤 include。只要有一份定義沒有本體的 object-like 巨集（例如 `FD2_EXTERN_C_BEGIN`），出現在宣告中時就略過。

## src/ 這一邊：函式與標頭

- **函式定義**：同名的多個定義（例如組語版與可攜 C 版）原型必須完全相同，否則報 `src-ambiguous`。src/ 有定義而 Ghidra 沒有同名函式的只列在報告裡，不算差異。
- **標頭**：上一個定義結束到這個定義之間，最後一個內文以函式名稱開頭的區塊註解。內文的正規化：去掉 `/*` 與 `*/`，每行去掉開頭的 `*` 與其後一個空白、去掉行尾空白，再去掉開頭與結尾空的或只有 `-`、`=` 的行。同名的多個定義只能有一份標頭。
- **型別**：展開全部 `typedef`，基本型別依 Watcom 32 位元的大小與號性換成描述（`uint32` → `u4`、`int` → `s4`、`char` → `char:1`），陣列參數當成指標。`typedef struct tag {…} X` 之後寫的 `struct tag` 就是 `struct:X`。不在 src/ 的 typedef、函式指標參數、同名而不同的 typedef 都解不出，報 `src-unparsed`，該項不再比型別。
- **enum 註解**：宣告中的 `/* enum X */` 標在最底層的整數上，經過指標與陣列。Ghidra 的「大小 N 的 enum X」對應 src/ 的「N byte 整數加上這個註解」，號性不比。
- **呼叫慣例**：定義或任何一個原型有 `__cdecl`、`__watcall`、`__stdcall` 等關鍵字就用它，兩處不同報 `src-ambiguous`；都沒有時依 `tools/fd2_build/build_fd2.py` 的編譯旗標，`-3s` 是 `__cdecl`，`-3r` 是 `__watcall`。只帶 `modify [...]` 的 `#pragma aux` 不改變呼叫慣例；帶 `parm`、`value`、內嵌程式碼、別名，或繼承別的慣例時無法判定，報 `pragma-aux`。

## src/ 這一邊：型別、常數與全域

- **型別名稱**：有 typedef 時用 typedef 名稱，沒有時用 tag。同名的多個定義必須相同，否則報 `src-ambiguous`。
- **category**：`/fd2/<定義型別的檔名主幹>`，例如 `common.h` 的型別在 `/fd2/common`，與資料夾無關。不同位置的同名檔案都定義型別時報 `src-ambiguous`。
- **版面**：只計算 `#pragma pack(1)` 之下的 struct 與 union；每個檔案從建置旗標的 `-zp<n>` 開始追蹤 `#pragma pack`。其他 packing、bitfield、欄位內的巢狀型別定義、大小未知的欄位（src/ 沒有定義的型別、指向這種型別的指標、`enum X` 型別的欄位）都不計算，報 `src-unparsed`。
- **enum 註解的位置**：struct 欄位與全域的 `/* enum X */` 寫在宣告之內，或分號之後的同一行（`uint8 team; /* enum team */`）；前一行的註解不算。
- **全域**：名稱以 `data_fd2_` 開頭的最上層變數。`extern` 宣告與定義的型別必須相同，沒寫大小的 `extern x[]` 取定義的大小；定義沒寫大小時由初始值決定。名稱以 `data_fd2_` 開頭的 object-like 巨集是全域的別名，不比對。
- **全域的標頭**：定義前面、上一個敘述結束之後，最後一個內文以全域名稱開頭的區塊註解；內文的正規化與函式標頭相同。
- **常數運算式**：支援整數與字元字面值、enum 常數、object-like 巨集（定義多次而值不同的不算常數）、轉型成整數型別、`sizeof(型別)`、`offsetof(型別, 欄位)`，以及一元、二元與 `?:` 運算子。plain `char` 是無號。算不出值的 enum 成員報 `src-unparsed`。
