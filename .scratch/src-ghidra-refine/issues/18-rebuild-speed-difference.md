# 重建版與原版的執行速度差異

Type: task
Status: resolved
Blocked by: (none)

## Question

[整局差分試做](04-whole-game-differential-prototype.md) 以送鍵 TSR 的緩衝區紀錄發現：同一串按鍵、同樣固定 cycles 下，重建版 `FD2.EXE` 在某些段落比原版慢 1～2 tick（第 0 章戰場的單位移動動畫、讀檔流程；平移游標也有差異），代表有函式的指令數與原版不同。邏輯按鍵流的整局差分會吸收這種差異，所以它看不出來；但專案已有指令數改變造成可見差異的實例（`rebuild_info/equivalence/rules.md`「時序敏感的純 CPU 熱迴圈」：商店腳步聲被切掉）。查清：

- 哪些函式的執行時間與原版不同：以 `tools/src_ghidra_refine/proto_keyinj.S` 模式 0（依 tick 送鍵）加緩衝區紀錄、`proto_keylog.py` 比對兩邊讀鍵時刻，把差異縮小到具體的動畫或流程，再以 asm 對照找出指令數不同的函式與原因（codegen 差異、改寫、CRT／vendor 差異等）。
- 每一處差異是否屬於時序敏感（會改變動畫長度、與音效等真實時間事件的相對時序），由判斷者依 asm 逐項決定；腳本只提供時刻差與指令數當證據。
- 結果作為 [三層驗證的最終規格](09-verification-spec.md)「時序」一項的依據：時序要不要列入行為一致的驗收、用什麼方法量測（例如以本工具對固定 cycles 的讀鍵時刻做差分）。

## Answer

**重建版系統性地比原版慢，主因是原版的手寫組語繪圖函式在 src/ 中改寫成可攜 C。** 戰場上每個 tick 的重繪，重建版執行的指令數約是原版的 2.6 倍；遊戲畫格以 BIOS tick 為節拍，重繪變慢會讓畫格相位後移、超過一個 tick 的預算時每格多佔一個 tick。第 0 章同一份 12 個行動的巨集，固定 20000 cycles 下重建版累積慢 51 tick（約 1.5%），7800 cycles 下慢 249 tick（約 7.4%）；兩邊靜置檢查點的亂數種子與全部 runtime_char 仍逐 byte 相同，邏輯沒有分歧。這違反 `rebuild_info/equivalence/rules.md`「時序敏感的純 CPU 熱迴圈」的要求，對齊方式另開 [手寫組語函式的時序對齊方式](19-handwritten-asm-timing-alignment.md) 決定。

### 1. 差異在哪些流程

- **依 tick 送鍵（模式 0）只看得到少數幾處**：同一份排程兩邊 390 個鍵的去向完全相同，只有 4 個鍵的時刻不同（片頭被清掉的第 5、6 鍵晚 1 tick；確認移動目的地之後的第 271、272 鍵晚 1～2 tick）。各自重跑逐 tick 相同，差異是確定性的。依絕對 tick 送鍵時，下一個鍵到達前遊戲多半已在等待，相位差被吸收，所以這個方法偵測力弱。
- **邏輯按鍵流（模式 1）逐鍵量處理時間，偵測力強得多**：每個鍵在前一鍵被讀走後 1 tick 送入（`--gap 1`），兩邊保持邏輯同步，「前一鍵被讀走到這一鍵被讀走」的 tick 數就是遊戲處理前一鍵的時間，可以逐鍵比較（`proto_speed_timeline.py --stream`）。固定 20000 cycles：390 鍵中 32 鍵不同，每次重建版多 1～2 tick，分布在選單、移動、確認、敵方回合對話等各種動作。固定 7800 cycles：137 鍵不同，連「待命中按 G」這種無作用的鍵也從 1 tick 變 2 tick。第 04 張說「邏輯按鍵流會吸收速度差異、看不出來」只對狀態比對成立，對讀鍵時刻不成立。
- **片頭**：不送鍵時兩邊片頭畫面序列相同，但白底筆觸的 ANI 動畫（`fd2_play_ani_file_animation_sequence`，每格讀檔 → 解碼寫進顯示記憶體 → `fd2_delay_ms` 相對等待）重建版較晚結束（7800 cycles 下原版第 204 tick、重建版第 209 tick 換到下一個畫面）。

### 2. 哪些函式、為什麼

以 `proto_speed_emu.java` 在兩邊各自的第 0 章戰場待命快照上執行同一個呼叫，逐指令計數並歸到所屬函式（等 tick 的函式跳過、當作畫格分界；`REP` 字串指令的額外重複另計）：

| 呼叫 | 原版：指令 + 字串重複 | 重建版：指令 + 字串重複 |
|---|---|---|
| `fd2_composite_battle_frame(0)`（待命時每個 tick 一次） | 123722 + 81346 | 521149 + 14976 |
| 　其中 `fd2_tile_blit_24x24_passthrough` | 103938 + 63824 | 484146 + 0 |
| 　其中 `fd2_rle_blit_sprite` | 4280 + 2546 | 20535 + 0 |
| `fd2_walk_step_down(0)` 每一格（共 6 格） | 約 115700 + 78030 | 約 492150 + 14984 |

