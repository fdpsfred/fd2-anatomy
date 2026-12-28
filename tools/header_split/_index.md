# tools/header_split/ -- struct 版面斷言的實測

| 檔案 | 用途 |
| --- | --- |
| `assert_probe.py` | 實測 `src/include/` 的 struct 版面斷言（`ASSERT_OFFSET`、`ASSERT_SIZE`，巨集定義在 `src/include/common.h`）：位移或大小與原版不符時編譯會失敗，符合時不產生程式碼也不佔資料 |

## assert_probe.py

```bash
python tools/header_split/assert_probe.py
```

- 需要 DOSBox-X 與 Watcom，沒有參數；用正式建置給遊戲檔的編譯器與旗標編譯。改了這兩個巨集，或換了編譯器、編譯旗標之後，用它確認斷言仍然有效。
- 最後一行印出 `RESULT: PASS`、結束碼 0，代表全部符合預期；結束碼 1 是有案例不符合預期，或編譯沒有完成。
- 案例的 header 複本、原始檔、目的檔與編譯器輸出在 `workspace/header_split/assert_probe/`。每次執行都會先清空這個資料夾，中途還會再清空一次，所以不要同時跑兩份；跑完只留下 `ok`、`badoff`、`badsize` 三個案例，先編譯的 `probe` 不會留下。
- 實測只改動 `runtime_char` 的一筆位移斷言與它的大小斷言。各案例改了哪一行、預期什麼結果，寫在檔頭的說明。
