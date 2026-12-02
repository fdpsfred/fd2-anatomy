# 78: 手寫組語：共用暫存器狀態的函式併成一個處理單位

Status: ready-for-agent
Blocked by: (none)

## What to build

`rebuild_info/equivalence/rules.md`「手寫組語函式」與 ADR 0001 規定，在暫存器中共用狀態的一組手寫組語函式只能整組改成組語。第 3 階段的單位卻沿用第 1 階段的分法（`tools/rewrite_run/plan.py` 讀 `Classify-Unit` 的單位），這樣的一組會被拆成好幾個單位，任何一個先做都過不了組語逐條比對與逐次呼叫計數：被呼叫者改成組語後，還是 C 的呼叫者無法以暫存器傳入、收回狀態；反過來先改呼叫者也一樣。

已知的一組（第 35 張試跑時由改寫者發現，asm 已核對）：`fd2_decode_dialog_pixel_byte`（0x4E916）以 AH／AL 收進並傳回狀態、以 ESI 為串流游標並以 `LODSB` 推進；三個呼叫者 `fd2_blit_sprite_with_decoded_pixels`（0x4E85B）、`fd2_dialog_sprite_blit_normal`（0x4E8AF）、`fd2_dialog_sprite_blit_mirrored`（0x4E8E1）只在列迴圈外清一次 AX（例如 0x4E8FA 的 `XOR AX,AX`），整張圖解碼期間把 AX 與 ESI 留在暫存器中反覆 `CALL 0x4E916`。四者在計畫中是第 63 張的四個單位（第 126、211、212、213 個）。

1. 判斷者依 asm 逐一檢查第 63 張的每個單位（不抽樣）：它與它的 callee、caller 之間有沒有不經堆疊、而經暫存器（含旗標與字串指令的游標）傳遞的狀態。是就寫下這一組的成員與依據（位址、暫存器）。結論寫進判斷者紀錄（位置與格式由本票決定，寫進 `rebuild_info/records/_index.md`），不以名稱或腳本推定。
2. `plan.py` 讀這份紀錄，把同一組的單位併成一個單位（成員、`deps`、層級與工作包一併合併），測試以紀錄中的每一組驗證；第 1 階段的分法以外只有這一種併法。
3. `fd2_decode_dialog_pixel_byte` 在第 35 張試跑中只合併了英文標頭（快速通道）；併組後由該組的單位依第 63 張做完整流程。

## Acceptance criteria

- [ ] 第 63 張每個單位都有「是否與他人共用暫存器狀態」的判斷與 asm 依據
- [ ] 判斷者紀錄的位置與格式寫進 `rebuild_info/records/_index.md`
- [ ] `plan.py` 依紀錄併組，`tools/rewrite_run/_index.md` 與測試同步；上面那一組成為一個單位
- [ ] 第 63 張的第 2 步（分族）以併組後的單位進行

依據：[第 35 張](35-phase3-pilot-one-function.md) Comments、[spec](../spec.md)。
