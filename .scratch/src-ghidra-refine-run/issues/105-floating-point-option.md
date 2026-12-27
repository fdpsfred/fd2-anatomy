# 105: 原版的浮點編譯選項

Status: resolved
Blocked by: 104

## What to build

原版連結了 387 模擬器（`__init_387_emulator` 等），重建版沒有。小型編譯實驗（9.5a）中 `-fpi` 與 `-fpi87` 的程式碼逐 byte 相同，只有 `-fpi` 會引用 `__init_387_emulator` 並要求 `emu387`，由此推論原版至少有一個含浮點運算的目的檔用 `-fpi` 編譯；沒有逐檔確認，有浮點硬體時的影響也沒有查。`rebuild_info/link/wlink_settings.md` 把「連入 emu387」當成 `-fpi87` 的證據，方向相反。依據見[第 47 張](47-kb-rebuild-tools-tests.md) Comments 的「第 42 張交接」。

這張票先查清楚，再決定要不要改建置選項；與[第 104 張](104-main-takes-arguments.md)分開做，驗證出現差異時才分得清成因。

## Acceptance criteria

- [x] 列出原版含浮點運算的每一個目的檔（遊戲、AIL、CRT 分開），逐檔寫明能不能判斷它用哪個選項與依據；判斷不出來的照實寫
- [x] 查明有浮點硬體時，模擬器有沒有連入對遊戲狀態、畫面、記憶體排列的影響，附 asm 或 runtime 證據
- [x] 結論與建議（改或不改建置選項、代價、要過哪些關卡）寫在 Comments。證據足夠而且改了更接近原版時，直接改並過 `rebuild_info/verification.md` 的關卡、更新 baseline；證據不足以決定時交使用者決定
- [x] `rebuild_info/link/wlink_settings.md` 與其他推論方向相反的說明已更正；不改建置選項時，記為已知差異

依據：[spec](../spec.md)。

## Comments

- 結論：原版的遊戲程式用 `-fpi`（或不給選項，兩者輸出相同），建置選項已由 `-fpi87` 改成 `-fpi`。依據、逐目的檔的清單與模擬器的作用在 `rebuild_info/original_compiler.md`「浮點選項」。
- 判斷不出來的：`DLLLOAD.C` 與 AIL 沒有浮點運算（AIL 也沒有原廠目的檔）；CRT 的組語模組沒有編譯選項。
- 有浮點硬體時模擬器不安裝，遊戲狀態與畫面不變；代價是執行檔大 20200 byte、位址改變，重建版的資料物件載入到程式碼物件之後（原來在前面，`rebuild_info/link/le_layout.md`）。沒有浮點硬體或設了 `NO87=` 的情形由 asm 得出，沒有實測。
- 關卡：遊戲函式機器碼全部相同；整局差分正式建置與區塊涵蓋率版各 143/143 一致；模擬差分 `fd2_ai_score_item_use` CH02、CH26 一致；golden 5/5；單元測試 30/30；第 1 層點名 failures 0。
- 雜湊：舊 `80d1d2b5389b5b7ff7c0722fefed7af20941b3b2efd4a7a481df99c93ae5a0d4`，新 `3c9da15b3afc36946446314d3173ada28983a9bc1c8dc571def2c522d16ebba6`。
- 五則例外紀錄仍成立，數值已更新。走出地圖的案例（`rebuild_info/records/runtime/P1-132.md`）重測，仍與原版停在同一格。
- 區塊涵蓋率版的載入位置檢查（`tools/wgd/blockcov.py`）原本只接受「資料物件位址與參考建置相同」，資料物件排在程式碼物件之後時不成立，改成比「兩邊都在各自程式碼物件之後的第一個分頁」，其他位置照樣拒絕。
- 由第 107 張處理：資料物件換位置後，重建版的 AIL 鎖定記憶體的範圍不再含 mixer 函式（`rebuild_info/ail/inventory.md`「已知差異」）。
