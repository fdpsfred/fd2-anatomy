# wgd — 整局差分

原版 `FD2.EXE` 與重建版吃同一個存檔與同一份按鍵排程，在排程的靜置檢查點比對遊戲狀態，是第 3 層驗證（整局差分）的骨幹。兩邊都跑未修改的執行檔、固定 cycles、DOSBox-X 一律 silent；按鍵由客體內的送鍵 TSR 以邏輯按鍵流送進 BIOS 鍵盤緩衝區，不用 DOSBox-X 的 autotype。做法的原理（為什麼要邏輯按鍵流、autotype 的競爭與真實時間計時、哪些等待會抽亂數）見 `rebuild_info/verification.md`「原版 runtime 差分」。

| 檔案 | 內容 |
| --- | --- |
| `keyinj.S` | 客體內送鍵 TSR（16 位元 .COM）：安裝時把 BIOS tick 歸零、掛 INT 1Ch；一次只管一個鍵，緩衝區空了才送、被遊戲讀走才換下一鍵、被 `fd2_clear_keyboard_buffer` 丟掉就在下一個 tick 重送；已讀鍵數、TSR 的段與緩衝區紀錄筆數寫在 BDA 0040:00F0／F2／F4，緩衝區每次變化與每次送鍵記在程式尾端的紀錄（最多 6000 筆） |
| `keyinj.py` | 排程文字的解析與檢查點、以 LLVM `clang`／`ld.lld` 組譯 `keyinj.S` 並接上排程產生 `KEYINJ.COM`、把緩衝區紀錄解成每次送鍵的去向（讀走或丟掉）與時刻 |
| `snapshot.py` | 讀 DOSBox-X 快照：客體 RAM、BDA、mode 13h 畫面（另附不依賴外部套件的灰階 PNG 寫出）；從跑的那支 EXE 解析 LE 物件，以物件初始內容的 64 byte 簽章投票定位每個物件在 RAM 的位置；符號位置原版取自 `src/include/globals.h` 的位址註解、重建版取自它的 wlink map（map 的群組大小必須等於 EXE 的物件大小）；讀出比對用的狀態 |
| `dosrun.py` | 準備遊戲目錄（`fd2_game_files/` 的真實檔案、指定的 FD2.EXE 與 FD2.SAV、`KEYINJ.COM`）、寫 DOSBox-X 設定、執行並逐張複製 autosave 快照；全部鍵讀完且 BIOS tick 再過 `tail`（預設 500）後停止，DOSBox-X 自己結束或超過牆鐘時間也停止 |
| `wgd.py` | 命令列：`run` 跑一邊並解碼、`compare` 比對兩次執行、`diff` 同時跑原版與重建版再比對 |
| `test_wgd.py` | 測試（見下） |

`tools/fd2_diff/run_original.py` 也用 `dosrun.py` 與送鍵 TSR 跑原版，但保留全部快照與畫面，供 `verify_battle_saves.py` 讀取。

## 排程

排程是文字檔，`#` 到行尾是註解：

| 寫法 | 意思 |
| --- | --- |
| `gap=N` | 每個鍵預設的延遲（BIOS tick），必填，要寫在第一個鍵之前 |
| `rest=N` | 延遲至少 N tick 的鍵前面是一個檢查點，必填 |
| `+N` | 只有下一個鍵改用延遲 N |
| `enter`、`esc`、`space`、`up`、`down`、`left`、`right`、`g`、`j`、`y`、`n` | 一個鍵；`名稱*K` 重複 K 次（`+N` 只套用在第一個） |
| `sc_XX` | 掃描碼 XX（十六進位）、ASCII 0，供功能鍵組合 |

延遲從前一鍵被讀走的那個 tick 起算（那個 tick 算第 1 個，0 與 1 相同）；第一個鍵從 TSR 安裝起算。檢查點以已讀鍵數 k 表示：前 k 個鍵已讀走、第 k 個鍵（從 0 起算）的延遲至少 `rest`，加上排程結束 k = 鍵數。檢查點只能設在不抽亂數的等待上（戰場等待指令、城鎮地點選單、標題主選單），這由寫排程的人負責。

長期留存的排程放在 `tests/wgd/`。

## 執行

```
python tools/wgd/wgd.py diff --case ch01_end_turn --sav tests/saves/battle/ch01.sav \
    --sched tests/wgd/ch01_end_turn.sched [--exe 重建版 FD2.EXE --map 它的 wlink map]
python tools/wgd/wgd.py run --case C --tag T --sav S --sched F [--exe E --map M]   # 一邊；不給 --exe 是原版
python tools/wgd/wgd.py compare --case C --a T1 --b T2 [--keep-snapshots]
```

- `diff` 不給 `--exe`／`--map` 時先以 `python tools/fd2_build/build_fd2.py --map` 從目前的 src/ 建置重建版；開跑時把 EXE 與 map 複製到案例目錄（`<tag>_exe/`），執行中重新建置不會換掉它。
- 預設 `--cycles "fixed 20000"` 加 turbo；cycles 必須是 `fixed`。`--no-turbo` 以一般速度執行，`--timeout` 改牆鐘上限（預設 300 秒加每鍵 0.5 秒）。
- `compare` 的 exit code：每個檢查點都一致是 0，否則 1。

## 輸出

每次執行寫到 `workspace/wgd/<case>/<tag>/`（`diff` 的兩邊是 `orig` 與 `rebuild`），開跑時清空：

