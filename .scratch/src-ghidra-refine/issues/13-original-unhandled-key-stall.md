# 原版的自動按鍵注入：停擺根因與 turbo 加速

Type: task
Status: open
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
