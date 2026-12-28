# 模擬差分的比對與結果

## 分類與比對

每次執行記錄每個被寫過的 byte 的最終值，以及 live-in（先讀後寫的 byte 與讀到的值）；堆疊與 code 物件不記錄。`dat` 替身放進配置區的資源內容不算寫入，受測函式讀到時算 live-in。每個 byte 分成兩類：

| 類別 | 內容 | 比對 |
| --- | --- | --- |
| 遊戲資料 | `data_fd2_` 全域（`名稱+位移`）、`owner` 所指的堆積區塊（`*擁有者+位移`）、`arg buf` 的緩衝區（`bufN+位移`）、`alloc` 與 `dat` 替身的配置區（`arena+位移`） | 比 |
| 其他 | CRT 與 AIL 的全域、沒有名稱的 static、其他堆積、快照 RAM 之外而不屬於上述緩衝區或配置區的野位址 | 只計數 |

兩邊的位址不同，一律以名稱對應。只有規格以 `pointer` 列出的欄位會把 4 byte 換成記號（`&名稱+位移`、`&*擁有者+位移`、`&函式+位移`，空指標是 `&0`，認不出指向哪裡的是 `&?` 加原值），其餘照原值比對。

每次執行要符合下列各項，全部執行都通過才是結束碼 0：

- 兩邊的狀態都是 `ok`；
- `EAX` 依 `returns` 相等；
- 遊戲資料的寫入相等，扣掉例外紀錄（`rebuild_info/records/exceptions/`）中「## 函式級模擬差分」表列出的全域；
- 呼叫替身的順序與次數相同（不比參數）；
- 遊戲資料的 live-in 一致：兩邊都讀的位置值相同；只有一邊讀的位置，另一邊的起始值（快照的值，或 `patch` 與種子寫入的值）要相同。

## 盲點

- 「其他」的 byte 只計數：只有一邊寫野位址或 CRT 全域時，只看得到兩邊的計數不同。原版自己的緩衝區溢出會寫到野位址，寫入的值隨堆積佈局而定，所以不比；實例見 [`fd2_ai_score_offensive_spell.md`](../../rebuild_info/records/emulation/fd2_ai_score_offensive_spell.md)。
- 只有一邊讀、而另一邊沒有這個名稱的位置不檢查（報告的 `one-sided reads the other side cannot name`）。重建版的名稱取自 map，map 不列編譯器產生的常數（區域陣列的初值、字串、浮點數）與檔案層級的 static，所以原版讀這些資料時都落在這裡，例如職業魔法抗性表 `data_fd2_battle_job_magic_resist_table`（0x51F96）；它們的內容不同時，只能從回傳值與寫入的差異看出來。只有一邊讀的配置區 byte 也不檢查，以 `arena` 計入同一項。
- 替身的參數不比；兩邊配置與載入的順序不同時，配置區的比對會跟著失敗，先看有沒有 `stubbed calls` 的差異。

## 不通過時

畫面上每張快照的 `BEHAVIOUR`、`INPUT`、`NOT OK` 各只印前 6 次執行，報告檔有全部；一次執行的寫入差異與輸入差異各只記前 8 項。

| 輸出 | 意思與處理 |
| --- | --- |
| `BEHAVIOUR <鍵>: eax …`、`out 名稱+位移: 原版 \| 重建版` | 行為不同；`None` 表示那一邊沒有寫這個位置。值是位址時，先確認規格是否少了 `pointer`；兩邊不同而不影響行為的暫存全域由判斷者寫成例外紀錄 |
| `BEHAVIOUR …: stubbed calls …` | 呼叫替身的順序或次數不同 |
| `INPUT <鍵>: …` | 兩邊讀到不同的輸入：快照的狀態不同，或讀到的是指標而沒有宣告 `pointer` |
| `NOT OK …: maxsteps@PC` | 停在等 tick 的迴圈（在 callee 裡就換成替身），跳到沒有內容的記憶體，或 `maxsteps` 不夠 |
| `NOT OK …: fault@PC:原因` | 模擬器做不到的指令（軟體中斷、I/O 埠）：把那個 callee 換成替身。無效的指令也是這個狀態 |
| `NOT OK …: error@PC:原因` | `alloc` 或 `dat` 替身做不到：配置區用完、沒有這個名稱的 DAT 檔、資源編號超出範圍 |

`NOT OK` 的 `PC` 是那一邊快照中的線性位址，不是 Ghidra 位址。`NOT OK` 的執行不再比對其他項目。

`distinct_outcomes` 是原版那一邊的相異結果數（回傳值加上遊戲資料的寫入，不含亂數種子），太少時輸入可能沒有走到不同的路徑。`exceptions applied` 列出因例外紀錄而不比的全域與次數。

輸出在 `workspace/emu/out/<函式>/`，每次先清空：每張快照每邊的工作檔（`.job`）、模擬輸出（`.tsv`）與比對報告（`chNN.report.json`；補拍快照以快照名稱代替 `chNN`）。另有這次匯出的原版符號表 `orig_symbols.tsv`；原版那一邊重新產生時多出的檔案見 [`original_cache.md`](original_cache.md)。
