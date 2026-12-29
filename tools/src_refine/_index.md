# tools/src_refine/ -- 建置後與 baseline 比較

| 檔案 | 用途 |
|---|---|
| `hash_check.py` | 檢查建置出的 `FD2.EXE` 的 sha256 是否等於 `data/baseline_hash.txt` 第一行 |
| `eqcheck.py` | 判定建置出的 `FD2.EXE` 與 baseline 是否只差資料的位置與 fixup 紀錄的次序（`PASS[STRICT]`／`PASS[RELOC]`），比對的是 `data/baseline_eq.json`；`--gen` 重產這個檔 |
| `data/baseline_hash.txt`、`data/baseline_eq.json` | 目前主線建置的 baseline；何時更新、怎麼更新見[驗證關卡](../../rebuild_info/verification.md#改動-src-後的驗證關卡) |
| `limit_wait.py` | 由用量上限的訊息（例如 `resets 6:50am`）算出要等幾秒；用法 `python tools/src_refine/limit_wait.py "<訊息>" [緩衝秒數]` |

## 用法

```
python tools/src_refine/hash_check.py [FD2.EXE 的路徑]
python tools/src_refine/eqcheck.py [FD2.EXE 的路徑]
python tools/src_refine/eqcheck.py --gen <FD2.EXE 的路徑>
```

- 前兩個指令只讀檔，不給路徑時檢查 `workspace/fd2_build/exe/out/FD2.EXE`；通過時結束碼是 0，不通過或找不到檔案時是 1。
- `--gen` 一定要給路徑，會直接覆寫 `data/baseline_eq.json`，不檢查給的執行檔是否就是 `baseline_hash.txt` 記的那次建置；`baseline_hash.txt` 要自己改。
- 哪一種改動用哪一個指令，見[驗證關卡](../../rebuild_info/verification.md#改動-src-後的驗證關卡)。

`PASS[RELOC]` 看不出「換掉某個 fixup 指向的符號」這種改動，原因見 [eqcheck 的盲點](../../rebuild_info/verification.md#eqcheck--rename-功能等價-gate)，改用什麼方法確認見[跨符號讀取不變式](../../rebuild_info/equivalence/rules.md#跨符號讀取不變式禁越界索引)。