| 檔案 | 內容 |
| --- | --- |
| `run.json` | 設定、結束方式（`done`、`exited`、`timeout`）、每張快照的已讀鍵數、BIOS tick、純量與每個區塊的摘要 |
| `checkpoints.json` | 排程的摘要，每個檢查點的狀態（`settled`、`unsettled`；`undecoded`：到達了但沒有一張快照讀得出狀態；`missing`：沒有到達）、所屬快照、穩定段的張數與 tick 範圍、穩定狀態的全部欄位 |
| `keylog.bin` | 最後一張可讀快照中的緩衝區紀錄（`keyinj.deliveries` 解碼） |
| `snap/kNNNNN.sav` | 代表檢查點 k 的快照 |
| `snap/last.sav` | 這次執行最後一張讀得出的快照 |

比對結果寫到 `workspace/wgd/<case>/compare_<a>_<b>.json`。

## 狀態與檢查點

每張快照讀出的狀態：

- 純量：亂數種子、章節、結束碼、回合、play-active 旗標，讀城鎮存檔欄位時寫入的選單隊伍人數、金錢、地形 HUD／速度／BGM／音效旗標，以及戰場人數。寬度依 `globals.h` 的宣告。
- 堆積區塊（經指標全域，只取已配置的長度）：全部 runtime_char（戰場人數 × 0x50）、隊伍 roster 與事件已觸發旗標（長度取自 `src/` 中配置它們的那一個 `malloc`）、地圖事件表（FDFIELD.DAT 第「chapter_id × 3 + 1」筆資源的長度）、地圖格資料（4 byte 標頭的寬 × 高 × 4 + 4）。指標為 0 的區塊是空的。

快照依已讀鍵數分組。同一模擬時刻被複製兩次的快照（BIOS tick 相同）只算一張。檢查點 k 的穩定狀態是組內結尾連續相同的狀態；至少兩張才算 `settled`。比對只判定兩邊都 `settled` 的檢查點，其他的列為「不判定」（例如敵方回合跨過靜置窗口、窗口短到只拍到一張），只在一邊穩定的另計筆數；某一邊 `missing` 或 `undecoded` 的檢查點算不一致。比對先印出兩次執行各自的結束方式。比對依檢查點順序進行，遇到第一個不一致就列出該檢查點所有不同的欄位後停止：純量列兩邊的值，區塊列兩邊長度、不同的 byte 數與第一個不同的位移（runtime_char 另列第幾個單位的哪個位移）。

哪些欄位在哪個檢查點不算遊戲狀態，由判斷者依 asm 決定並寫進例外紀錄（`rebuild_info/records/`），工具目前不過濾任何欄位。

## 快照保存

執行結束、解碼完成後，只留每個檢查點的代表快照，其餘立即刪除，DOSBox-X 的 autosave 槽也刪除。`compare` 之後每邊只留最後一個一致的檢查點與第一個不一致的檢查點兩張，第一個不一致的檢查點在某邊沒有快照（`missing`、`undecoded`）時，該邊改留 `last.sav`；全部一致就全部刪除（`--keep-snapshots` 保留）。檢查點的狀態已存在 `checkpoints.json`，刪掉快照不影響之後再比對。

## 測試

```
python tools/wgd/test_wgd.py
```

需要 DOSBox-X、Watcom（經 `build_fd2.py`）與 LLVM。每次先以 `build_fd2.py --map` 建置重建版，再把 CH01 戰場起點存檔在原版與重建版各跑一次短案例（讀檔後兩次 `Esc`，三個檢查點），並以 `run_original.py` 跑同一份排程，全部寫進清空的 `workspace/wgd/test/`。約 1 分鐘。

- 排程文法、錯誤寫法、驗收排程的檢查點（以鍵數另行算出）；`KEYINJ.COM` 以 capstone 反組譯確認排程正好接在 `sched` 標籤、紀錄容量與組語一致、過長排程被拒。
- LE 物件與 `tools/fd2_play/expect.py` 的獨立解析器一致（原版 EXE、FD2.LE、重建版）；原版的符號位址與寬度和 `ghidra_snapshot/data.txt` 一致（Ghidra 沒有具名資料項目的兩個指標除外）；重建版 map 中一個字串符號的位移正好落在 EXE 裡那個字串；不屬於這支 EXE 的 map 被拒；`malloc` 長度的讀法。
- 兩邊讀檔後的狀態對照存檔本身（以 `gen_scenario.py` 解密、依 `resource_info/save_format.md` 的位移）：runtime_char、roster、事件已觸發旗標、地圖事件表逐 byte 相同，地圖事件表長度等於測試自己解析的 FDFIELD.DAT 資源長度，地圖格標頭與長度對得上，章節 0、回合 1、play-active 1、種子 0x5885；原版另與 `extract_state.py` 以 CONST 字串定位 DGROUP 的讀法逐欄相同。
- 緩衝區紀錄：每個鍵都讀走一次，每次送鍵的 tick 都恰好等於排程延遲推出的值（被丟掉的鍵在同一 tick 重送）。
- 執行後只剩三張代表快照與 `last.sav`；`run_original.py` 每張快照都有畫面 PNG，以測試自己的 PNG 解碼（檢查 CRC、zlib）還原後與快照畫面逐 byte 相同。
- 比對：在真實輸出的複本上注入純量差異、區塊差異（含多個檢查點時只報第一個）、長度差異、某邊未穩定、某邊未到達、某邊讀不出、不同排程，檢查回報內容、exit code 與快照的保留與刪除。
