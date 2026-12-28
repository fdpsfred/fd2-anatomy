# tools/stkdiag/

重建版顯示 "Stack Overflow!" 後結束時，用來找出是哪個函式的堆疊探測觸發的。

| 檔案 | 用途 |
|---|---|
| `gen_stkdiag.py` | 產生 `STKDIAG.OBJ`，寫到 `workspace/fd2_build/exe/out/obj/`。連結時它取代 Watcom 程式庫 `CLIB3S.LIB` 的 `stk` 模組（`__CHK` 等堆疊檢查函式）：ESP 與堆疊下限的比較相同，只省略「SS 與程式啟動時不同就放行」這一項（主堆疊與 AIL 私有堆疊的 SS 相同，不影響結果）；觸發時先印出 `PROBE=xxxxxxxx ESP=xxxxxxxx`，再印出 `Stack Overflow!` 並結束程式 |

探測誤判的實例與原因見[堆疊探測的分布](../../rebuild_info/build_test/playtest_bugs.md#g-堆疊探測的分布音效初始化時顯示-stack-overflow-後結束)。

## 用法

1. 先完成一次正式建置（[`tools/fd2_build/`](../fd2_build/_index.md)），再執行 `python tools/stkdiag/gen_stkdiag.py`。建置會清空放目的檔的資料夾，所以重新建置後要再產生一次。
2. 在 `workspace/fd2_build/exe/` 把 `fd2.lnk` 複製成 `diag.lnk`：`name` 與 `option map=` 改成別的檔名（例如 `FD2DIAG.EXE`、`fd2diag.map`），並在 `library` 各行之前加一行 `file E:\out\obj\STKDIAG.OBJ`。
3. 把同一個資料夾的 `fd2build.conf` 複製一份，最後一行的 `E:\build.bat` 改成 `D:\BIN\WLINK.EXE @E:\diag.lnk`，用 DOSBox-X 執行它來連結。
4. 把連結出的執行檔放進遊戲資料夾，重現問題，記下畫面上的 `PROBE` 與 `ESP`。訊息寫到標準錯誤輸出，用 `>` 轉向不會進到檔案。

## 對照 map

`PROBE` 減 10 是觸發探測的函式的開頭。它與 `ESP` 都是執行時的位址，不是 map 上的位址，相差物件載入的位置（[DOS/4GW 把物件載入到哪裡](../../rebuild_info/link/le_layout.md#dos4gw-把物件載入到哪裡)）：

- **函式**：物件從 4 KB 分頁的開頭載入，所以 `PROBE` 減 10 的最後三個十六進位數字，與 map 中這個函式的 `0001:` 位移相同。只有從 `src/` 編譯的函式可能帶有探測，`ailv3.lib` 與 Watcom 程式庫的函式不必考慮。符合的仍不只一個時，把 `PROBE` 減 10 再減去各自的位移，得到的載入位置在 DOSBox-X 中應該接近上述文件量到的程式碼物件位置。
- **堆疊**：`ESP` 減去資料物件的載入位置，得到 `0002:` 位移。落在 `STACK` 區段的是主堆疊；略低於 `data_ail_isr_private_stack_gap_8b` 結尾的是 AIL 計時器中斷的堆疊，表示中斷中執行了帶有探測的函式。
