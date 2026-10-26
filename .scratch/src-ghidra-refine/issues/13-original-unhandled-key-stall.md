# 原版的自動按鍵注入：停擺根因與 turbo 加速

Type: task
Status: resolved
Blocked by: (none)

## Question

原版 `FD2.EXE` 在 DOSBox-X 中、第 0 章戰場等待指令時，用 autotype 連續送約 100 個以上「遊戲不處理的鍵」（`G` 0x22、`J` 0x24，每 0.5～1 秒一個）後會停擺：autosave 不再產生、後續按鍵（例如系統選單存檔）不再生效，但 DOSBox-X 仍佔滿一個 CPU 核心。同樣條件下重建版 `FD2.EXE` 收 200 個 `J` 不會停；原版收 20 個 `J`、或 200 次左右方向鍵也不會停。停擺時點（真實時間）每次不同。細節與已排除的方向見 [整局差分試做](04-whole-game-differential-prototype.md) 第 3 節。

追到根因並判定歸屬：

- 原版停在哪裡（客體程式碼位置、是遊戲碼、CRT、AIL、DOS4GW 還是 BIOS／DOSBox-X 的處理）。可行做法：縮短 autosave 間隔取得停擺前最後的 CPU 狀態（save-state `CPU` 元件的 EIP 與堆疊）、比較原版與重建版在每個按鍵前後的記憶體差異，或改用 DOSBox-X 除錯版。
- 為什麼重建版不會：若是重建版的行為與原版不一致，src/ 要依原版修正（並依 CLAUDE.md 更新 eqcheck baseline）；若是 DOSBox-X 或 autotype 的問題，說明觸發條件與迴避方式。
- 兩項結論共同決定整局差分中原版那側的按鍵注入方式與執行速度（autotype 能否連打推進對話、能否快轉，或改採其他方式）。

另外徹底研究 autotype 能否搭配 DOSBox-X turbo（快轉），目的是大幅縮短原版那側的執行時間（目前只能約 1 倍速，每回合約 1～2 分鐘）：

- autotype 的 `-w` / `-p` 與逗號停頓是依真實時間還是模擬時間計時；autosave 間隔同樣要查。以 DOSBox-X 原始碼（autotype、turbo、autosave 的排程實作）為準，並以實驗佐證。
- 已知現象：`turbo=true`、`stop turbo on key=false`、`cycles=fixed 150000` 下，原本能正確讀檔的按鍵序列（`enter down down enter`）落空，遊戲進了新遊戲序章（`workspace/fd2_diff/run/wgd_t`）。要找出確切原因，排除「cycles 數值改變片頭長度」等其他可能。
- 若 autotype 依真實時間：找出能讓按鍵依模擬時間送出的方法（DOSBox-X 其他設定或功能、可在客體內依 BIOS tick 送鍵的程式等），或確認不可行。
- 若可行：量測加速倍率，並驗證 turbo 下結果與一般速度逐 byte 相同（第 0 章結束回合 3 回合的種子與 runtime_char），且原版自身兩次執行仍可重現。

重現用的設定與快照在 `workspace/fd2_diff/run/wgd_h3`（原版，200 個 `J`）、`wgd_h9`（重建版，200 個 `J`）、`wgd_x`（原版，20 個 `J`）、`wgd_z1`（原版，200 次方向鍵），以 `tools/fd2_diff/run_original.py --keep` 產生、`dosbox-x -silent -conf <run.conf>` 直接執行。

## Answer

**停擺與 FD2 無關，是 DOSBox-X `autotype` 的跨執行緒資料競爭；重建版同樣會停，src/ 不需修改。autotype、`-w`／`-p`／逗號停頓與 autosave 間隔都依真實時間計時，所以 autotype 不能用來長時間連打，也不能搭配 turbo。改用客體內的送鍵 TSR（在 BIOS tick 上把鍵寫進 BIOS 鍵盤緩衝區）後，原版可以連打、可以 turbo，且結果逐 byte 可重現。**

以下以 DOSBox-X 2026.08.02（commit 784240a，本機 `C:\DOSBox-X`）的原始碼與實驗為準。

### 1. 停擺根因

