# tools/program_analysis/function_audit/

`sync_check.py` 列出 `program_info/`、`rebuild_info/`、`resource_info/`、`assets/`、`tools/` 與根目錄文件中提到某個舊名稱的每一行；不搜尋 `src/`、`tests/`、`chapters/`。用法 `python tools/program_analysis/function_audit/sync_check.py <舊名> [新名]`。
與 [`data_audit/`](../data_audit/_index.md) 的同名腳本作用相同。
