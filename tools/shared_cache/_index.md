# tools/shared_cache/ -- repo 外的共用快取與遊戲檔位置

所有 git worktree 共用、放在 repo 外的快取，也是「真實遊戲檔在哪裡」的唯一出處。寫工具要保存共用結果、取得某個 commit 的建置或讀遊戲檔時用它，不自己組路徑。

| 檔案 | 用途 |
|---|---|
| [`usage.md`](usage.md) | 程式介面、快取與遊戲檔的位置（環境變數 `FD2_CACHE`、`FD2_GAME_DIR`）、指紋、寫入、主線建置與清理的規則 |
| `shared_cache.py` | 模組與命令列 |
| `test_shared_cache.py` | 測試 |

## 跑法

```bash
python tools/shared_cache/shared_cache.py where                 # 快取位置
python tools/shared_cache/shared_cache.py game-dir              # 遊戲檔位置
python tools/shared_cache/shared_cache.py mainline-build HEAD   # 取得（必要時建置）一個 commit 的建置，印出資料夾；不給 commit 就是 HEAD
python tools/shared_cache/shared_cache.py prune                 # 清理主線建置與 30 天沒被取用的結果；主線分支不是 main 時加 --mainline 分支名
python tools/shared_cache/test_shared_cache.py -k Unit          # 單元測試，約半分鐘，不需要 DOSBox-X
python tools/shared_cache/test_shared_cache.py                  # 全部，約 17 分鐘
```

`mainline-build` 在快取沒有該 commit 時需要 DOSBox-X 與 Watcom。單元測試使用暫存的快取目錄與暫存的 git repo，但需要真實遊戲檔。

全部的測試另外需要 DOSBox-X、Watcom、`tools/wgd/` 用的 LLVM，以及開著 FD2.LE 的 Ghidra（建置時的組語逐條比對關卡要用），執行時注意：

- 整合測試檢查的是已 commit 的 HEAD，`src/`、`libs/`、`tools/`、`tests/` 有未 commit 的改動（包括未追蹤的檔案）時直接報錯。
- 它的 DOSBox-X 名額與 Ghidra 腳本名額都放在暫存的快取目錄，不與其他工作一起計算或排隊，所以執行期間不要有其他使用 DOSBox-X 或 Ghidra 腳本的工作。
- 它也在主工作目錄執行整局差分、單元測試與 replay 建置，會覆寫 `workspace/wgd/`、`workspace/emit_drive/`、`workspace/fd2_play/` 與 `tests/OUT/` 的輸出，不要與用到它們的工作同時執行。