- **機制（原始碼）**：`autotype` 由 `Typer::Callback`（`src/gui/sdl_mapper.cpp`）在獨立的主機執行緒執行，以 `std::this_thread::sleep_for` 等待後直接呼叫 `CKeyEvent::Active` → `KEYBOARD_AddKey` → `KEYBOARD_AddBuffer` → `PIC_AddEvent`；緩衝區滿時走 `KEYBOARD_ClrBuffer` → `PIC_RemoveEvents`（`src/hardware/keyboard.cpp`）。PIC 事件串列 `pic_queue`（`src/hardware/pic.cpp`）沒有任何鎖，模擬執行緒同時在增刪與走訪同一條串列，競爭會把串列弄壞。
- **停擺位置（實測）**：停擺時對 dosbox-x 行程的每條執行緒取樣 RIP（`proto_autotype_race.py --sample`），卡住的執行緒一律在下列三個迴圈之一打轉，三者讀的都是同一個全域 `pic_queue.next_entry`（RIP 相對定址解出同一位址），只有串列成環時才可能無限打轉：
  - `PIC_AddEvent` 內聯的 `AddEntry` 沿 `next` 尋找插入點的迴圈（模擬執行緒）；
  - 每模擬毫秒把所有事件 `index -= 1.0` 的走訪迴圈（模擬執行緒）；
  - `PIC_RemoveEvents` 的走訪迴圈（與卡在 `AddEntry` 的模擬執行緒同時打轉的另一條執行緒）。
- **症狀對應**：autosave 寫在 `VGA_VerticalTimer` 這個 PIC 事件裡，模擬執行緒卡死後不再執行，所以 autosave 停止、DOSBox-X 吃滿一個核心。較輕的毀損只丟掉鍵盤傳送事件：模擬照常（autosave 照常、心跳繼續），但之後的按鍵再也送不進客體。
- **與 FD2 無關（實測）**：客體不跑 FD2，只跑讀鍵心跳程式 `proto_kbd_heartbeat.S`，autotype 每 0.1 秒一鍵、每次 100 鍵：6 次中 3 次整體卡死（心跳同時停止）、1 次鍵盤在第 52 鍵後失效、2 次正常。
- **重建版也會停（實測）**：重建版 `FD2.EXE` 在第 0 章戰場收 400 個 `J`（每 0.1 秒），3 次中 2 次卡死，卡死點同上。上述「重建版 200 個 `J` 不會停」、「原版 20 個 `J`／200 次方向鍵不會停」都只是單次執行的機率結果，不是原版與重建版的行為差異。
- **結論**：autotype 送的鍵越多，DOSBox-X 卡死或鍵盤失效的機率越高，與客體程式、按鍵種類無關。少量按鍵（如讀檔的 4 鍵）只是機率低，並非安全。

### 2. autotype 與 turbo

- **計時（原始碼）**：`-w`、`-p` 與逗號停頓都是 typer 執行緒的 `sleep_for`，依主機時鐘；`-w` 沒有上限。autosave 的判斷寫在 `VGA_VerticalTimer` 內，但門檻用 `GetTicks()`（主機毫秒），所以間隔是真實時間（turbo 下仍約每 N 秒真實時間存一次，實測相符）。
- **turbo（原始碼）**：`turbo=true` 設定 `ticksLocked`，`increaseticks` 不再等待主機時鐘，模擬時間能跑多快就跑多快；cycles 數不變。主機跑不動設定的 cycles 時 turbo 沒有加速效果：`wgd_t`（`fixed 150000` + turbo）的模擬時間與主機時鐘大致同步（約 1 倍速）。
- **`wgd_t` 讀檔失敗的確切原因（實測）**：開環按鍵在模擬時間上落點不同。片頭各場景依模擬時間推進，有的場景中按鍵會跳過片頭，有的場景中按鍵不會被讀取（BIOS 緩衝區 head 不前進）。autotype 依真實時間送鍵，同樣「15 秒後」在模擬時間上的落點取決於模擬／真實時間比：
  - cycles=max：模擬時間一路落後主機（約 4 秒後落後 1.4～1.8 秒、約 25 秒後落後 5 秒），第一個 Enter 落在捲軸場景，跳到標題選單，`down down enter` 選到第 3 項讀檔成功。
  - `fixed 150000` + turbo：前段與主機同步、標題選單等輕負載段落還會超前，第一個 Enter 比前者晚約 3 秒落到龍與老人的場景，沒有被讀取；後續按鍵錯位。`wgd_t` 前三鍵都沒被讀取、第四個 Enter 在標題選單出現後才到而選了 START；重跑同樣設定則停在存檔欄位清單。佐證：快照 `Keyboard` 元件的 8042 傳送環留有四鍵的掃描碼，BIOS 緩衝區 head 在片頭期間不動。
