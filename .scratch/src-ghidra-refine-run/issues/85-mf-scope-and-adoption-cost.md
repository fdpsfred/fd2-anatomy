# 85: `-mf`（flat 記憶體模型）的適用範圍，以及重建版加上它需要的改動

Status: resolved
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

- [x] `-mf` 與 `-ms` 可觀察的差別以小型測試在 DOSBox-X 內實測，結果記在 Comments（兩個編譯器、測過的寫法）
- [x] 原版中有這些寫法的遊戲函式逐一檢查，適用範圍的結論與把握程度寫進知識庫；無法分辨時寫明原因
- [x] 加上 `-mf` 的改動清單涵蓋每個受影響的工具（各附實測到的失敗或「不受影響」的依據）、連結的影響與驗證關卡，連同建議記在 Comments
- [x] 沒有改動 src/ 的編譯旗標；試做在暫存區進行

依據：第 84 張 Comments「原廠的記憶體模型是 `-mf`，重建版沒有採用」與使用者的指示。

## Comments

### 前提的檢查（開工前）

- **成立**：`src/ail/dllload.c` 以 WCC386 加 `-4s -mf` 編譯時 `_TEXT` 開頭多 8 byte、18 個函式距離全為 0（`python tools/compiler_id/dllload.py --opt=-4s --opt=-mf` 重跑）；原版 `0x360FF` 起的 8 byte 是 `20 20 00 00 20 20 00 00`，讀取者是 `DLL_size`（`0x3634D`）與 `DLL_load`（`0x3648B`）。
- **不成立**：「`-mf` 是原廠另外加的旗標」。9.5a 的兩個編譯器不給任何 `-m` 選項時的目的檔與給 `-mf` 時逐 byte 相同，flat 是預設；多加旗標的是重建版（`-ms`）。
- **不成立**：「程式碼段中屬於區域陣列初值的只有那 8 byte，由此推論遊戲程式碼不是 `-mf`」。遊戲函式是 WPP386 的輸出，WPP386 在兩種模型下都把初值與 `const` 資料放在 `_DATA`，資料的擺放對遊戲函式沒有分辨力。
- 兩個問題本身仍然成立，照票進行；第 1 點的答案與票的推論相反。

### 1. 適用範圍：遊戲函式也是 flat 模型

結論與依據寫在 `rebuild_info/original_compiler.md`「記憶體模型」與 `rebuild_info/link/wlink_settings.md`。工具是 `tools/compiler_id/memmodel.py`（`micro`、`matrix`、`orig`）與 `micro/model.c`。

- **小型測試**（DOSBox-X 內，WCC386 與 WPP386 9.5a，重建版旗標去掉 `-ms` 後分別不給 `-m` 選項、給 `-ms`、給 `-mf`，各再加一組 `-oi`）。測過的寫法 32 個函式：帶初值的區域陣列（4 byte 字串、`int[4]`、`int[16]`、32 與 7 byte 的字元陣列、結構、零初值）、4／8／12／16／40／7／23 byte 的結構複製、複製到全域與區域、回傳與傳遞結構、`memcpy`（變數與常數長度）、`memset`、`strlen`、`strcpy`、`memcmp`、字串常數、`double` 與 `float` 常數、`switch`、`const` 全域、`static const` 區域、函式指標表。
  - 兩個編譯器相同的差別：`-ms` 下每個字串搬移或比較之前有 `MOV EAX,DS`／`MOV ES,EAX`，`-mf` 下沒有；其他指令相同。
  - 只有 WCC386 有的差別：`-mf` 把 `const` 全域、`static const`、帶初值的區域陣列與結構的初值、函式指標表放進 `_TEXT`。WPP386 兩種模型的資料擺放相同。
  - 兩種模型相同：字串常數與浮點常數在 `CONST`、跳躍表在 `_TEXT`、要求的預設程式庫。`-mf` 的目的檔多一個 `FLAT` 群組。
  - 重建版旗標（含 `-ms`）之後加 36 組選項之一：只有 `-mf` 讓載入 `ES` 的函式數變成 0（WPP386 含 `-d2`、`-d3` 的 4 組目的檔工具讀不了、`-zu` 編不過，不計）。
