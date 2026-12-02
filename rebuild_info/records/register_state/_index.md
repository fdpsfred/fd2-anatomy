# rebuild_info/records/register_state/ — 手寫組語函式之間經暫存器共用的狀態

`functions.tsv` 一份。有手寫組語成員的處理單位，每個成員一列：判斷者讀過它與它的每個呼叫者、被呼叫者之間的 asm 後，寫下它們之間有沒有不經堆疊、而經暫存器傳遞的狀態。格式與判準見上層 `_index.md`「register_state/functions.tsv」；點名與併組由 `tools/rewrite_run/plan.py` 執行。
