# 全域詞彙的寫法慣例與 header 組織

Type: grilling
Status: resolved
Blocked by: 02, 12

## Question

根據 runtime_char 試做的結果，定下全域詞彙的寫法：

- struct 欄位命名、bit flag 寫法（mask 巨集 vs bitfield；bitfield 對 Watcom 9.5a 佈局的風險）、陣列型欄位（如 `status_flags_block[5]`）要拆成具名欄位還是保留陣列 + 索引常數。
- 列舉值用 `enum` 還是 `#define`（Watcom 9.5a 下 enum 大小與存入 byte 欄位時的行為）。
- 畫面座標（`0xA????` VGA 位址）、文字 ID、buffer 大小等數值類常數的表達方式。
- header 怎麼組織：維持 `types.h` / `consts.h` 兩檔，還是依子系統拆分；Ghidra 端的型別 category 怎麼對應。
- 詞彙補充請求的格式與集中審核流程。
- 歸類紀錄的「常數種類」清單（全集裡每個立即數可歸入哪些類別）。清單只是選項；依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），每筆歸入哪一類由判斷者依 asm 決定。
- 歸類紀錄的格式：證據欄（腳本填：使用點、主體、反編譯器欄位解析、延伸路徑、位址來源）與決定欄（判斷者填：歸類、種類、依據的 asm 位置、判斷者）要分開，讓點名腳本能檢查決定欄不是腳本填的。試做的紀錄格式、類別清單、區塊範圍寫法與點名檢查項目見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 7 節，以它為起點定案；封閉事實清單新增的直接位址類別（第 6 節）要給一個事實類別名稱，點名要依位址來源的三個條件雙向檢查（符合條件的必須是這個類別、這個類別必須符合條件）。

試做已知必須處理的具體情況（細節見 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md)）：

- byte 區塊內的隱藏 16 位元欄位（`runtime_char` +0x32 / +0x37 / +0x39 / +0x3E），以及這類未對齊 word 欄位在 `#pragma pack(1)` 下的宣告方式。
- 欄位選擇器：以欄位位移當參數傳遞的函式（`fd2_apply_item_stat_modifier_with_anim` 等），位移常數用 `offsetof` 還是具名常數。
- src/ 把結構指標全域宣告成 `uint32`（0x53BF7 角色樣板陣列、0x53C1B speaker 指標），改成具型別指標的規則。
- 欄位常數 enum 候選（flags、team、job_id、portrait_id、AI 模式）的命名與存放位置。

## Answer

寫法慣例定案如下。依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)），下列每一條只規定「怎麼寫」；某個區塊要拆成哪些欄位、某個值屬於哪個列舉、某個全域是什麼型別、某個常數叫什麼名字，一律由判斷者依 asm 逐筆決定。Watcom 9.5a 的相關事實已實測並寫進 `rebuild_info/equivalence/watcom_abi.md`「型別版面與常數的 codegen」（試做腳本 `tools/src_ghidra_refine/proto_watcom_probe.py`）。

### 1. 命名

- struct 型別、欄位、函式參數、區域變數在 src/ 與 Ghidra 用同一個名稱，一律小寫底線，不加匈牙利前綴、型別名不加 `_t`。Ghidra 現有的 `bFlags`、`wHP_current`、把陣列標成 `p` 的欄位名，以及 src/ `glyph_blit_state` 的匈牙利式欄位，都要改。
- 常數名一律大寫底線。專有名詞 ID 的常數名是「類別前綴 + `assets/proper_nouns.md` 的識別字」：`CHAR_`、`UNIT_`、`RACE_`、`JOB_`、`ITEM_`、`SPELL_`（例如 `CHAR_HANNO`）；章節直接用 `CH01`–`CH30`。

### 2. struct 版面

- 元素意義各不相同的 byte 區塊（`status_flags_block[5]`、`combat_aux_block[21]`、`ai_target_and_dx_block[3]`、`sprite_state[3]`）拆成各自具名的欄位；藏在裡面的 16 位元欄位（+0x32、+0x37、+0x39、+0x3E）直接宣告成 `uint16`，`#pragma pack(1)` 下奇數位移的 word 欄位照宣告順序擺放、以 word 存取（已實測）。
- 元素意義相同、以索引存取的陣列保留陣列；元素是一筆多欄位記錄時，宣告成記錄 struct 的陣列（例如 `inventory_slot[8]`），不攤平成 byte 陣列。
- 每個 struct 的 header 對每個欄位加「`offsetof` 等於原版位移」的編譯期斷言，並加「`sizeof` 等於原版大小」的斷言（9.5a 的陣列大小寫法可用，已實測）。

### 3. 列舉、旗標與常數（[ADR 0002](../../../docs/adr/0002-enum-names-fixed-width-storage.md)）

