# 03: 全集列舉

Status: resolved
Blocked by: (none)

## What to build

正式化指令層全集：涵蓋全部 `fd2_` 函式與 `main` 的記憶體、堆疊、立即數、`LEA` 位移四種 key（[規劃票 01](../../src-ghidra-refine/issues/01-destination-and-principles.md)「完整性保證」、[規劃票 14](../../src-ghidra-refine/issues/14-universe-lea-and-uncovered-constants.md)、[規劃票 16](../../src-ghidra-refine/issues/16-universe-stack-keys-and-frame-offsets.md)）。

## Acceptance criteria

- [x] 產生四種 key 的全集，堆疊 key 以「運算元自己的位址 varnode 被 LOAD／STORE 使用」的指令事實產生
- [x] 與運算元普查逐筆對照：帶常數或資料位址的運算元不是被某個 key 涵蓋，就是有指令事實說明為何不算
- [x] 每個堆疊 LOAD／STORE 不是被堆疊 key 涵蓋就是隱含存取；讀寫方向與 Ghidra reference type 一致
- [x] 全集的筆數與試做結果一致，不一致的逐筆以指令事實說明
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成。工具在 `tools/universe/`：`EnumerateUniverse.java`（Ghidra script，只讀）列出事實與運算元普查，`universe.py` 產生全集 `universe.tsv` 並做六項檢查，`test_universe.py` 對執行中的 Ghidra 實跑 25 項測試全數通過（含 16 種注入錯誤，Ghidra 另開著其他程式，所以「拒絕對其他程式執行」的測試有實際跑到）。輸出在 `workspace/universe/`，每次先清空再重新列舉。
- 與試做逐筆一致：同一個 Ghidra 狀態下，`raw.tsv` 去掉新增的 `owner` 欄後與 `proto_enum_raw.java` 的輸出逐 byte 相同；key 清單與試做點名腳本的推導逐筆、逐順序相同。全集是 641 個函式、46581 條指令：記憶體 6905、堆疊 4392、立即數 17489、`LEA` 位移 326、堆疊 `LEA` 位移 195，共 29307，與規劃票 16 相同，沒有不一致需要說明。
- 普查對照：帶 scalar 或位址的 36946 個運算元中，立即數 17489、直接位址 4074、堆疊 3975、一般記憶體運算元 1632、`LEA` 326、堆疊 `LEA` 195 由 key 涵蓋，其餘 9255 個是流程目標（運算元型態 CODE），沒有未涵蓋者。
- 堆疊存取：沒有 `S:` key 的堆疊 `LOAD`／`STORE` 全部不屬於任何運算元、且所在指令本身寫 ESP（`PUSH` 14004、`CALL` 5138、`POP` 829、`RET` 465、`PUSHAD` 104、`POPAD` 104）；4221 個擁有存取的堆疊運算元，讀寫方向與 Ghidra reference type 零不一致。不屬於任何運算元的非堆疊存取只在字串指令，照樣是 `M:` key。
- 與試做的差異：(1) 每個 `LOAD`／`STORE` 列記下擁有它的運算元（`owner`），檢查改為逐列核對；只看方向集合或逐筆計數都不精確，因為 `INC [ESP]` 這類指令的 p-code 會讀同一運算元數次。(2) EBP 框架改以 p-code 事實判定（把 ESP 原樣 COPY 到 EBP 的指令），不再比對指令文字；判定結果與試做相同，42 個函式、139 個 EBP 堆疊運算元。(3) 框架位移與 Ghidra stack reference（試做的 `frame_ghidra.tsv`）屬於實作票 05，本工具不輸出。
- review（標準面與規格面各一個 agent）指出的問題都已修正：文件宣稱不比對助記符但程式比對 `MOV EBP,ESP` 文字、運算元的存取列遺失會被同指令同方向的其他列掩蓋、`--out` 可指向 `workspace/` 以外而被清空、缺 null 檢查、測試重複送請求的程式碼。Ghidra 只讀，重新匯出的快照與 HEAD 逐 byte 相同。
