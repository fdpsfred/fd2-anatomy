# 41: 成長數值網頁：新功能與 headless 驗證

Status: ready-for-agent
Blocked by: 40

## What to build

搬入 fdps 版有、fd2 版沒有的功能，並依 fd2 規則調整三項（[規劃票 25](../../src-ghidra-refine/issues/25-kb-renewal-process.md) 第 9 節）。

前置票：[40：成長數值網頁：改讀原版遊戲檔與單元測試](40-growth-page-data.md)

## Acceptance criteria

- [ ] 規劃票 25 第 9 節列的功能全部搬入，fd2 原有的功能保留
- [ ] 轉職等級滑桿（LV20～40）依 fd2 轉職時重擲成長的規則計算；橫軸改成累計等級；加入方式顯示「加入條件」文字
- [ ] headless 瀏覽器載入網頁本身逐值比對，並操作每個控制項

依據：[spec](../spec.md)。
