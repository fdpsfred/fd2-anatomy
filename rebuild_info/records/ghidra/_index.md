# rebuild_info/records/ghidra/ — Ghidra 對齊的判斷者紀錄

`tools/ghidra_align/` 比對 Ghidra 與 src/ 時，只有下列兩種情形需要判斷者的決定；兩份都是 UTF-8、tab 分隔的表，第一行是欄名，每筆一列。依據的寫法與共通規則見上層 `_index.md`（指令起點或遞增範圍、判斷者不能是 `script`）。點名由 `tools/ghidra_align/` 執行，規則見該資料夾的 `_index.md`「判斷者紀錄」。

| 檔案 | 欄 | 內容 |
| --- | --- | --- |
| `flow_overrides.tsv` | `instr func override reason basis judge` | 判斷者決定保留的 flow override：所在指令、函式、Ghidra 的 override 種類（如 `CALL_RETURN`）與保留的理由。移除的 override 不寫；Ghidra 中留著卻沒有一列的 override 是對齊差異 |
| `no_src.tsv` | `func reason basis judge` | Ghidra 中確定不會有 src/ 定義的遊戲函式（例如不可獨立宣告的共用結尾片段，見 `rebuild_info/equivalence/watcom_abi.md`「Shared epilogue / out-of-line tail」）與理由；這些函式仍檢查 Ghidra 這一邊的項目 |

兩份紀錄在逐函式改寫時由負責該函式的判斷者寫入：改 Ghidra 時決定該函式內 flow override 的去留，以及確認函式沒有 src/ 定義的理由。
