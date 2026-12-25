# 45: 對話說話者改成人名

Status: resolved
Blocked by: 67

## What to build

對話文字的說話者由頭像編號換成人名（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節）。

前置票：[67：知識庫點名、資料表比對與對話全文比對工具](67-kb-rollcall-and-compare-tools.md)（對話全文的比對要能處理說話者標記）

規模：`chapters/` 共 1,450 個頭像標記。以編號指定的 1,177 處用到 85 個不同的編號，由一個 agent 定對照表（每筆要解出頭像圖，並找程式或資料中把這個頭像與名字連在一起的依據）；以角色欄位指定的 273 處要逐處判斷是誰，按章切成 30 批，一章一個 agent。這張票不依賴第 3 階段，可以先做。

## Acceptance criteria

- [x] 判斷者定「頭像編號 → 人名」對照表，共用頭像寫身分；`fd2-knowledge` 的頭像資料只當參考，每筆查證並寫明依據；對照表列入[第 71 張](71-phase4-user-review.md)交使用者過目
- [x] 逐處判斷「角色欄位 → 是誰」，程式看不出來時以戰場存檔或快照確認
- [x] 對話解碼工具依紀錄輸出人名，不寫左右、不寫編號；原始編號只留在核對紀錄
- [x] 重新產生的章節對話以第 67 張的對話全文比對零差異

依據：[spec](../spec.md)。

## Comments

- 說話者的紀錄在 `rebuild_info/records/dialog_speakers/`（格式見上一層 `_index.md`），點名與判斷步驟在 `tools/dialog_speakers/`，解碼與改寫文件用 `tools/decoders/fdtxt_dialog_decoder.py`。1,450 個標記全部有紀錄；30 份章節文件與 `assets/text/endgame_text.md`（結局、序章）的全文都寫人名，以第 67 張的比對工具比對零差異。
- 以編號指定的標記實際用到 61 個不同的角色編號，不是 85 個；對照表另收 13 個由程式直接指定的頭像，共 74 列。
- 名稱以畫面上的頭像為準；台詞像別人說的，仍寫畫面上的人並標「待確認」。待確認的 7 個頭像與 5 處標記交第 71 張。
- 頭像與控制碼的結論交第 39 張，章節文件的不符交第 46 張（`speaker_kb_followups.md`）。