- **「cycles 改變片頭長度」的影響（實測）**：固定 cycles 時片頭在模擬時間上幾乎不變（第一個騎士場景出現在 tick 272／274／284，分別是 `fixed 150000`／`50000`／`20000`）；同一組模擬時間按鍵節奏在 `fixed 50000`／`150000` × 一般／turbo 四種組合下結局畫面完全相同。cycles=max 則不固定，兩次執行的同一場景差了約 84 tick（263 與 347，約 4.6 秒）。所以 cycles=max 與 autotype 的真實時間計時都會讓開環按鍵落點漂移，turbo 本身不是原因。

### 3. 依模擬時間送鍵：客體內送鍵 TSR

- **做法**：`tools/src_ghidra_refine/proto_keyinj.S` 是一支 DOS TSR，在 `FD2.EXE` 之前載入：安裝時把 BIOS tick（0040:006C）歸零、掛 INT 1Ch，依附加在程式尾端的排程表（「距上一鍵的 tick 數、BIOS 鍵碼字組」）在 tick 到時把鍵寫進 BIOS 鍵盤緩衝區尾端（緩衝區滿就下一個 tick 再試），已送鍵數寫在 0040:00F0 供快照讀取。原版只透過 BIOS 讀鍵（輪詢 0040:001A／001C、以 INT 16h AH=10h 讀取），所以這等同使用者按鍵；送鍵在模擬執行緒內、不經 8042 與 PIC 事件，沒有競爭。原版在 DOS/4GW 下執行時 INT 1Ch 照常每 tick 被呼叫（實測送鍵進度正確）。
- **條件**：cycles 必須固定（`fixed N`）。TSR 把 BIOS tick 歸零是為了讓每次執行看到相同的 tick 值（未單獨驗證其必要性）。
- **讀檔序列**：`esc×6`（tick 60 起每 9 tick 一個）→ `up` → `enter`，不受片頭場景時機影響（片頭被 Esc 跳過、標題選單忽略多出的 Esc、`up` 從 START 繞到第 3 項）。在 `fixed 50000` 一般速度與 turbo 都讀進第 0 章戰場（回合 1、種子 0x5885）。
- **3 回合驗證**：排程為讀檔後每回合「靜置 500 tick → 右、Enter、下、Enter、Enter 結束回合 → 每 9 tick 一個 `G` 共 240 個推進敵方回合中的對話」，共 744 鍵，零停擺。在每回合起點的靜置段取快照比較（`proto_keyinj_compare.py`）：
  - `fixed 50000` 一般速度兩次、`fixed 50000` turbo、`fixed 20000` turbo，四次在回合 1～4 起點的回合數、結束碼、亂數種子與全部 runtime_char 逐 byte 相同；同一靜置段內的多張快照也彼此相同。
  - 回合 1～3 起點的種子 0x5885／0x44CF／0x3690 與 runtime_char 和第 04 張以 autotype 驅動的原版（`wgd_b`、`wgd_c`）相同；回合 4 起點種子 0xCE7C。
- **加速倍率**（同一份 3 回合排程，模擬時間約 484 秒，每 1 秒 autosave 也計入成本）：

  | 設定 | 真實時間 | 模擬／真實 |
  |---|---|---|
  | `fixed 50000` 一般速度 | 585 秒 | 0.83× |
  | `fixed 50000` turbo | 170 秒 | 2.84× |
  | `fixed 20000` turbo | 81 秒 | 6.00× |

### 4. 對整局差分的意義

- autotype 不適合驅動原版：連打會隨機卡死或讓鍵盤失效，也無法在模擬時間上定位按鍵。
- 送鍵 TSR 可行：不修改原版執行檔、送鍵依模擬時間、可 turbo、結果可重現；原版那側的注入方式由 [整局差分試做](04-whole-game-differential-prototype.md) 決定，可在它與「維持 autotype」「原版副本加輸入 hook」之間選擇。
- 現行 `tools/fd2_diff/run_original.py`（30 章戰場存檔驗證也用它）仍是 autotype：每次只送數個鍵，卡死機率低但不是零；是否改用 TSR 一併交由第 04 張與 [三層驗證的最終規格](09-verification-spec.md) 決定。

工具：`proto_autotype_race.py`（autotype 競爭重現與卡死取樣）、`proto_kbd_heartbeat.S`、`proto_keyinj.S` + `proto_keyinj_run.py`（TSR 驅動與快照讀取）、`proto_keyinj_compare.py`、`proto_keyinj_grid.py`、`proto_snap_timing.py`（autotype 執行的模擬／真實時間差與鍵盤緩衝區），說明見 `tools/src_ghidra_refine/_index.md`。
