# 85: `-mf`（flat 記憶體模型）的適用範圍，以及重建版加上它需要的改動

Status: ready-for-agent
Blocked by: (none)

## What to build

[第 84 張](84-dllload-module-vendor-names.md)發現音效程式庫的支援模組 `DLLLOAD.C`（原版 `0x36107`～`0x36AE6` 的 18 個函式）是原廠以 flat 記憶體模型 `-mf` 編譯的：`DLL_size`、`DLL_load` 的區域陣列 `cword` 的兩份 4 byte 初值位在程式碼段、模組第一個函式之前（`0x360FF`、`0x36103`），WCC386 加 `-mf` 編譯 `src/ail/dllload.c` 時的輸出正是這個擺法，指令不變（依據與實測見 `rebuild_info/original_compiler.md`「音效程式庫的 `DLLLOAD.C` 模組」）。重建版目前對這個檔只加 `-4s`、沒有加 `-mf`，兩份初值在資料段。

這張票回答兩個問題，只做調查與評估，不改 src/ 的編譯旗標：

1. **`-mf` 的適用範圍**：原版的遊戲程式碼是不是也以 `-mf` 編譯，還是只有這個模組。
   - 目前的狀況：知識庫對遊戲旗標的說法是「`-ms` 與 `-mf` 從已比對的證據分不出來」（`rebuild_info/link/wlink_settings.md`）；`rebuild_info/link/code_coverage.md` 列出的程式碼段中不屬於任何函式的範圍裡，屬於區域陣列初值的只有上述 8 byte。由此推論遊戲程式碼不是 `-mf`，但這個推論沒有實驗支持。
   - 要做的驗證：
     - 找出 `-mf` 與 `-ms` 在兩個編譯器（遊戲函式是 WPP386 的輸出，見 `original_compiler.md`）下會產生可觀察差別的寫法，不只帶初值的區域陣列，也包括字串常數、`const` 資料、區段與群組的名稱、指令本身有沒有差別。以小型測試在 DOSBox-X 內實測，不憑記憶。
     - 在原版中逐一檢查有這些寫法的遊戲函式（例如以 `REP MOVSD` 複製初值的函式）：初值或常數的位址落在資料段還是程式碼段。不抽樣。
     - CRT 與 AIL 程式庫本體不在範圍內（廠商自己的建置）；手寫組語函式不經編譯器，也不在範圍內。
   - 結論寫進 `rebuild_info/original_compiler.md` 與 `rebuild_info/link/wlink_settings.md`：遊戲程式碼是 `-ms`、`-mf`，或分不出來（分不出來時寫明哪些寫法查過、為什麼沒有分辨力）。

2. **重建版要對 `src/ail/dllload.c` 加上 `-mf`（或依第 1 點的結論對更大的範圍加上）需要哪些改動**。第 84 張已知的阻礙是區塊涵蓋率版的檢查：`tools/wgd/blockcov.py` 的 `check_unreached` 把程式碼段中遊戲函式視窗內的每個 byte 都當成程式碼，那 8 byte 落在前一個遊戲函式的視窗裡、被 fixup 引用而沒有任何走訪到達，建置因此被拒絕。要評估的是：
   - 這項檢查怎麼改才能在原則上分辨「程式碼段裡的資料」與「沒有區塊起點的遊戲程式碼」，而不是放寬檢查（例如只被記憶體運算元讀取、不被分支或呼叫當成目標的位址）。
   - 其他把 `_TEXT` 的每個 byte 當成程式碼、或以符號之間的範圍當成函式本體的工具會不會受影響，逐一實測而不是只讀程式：`tools/code_compare/`、`tools/asm_align/`、`tools/wgd/`（區塊名單與指紋）、`tools/emu/`、`tools/timing/`、`tools/func_io/`、`tools/fd2_play/`（涵蓋率版）、`tools/compiler_id/`（`cid.py`、`omf.py` 要求 `_TEXT` 以公開符號開頭）、`tools/code_emit/` 的單元測試建置。
   - `-mf` 對連結的影響：目的檔要求的預設程式庫、區段與群組、與 `-ms` 的目的檔混合連結時有沒有警告（建置把任何警告當成失敗）。
   - 加上之後 `FD2.EXE` 的差別（機器碼比對的結果）與要走的驗證關卡。
   - 產出是一份改動清單與工作量評估，寫在本票的 Comments，並給出建議（採用或維持現狀）；實際採用另開票，由使用者決定。

## Acceptance criteria

- [ ] `-mf` 與 `-ms` 可觀察的差別以小型測試在 DOSBox-X 內實測，結果記在 Comments（兩個編譯器、測過的寫法）
- [ ] 原版中有這些寫法的遊戲函式逐一檢查，適用範圍的結論與把握程度寫進知識庫；無法分辨時寫明原因
- [ ] 加上 `-mf` 的改動清單涵蓋每個受影響的工具（各附實測到的失敗或「不受影響」的依據）、連結的影響與驗證關卡，連同建議記在 Comments
- [ ] 沒有改動 src/ 的編譯旗標；試做在暫存區進行

依據：第 84 張 Comments「原廠的記憶體模型是 `-mf`，重建版沒有採用」與使用者的指示。
