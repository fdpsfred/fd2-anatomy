# evidence — 立即數與位址來源的證據

為全集（[`tools/universe/`](../universe/_index.md)）的立即數（`I:`）、非堆疊的記憶體存取（`M:`）與 `LEA` 位移（`D:`）產生判斷者要讀的證據：立即數用在哪裡、位址從哪裡來。唯一由腳本記錄的類別是立即數的四種封閉事實（fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`），其餘全部只是證據，每一筆的歸類由判斷者依 asm 決定。Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `evidence.py` | 命令列：重新列舉全集、執行 `EvidenceFacts.java`、檢查，寫出證據檔與報告 |
| `EvidenceFacts.java` | Ghidra script，收集事實 |
| [`fields.md`](fields.md) | 輸出各欄的意義：封閉事實的條件、使用點與主體的寫法、位址的形式、分組與延伸路徑、檢查項目，以及讀證據時的限制 |
| `test_evidence.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/evidence/evidence.py            # 輸出到 workspace/evidence/
python tools/evidence/evidence.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空輸出目錄，不沿用任何既有資料。輸出目錄必須在 `workspace/` 底下，否則拋例外。
- 報告同時印出來。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後；腳本沒有在 FD2.LE 上跑完時拋例外。
- 執行不到一分鐘；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 也可以從 Ghidra MCP 直接執行 `EvidenceFacts.java`，只得到事實檔。兩個參數都必填：輸出目錄、全集的 `raw.tsv`。目前的 program 不是 FD2.LE 時拋例外，不寫任何檔案。

## 輸出（`workspace/evidence/`）

全部是 UTF-8、LF。`.tsv` 以 tab 分隔，第一行是欄名，位址欄是 8 位小寫十六進位；`report.txt` 是給人讀的文字。同一個 Ghidra 狀態重複執行，全部輸出逐 byte 相同。各欄的意義見 [`fields.md`](fields.md)。

| 檔案 | 內容 |
| --- | --- |
| `imm.tsv` | 證據，每個 `I:` key 一列，依全集順序：`key func instr mnem value size fact fixup op subject how check released group text` |
| `addr.tsv` | 證據，每個非堆疊 `M:` 與 `D:` key 一列，依全集順序：`key func instr via size form g a idx stk c terms addr labels inner dynamic item text` |
| `groups.tsv` | 閱讀順序的分組：`group family subject count funcs values_seen` |
| `links.tsv` | 延伸路徑：`subject reaches depth path` |
| `report.txt` | 各種證據的筆數、要回 asm 確認的 `PUSH` 清單，最後是檢查結果 |
| `universe/` | 這次重新列舉的全集（`tools/universe/` 的輸出） |
| `imm_raw.tsv` | 每個立即數的事實：`func instr opidx mnem value size fixup fact op subject how check text` |
| `addr_raw.tsv` | 每筆非堆疊存取與 `LEA` 位移的事實：`kind func instr ord size form terms addr labels inner dynamic item text` |
| `edges.tsv` | 反編譯器看到的值流向：`func instr kind from to`（`kind` 為 `store`／`arg`／`ret`／`cmp`） |
| `funcs.tsv` | 每個遊戲函式：`func entry instrs reached ext_entries iterations`（指令數、抽象解譯走到的指令數、從函式外進入的指令數、處理指令的總次數） |
| `chk.tsv` | 每個 `CALL __CHK`：`func instr prev_instr prev_text` |
| `fixups.tsv` | 遊戲指令內的每筆 fixup：`func instr pos stored length text`（在指令內的位置、存的 dword、指令長度） |

`test_evidence.py` 以這個表核對實際輸出的欄名，改欄位時兩邊一起改。

## 測試

```
python tools/evidence/test_evidence.py
```

需要 Ghidra 開著 FD2.LE，狀態與 commit 中的 `ghidra_snapshot/` 相同，並需要真實遊戲檔。輸出寫到 `workspace/evidence/test/`。Ghidra 只開 FD2.LE 時，「拒絕其他程式」那一項略過。
