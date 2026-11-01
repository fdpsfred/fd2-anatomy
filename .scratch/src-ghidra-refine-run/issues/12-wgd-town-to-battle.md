# 12: 整局差分：城鎮到戰場（CH02～CH30）

Status: ready-for-agent
Blocked by: 10

## What to build

從城鎮存檔走到戰場的差分案例（[規劃票 11](../../src-ghidra-refine/issues/11-town-to-battle-differential-prototype.md)、[規劃票 09](../../src-ghidra-refine/issues/09-verification-spec.md) 第 4 節）。

前置票：[10：整局差分：送鍵 TSR 與對稱比對](10-wgd-key-injection-and-compare.md)

## Acceptance criteria

- [ ] 排程為城鎮與編成段的精確按鍵，加上開場段的 `enter×K`，K 由一邊探測一次定出
- [ ] 檢查點只設在不抽亂數的等待上；堆積區塊只比已配置長度，地圖事件表用該章資源的長度
- [ ] 驗收：重現規劃票 11 的試做結果（第 1、16、22 章的戰場檢查點全部欄位逐 byte 一致）
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
