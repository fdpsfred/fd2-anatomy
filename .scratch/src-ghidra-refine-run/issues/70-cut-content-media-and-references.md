# 70: 刪減與未用：素材產生與引用一致

Status: resolved
Blocked by: 43, 44

## What to build

[第 43 張](43-cut-content-entries.md)的條目定案後，以[第 44 張](44-cut-content-media.md)的轉換工具產生每個條目引用的素材，進版控（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節）。

## Acceptance criteria

- [x] 條目引用的每個素材都由工具從原版遊戲檔產生：圖存 PNG、音樂轉標準 MIDI、取樣音效存 WAV、文字全文照錄
- [x] 素材進版控，重新產生逐 byte 相同
- [x] 素材與條目引用雙向一致：每個素材至少被一個條目引用，條目引用的每個素材都存在；由腳本檢查
- [x] `cut_content/` 的 `_index.md` 與素材資料夾的 `_index.md` 已更新；素材檔本身不寫核對紀錄，引用它的條目段落在核對紀錄中以產生指令當證據

依據：[spec](../spec.md)。

## Comments

- 第 43 張交接：每條的「素材」一項寫明資源檔、第幾筆、第幾格，格式說明在 `cut_content/_index.md`「條目的寫法」。標「供對照」的是別處看得到的圖，不是該條的內容；沒有「素材」一項的條目不需要素材。
- 第 43 張交接：C001a 的三張圖已由 `resource_info/fdother.md` 引用（`resource_info/img/fdother_dead_*.png`），不必再產生一份。
- 結論：69 個素材（65 張 PNG、4 個 WAV）在 `cut_content/media/`，產生與檢查用 `python tools/cut_content/media.py make`、`check`，寫法見 `cut_content/_index.md`「條目的寫法」。沒有條目以樂曲為素材，所以沒有 MIDI。文字寫在條目裡，或連到 `assets/text/` 的全文。
- C001a 的三張圖沿用 `resource_info/img/`，不在素材清單裡，`check` 不檢查它們。
- 改了主題檔的「素材」一行，要再跑 `media.py check`。圖與說明是否相符、表格中列的項目、文字的說話者、換行與頁碼，`check` 不檢查，要由人核對。
