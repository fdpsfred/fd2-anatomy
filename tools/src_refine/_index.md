# tools/src_refine/ -- 建置後與 baseline 比較

| 檔案 | 用途 |
|---|---|
| `hash_check.py` | 建置出的 `FD2.EXE` 的 sha256 必須等於 `data/baseline_hash.txt` 第一行 |
| `eqcheck.py` | 判定兩次建置是否只差資料位置（`PASS[STRICT]`／`PASS[RELOC]`），baseline 是 `data/baseline_eq.json` |
| `data/baseline_hash.txt`、`data/baseline_eq.json` | 目前主線建置的 baseline；何時更新見 [`rebuild_info/verification.md`](../../rebuild_info/verification.md) |
| `data/src_info.json`、`data/src_info_by_name.json` | 逐符號精煉 src/ 時的歷史紀錄（名稱、說明停在當時，沒有工具讀它）。現行的名稱與語意以 src/ 與 `rebuild_info/records/` 為準 |

**`PASS[RELOC]` 看不出的改動**：RELOC 在比對前把每個 fixup 的位置與整張 Fixup Record Table 塗白，所以「換掉某個 fixup 指向的符號」對它完全隱形。這種改動（例如跨符號讀取修正，見 `rebuild_info/equivalence/rules.md`「跨符號讀取不變式」）要用 WDISASM 反組譯 `.obj`、讀出 fixup 的符號名來確認。`PASS` 只保證沒有新增的程式碼或資料 bytes 差異。
