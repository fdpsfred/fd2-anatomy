# 函式級模擬差分試做

Type: prototype
Status: resolved
Blocked by: (none)

## Question

能否在 Ghidra 中對原版與重建版的同一個函式，以相同輸入與記憶體狀態 `emulate_function`，比對回傳值與記憶體寫入？回答：

- 重建版 `FD2.EXE` 能否匯入同一個 Ghidra project 作為第二個 program，並用符號名找到對應函式？兩邊全域變數位址不同，記憶體狀態怎麼對映？
- 初始記憶體狀態：能否從原版載入存檔後的 DOSBox-X 記憶體快照取出（真實的 runtime_char、道具、敵人資料），灌進兩邊的模擬？
- 拿 2～3 個代表性函式實測（例如 `fd2_calc_magic_damage`、命中判定、AI 評分），亂數相關函式怎麼處理。
- 哪幾類函式適合這一層（純計算、輸入可控），哪幾類不適合（畫面、DOS 中斷、AIL 音效、等待輸入）；估計 640 個 `fd2_` 函式各類的數量。

使用 `emulate_function` 前先讀 `ghidra-usage` skill 確認參數格式。產出試做結果，作為函式級差分規格的依據。

## 試做結果

原版與重建版的同一個函式，可以從各自載入同一個戰場存檔後的 DOSBox-X 快照出發，在 Ghidra 的 `EmulatorHelper` 中以同一份符號化輸入模擬，比對回傳值、遊戲資料寫入與讀到的輸入。魔法傷害與命中判定兩個函式實測全部一致；AI 評分排除一項經判斷者依原版 asm 確認的暫存全域後全部一致。反向對照（故意改壞重建版的一筆表值）也正確抓到差異。主要限制在「取得快照」（依賴開環送鍵）與「比對邊界」（需要型別資訊與一份經審核的等價例外清單）。

試做腳本（一次性，`proto_` 開頭，說明見 `tools/src_ghidra_refine/_index.md`）：`proto_build_with_map.py`、`proto_le_flatten.py`、`proto_apply_map.java`、`proto_snapshot.py`、`proto_snapmap.py`、`proto_emu_diff.java`、`proto_dump_data_symbols.java`、`proto_emu_compare.py`、`proto_classify_fns.java`、`proto_cost_index_bounds.py`。輸出在 `workspace/src_ghidra_refine/`。

### 1. 重建版匯入 Ghidra 與跨 program 對映

- **這台 Ghidra 沒有可用的 LE 載入器**（直接匯入重建版 LE 得到空 program）。改用攤平法：解析 LE 物件表、頁表與 fixup，把各物件放到偏好基底並套用全部 fixup，輸出平面映像，以 raw binary（語言 `x86:LE:32:watcom`，與原版相同）匯入，再依物件表切出 `.object1/.object2`。攤平法以原版驗證：產生的三個物件與 Ghidra 中原版 program 逐 byte 相同（差異 0）。
- **符號來自 wlink map**：map 的段號就是 LE 物件編號（`0001` → code 物件、`0002` → DGROUP）。1313 個程式碼符號建立了 1292 個函式、2361 個標籤；兩個 map 符號（`_fltused_`、`__DOSseg__`）是絕對值，不是位址。重建版建置要加 `--map`（`proto_build_with_map.py` 把輸出導到獨立目錄，不動正式產物；產物與正式建置逐 byte 相同）。
- **結構差異**：重建版只有兩個 LE 物件（原版的 FAR_DATA 第三物件併入 DGROUP），所以同名全域在兩邊位址不同，**一律以符號名對映**，不能用位址。
- **名稱不一致的三類**（正式化前要處理）：
  - CRT 全域：原版是專案自訂名（`data_crt_stk_check_stack_limit`、`data_crt_bootstrap_esp_at_entry`），重建版是 CRT 真名（`_STACKLOW`、`_STACKTOP`）。需要一份 CRT 別名表。
  - `data_fd2_` 資料：重建版 384 個，全部存在於原版；原版另多 177 個，是 src/ 中沒有對應的唯讀表與字串，以及 src/ 宣告為 `static const`（不進 map）的表。這些位置只有原版能命名。
  - 檔案層級可變 static 不進 map：src/ 只有 `src/anim/anidec.c` 的 `g_ani_cursor` 一個（名稱也不符合 `data_fd2_` 慣例），是比對盲區。
- **Ghidra 端命名問題**：原版在 `data_fd2_battle_pathfind_step_stack`（`byte[256]` @ 0x60079）內部殘留兩個舊標籤 `pathfind_unique_dir_state`（0x6007C）、`pathfind_dest_check_state`（0x60084），沒有 `data_fd2_` 前綴。命名時須以「包含該位址的已定義資料」為準。

