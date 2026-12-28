# ghidra_snapshot — Ghidra 狀態文字快照

把 Ghidra 目前對 `FD2.LE` 的分析成果匯出成排序穩定的純文字，讓 Ghidra 的變化成為 git 看得到的 diff，同時當作 Ghidra 內容的備份。採用這個做法的理由見 [ADR 0004](../../docs/adr/0004-ghidra-state-as-versioned-text.md)，輸出放在 repo 根目錄的 [`ghidra_snapshot/`](../../ghidra_snapshot/_index.md)（進版控）。

| 檔案 | 內容 |
| --- | --- |
| `ExportGhidraSnapshot.java` | 匯出工具（Ghidra script），不修改程式。`tools/data_design/unit.py`、`tools/rewrite_run/ghidra_sync.py` 與 `tools/kb_rollcall/facts.py` 也會執行它 |
| `test_snapshot.py` | 匯出工具的測試 |

## 匯出

需要 Ghidra 開著 FD2.LE。透過 Ghidra MCP 執行，約 2 秒；`<repo>` 代表 repo 根目錄的絕對路徑（正斜線）：

```
run_ghidra_script(
  script_name="<repo>/tools/ghidra_snapshot/ExportGhidraSnapshot.java",
  program="FD2.LE",
  args="<repo>/ghidra_snapshot")
```

- 唯一的參數是輸出目錄，必填，沒給就拋例外。Ghidra MCP 執行前會把腳本複製到 `~/ghidra_scripts/`，腳本無法從自己的位置找到 repo，所以沒有預設路徑。
- 目前的 program 不是 `FD2.LE` 就拋例外，避免把快照換成另一個 binary 的狀態。
- 拋例外或收集內容的中途失敗時，不會建立輸出目錄，也不會寫任何檔案。
- 用 HTTP 直接呼叫時，目標程式要放在 query string（`run_ghidra_script?program=FD2.LE`）。放在 JSON body 裡會被忽略，腳本會在當下的 current program 上執行；回應中的 `Program:` 行是實際執行的程式。

## 輸出

每個檔案的開頭有 `#` 註解說明內容，欄位以 `|` 分隔；`program.txt` 的識別與筆數、enum 的成員寫成「名稱 = 值」。大多是一行一筆；函式的 storage 與區域變數、型別的欄位與成員，以縮排的行接在所屬的那一筆之後，註解則是一則一個區塊。

| 檔案 | 內容 |
| --- | --- |
| `program.txt` | 程式識別（格式、語言、compiler spec、執行檔 MD5／SHA-256）、memory block、各檔的筆數 |
| `functions.txt` | 每個 function 的位址、本體大小、呼叫慣例、簽章來源、stack purge、thunk／noreturn 等旗標、function tag、簽章、custom storage 配置、已命名的區域變數 |
| `comments.txt` | plate、pre、post、EOL、repeatable 註解全文 |
| `data_types.txt` | struct、union、enum、typedef、function definition 的定義、struct 與 union 的欄位註解、型別的說明 |
| `labels.txt` | 標籤的位址、符號種類、來源、是否為 primary、含 namespace 的名稱 |
| `data.txt` | 每一筆 defined data 的位址、大小、型別、主要符號名與其來源 |
| `bookmarks.txt` | 全部 bookmark |

同樣的 Ghidra 狀態重複匯出，輸出逐 byte 相同。檔案一律是 UTF-8、LF 換行，不含時間戳；`.gitattributes` 把 `ghidra_snapshot/*.txt` 固定成 `eol=lf`，Windows checkout 不會改成 CRLF。

### 不列出的內容

LE loader 依重定位表產生的三類產物不是分析成果，只把筆數記在 `program.txt`：

| 產物 | 判定方式 | `program.txt` 的筆數 |
| --- | --- | --- |
| fixup 型別 | category 是 `/_le` 或在其底下 | `counts.excluded.loaderFixupTypes` |
| fixup 標籤 | 名稱完全符合 `fix_off32_` 加 8 位小寫十六進位，不看來源 | `counts.excluded.loaderFixupLabels` |
| fixup 註解 | PRE 註解全文完全符合 `fixup to -> ` 加 8 位小寫十六進位 | `counts.excluded.loaderFixupComments` |

fixup 標籤已從 FD2.LE 刪除，所以筆數是 0；不是 0 就表示有這種標籤又出現了。

另外有兩種內容也不列出：

- 自動命名的符號（`DAT_`、`LAB_`）、內建型別，以及指標與陣列型別，因為它們不帶判斷。`data.txt` 仍逐筆列出 defined data，所以對某個位址套用型別或改名都會出現在 diff 裡。
- 指令本身（反組譯的結果）、reference、指令的 flow override、equate、變數與 enum 成員的註解。只改這些內容時快照不會變（函式的本體大小跟著改變時除外），要另外記錄。

## 匯出時機

- 改過 FD2.LE 的工作，存檔後重新匯出，快照的 diff 與造成它的改動放在同一個 commit。改了快照涵蓋的內容，commit 卻沒有快照 diff，就是漏匯出。
- 只讀 Ghidra 的工作，結束時重新匯出應與 HEAD 的快照逐 byte 相同，以此確認快照涵蓋的內容沒有被改到。
- 匯出的是整個程式的狀態，同一時間只能有一個 agent 修改 Ghidra 並匯出。
- 工作中斷後續跑時，若快照與 HEAD 不同，重新匯出並以匯出結果為準，不要把快照還原成 HEAD。中斷前 Ghidra 可能已經存檔，還原會讓快照與 Ghidra 的實際狀態不符。

## 測試

```
python tools/ghidra_snapshot/test_snapshot.py
```

需要 Ghidra 開著 FD2.LE 並在 127.0.0.1:8089 服務，而且 `ghidra_snapshot/*.txt` 已 stage 或 commit。輸出寫到 `workspace/ghidra_snapshot/`，每次會先清空要用的子資料夾，所以不要同時執行兩份。Ghidra 只開 FD2.LE 時，「拒絕其他程式」那一項略過。
