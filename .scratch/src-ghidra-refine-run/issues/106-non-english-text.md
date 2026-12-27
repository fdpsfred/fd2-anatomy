# 106: src/ 與 Ghidra 中英文以外的文字

Status: ready-for-agent
Blocked by: 105, 107

## What to build

使用者要求（2026-12-27）：檢查 src/ 與 Ghidra，除了遊戲專有名詞可以是中文以外，還有哪些地方寫成英文以外的文字，並且修正。

規定的正本是 `rebuild_info/src_conventions.md`「真相來源與語言」：註解、識別字、型別名、欄位、標籤、plate 等一律英文；唯一例外是註解提到遊戲專有名詞時寫中文原名，識別字中的專有名詞用 `assets/proper_nouns.md` 的識別字。

兩部分都要做：

1. **中文、日文等文字**：`tools/english_check/english_check.py` 列得出來。除了待處理的，也要檢查放行的與字串常數，確認放行得對。
2. **用英文字母寫的非英文**（拼音、中文詞直接音譯、其他語言的單字）：工具抓不到，要逐一判斷每個識別字與每段註解。`GLOSSARY.md` 所訂的人名、地名自訂拼寫（例如 `HANNO`）是規定的寫法，不算。

## Acceptance criteria

- [ ] `python tools/english_check/english_check.py`（不加範圍選項）沒有待處理；放行的段落逐筆確認真的是遊戲專有名詞，字串常數逐筆確認是遊戲資料
- [ ] 工具的涵蓋範圍已核對：src/ 的檔名與資料夾名、Ghidra 中使用者能編輯而工具沒有收集的文字、不屬於中日韓文字的其他非 ASCII 字元，都有檢查結果；有缺口就補工具（tdd）
- [ ] src/ 與 Ghidra 的每一個識別字（函式、全域、參數、區域變數、型別、欄位、enum 成員、常數、巨集、標籤）與每一段註解都判斷過有沒有用英文字母寫的非英文；全部逐一判斷，不抽查，判斷結果有紀錄可查。與對照表識別字不同的專有名詞拼寫也在內
- [ ] 找到的都已修正，src/、Ghidra、知識庫三邊同名；改名的函式與全域在工具資料與文件中的舊名一併更新，不留斷掉的引用
- [ ] 外部函式庫（AIL、CRT）的原廠名稱不改；我們自己加在上面的註解仍要是英文
- [ ] 依 `rebuild_info/verification.md` 過完適用的關卡，FD2.EXE 與 baseline 相同；Ghidra 沒有 error bookmark，已存檔並重新匯出快照
- [ ] Comments 附清單：找到哪些、各改成什麼，以及判斷後保留的與理由

依據：[spec](../spec.md)。

## Comments