### 2. 初始記憶體：DOSBox-X 快照

- **兩邊各自拍快照，而不是把原版快照翻譯成重建版佈局。** 原版與重建版載入同一個戰場存檔後，戰鬥狀態逐 byte 相同（第 03 張已驗證；本次第一章 runtime_char 21 筆相同，連亂數種子都相同），但堆積位址與重定位後的指標不同（例如 runtime_char 陣列在 `0x2719E8` 對 `0x2699E8`），翻譯整份記憶體不可行。輸入是否真的相同，改由下面的 live-in 一致性檢查保證。
- **快照格式**（由快照與 LE 表推導，不寫死）：`Memory` 元件 = 0x88 byte 標頭 + RAM，`Memory_Size` 是 ASCII 的 4 KB 頁數（4096 = 16 MB）。DOS4GW 在此是平面無分頁（線性 = 實體）。各物件執行時基底由 code 物件內 fixup 的值反推，且每個物件全票一致（原版 code `0x1C6000`／DGROUP `0x199000`／FAR_DATA `0x205000`；重建版 code `0x1C5000`／DGROUP `0x199000`）。整個 code 物件重定位後與 RAM 比對，只有 CRT 啟動時存 DS 選擇子的 2 個 byte 不同（`_cstart_` 寫、`__GETDS` 讀），符合預期。
- **模擬在執行時位址空間進行**：整份 16 MB RAM 灌進模擬器，入口與全域以符號名查靜態位址再換算成執行時位址。堆疊用 CRT 的堆疊上下限全域定位。
- **取得快照是瓶頸**：autotype 開環送鍵不穩定。片頭的實際長度隨模擬速度（`cycles=max`、主機負載）大幅變動，固定時間點的按鍵會落在不同畫面；目前重建版以「先送數個 Esc 跳過片頭（選單迴圈忽略 Esc），再以「上」從 START 繞到第三項讀檔」取得戰場快照，但仍是開環、沒有保證。正式化要靠第 04／11 張的閉環或決定論送鍵。

### 3. 三個代表性函式的實測

| 函式 | 輸入組合 | 結果 | 每次執行 |
|---|---|---|---|
| `fd2_calc_magic_damage` | 目標 0～20 × 法術 0～35 × 種子 0～63 = 48384 | 全部一致，4460 種相異結果 | 約 1.8 ms |
| `fd2_calculate_combat_hit_outcome` | 攻擊方 0～20 × 防守方 0～20 × 種子 0～63 = 28224 | 全部一致（含輸出結構 24 byte），108 種相異結果 | 約 5.7 ms |
| `fd2_ai_score_physical_attack` | 單位 0～20 × 陣營 0～2 = 63 | 排除 `data_fd2_battle_pathfind_step_stack`（判斷者確認為純暫存，見文末 Answer）後全部一致；不排除時 45 組只差在這張表 | 約 3 秒（最多 137 萬步） |

- **反向對照**：把重建版職業魔法抗性表第一筆改掉，3024 組中正好 61 組不一致，全部落在 0 號單位（職業 1），其餘照常一致。
- **亂數**：亂數狀態是 16 位元全域 `data_fd2_shared_rng_seed`，當作輸入直接設定、在兩邊設相同值並掃描；值域只有 65536，可以窮舉。原版用有號除法（`IDIV`）、重建版部分改用無號除法（`DIV`）；判斷者依原版 asm 確認兩者在全部 39 個呼叫點都等價（見文末 Answer）。
- **模擬器需要的補強**：`__CHK` 的 `XCHG [ESP+4],EAX` 會產生 `LOCK`/`UNLOCK` 特殊 p-code，需註冊成空操作；寫入追蹤集合會混入 p-code 暫存空間，要只取記憶體空間。

### 4. 比對模型（正式規格的依據）

