# tools/src_refine/_index.md

判斷者：agent
commit：c9f390aa1

## L3-8 6:4622fbdc9b5c

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `hash_check.py` 比對 sha256 與 `baseline_hash.txt` 第一行 | repo tools/src_refine/hash_check.py；repo tools/src_refine/data/baseline_hash.txt:1；run `python tools/src_refine/hash_check.py`，目前的建置印出 `PASS`、結束碼 0，給另一個執行檔印出 `FAIL`、結束碼 1 | 保留 | |
| `eqcheck.py` 判定與 baseline 是否只差資料的位置與 fixup 紀錄的次序 | repo tools/src_refine/eqcheck.py；repo tools/src_refine/data/baseline_eq.json；run `python tools/src_refine/eqcheck.py`，目前的建置印出 `PASS[STRICT]`、結束碼 0 | 修改 | 原寫「兩次建置是否只差資料位置」；程式比的是一個執行檔與 `baseline_eq.json`，而且 `PASS[STRICT]` 指的是只有 fixup 紀錄的次序不同。也補上 `--gen` |
| `baseline_hash.txt` 與 `baseline_eq.json` 是目前主線建置的 baseline | run 以 `eqcheck.py` 的 `profile` 重算目前的建置，各欄與 `baseline_eq.json` 相同，`hash_check.py` 對同一個執行檔 `PASS` | 保留 | |
| 何時更新、怎麼更新 | repo rebuild_info/verification.md | 改成連結 | 原來只連到整份文件，改成連到「改動 src/ 後的驗證關卡」 |
| limit_wait.py 由重設時刻算出等待秒數 | repo tools/src_refine/limit_wait.py；run `python tools/src_refine/limit_wait.py "resets 6:50am"`，exit 0，印出秒數 | 保留 | |

## L12-20 8:fb2034613fa6

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| 三個指令的寫法 | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py；run 三個指令都執行過，`--gen` 在另一個資料夾的複本中執行，產生的各欄與 `baseline_eq.json` 相同 | 修改 | 原來沒有寫用法，而 `rebuild_info/verification.md` 指到這裡看怎麼執行 |
| 只讀檔、預設路徑、結束碼 | repo tools/src_refine/hash_check.py；repo tools/src_refine/eqcheck.py；run 不給路徑時檢查 `workspace/fd2_build/exe/out/FD2.EXE`，路徑不存在、執行檔不同時兩支都是結束碼 1 | 修改 | 原來沒有寫 |
| `--gen` 要給路徑、直接覆寫、不核對 `baseline_hash.txt` | repo tools/src_refine/eqcheck.py | 修改 | 原來沒有寫 |
| 哪一種改動用哪一個指令 | repo rebuild_info/verification.md | 改成連結 | 原來沒有寫，正本是驗證關卡的表格 |

## L22-22 1:02fd455dc61b

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `PASS[RELOC]` 看不出換掉 fixup 指向的符號 | repo rebuild_info/verification.md；run 把目前建置中一筆 fixup 的目標改掉（紀錄與程式碼中的值一起改），以 `eqcheck.py` 的 `profile` 判定，得到 `RELOC` 通過，改一個不屬於 fixup 的 byte 則不通過 | 改成連結 | 原來在這裡重述塗白的原因與 `PASS` 保證的範圍，正本是驗證文件的「盲點」 |
| 改用什麼方法確認 | repo rebuild_info/equivalence/rules.md | 改成連結 | 原來在這裡重述以 WDISASM 反組譯 `.obj` 讀 fixup 的符號名，正本在等價規則 |

## 刪除

| 說法 | 證據 | 結論 | 說明 |
| --- | --- | --- | --- |
| `data/src_info.json`、`data/src_info_by_name.json` 是逐符號精煉的歷史紀錄 | run 在 `tools/` 與 `tests/` 的程式中搜尋 `src_info` 與 `name_final`，沒有程式使用；run 以每筆的 `name_final` 查 src/，1016 筆中有 262 筆不存在；commit c47448654 | 刪除 | 兩個檔都已刪：內容過時、沒有人讀 |