- **`fd2_tile_blit_24x24_passthrough`（判斷：時序敏感）**：原版是手寫組語，「同色連續」段一條 `REP STOSB`、「照抄」段一條 `REP MOVSB`、隔點段 `INC EDI; STOSB; LOOP`；重建版是逐像素的 C 迴圈，每像素 4～6 條指令（`MOV`／`INC`／`DEC`／`JNZ`），另加 `PUSH 0x14; CALL __CHK` 開頭。它在每個 tick 的戰場重繪與走路動畫的每一格裡，那些畫格以 `fd2_wait_one_bios_tick`（等到下一個 tick）或待命迴圈的 tick 變化節拍，繪製變慢直接改變動畫長度與按鍵反應時間：7800 cycles 下走路一步原版 19 tick、重建版 25 tick，正好是 6 格各多 1 tick（重建版每格約 50.7 萬，超過該 cycles 下一個 tick 的預算約 42.8 萬；原版約 19.4 萬）；待命按 G 在 20000 cycles 兩邊都是 1 tick、7800 cycles 重建版變 2 tick，也與重繪量超不超過預算一致。
- **`fd2_rle_blit_sprite`（判斷：時序敏感）**：同樣是手寫組語（`REP MOVSB`／`REP STOSB`／`LOOP`）改成 C 迴圈，量到的倍率約 3 倍。除了待命重繪，它也在戰鬥特寫的畫格裡（例如 `src/anim/anicine.c` 的 FIGANI 迴圈：繪製 → `fd2_wait_n_bios_ticks(n)`），那裡的等待從呼叫時起算，繪製時間直接加在每一格上，而且格子上掛著音效觸發點。
- **ANI 解碼的區塊處理函式（判斷：時序敏感；歸因已證實）**：原版 `fd2_ani_decoder_chunk_*` 是手寫組語（`REP STOSD`／`REP MOVSD`／`LODSB`），重建版改成帶 `__CHK` 的 C 並呼叫 CRT 的 `memset`／`memcpy`。片頭 ANI 每格以 `fd2_delay_ms` 相對等待，第 0 格同時觸發開場音效，所以解碼變慢會拉長片頭並改變動畫與音效的相對時序。片頭變慢是實測；歸因由 [手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 證實：直接以真實 `ANI.DAT` 的片頭 51 格模擬解碼，C 版指令數是原版的 4.7 倍（6,459,514 對 1,381,903）。
- **一般編譯的 C 函式**：codegen 差異雙向都有、量很小（例如 `fd2_composite_battle_tile_map` 原版 3437、重建版 3221；`fd2_paint_char_sprite_at_world_pos` 838 對 813），不是本次量到的差異的成因。`__CHK`／`__STK` 的次數重建版約多一倍，來源就是上述手寫組語函式在重建版都多了 `__CHK` 開頭。
- **受影響的函式範圍**：原版沒有 `__CHK` 開頭的遊戲函式有 100 個；其中帶字串指令、`LOOP` 或 `ROL` 慣用法的手寫組語集中在 0x4DB84～0x4EB90（圖塊與 RLE 精靈繪製、調色盤、存檔校驗與加解密、尋路、對話字型）與 0x36AE7～0x36C9E（ANI 解碼）。重建版中我列出的 54 個對應函式全部帶 `__CHK`、沒有任何字串指令。這份清單是指令事實，哪些函式真的落在畫格迴圈裡、要不要對齊，由下一張票逐一判斷。

### 3. 給三層驗證規格（第 09 張）的依據

- **時序要列入行為一致的驗收。** 原版本身的動畫長度隨 CPU 速度變（畫格 = 繪製時間 + tick 量化），所以沒有單一「正確的 tick 數」；但在同一個 CPU 速度下它是確定的，而重建版目前在各種速度下都比原版慢，在 386～486 等級的固定 cycles 下肉眼可見（走路動畫、按鍵反應、片頭長度）。已知的商店腳步聲實例說明這類差異會變成音效被切掉的可觀察偏差。
- **量測方法（兩種都已實測可行）**：
  - 函式級：`proto_speed_emu.java` 在快照上執行一格畫格的呼叫，逐函式比較指令數與字串重複次數。確定、可歸因到函式，一次數秒到十數秒；限制是畫格裡不能有 DOS 中斷（讀檔的動畫要另外拆開量）。DOSBox-X 對 `REP` 每次重複如何計費沒有判定出來（2800 cycles 的判別實驗結果 1、2 tick 混雜），所以驗收應要求「指令數」與「字串重複次數」分別相等，而不是換算成單一成本。
  - 整局：邏輯按鍵流的排程在固定 cycles 下兩邊各跑一次，以 `proto_speed_timeline.py --stream` 比較每鍵處理時間。可當偵測器，但 tick 量化會漏掉沒跨過 tick 邊界的差異，低 cycles（例如 7800）比高 cycles 敏感得多。
- 時間成本：每次模擬計數 2～18 秒；邏輯按鍵流 390 鍵在 turbo 下每邊約 30～40 秒。

### 試做工具

`tools/src_ghidra_refine/`：`proto_speed_emu.java`（新增）、`proto_speed_timeline.py`（新增，含 `--stream`），沿用 `proto_keyinj_run.py`、`proto_keylog.py`、`proto_wgd_sym.py`、`proto_keyinj_grid.py`、`proto_build_with_map.py`、`proto_le_flatten.py`、`proto_apply_map.java`、`proto_snapmap.py`。重建版以攤平法匯入 Ghidra 專案 `/refine_proto/FD2REB.BIN`（由 `proto_build_with_map.py` 的建置產生）。輸出在 `workspace/src_ghidra_refine/speed/` 與 `stall/sp_*`。
