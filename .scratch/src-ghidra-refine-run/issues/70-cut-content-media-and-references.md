# 70: 刪減與未用：素材產生與引用一致

Status: ready-for-agent
Blocked by: 43, 44

## What to build

[第 43 張](43-cut-content-entries.md)的條目定案後，以[第 44 張](44-cut-content-media.md)的轉換工具產生每個條目引用的素材，進版控（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 8 節）。

## Acceptance criteria

- [ ] 條目引用的每個素材都由工具從原版遊戲檔產生：圖存 PNG、音樂轉標準 MIDI、取樣音效存 WAV、文字全文照錄
- [ ] 素材進版控，重新產生逐 byte 相同
- [ ] 素材與條目引用雙向一致：每個素材至少被一個條目引用，條目引用的每個素材都存在；由腳本檢查
- [ ] `cut_content/` 的 `_index.md` 與素材資料夾的 `_index.md` 已更新；素材檔本身不寫核對紀錄，引用它的條目段落在核對紀錄中以產生指令當證據

依據：[spec](../spec.md)。

## Comments

- 第 43 張交接：每條的「素材」一項寫明資源檔、第幾筆、第幾格，格式說明在 `cut_content/_index.md`「條目的寫法」。標「供對照」的是別處看得到的圖，不是該條的內容；沒有「素材」一項的條目不需要素材。
- 第 43 張交接：C001a 的三張圖已由 `resource_info/fdother.md` 引用（`resource_info/img/fdother_dead_*.png`），不必再產生一份。
