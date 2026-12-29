# 常數以 enum 命名、儲存型別用固定寬度整數、旗標用遮罩

值的集合（team、AI 模式、狀態機狀態、遊戲 ID）與位元旗標都寫成具名 `enum` 的常數，但 struct 欄位、全域與參數的儲存型別一律宣告成固定寬度整數（`uint8`、`int16` 等），宣告後以 `/* enum <名稱> */` 註明取值的 enum。旗標一律以遮罩常數搭配 `&`、`|`、`&= ~` 表達，多 bit 子欄位用遮罩加位移常數，不使用 bitfield。Ghidra 端的同一個欄位、全域或參數直接宣告成指定大小的 enum 型別，讓反編譯結果顯示常數名；Ghidra 對齊以「大小 N 的 enum X」對應 src/ 的「N byte 整數加上註解 X」。

## Considered Options

- **儲存型別直接用 enum**：Watcom 9.5a 的 enum 大小與號性取決於值域（最小可容納的整數型別，見 `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」），新增一個負值或大於 255 的值就會悄悄改變結構版面與讀取指令；`-ei` 會把全部 enum 變成 4 byte，與原版的 byte 欄位不合。
- **`#define` 常數**：codegen 與 enum 常數相同，但沒有型別名可以對應 Ghidra 的 enum，也看不出一組常數屬於同一個值集合。
- **`const` 全域**：9.5a 不把它摺成立即數，會多出記憶體讀取與資料。
- **bitfield**：單一 bit 的設定、清除、測試與遮罩寫法指令相同，但讀成 0／1 值與寫入變數值時指令不同；bit 配置順序由編譯器決定，讀 src/ 時看不出對應哪個 bit；原版常把旗標 byte 當整體寫入或遮罩（例如寫 0x85、AND 0x7F），遮罩寫法能直接對照 asm。

## Consequences

- 只有時序必須對齊的熱迴圈、而且原版指令序列只有 bitfield 產生得出來時，判斷者附 asm 理由後才可以用 bitfield。
- 整數儲存型別的寬度依原版資料版面，號性由判斷者依 asm（`MOVSX`／`MOVZX`、有號或無號的條件跳躍）決定，與取值的 enum 無關。
- `#define` 只用於帶參數的巨集與非整數常數。
- Ghidra 的 enum 只有一種大小，所以一個 enum 只註明在一種寬度的整數上：存在欄位或全域的值集合以該儲存的寬度為準，寬度不同的參數與回傳值不加註解、Ghidra 端維持整數（`rebuild_info/src_conventions.md`）。沒有採用「同一個 enum 在 Ghidra 另建不同大小的分身」：成員要在兩處維護，改名與比對工具都得認得分身。

## 加註

- 遊戲檔的編譯器是 C++ 編譯器 WPP386（`rebuild_info/original_compiler.md`），決定不變，但下面三個理由只在限定的情況成立：
- `-ei` 會把全部 enum 變成 4 byte 的只有 C 編譯器 WCC386。WPP386 不支援這個選項，只印警告 `W366`，enum 的大小不變，所以不能靠它固定大小（`rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」）。
- enum 常數與 `#define` 常數的指令在大多數用法相同，有三種用法不同，要寫成 `(int)常數`（`rebuild_info/src_conventions.md`「列舉、旗標與常數」）。整數常數仍一律用 enum。
- `const` 全域不摺成立即數的是 WCC386。WPP386 會在定義它的模組內把 `const` 純量摺進指令，但把這個物件放進程式碼段，與原版的版面不合，所以仍不用 `const` 變數當常數（`rebuild_info/src_conventions.md`「唯讀資料的 `const` 與擺放」）。
