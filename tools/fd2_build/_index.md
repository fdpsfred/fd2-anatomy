# fd2_build — 正式建置

只用 `src/` 與程式庫建置重建版 `FD2.EXE`。編譯與連結不使用 `tests/` 的檔案，只有連結之後的組語逐條比對關卡讀 `tests/asm_align/` 的判斷者紀錄。單元測試的建置是另一套，見 [`tools/code_emit/_index.md`](../code_emit/_index.md)；三種建置的分工見 [`workflow.md`](../../rebuild_info/build_test/workflow.md)。

| 檔案 | 用途 |
| --- | --- |
| [`usage.md`](usage.md) | 輸出、選項、結束碼、連結後的檢查、供其他工具呼叫的函式，以及兩支分析工具的用法 |
| `build_fd2.py` | 編譯 `src/` 並連結成 `FD2.EXE`，再檢查結果。編譯器與旗標也定義在這裡，其他要編譯 `src/` 的工具由它取用 |
| `wlink_map.py` | 讀 wlink map 的符號行，供建置的檢查與其他要從 map 取名稱的工具使用 |
| `analyze_undefined.py` | 把正式建置回報的未定義符號分類，並列出引用它們的目的檔 |
| `crt_modules.py` | 列出原版有、重建版沒有連結的 Watcom 程式庫模組 |
| `test_build_fd2.py` | 編譯器與旗標的選用、建置輸出的判讀、`analyze_undefined.py` 的測試 |
| `test_wlink_map.py` | `wlink_map.py` 與連結後兩項檢查的測試 |
| `test_crt_modules.py` | `crt_modules.py` 的測試 |

## 跑法

```bash
python tools/fd2_build/build_fd2.py            # 正式建置，輸出 workspace/fd2_build/exe/out/FD2.EXE
python tools/fd2_build/build_fd2.py --src DIR/src --libs DIR/libs --out DIR/build --no-gate   # 建置另一棵來源樹
python tools/fd2_build/analyze_undefined.py    # 正式建置有未定義的符號時，把它們分類
python tools/fd2_build/crt_modules.py          # 正式建置少了原版的哪些程式庫模組；沒有輸出就是都有
python tools/fd2_build/test_build_fd2.py
python tools/fd2_build/test_wlink_map.py
python tools/fd2_build/test_crt_modules.py
```

正式建置需要 DOSBox-X、Watcom，以及開著 `FD2.LE` 的 Ghidra（組語關卡要用）。三支測試都不需要 DOSBox-X；`test_crt_modules.py` 與 `test_wlink_map.py` 各有項目讀正式建置的 map，還沒有建置時略過那些項目。

連結指示檔與編譯旗標的內容和理由見 [`wlink_settings.md`](../../rebuild_info/link/wlink_settings.md)，改動 `src/` 後要過的關卡見 [`verification.md`](../../rebuild_info/verification.md#改動-src-後的驗證關卡)。
