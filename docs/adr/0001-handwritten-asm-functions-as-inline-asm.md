# 手寫組語函式以內嵌組語對齊原版指令數

原版執行檔的手寫組語函式改寫成可攜 C 後，執行的指令數變成數倍，讓戰場重繪、走路動畫、按鍵反應與片頭動畫在同樣的 CPU 速度下變長，違反時序也要與原版一致的要求。因此每個手寫組語函式都保留兩份實作：預設編譯的是整個本體寫成 `#pragma aux` 的內嵌組語，指令序列與原版逐條相同、沒有 `__CHK` 開頭；可攜 C 版加上 `FD2_PORTABLE_C` 才編譯，用來閱讀。組語版以逐函式、逐次呼叫的指令數與字串重複次數分別等於原版驗收；C 版以函式級模擬差分驗證功能等價。

## Considered Options

- **只用可攜 C**：可讀性最好，但 wcc386 9.5a 從可攜 C 產不出 `LODSB`／`STOSB`／`LOOP`，逐像素迴圈的指令數無法對齊。
- **`memset`／`memcpy` 內建展開**：要加 `#pragma intrinsic` 才會展開；展開後 `memset` 是 `REP STOSW` 加 `ADC` 補奇數 byte，`memcpy` 是 `REP MOVSD` 加 `REP MOVSB` 收尾，另有 ES 存取還原與額外的 PUSH／POP，REP 前綴是 `F2`。指令數與字串重複次數都不等於原版的單一 `REP STOSB`／`REP MOVSB`。
- **獨立 `.asm` 檔**：Watcom 9.5a 沒有附組譯器。

## Consequences

- 組語用助記碼，Watcom inline assembler 對 reg,reg 指令選用的編碼（`89`／`31` 一組）與原版（`8B`／`33` 一組）不同；這不影響指令數與行為，不追求逐 byte 相同。
- 原版本體改寫 callee-saved 暫存器而不保存時，不在本體補 PUSH／POP（會改變指令數），改在宣告端以 `#pragma aux <函式> modify [...]` 讓呼叫端知道（這個寫法在 9.5a 上的效果尚待實測）。
- 兩份實作共用一份英文標頭，組語本體不加逐段註解；兩份任一改動，兩份都要重跑各自的驗證。
