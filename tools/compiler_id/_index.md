# compiler_id — 原版的編譯器與原始碼語言

判定原版的遊戲函式是哪一個 Watcom 編譯器的輸出（C 編譯器 WCC386 或 C++ 編譯器 WPP386）、有沒有混用、以什麼選項編譯，以及原始碼是不是 C 風格。結論在 [`rebuild_info/original_compiler.md`](../../rebuild_info/original_compiler.md)，這裡是產生證據的工具。改寫函式時常用的 `fndiff.py` 與 `signedness.py` 也在這裡。

工具只列出事實與計數，不下結論：哪一類差異算什麼、某個函式為什麼偏向某一邊，由判斷者讀 asm 決定，寫在 `signatures.py` 的偵測器與 `data/` 的紀錄。

指令、旗標、需要的環境、輸出與測試的跑法，以及判讀數字時要知道的事，見 [`usage.md`](usage.md)。

## 平常要用的

```
python tools/compiler_id/fndiff.py fd2_check_battle_end_condition   # 函式與原版不同的指令
python tools/compiler_id/signedness.py                              # 條件跳躍號性與原版不同的地方
python tools/compiler_id/wppcheck.py                                # src/ 與 tests/ 以 WPP386 編譯有沒有錯誤或警告
```

前兩個讀正式建置的目的檔，要先執行 `tools/fd2_build/build_fd2.py`；第三個在 DOSBox-X 內編譯。

## 命令列工具

| 檔案 | 用途 |
| --- | --- |
| `compile.py` | 在 DOSBox-X 內以指定的編譯器、版本與選項編譯 src/；其他工具也用它編譯 |
| `wppcheck.py` | src/ 與 tests/ 的每個 `.c` 能不能以 WPP386 編譯而沒有任何訊息 |
| `survey.py` | 原版的每個遊戲函式與兩次建置的距離、堆疊探測數值與特徵計數；多個建置各一列的比較；特徵沿原版位址的分布 |
| `diffcat.py` | 兩次建置之間有哪些種類的差異，原版的每一段與哪一邊相同 |
| `explain.py` | 列出讓某個函式偏向某一邊的每一段指令；點名 `data/nearer_wcc.tsv` |
| `fndiff.py` | 指名的遊戲函式在原版與正式建置之間不同的指令 |
| `signedness.py` | 原版與正式建置只差在有號／無號條件跳躍的地方；數值在 0x80000000 以上時，這是行為差異 |
| `units.py` | 從函式之間共用的結尾找出原版的編譯單位；實驗兩個檔合成一個單位編譯的結果 |
| `micro.py` | 以兩個編譯器在各組選項下編譯 `micro/` 的小型測試檔，看每種寫法產生什麼指令 |
| `datalay.py` | 不靠機器碼的證據：重複的字串常數存幾份、公開資料放在哪個區段 |
| `asmdecl.py` | 手寫組語函式在 C 這一邊怎麼宣告，呼叫者才最接近原版；點名 `data/asm_decl.tsv` |
| `noprobe.py` | 沒有堆疊探測開頭的遊戲函式是手寫組語還是編譯器輸出的證據；點名 `data/no_probe.tsv` |
| `dllload.py` | 音效程式庫的 `DLLLOAD.C` 模組（`src/ail/dllload.c`）編譯後與原版的距離 |
| `memmodel.py` | 記憶體模型（`-ms`、`-mf`）對輸出的影響，與原版的對照 |
| `fpmodel.py` | 浮點選項對輸出的影響；387 模擬器由哪個目的檔帶進執行檔 |
| `quirks.py` | 實測 [`toolchain_quirks.md`](../../rebuild_info/build_test/toolchain_quirks.md) 記載的工具鏈陷阱 |
| `driver.py` | 編譯驅動程式 WCL386 對各種副檔名執行哪一個編譯器 |
| `strings_scan.py` | 執行檔中可能透露原始碼語言的字串 |
| `traces.py` | C++ 可能留下的痕跡：執行期名稱、啟動時的初始化表、虛擬函式表形狀的資料、重複的指令片段 |

## 共用的模組、資料與測試

| 檔案 | 用途 |
| --- | --- |
| `omf.py` | 讀編譯器的目的檔。一個函式的程式碼不一定連續放在它的符號之後，`pieces` 給出屬於它的每一段。限制：`parse` 與 `objects` 只能讀標準的 32 位元 OMF，不能讀 Easy OMF-386 的模組（兩者的差別見 [`omf_386.md`](../../rebuild_info/link/omf_386.md)）；`library` 只讀符號名稱，兩種都可以 |
| `cid.py` | 原版與目的檔中每個遊戲函式的機器碼、正規化的指令序列、兩個序列的距離、迴圈與位元組比較的計數 |
| `signatures.py` | 判斷者命名的差異類別，寫成偵測器，各附它出現在哪一個編譯器的輸出 |
| `micro/*.c` | 小型測試檔，每一份的用途寫在檔案開頭的註解；哪支工具編譯哪一份見 `usage.md` |
| `data/nearer_wcc.tsv` | 距離偏向 WCC386 的每個函式的成因 |
| `data/no_probe.tsv` | 沒有堆疊探測的每個遊戲函式的判定（`asm` 或 `compiler_tail`）與依據 |
| `data/asm_decl.tsv` | 被 C 呼叫的每個手寫組語函式決定用的宣告，與寫下時的數字 |
| `test_compiler_id.py` | 以上全部的測試 |