- **原版逐一檢查**（`memmodel.py orig`，不抽樣）：不是手寫組語的 564 個遊戲函式中 60 個有字串指令（`REP MOVSD` 67、`MOVSD` 90、`MOVSW` 27、`MOVSB` 37），載入 `ES` 的 0 個；指向程式碼物件而不是呼叫或跳躍運算元的 fixup 0 個。原版其他函式有 79 處載入 `ES`，都在 CRT、音效程式庫與手寫組語。
- 把握：已驗證。四種字串指令都在小型測試中出現，`-ms` 下每個含有它們的函式都載入 `ES`。

### 2. 重建版改用 flat 模型需要的改動

試做都在暫存區（`workspace/mf_scope/`，旗標只在記憶體中替換），src/ 與建置旗標沒有改動。兩個範圍分開評估。

**(A) 只對 `src/ail/dllload.c` 加 `-mf`**

連結與 `FD2.EXE`：

- 與其餘 `-ms` 的目的檔混合連結，編譯與連結 0 警告、0 undefined；要求的預設程式庫與 `-ms` 相同，目的檔多一個 `FLAT` 群組。
- `FD2.EXE` 由 336585 byte 變成 336577 byte。648 個函式的指令序列距離全為 0；兩份初值從 `_DATA` 移到 `_TEXT`（該模組第一個函式之前）。
- 機器碼比對（對主線建置）：`DIFFERENT`，函式不同 3 個（`DLL_size`、`DLL_load` 各一條指令的 fixup 目標換段；`fd2_load_save_and_init_engine` 是誤報，見下），受資料影響 10 個，資料區段不同 2 個。

逐一實測的工具（建置都確認用到 `-mf`：各自的 `DLLLOAD.OBJ` 在第一個符號之前有 8 byte）：

| 工具 | 實測 | 結果 |
|---|---|---|
| `tools/fd2_build/`（含組語逐條比對關卡 `tools/asm_align/`） | 正式建置 | 通過 |
| `tools/wgd/blockcov.py` | `build` | **失敗**：`check_unreached` 報 `0x10BAC in the window of fd2_load_save_and_init_engine is reached by no walk but referred to from 0x10DFB` |
| `tools/code_compare/` | `compare base` | **誤報**：那 8 byte 被算成 `fd2_load_save_and_init_engine`（連結順序在它前面的遊戲函式）多出 39 條指令，這個函式被列為受影響 |
| `tools/compiler_id/` | 以 `cid.object_functions` 讀 `DLLLOAD.OBJ` | **失敗**：`_TEXT does not start with a public symbol`（`survey.py` 等讀整份建置的命令會停在這裡）；`dllload.py` 自己的讀法不受影響 |
| `tools/code_emit/build_test.py` | 單元測試建置 | 先報 `tests/build.bat compiles ail\dllload.c without -mf`；以 `tests/genbuild.py --apply` 重產後通過（試完已還原 `tests/`） |
| `tools/timing/` | `snap --chapters 1`、`count tests/timing/save_compute_checksum.md` | 不受影響：30 個指紋計數全部等於原版 |
| `tools/func_io/` | `snap --sides orig,c --chapters 2`、`run tests/func_io/save_compute_checksum.md` | 不受影響：31/31 相同 |
| `tools/emu/` | `snap --chapters 2,26`、`run fd2_ai_score_item_use` | 不受影響：`behaviour_mismatch=0` |
| `tools/fd2_play/` | `build_replay.py`、`build_replay.py --cov`、`run_all.py boot combat_attack --cov` | 不受影響：兩種建置通過，兩個場景 PASS（含傷害公式 oracle） |
| `tools/wgd/`（區塊名單、執行期比對） | 以下述新規則試做的涵蓋率版跑 `ch01_end_turn`（原版取共用快取） | 7 個檢查點全部一致，區塊名單與現有的相同；只跑了這一個案例 |

