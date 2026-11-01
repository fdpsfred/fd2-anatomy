# 03: 全集列舉

Status: ready-for-agent
Blocked by: (none)

## What to build

正式化指令層全集：涵蓋全部 `fd2_` 函式與 `main` 的記憶體、堆疊、立即數、`LEA` 位移四種 key（[規劃票 01](../../src-ghidra-refine/issues/01-destination-and-principles.md)「完整性保證」、[規劃票 14](../../src-ghidra-refine/issues/14-universe-lea-and-uncovered-constants.md)、[規劃票 16](../../src-ghidra-refine/issues/16-universe-stack-keys-and-frame-offsets.md)）。

## Acceptance criteria

- [ ] 產生四種 key 的全集，堆疊 key 以「運算元自己的位址 varnode 被 LOAD／STORE 使用」的指令事實產生
- [ ] 與運算元普查逐筆對照：帶常數或資料位址的運算元不是被某個 key 涵蓋，就是有指令事實說明為何不算
- [ ] 每個堆疊 LOAD／STORE 不是被堆疊 key 涵蓋就是隱含存取；讀寫方向與 Ghidra reference type 一致
- [ ] 全集的筆數與試做結果一致，不一致的逐筆以指令事實說明
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
