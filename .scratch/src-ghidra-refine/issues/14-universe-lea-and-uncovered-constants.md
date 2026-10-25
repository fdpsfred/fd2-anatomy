# 全集補上 LEA 位移與其他漏收的指令常數

Type: task
Status: open
Blocked by: (none)

## Question

[runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節實測發現，指令層全集（`tools/src_ghidra_refine/proto_enum_raw.java`）漏收了帶語意的常數：

- `LEA` 的位移：`LEA` 不存取記憶體，所以不算記憶體存取；它的位移又屬於記憶體運算元型態，被排除在立即數之外，兩邊都不收。實例：
  - `LEA EAX,[ESI+0x37]` 把 runtime_char 欄位位址傳給 callee（0x1E45B、0x1E475、0x1E48F、0x1E4A9、0x1E4C3）。
  - `LEA EAX,[ESI+0x37]` 當 sprite 編號 0x37+i（0x18288）。
  - `LEA EDX,[EAX+0x1B9]` 是文字編號（0x1E389）。
  - `LEA ESI,[EAX+0x83]` 是紀錄基底（0x10D79）。
  - `LEA EAX,[EDI+0x2A06]` 等是畫面位置（`fd2_render_full_char_stat_panel`）。
- 經 CRT 代寫的欄位：`memset(slot+0x22,0,6)`、`memmove(slot+0x1A,...,4)` 對 runtime_char 欄位的寫入發生在 CRT 內，本函式只看得到 `ADD EAX,0x22` 這類立即數（0x10F73、0x10F89）。

要做的事（task：只補全集與量測，不做語意決定）：

1. **找出全部漏收的形式。** 對全部遊戲函式的每條指令、每個運算元，依 Ghidra 的運算元型態列出「含常數、但既不在記憶體 key、也不在立即數 key」的情況；`LEA` 位移是已知的一種，其他形式也要列出，例如沒有實際存取記憶體的位址運算元。逐種說明它為什麼漏收、要不要收進全集。
2. **修改列舉腳本**：新增一種 key，例如 `D:<指令位址>:<運算元索引>`，收「不存取記憶體的位址運算元位移」（至少包含 `LEA`），並重跑全集，記錄新增的筆數與函式分布。
3. **說明「欄位引用」怎麼在全集中完整出現**：直接存取（記憶體 key）、取位址（`LEA` 位移 key）、以立即數加到結構指標（`field_offset` 類立即數，含交給 CRT 代寫的情況）。三種是否涵蓋所有引用某欄位的方式；有漏的形式要列出實例。
4. **補齊第 02 張的 8 個函式**：用 `proto_worklist.py` 重產工作清單，判斷者只對新增的 key 逐筆歸類，追加到 `workspace/src_ghidra_refine/judge/judge_<func>.tsv`，並量測新增部分的成本。`proto_worklist.py`、`proto_rollcall.py` 要認得新 key。

完成後回到第 02 張的重做第 2–4 項：第 2 項的位址來源規則要把 `LEA` 位移一起考慮；第 4 項的 +0x3C／+0x4E 裁決，要以補齊後的全集找出所有引用。
