# tools/ail_extract/ghidra_align_nop.md

判斷者：agent
commit：be492d71e

## L3-10 7:7a64e68955f8

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 兩段程式碼的函式對齊到 16 byte，中間有填充 | repo rebuild_info/ail/inventory.md | 改成連結 | 原寫 Watcom 只對齊常執行的函式（多為中斷與驅動程式的進入點）；實際上這兩段的每個函式都對齊 |
| 填充可能被併進後面的函式 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3；run 讀 0x3FEB3 起 13 bytes，是 `8D 80 00 00 00 00 8D 92 00 00 00 00 90`，緊接著 0x3FEC0 的函式 | 修改 | 原來沒有寫成假設的情形；目前 Ghidra 中的填充都已分開 |
| 要以實際的 byte 對照編碼表 | repo rebuild_info/equivalence/pool_classification.md | 改成連結 | 移到第一步，因為要先確定是填充才能刪函式 |
| 修正的步驟與名稱 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3；run 查 `ghidra_snapshot/`，94 個填充函式都是這種名稱 | 修改 | 原寫新函式一律命名成 `AIL_internal_<原名>`；應沿用原來的名稱，公開函式沒有這個前綴 |
| plate 寫明對齊填充與長度 | ghidra 0x3FEB3 binary_artifact_align_nop_3feb3 | 修改 | 原寫要寫 NOP 的編碼與對齊目的；現有的 plate 寫的是長度與不會執行 |
