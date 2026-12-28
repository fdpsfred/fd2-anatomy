# rebuild_info/equivalence/

維護 `src/` 時必須守住的等價規則，以及把 FD2.LE 的函式對應到 C 原始碼時需要的分類與呼叫慣例。等價的目標是 [`rules.md`](rules.md#等價層級) 定義的 Layer 2，不要求執行檔逐 byte 相同。

## 文件

| 檔案 | 內容 |
|---|---|
| [`rules.md`](rules.md) | 等價規則的正本：三個等價層級；必須對齊原版指令的三種例外（時序敏感函式、數學函式的呼叫形式、手寫組語函式）；字串常數與絕對位址的寫法；相鄰的全域與超出範圍的索引；函式之間順序落入的五種模式（A～E）。改 `src/` 之前先看 |
| [`watcom_abi.md`](watcom_abi.md) | FD2.LE 的呼叫慣例與編譯結果的特徵：三種呼叫慣例與怎麼由 asm 判斷、CRT 數學函式怎麼回傳 double、堆疊探測 `__CHK`、Ghidra 的堆疊框架資訊哪些可信、經函式指標表呼叫的函式的簽章、不能獨立宣告的共用結尾片段清單、`enum`／bitfield／`offsetof`／匿名 union 等型別寫法的編譯結果。檢查 Ghidra 的函式簽章或決定 `src/` 的原型時看 |
| [`pool_classification.md`](pool_classification.md) | 函式的四個 pool（`ail`、`crt`、`fd2`、`binary_artifact`）怎麼依名稱分類、怎麼列出，以及函式之間與連結時的對齊填充、軟體中斷的 stub 表。替函式命名或判斷它的來源時看 |

## 相關文件

- 產生全部函式的呼叫圖與 pool 分類：[`tools/program_analysis/_index.md`](../../tools/program_analysis/_index.md)
- 改動 `src/` 後要通過的關卡：[`verification.md`](../verification.md#改動-src-後的驗證關卡)
- 違反等價規則而造成的實際錯誤：[`playtest_bugs.md`](../build_test/playtest_bugs.md)
