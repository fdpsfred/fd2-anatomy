# universe — 指令層全集列舉

列出全部遊戲函式（名稱以 `fd2_` 開頭的函式與 `main`）中需要歸類的指令運算元與記憶體存取，每一筆是一個 key，全部 key 合稱全集；同時檢查全集沒有漏收。除了由點名腳本即時算出的封閉事實，每個 key 都要由判斷者依 asm 歸類。本工具只列舉與檢查，不做歸類；Ghidra 端只讀不改。

| 檔案 | 內容 |
| --- | --- |
| `universe.py` | 命令列：執行 `EnumerateUniverse.java`、產生 key、檢查，寫出全集並印出報告；`tools/evidence/`、`tools/frame/`、`tools/worklist/` 等工具也引用它 |
| `EnumerateUniverse.java` | Ghidra script，收集指令事實與運算元普查 |
| [`rules.md`](rules.md) | 哪些存取與運算元產生 key、堆疊基底與運算元歸屬的判定、檢查項目 |
| `test_universe.py` | 測試 |

## 執行

需要 Ghidra 開著 FD2.LE，Ghidra MCP 在 127.0.0.1:8089 服務。

```
python tools/universe/universe.py            # 輸出到 workspace/universe/
python tools/universe/universe.py --out DIR  # 輸出到 workspace/ 底下的其他目錄
```

- 每次執行先清空整個輸出目錄，不沿用任何既有資料。輸出目錄要是 `workspace/` 底下的子目錄，否則拋例外（`workspace/` 本身也不行）。
- 預設的輸出目錄包含測試的輸出目錄，所以不要與測試同時執行。
- 報告印在畫面上，不寫成檔案。任一檢查失敗就以 exit 1 結束，失敗的項目列在報告最後（最多 50 筆）；腳本沒有在 FD2.LE 上跑完時拋例外。
- 執行約數秒；另有別的工具在用 Ghidra 時會先排隊（[`tools/ghidra_slot/`](../ghidra_slot/_index.md)）。
- 也可以從 Ghidra MCP 直接執行 `EnumerateUniverse.java`，只得到 `raw.tsv` 與 `operands.tsv`。唯一的參數是輸出目錄，而且必填；這時不會先清空目錄，也不限制它的位置。目前的 program 不是 FD2.LE 時拋例外，不建立任何東西。
- 自己經 HTTP 呼叫 `run_ghidra_script` 時，目標程式要放在 query string；放在 JSON body 會被忽略，腳本會在當下的 program 上執行。

## key

| key | 種類（`kind` 欄的名稱） | 意思 |
| --- | --- | --- |
| `M:<指令位址>:<R\|W>` | `memory` | 一般（非堆疊）記憶體的讀或寫；同一條指令同方向只有一個 key |
| `S:<指令位址>:<R\|W>` | `stack` | 運算元明寫的堆疊記憶體讀或寫；又讀又寫的運算元有兩個 key |
| `I:<指令位址>:<運算元索引>` | `immediate` | 立即數 |
| `D:<指令位址>:<運算元索引>` | `lea-displacement`；堆疊位址是 `stack lea-displacement` | `LEA` 位址運算元中的常數，位移與比例都算；位址沒有用到暫存器的 `LEA` 是 `I:` |

精確的條件與不在全集內的項目見 [`rules.md`](rules.md)。

## 輸出（`workspace/universe/`）

全部是 UTF-8、LF、tab 分隔，第一行是欄名；位址是 8 位小寫十六進位。同一個 Ghidra 狀態重複執行，三個檔案都逐 byte 相同。

| 檔案 | 內容 |
| --- | --- |
| `raw.tsv` | 事實，每筆一列：`kind func entry instr ord mnem size regs consts is_stack text owner`；`kind` 為 `LOAD`／`STORE`／`ABSR`／`ABSW`／`FRAME`／`IMM`／`DISP`／`SLOAD`／`SSTORE` |
| `operands.tsv` | 運算元普查，每個運算元一列，沒有運算元的指令也有一列（`opidx` 為 -1）：`func instr opidx mnem optype objs ldst ramvn absvn wesp mem stack reftype text` |
| `universe.tsv` | 全集，每個 key 一列：`key kind func entry instr text`，依函式位址、指令位址排列；同一條指令內依 `raw.tsv` 的列順序 |

`raw.tsv` 與 `operands.tsv` 各欄的意義寫在 `EnumerateUniverse.java` 開頭。

## 測試

```
python tools/universe/test_universe.py
```

需要 Ghidra 開著 FD2.LE。輸出寫到 `workspace/universe/test/`，每次重新產生。Ghidra 只開 FD2.LE 時，「拒絕其他程式」那一項略過。