- **輸出**：每次執行記錄所有被寫過的 byte 的最終值（不能只記「有改變」的，否則兩邊快照中殘值不同的暫存全域會漏記）。只比遊戲資料：`data_fd2_*` 全域、遊戲指標全域擁有的堆積區塊、測試提供的輸出緩衝區。CRT／AIL 內部狀態、已釋放的堆積暫存、無名位址只計數不比。
- **堆積區塊與擁有者**：Watcom near heap 每個區塊前 4 byte 是「含標頭大小 | 使用中位元」，使用中區塊可以機械列出。「值等於某個區塊資料指標的 `data_fd2_` 全域」只是擁有者的候選（第一章快照有 19 個區塊）；哪些全域擁有該區塊，由判斷者依配置與釋放它的 asm 決定，`proto_emu_diff.java` 只接受判斷者給的擁有者清單。數值相等確實會誤判：第一章的地形主表區塊同時被 `data_fd2_tile_attribute_flags_buffer_ptr` 與 `data_fd2_animation_ani_decoder_src_buf` 指到，後者只存呼叫端傳入的指標、自己不配置也不釋放，值是殘留。
- **回傳值依 src/ 原型決定是否比對**：`void` 函式的 EAX 是殘值（`fd2_calculate_combat_hit_outcome` 兩邊 EAX 不同，但行為一致）。
- **輸入以 live-in 檢查「一致」，不要求「相等」**：記錄每次執行「寫之前先讀」的 byte。兩邊都讀的位置值要相同；只有一邊讀的位置回到另一邊快照查值。編譯結果本來就會讀得不一樣多（原版把整張 28 筆魔法抗性表複製到堆疊，重建版只讀需要的那一筆）。live-in 清單也正好是該函式真正用到的欄位，可回饋詞彙設計。
- **指標值需要型別資訊**：只憑數值猜指標會誤判（runtime_char 的兩個 16 位元 HP 37、37 拼成 `0x00250025`，剛好落在堆積範圍）。哪些欄位是指標由判斷者決定，`proto_emu_diff.java` 只改寫判斷者列出的指標欄位，不做數值猜測。
- **等價例外清單**：「原版當暫存用、重建版不寫或寫法不同」的全域，需要一份由判斷者逐項依 asm 審核過、附理由的例外清單，比較時以 `proto_emu_compare.py --ignore` 排除。目前清單只有 `data_fd2_battle_pathfind_step_stack` 一項（理由見文末 Answer）。

### 5. 函式適用性分類（641 個遊戲函式 = 640 個 `fd2_` + `main`）

以遞移呼叫閉包中出現的事實分桶（`proto_classify_fns.java`），並假設在 26 個廠商／CRT 邊界函式放「記錄呼叫、直接返回」的替身。這是工作量的粗估：閉包事實不能說明函式的用途，每個函式用哪一層驗證，由判斷者依該函式的 asm 決定。

| 類別 | 數量 | 函式級差分 |
|---|---|---|
| 純計算 | 254 | 直接可做 |
| 只用堆積（malloc/free） | 18 | 直接可做；堆積要擴張時才會呼叫 DPMI，模擬會以失敗呈現 |
| 寫畫面記憶體（0xA0000，含堆積） | 14 | 直接可做，畫面記憶體併入輸出比對 |
| 遊戲碼自己下 I/O 埠 | 16 | 需要埠模型：唯一自己下 `OUT` 的遊戲函式是 `fd2_update_palette_cycle_anim`，其餘 15 個是呼叫它的游標／捲動／畫面合成函式 |
| 需要替身（AIL 音效、`outp`、`fopen/fread/fseek/fclose/fwrite`、`printf`、`sqrt`） | 100 | 放替身後可做，替身呼叫序列當輸出比對 |
| 會讀鍵盤／BIOS（`int386`、`getch`） | 202 | 需要輸入模型，或改用整局差分 |
| 遊戲碼有間接呼叫 | 37 | 呼叫目標靜態不確定，需要確定目標，或改用整局差分 |

- 直接可做 286 個（45%）；加上埠模型與替身 402 個（63%）；都是粗估。
- 替身邊界只有 26 個函式：AIL 16 個、CRT 檔案 I/O 5 個、`printf`、`outp`、`sqrt`、`int386`、`getch`。`sqrt` 用到 x87，Ghidra 模擬器對 x87 的支援尚未實測。
- 靜態分類的盲點（模擬時遇到會以失敗呈現，不會誤判為通過）：`__int386x_` 以「push 目標位址後 RET」跳進 `_DoINTR_` 的中斷表，呼叫圖看不到，`int386` 系列要以名稱標記；出錯才會走的中止路徑（例如 `sprintf > __prtf > __FpAbort > __exit_with_msg`）要當葉節點，不往上傳遞；CRT 內部的間接呼叫（格式化器的輸出回呼）不算遊戲碼的不確定性。

### 6. 時間成本

- Ghidra 腳本在單一 UI 執行緒上排隊執行，兩個 program 的模擬無法並行；純計算函式每次 2～6 ms，含洪水填充的 AI 函式每次數秒。
- 每份快照要一次 DOSBox-X 執行（約 1 分鐘）加上轉換；同一份快照可供所有函式重用。

### 對下游的影響

