# 重建版與原版的執行速度差異

Type: task
Status: open
Blocked by: (none)

## Question

[整局差分試做](04-whole-game-differential-prototype.md) 以送鍵 TSR 的緩衝區紀錄發現：同一串按鍵、同樣固定 cycles 下，重建版 `FD2.EXE` 在某些段落比原版慢 1～2 tick（第 0 章戰場的單位移動動畫、讀檔流程；平移游標也有差異），代表有函式的指令數與原版不同。邏輯按鍵流的整局差分會吸收這種差異，所以它看不出來；但專案已有指令數改變造成可見差異的實例（`rebuild_info/equivalence/rules.md`「時序敏感的純 CPU 熱迴圈」：商店腳步聲被切掉）。查清：

- 哪些函式的執行時間與原版不同：以 `tools/src_ghidra_refine/proto_keyinj.S` 模式 0（依 tick 送鍵）加緩衝區紀錄、`proto_keylog.py` 比對兩邊讀鍵時刻，把差異縮小到具體的動畫或流程，再以 asm 對照找出指令數不同的函式與原因（codegen 差異、改寫、CRT／vendor 差異等）。
- 每一處差異是否屬於時序敏感（會改變動畫長度、與音效等真實時間事件的相對時序），由判斷者依 asm 逐項決定；腳本只提供時刻差與指令數當證據。
- 結果作為 [三層驗證的最終規格](09-verification-spec.md)「時序」一項的依據：時序要不要列入行為一致的驗收、用什麼方法量測（例如以本工具對固定 cycles 的讀鍵時刻做差分）。
