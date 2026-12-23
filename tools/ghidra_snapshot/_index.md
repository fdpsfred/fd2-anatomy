# ghidra_snapshot — Ghidra 狀態文字快照

把 Ghidra 目前對 `FD2.LE` 的分析成果匯出成排序穩定的純文字，讓 Ghidra 的變化成為 git 看得到的 diff，同時當作 Ghidra 內容的備份。這是 [ADR 0004](../../docs/adr/0004-ghidra-state-as-versioned-text.md) 的實作，輸出在 repo 根目錄的 [`ghidra_snapshot/`](../../ghidra_snapshot/_index.md)（進版控）。

| 檔案 | 內容 |
| --- | --- |
| `ExportGhidraSnapshot.java` | 匯出工具（Ghidra script），不修改程式 |
| `test_snapshot.py` | 匯出工具的測試，對執行中的 Ghidra 實跑 |

## 匯出

透過 Ghidra MCP 執行，唯一的參數是輸出目錄，而且必填。`<repo>` 代表 repo 根目錄的絕對路徑（正斜線）：

```
run_ghidra_script(
  script_name="<repo>/tools/ghidra_snapshot/ExportGhidraSnapshot.java",
  program="FD2.LE",
  args="<repo>/ghidra_snapshot")
```

- 參數必填的原因：Ghidra MCP 執行前會把腳本複製到 `~/ghidra_scripts/`，腳本無法從自己的位置找到 repo，所以不猜預設路徑；沒給參數就在建立任何東西之前拋例外。
- 目前的 program 不是 `FD2.LE` 就拋例外，連輸出目錄都不建立，避免把快照換成另一個 binary 的狀態。
- 全部內容先在記憶體收齊才開始寫檔，避免中途失敗留下新舊混雜的目錄。

## 輸出

一個面向一個檔案，每行一筆，欄位以 `|` 分隔；每個檔案開頭幾行 `#` 註解說明欄位。

| 檔案 | 內容 |
| --- | --- |
| `program.txt` | 程式識別（語言、compiler spec、執行檔 MD5／SHA-256）、memory block、各節筆數 |
| `functions.txt` | 每個 function 的位址、本體大小、呼叫慣例、簽章與其來源、stack purge、thunk／noreturn 等旗標、function tag、custom storage 配置、具名的區域變數 |
| `comments.txt` | plate、pre、post、EOL、repeatable 註解全文 |
| `data_types.txt` | struct、union、enum、typedef、function definition 的完整定義與欄位註解 |
| `labels.txt` | 使用者或分析建立的標籤與其 namespace、來源 |
| `data.txt` | 每一筆 defined data 的位址、大小、型別、主要符號名 |
| `bookmarks.txt` | 全部 bookmark |

### 不列出的內容

LE loader 依重定位表產生的三類產物不是分析成果，不列出，只把筆數記在 `program.txt` 的 `counts.excluded.*`，數量變動仍看得見：

| 產物 | 判定方式 | `program.txt` 的筆數 |
| --- | --- | --- |
| fixup 型別 | category 是 `/_le` 或在其底下 | `counts.excluded.loaderFixupTypes` |
| fixup 標籤 | 名稱完全符合 `fix_off32_` 加 8 位小寫十六進位 | `counts.excluded.loaderFixupLabels` |
| fixup 註解 | PRE 註解全文完全符合 `fixup to -> ` 加 8 位小寫十六進位 | `counts.excluded.loaderFixupComments` |

標籤依名稱判定、註解依全文判定，兩者各自計數，筆數不必相同。兩者都涵蓋位在指令或資料項目中段的位置，所以筆數比只看 code unit 起點或只看資料區的計算多。標籤只看名稱、不看來源，手動取了同樣格式名稱的標籤也會被排除。

自動命名的符號（`DAT_`、`LAB_`）與由內建型別衍生的指標、陣列不帶判斷，也不列出；`data.txt` 仍逐筆列出 defined data，所以對某個位址套用型別或改名都會出現在 diff 裡。

### 決定性

同樣的 Ghidra 狀態重複匯出逐 byte 相同：所有集合都顯式排序，不含時間戳，檔案一律 UTF-8、LF 換行，註解內的 CRLF 正規化成 LF。repo 根目錄的 `.gitattributes` 把 `ghidra_snapshot/*.txt` 固定成 `eol=lf`，Windows checkout 不會改成 CRLF。

## 匯出時機

- 改過 FD2.LE 的工作，存檔後重新匯出，快照的 diff 與造成它的改動放在同一個 commit。commit 有 Ghidra 的改變卻沒有快照 diff，就是漏匯出。
- 只讀 Ghidra 的工作，結束時重新匯出應與 HEAD 的快照逐 byte 相同，以此證明沒有改到 Ghidra。
- 匯出的是整個程式的狀態，同一時間只能有一個 agent 修改 Ghidra 並匯出。
- **中斷續跑**：快照與 HEAD 不同時，重新匯出並以匯出結果為準，不要把快照還原成 HEAD。中斷前 Ghidra 可能已經存檔，還原只會讓快照描述一個不存在的狀態。

## 測試

```
python tools/ghidra_snapshot/test_snapshot.py
```

需要 Ghidra 開著 FD2.LE 並在 127.0.0.1:8089 服務。測試的暫存輸出依 `tools/` 的慣例寫到暫存區中以本工作命名的資料夾，每次都先清空，只讀自己剛寫入的資料：

- 輸出恰好七個檔案，UTF-8、只有 LF、結尾有換行；`program.txt` 識別為 FD2.LE；三類 loader 產物沒有出現在清單中，fixup 型別與註解的筆數大於零，fixup 標籤（已從程式刪除）是零；function 筆數與 Ghidra 回報的一致。
- 同一狀態連續匯出兩次，七個檔案逐 byte 相同。
- 對 Ghidra 中另一個開啟的程式執行時拋例外且不建立輸出目錄（Ghidra 只開 FD2.LE 時略過）；沒給輸出目錄時拋例外。
- 以 `core.autocrlf=true` 從 index 強制取出 `ghidra_snapshot/*.txt`，換行仍是 LF、內容與 index 相同（快照須已 stage 或 commit）。

用 HTTP 直接呼叫時，目標程式要放在 query string（`run_ghidra_script?program=FD2.LE`）；放在 JSON body 裡會被忽略，腳本會在當下的 current program 上執行。測試會核對回應中的 `Program:` 行，防止這種靜默錯置。
