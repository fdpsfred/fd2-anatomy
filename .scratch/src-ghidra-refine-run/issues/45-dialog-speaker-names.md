# 45: 對話說話者改成人名

Status: ready-for-agent
Blocked by: 44

## What to build

對話文字的說話者由頭像編號換成人名（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 5 節）。

前置票：[44：刪減與未用：素材產生工具](44-cut-content-media.md)

## Acceptance criteria

- [ ] 判斷者定「頭像編號 → 人名」對照表，共用頭像寫身分；`fd2-knowledge` 的頭像資料只當參考，每筆查證
- [ ] 逐處判斷「角色欄位 → 是誰」，程式看不出來時以戰場存檔或快照確認
- [ ] 對話解碼工具依紀錄輸出人名，不寫左右、不寫編號；原始編號只留在核對紀錄

依據：[spec](../spec.md)。