- 值的集合與位元旗標寫成具名 `enum` 的常數；struct 欄位、全域、參數的儲存型別一律是固定寬度整數，宣告後註明 `/* enum <名稱> */`。原因：9.5a 的 enum 大小與號性隨值域變動。
- Ghidra 端把同一個欄位、全域、參數宣告成指定大小的 enum 型別；Ghidra 對齊以「大小 N 的 enum X」對應 src/「N byte 整數加註解 X」。
- 旗標用遮罩常數加 `&`、`|`、`&= ~`，多 bit 子欄位用遮罩加位移常數（例如 `CAST_RANGE_DIST_MASK`、`CAST_RANGE_LINE`），不用 bitfield；只有時序必須對齊的熱迴圈、而且原版指令只有 bitfield 產生得出來時，判斷者附 asm 理由才可以用。
- `#define` 只用於帶參數的巨集與非整數常數；不用 `const` 變數當常數（9.5a 不把它摺成立即數）。
- 欄位選擇器：函式內部保留「基底 + 位移」，因為存取哪個欄位由呼叫端在執行時決定，而目標角色在函式內才取得；呼叫端的位移寫成 `offsetof(runtime_char, <欄位>)`，不另訂位移常數。
- 畫面位址：每個緩衝區有具名的基底與 pitch 常數，像素位址寫成 `PIXEL_ADDR(基底, pitch, x, y)`；拆不出 x、y 時寫成「基底 + 具名位移」。緩衝區大小與 pitch 盡量寫成 `sizeof` 或由寬高組成的具名常數。
- 文字 ID：判斷者能說出內容時用依內容命名的 `enum`；說不出時保留數字，註解寫明取自 FDTXT.DAT 的哪一頁、哪一筆。

### 4. 全域的型別

- 指標全域：所有解參考都符合同一種版面時宣告成該型別的指標；不同時期指向不同用途的緩衝區時宣告成 `void *`，每個使用處依當時用途轉型；只有 raw byte 緩衝區用 `uint8 *`。
- 整數全域：寬度依原版資料版面（相鄰性不能改變），號性由判斷者依 asm 決定。src/ 目前 125 個 `uint32` 全域都要逐一檢查。

### 5. header 組織

- `types.h`、`consts.h`、`globals.h`、`protos.h` 全部依子系統拆分，對應 src/ 的資料夾；每個子系統一份 header，放該子系統的型別、常數、全域與原型；基本整數型別與跨子系統共用的型別放一份共用 header。
- 總 header `fd2.h` include 全部子系統 header，各 `.c` 只 include `fd2.h`。
- Ghidra 型別放在 `/fd2/<子系統>` category，與 header 一對一對應。每個型別、全域、函式屬於哪個子系統由判斷者決定。

### 6. 歸類紀錄與點名

- 決定紀錄沿用 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 7 節的欄位（`key class target basis judge note range`），只放判斷者寫的內容並提交進 repo；證據（使用點、主體、反編譯器欄位解析、延伸路徑、位址來源）放在腳本可重新產生的工作清單，留在 `workspace/`，不提交。決定紀錄在 repo 的存放位置交給 [逐函式處理的執行編排](10-execution-orchestration.md)。
- 不另開「常數種類」欄：歸為 `named_const` 的立即數，`target` 寫它在 src/ 的實際寫法（例如 `TEAM_PLAYER`、`sizeof(runtime_char)`、`offsetof(runtime_char, hp_current)`、`CHAR_HANNO`）。[立即數全集歸類試做](12-immediate-classification-prototype.md) 第 5 節的種類清單只用來決定 header 要準備哪些詞彙群組，不是歸類選項。
- 封閉事實不寫進紀錄：點名腳本每次從全集算出封閉事實（fixup、堆疊調整、`__CHK` 堆疊大小、`RET n`、符合三個條件的直接位址），當成已涵蓋。決定紀錄不得出現封閉事實的 key，封閉事實以外的每個 key 都要有判斷者的紀錄；紀錄中不會出現 `judge = script`。直接位址的事實類別名稱是 `fact_direct_addr`，只出現在點名報告。
- 點名腳本另外檢查 `named_const` 的 `target` 裡每個識別字都存在於 src/ 的 header，擋下詞彙改名後過時的紀錄。

### 7. 詞彙補充請求與審核

- 逐函式處理時要新增名稱、欄位、列舉值，或發現既有詞彙與 asm 矛盾，判斷者寫一份請求：提議的寫法、理由、依據的 asm 位址與相關 key。
- 審核由另一個 agent（不是提出請求的判斷者）讀過 asm 證據後決定，包括推翻既有詞彙的請求；使用者不參與審核。請求的存放與平行作業中的序列化交給 [逐函式處理的執行編排](10-execution-orchestration.md)。

### 對下游的影響

- 這些慣例在逐函式處理時套用；header 拆分、Ghidra category 與欄位改名、版面斷言、點名腳本的兩項改動（事實由腳本即時算出、`target` 識別字存在檢查）、Ghidra 對齊的 enum 對應規則，以及把慣例寫進知識庫成為正式寫作規則，排在哪個位置由 [逐函式處理的執行編排](10-execution-orchestration.md) 決定（已加進該票）。
