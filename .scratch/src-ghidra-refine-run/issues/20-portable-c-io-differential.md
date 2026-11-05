# 20: 手寫組語 C 版的輸入輸出差分

Status: resolved
Blocked by: 15

## What to build

驗證手寫組語函式的可攜 C 版與原版行為一致（[規劃票 20](../../src-ghidra-refine/issues/20-handwritten-asm-alignment-prototype.md)）。

前置票：[15：函式級模擬差分](15-function-emulation-differential.md)

## Acceptance criteria

- [x] 由原版一格畫格的逐次呼叫紀錄與真實存檔產生案例，來源資料從原版快照複製、目的地清零
- [x] 每案從快照重新開始，記錄狀態、EAX、callee-saved 暫存器、ESP 變化、輸出區塊雜湊與指定全域
- [x] 逐案比較兩邊並列出每個不同的欄位，指令數只印不比
- [x] 驗收：重現規劃票 20 的試做結果（C 版以真實輸入差分與原版一致）
- [x] 工具與測試放在 `tools/` 下的工作資料夾，中間產物寫到 `workspace/` 下的對應資料夾；不假設暫存區已有任何資料
- [x] 通過自己的測試與嚴格 review，對應的 `_index.md` 與文件已更新

依據：[spec](../spec.md)。

## Comments

- 完成：正式版是 `tools/func_io/`（`func_io.py` 的 `snap`／`run`、`FuncIo.java`）。快照沿用 `tools/timing` 的計時快照與狀態檢查；`from` 案例由 `tools/timing/CallCount.java` 在原版快照上記下一格畫面中目標函式的全部參數，指標背後的 bytes 從原版快照複製進 RAM 之外的緩衝區、目的地清零，另可寫出以真實檔案與快照資料組成的 `case`。每邊在自己的同狀態快照上逐案執行、案例之間還原，記錄狀態、EAX、callee-saved 暫存器、ESP 變化、緩衝區內容雜湊、緩衝區以外的寫入與 live-in、指定全域；逐案列出每個不同的欄位，指令數只印不比；讀到未提供的緩衝區 byte、無名 RAM 或兩邊不一致的遊戲資料都算失敗。`tools/timing` 加了 `c` 邊（`proto_asmalign_build.py c`）。四份驗收規格（`tests/func_io/`）在 CH02 上 C 版與組語版對原版全部相同：戰場一格 96 案（`passthrough` 65、`remap` 16、精靈 5 種 × 3 種模式）、ANI 9 段 289 格、存檔校驗 31 份真實存檔、換色 10 張表。目前 src/ 的建置只在存檔校驗差 EBX（src/ 還沒有 ADR 0001 的 `modify [eax ebx ecx edx]`，C 版保存 EBX；原版呼叫端呼叫後都先寫 EBX，不影響行為）。`test_func_io.py` 全過。