`check_unreached` 原則上的改法（已在暫存腳本試做，建置檢查與上表最後一列都通過）：遊戲函式視窗內沒有被任何走訪到達的 fixup 目標，在「指向它的每個 fixup 都是某條被走訪指令（`LEA` 除外）的記憶體運算元位移」時判定為資料。理由：程式碼只能經由順序落入、跳躍或呼叫（走訪已涵蓋），或經由存放在某處的位址值進入；位址值必然帶一個 fixup，而位在記憶體運算元位移欄的 fixup 不產生位址值（`LEA` 會，所以排除）。引用者不在遊戲函式內（這裡是 `DLL_size`、`DLL_load`），所以要連引用者所在的函式一起走訪。這條規則分辨的是引用方式，不是放寬：以立即數或資料中的指標引用的目標仍然被拒絕。

改動清單：

1. `tools/fd2_build/build_fd2.py` 的 `FILE_CF` 改成 `-4s -mf`，重產 `tests/build.bat`。
2. `tools/wgd/blockcov.py` 的 `check_unreached` 加上述規則與測試。
3. `tools/code_compare/`：函式的範圍不要延伸到下一個模組開頭的資料（否則採用當次要對 `fd2_load_save_and_init_engine` 走完整路徑）。
4. `tools/compiler_id/`：`omf.functions`／`cid.object_functions` 接受 `_TEXT` 第一個符號之前的資料；`test_dllload_module_is_the_original_s` 的期望值跟著改。
5. 驗證關卡：改到 code 或 data，走完整路徑（`DLL_size`、`DLL_load`），過關後更新 baseline。
6. 知識庫：`original_compiler.md`、`wlink_settings.md` 中「重建版對它也用 `-ms`」的段落。

工作量：一張票。好處只有「這個原廠模組的 8 byte 與原版擺在同一個地方」，指令與行為都不變。

**(B) 整份 src/ 改用 flat 模型（拿掉 `-ms`）**

- 編譯與連結 0 警告，組語逐條比對關卡通過。`FD2.EXE` 由 336585 byte 變成 337621 byte。
- 指令只有 `fd2_play_spell_cast_sequence` 一個函式改變（src/ 以 `-ms` 編譯時唯一載入 `ES` 的函式），它與原版的距離由 738 變成 776。
- 179 個公開的資料符號與沒有名稱的初值搬進 `_TEXT`（`_TEXT` 多 16848 byte，`CONST2` 由 16224 byte 剩 260 byte）。原版這些表在資料物件。
- `blockcov.py build` 在走訪階段就失敗（`0x332CB lies inside the walked instruction at 0x332CA`：資料被當成指令）；機器碼比對把 179 個資料符號列成只有新建置才有的函式、23 個函式不同、157 個受資料影響；`cid.object_functions` 在 2 個目的檔失敗。
- 上述 (A) 的判定規則在這裡不夠用：初值的位址是以立即數載入（`MOV ESI, 位址`），與取函式位址的立即數從引用方式分不出來，工具得另外從目的檔得知 `_TEXT` 的哪些範圍是資料。
- 這個範圍只實測到上面三個工具就停下：建置檢查在走訪階段就無法通過，而且收益是負的，所以沒有再展開其餘工具的實測、改動清單與工作量。要採用 (B) 得先解決「工具如何得知 `_TEXT` 的哪些範圍是資料」，那之後才談得上其餘工具。

### 建議

- **(B) 不採用**。原版的遊戲函式確實是 flat 模型，但重建版以 WCC386 編譯，改成 flat 換來的是版面離原版更遠（16.8 KB 的表進了程式碼段）、指令沒有更近，還要讓驗證工具分辨程式碼段裡的大量資料。
- **(A) 維持現狀**，由使用者決定要不要另開票採用。它做得到、範圍清楚（一張票），但收益只有 8 byte 的位置；重建版不追求 byte-identical，而代價是改動三個驗證工具，其中一個是安全檢查。
- 知識庫中「`-ms` 與原版一致」的說法已更正：`-ms` 是重建版自己的選擇。