- 第 09 張（三層驗證規格）：上面的分類是工作量粗估，可當判準設計的參考，不能直接當判準；比對模型（輸出全寫入值、live-in 一致性、比對邊界、`void` 不比 EAX、指標正規化需型別、等價例外清單）是規格的骨架；替身庫與 I/O 埠模型是第 2 層要建的基礎設施。
- 第 04、11 張：快照取得依賴穩定送鍵；開環 autotype 的片頭長度會隨模擬速度變動，已在此實證。
- 地圖「尚未明確」中「src/ 沒有對應的資料」那一項：原版多出的 177 個 `data_fd2_` 符號，在函式級差分中會變成只有原版能命名的讀取位置。

### 試做留下的 Ghidra 變更

- 原版 `/FD2.LE` 全程只讀，沒有修改。
- 試做時匯入的重建版 program（`/refine_proto/FD2REB.BIN`）用完即刪除；需要時以 `proto_build_with_map.py` → `proto_le_flatten.py` → raw 匯入（語言 `x86:LE:32:watcom`、不自動分析）→ `proto_apply_map.java` 重新建立。

## Answer

函式級模擬差分可行：原版與重建版各自從同一戰場存檔的快照出發，以同一份符號化輸入在 Ghidra 模擬，比對回傳值、遊戲資料寫入與 live-in 一致性。三個代表函式以判斷者決定的擁有者與指標欄位重跑：魔法傷害 48384 組、命中判定 28224 組全部一致；AI 評分 63 組在排除一項經確認的暫存全域後全部一致。適用範圍、比對模型與限制見上方各節；正式規格由第 09 張決定。

重新開啟時的三項判斷：

1. **`data_fd2_battle_pathfind_step_stack` 是純暫存，列入等價例外。** 原版只有 4 處取它的位址（`LEA` @ 0x4E0CC、0x4E252、0x4E3DA、0x4E42B），洪水填充（7 byte 框架）與方向 DFS（8 byte 框架）都以 EDI 手刻遞迴；所有讀取都是同一次頂層呼叫中先前寫入的框架，呼叫前的內容讀不到、返回後沒有讀者。遞迴深度 ≤ 預算 + 1：各呼叫點預算最大 28（移動力最大 11、常數 0x1C、法術射程最大 20、AoE 範圍 < 16），每步成本 ≥ 1（消耗表每格 ≥ 1，真實 `FDSHAP.DAT` 的消耗列索引最大 5），所以最多寫到第 232 byte，不會溢出到 `data_fd2_battle_pathfind_mode_flags`。重建版的洪水填充改用 C 原生遞迴、不寫這張表，因此只有這張表的最終內容不同。完整依據寫在 `program_info/pathfind.md`「Step stack：純暫存與深度上限」。
2. **`IDIV` 與 `DIV` 等價。** 原版亂數函式以 `XOR EAX,EAX; MOV AX,[seed]` 回傳，值域 0～65535。39 個呼叫點中 37 處是 `SAR EDX,31; IDIV 除數`：常數除數都為正；兩處變數除數（0x1EFB1、0x2A1EA）除法前已夾成 ≥ 0 並跳過 0；屬性成長 0x1E554 的除數可能為負，但重建版該處也是有號除法。寫入 `program_info/battle.md` 亂數一節。
3. **擁有者與指標欄位由判斷者決定。** `proto_emu_diff.java` 改為只接受參數清單，數值相等的候選只印出來當證據。本次判斷（依原版 asm）：擁有者為 `data_fd2_battle_runtime_char_array_ptr`（`malloc(0x1E00)` @ 0x109DB）、`data_fd2_battle_tile_map_ptr`、`data_fd2_tile_attribute_flags_buffer_ptr`（兩者由讀檔函式配置，換新前先釋放舊的）；`data_fd2_animation_ani_decoder_src_buf` 不是擁有者。指標欄位為上述三者與 `data_fd2_battle_pathfind_battle_tile_map_ptr`、`data_fd2_battle_pathfind_move_cost_table_ptr`、`data_fd2_battle_pathfind_tile_cost_table_ptr`（皆在 asm 中當基底定址）。重跑後原版側輸出與先前逐筆相同，只有誤用的擁有者名稱被改正。

## Comments

- 重新開啟：AI 評分的例外只依 src/ 註解排除、`IDIV`／`DIV` 等價只以部分種子的模擬佐證、比對模型以數值相等自動判定堆積擁有者、函式分類把閉包事實寫成函式用途並當判準；已刪除或改寫這些結論，其餘試做結果保留。
- 重做完成：三項判斷依原版 asm 完成，`proto_emu_diff.java` 改為只接受判斷者清單，三個函式以新腳本兩邊完整重跑。
