# 修正 Ghidra 把對齊填充併進函式

程式庫有兩段程式碼的函式都對齊到 16 byte，函式之間有填充指令（範圍見
[`inventory.md`](../../rebuild_info/ail/inventory.md#函式之間的對齊填充)「函式之間的對齊填充」）。Ghidra 若把填充併進後面的函式，那個函式的進入點就會落在填充的起點，
而不是對齊的位址。修正的步驟：

1. 以 `read_memory` 讀出實際的 byte，對照 [`pool_classification.md`](../../rebuild_info/equivalence/pool_classification.md)「Compiler alignment NOP」的編碼表，
   確定那一段是填充。不能只看 Ghidra 顯示的指令：同一個指令有好幾種編碼，只有表中的才是這種填充。
2. 以 `delete_function` 刪除從填充起點開始的函式，再以 `create_function` 在對齊的位址建立函式，沿用原來的名稱，並把 plate 移過去。
3. 在填充的起點另外建立函式 `binary_artifact_align_nop_<位址>`，plate 寫明是對齊填充與它的長度。
