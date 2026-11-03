# 15: 函式級模擬差分

Status: ready-for-agent
Blocked by: 02

## What to build

讓計算類函式能在兩邊以相同輸入模擬並比對（[規劃票 05](../../src-ghidra-refine/issues/05-function-emulation-differential-prototype.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 3 節）。

前置票：[02：舊資料整理與存檔改章號](02-legacy-cleanup-and-save-names.md)

## Acceptance criteria

- [ ] 30 章戰場起點存檔，兩邊各拍一張快照並轉成模擬器輸入，逐 byte 驗證重定位
- [ ] 以符號化的輸入規格在兩邊模擬同一函式，記錄寫入的最終值與 live-in 讀取，分成遊戲資料與其他
- [ ] 比對：遊戲資料寫入與回傳值相等（`void` 不比 EAX）、live-in 一致；堆積擁有者與指標欄位由判斷者在規格中指定
- [ ] 驗收：重現規劃票 05 的試做結果（魔法傷害、命中判定、AI 評分全部一致）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 第 10 張交接：試做的 `tools/src_ghidra_refine/proto_snapshot.py` 以 autotype 參數呼叫 `tools/fd2_diff/run_original.py`，已與它目前的送鍵 TSR 介面不相容。正式版拍兩邊快照時改用 `tools/wgd/dosrun.py`（固定 cycles、送鍵 TSR，原版與重建版都只替換 FD2.EXE；讀檔序列見 `tests/wgd/ch01_end_turn.sched` 開頭），快照讀法可用 `tools/wgd/snapshot.py`（以跑的那支 EXE 定位 LE 物件、原版依 `globals.h`、重建版依 wlink map）。
