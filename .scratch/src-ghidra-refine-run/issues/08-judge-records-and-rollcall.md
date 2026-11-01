# 08: 判斷者紀錄格式與點名腳本

Status: ready-for-agent
Blocked by: 04, 07

## What to build

建好判斷者紀錄的存放位置，並把點名腳本正式化，讓第 1 階段有機械可驗的完成條件（[規劃票 08](../../src-ghidra-refine/issues/08-vocabulary-conventions.md) 第 6 節、[規劃票 10](../../src-ghidra-refine/issues/10-execution-orchestration.md) 第 3～5 節）。

前置票：[04：涵蓋率檢查](04-code-coverage-check.md)、[07：證據工作清單](07-evidence-worklist.md)

## Acceptance criteria

- [ ] 判斷者紀錄區依種類建好（逐筆歸類、函式層級判斷、資料物件、靜態 review 對照紀錄、例外紀錄、詞彙補充請求、知識庫核對紀錄、第 2 層輸入清單），格式寫成文件
- [ ] 點名腳本每次即時算出封閉事實，紀錄中出現封閉事實的 key 就失敗
- [ ] 新增檢查：`named_const` 的 `target` 中每個識別字都存在於 header；每條把堆疊位址複製到非 ESP 暫存器的指令都被某筆紀錄引用；共用結尾（0x10B46、0x1317D）是否只有封閉事實
- [ ] 每個函式都要有函式層級判斷（參數意義、是否手寫組語函式、是否時序敏感、是否計算類函式、痕跡候選）
- [ ] 靜態 review 對照紀錄的點名：函式本體的每條指令都落在某一段內（只檢查涵蓋，不檢查判斷內容；spec 故事 64、65）
- [ ] 試做點名腳本既有的測試（19 種注入錯誤）在正式版照樣全部如預期
- [ ] 拿一個葉函式由判斷者實際寫一份紀錄，點名通過
- [ ] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [ ] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。
