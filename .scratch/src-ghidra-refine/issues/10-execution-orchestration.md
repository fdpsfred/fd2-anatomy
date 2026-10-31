# 逐函式處理的執行編排

Type: grilling
Status: open
Blocked by: 08, 09, 21

## Question

逐函式完成 asm review、可讀性改寫、英文標頭、Ghidra 對齊的這個大階段，要怎麼執行：

- 處理單位（函式 / 檔案）、順序（依呼叫圖由葉往根？依子系統？）、平行度與 worktree 劃分，Ghidra 並發寫入的衝突怎麼避免。
- 每個函式的處理步驟與交付物（行為修正 commit、可讀性 commit、Ghidra 變更、歸類紀錄、驗證證據）。
- 何時 build、何時跑哪一層驗證；usage limit 與 Ghidra 斷線時的續跑。
- 詞彙補充請求在平行作業中如何序列化。
- 進度顯示（逐項 n/N）與完成判定（點名腳本、Ghidra 對齊比對腳本皆為零差異）。
- 依「語意判斷不交給機械」（見 [終點與基本原則](01-destination-and-principles.md)）：每個函式的判斷者是誰（使用者或哪個 agent）、判斷者怎麼取得腳本產生的證據、每筆決定怎麼留下 asm 依據、怎麼防止腳本或工具的輸出被直接寫進歸類紀錄、src/ 或 Ghidra（例如批次改型別、依名稱或樣式自動命名）。
- 依 [runtime_char 完整列舉與逐筆歸類試做](02-runtime-char-enumeration-prototype.md) 第 5 節的實測（8 個函式 604 筆，約 250 token／筆，全集外推約 600 萬 token）：
  - **歸類是否併入 asm review**：讀 asm、src/ 與 callee 本來就是 asm review 的工作，另外寫紀錄只占總量一成多。要不要定為「同一個判斷者在逐行 review 時寫下每筆歸類」，而不是另跑一輪。
  - **由 callee 往 caller 的順序**：傳給 callee 的常數，要知道 callee 參數的意義才能決定種類（實測有 23 筆無法決定；狀態面板一個函式的成本有三分之一花在讀 callee）。依呼叫圖由葉往根處理，caller 就能直接引用已定案的參數意義。遞迴、共用尾碼、間接呼叫怎麼排序。
  - **閱讀單位跨出函式範圍**：共用尾碼（例如 0x114FB 同時是 `fd2_recompute_runtime_char_total_stats` 的結尾與 `fd2_recalculate_combat_stats` 的跳躍目標）與共用結尾（0x10B46、0x1317D）。這類指令由誰判斷、判斷時要看哪些進入路徑。
  - **詞彙先設計與欄位語意需要全部歸類的順序矛盾**：[終點與基本原則](01-destination-and-principles.md) 規定全域詞彙在逐函式處理之前設計好，但欄位語意（例如 +0x3C）要等所有引用都歸類完才能裁決，而歸類是在逐函式處理時做。經暫存器的存取在歸類之前看不出指向哪個 struct，所以「所有引用」等於幾乎整個全集。要決定詞彙在何時、以多少證據定案，可能的做法：
    - 先把記憶體存取（`M:`／`S:`）的歸類從逐函式處理中拉到最前面，全部歸類後再設計 struct；證據最完整，但整份工作的順序要改，歸類時欄位還沒有名字，紀錄要先用位移記。
    - 詞彙先依已找到的證據暫定並標明暫定，正式歸類時由點名保證每筆引用都被看過，出現矛盾就走「集中審核補充」修正；成本最低，但詞彙翻案時已改寫的函式要跟著改。要決定這是否違反原則，以及衝突的裁決時點。
    - 以確定的事實證明其他存取不可能碰到某欄位，只歸類剩下的部分；目前沒有可靠的排除法（以堆疊框架大小排除已證實不可行，見 [堆疊上的結構與陣列實體是否收進全集](15-stack-instances-in-universe.md)）。
    - 這個決定也決定 [runtime_char +0x3C／+0x4E 欄位語意裁決](17-runtime-char-field-verdict.md) 是在試做階段做，還是併入執行階段。
- 堆疊存取（`S:` key 4392 筆、堆疊 `LEA` 195 筆，見 [全集加入堆疊存取 key 與框架位移證據](16-universe-stack-keys-and-frame-offsets.md)）哪些在詞彙階段處理（堆疊上的遊戲結構實體），哪些留給逐函式處理（一般區域變數）；兩者的區分本身是判斷者的決定。框架位移證據要用第 16 張的獨立推算，Ghidra 存下的 stack reference 不完整且對帶索引的運算元是錯的。堆疊實體可能只以 `MOV reg,ESP` 取位址、元素只在 callee 被存取（擁有者函式沒有 key），判斷者在 asm review 時怎麼記下這類實體、callee 的 `M:` key 怎麼連回 caller 的實體。
- 帶著框架被進入的 13 個片段（第 16 張第 2 節）與 Ghidra 在 26 個尾端 `JMP` 上設的 flow override（CALL_RETURN）：閱讀單位與歸類紀錄要以哪個入口正規化框架位移，override 要不要在 Ghidra 對齊時移除。
- 詞彙階段不處理、留給逐函式處理的立即數怎麼併入每個函式的步驟：區域變數組（508 組、897 筆）、主體無身分的組（62 組、415 筆）、無法定位的 74 筆、`PUSH; JMP exit` 尾跳的參數位置（見 [立即數全集歸類試做](12-immediate-classification-prototype.md)）。
- 手寫組語函式的改寫（依 [手寫組語函式的時序對齊方式](19-handwritten-asm-timing-alignment.md)）：全部手寫組語函式改成「預設組語、`FD2_PORTABLE_C` 選 C」的兩份實作，連同 `FD2_ASM_PRIMITIVES` 改名、`build_fd2.py`／`build_replay.py` 的註解、`rebuild_info/link/wlink_settings.md` 與 `rules.md`「手寫組語函數」一節的改寫，排在逐函式處理的哪個位置、與一般函式的步驟有何不同（判斷者逐一確認手寫組語身分、改寫暫存器集合與 src/ 對應函式）。
- 手寫組語函式改寫時要沿用 [手寫組語對齊的可行性試做](20-handwritten-asm-alignment-prototype.md) 的事實：ANI 解碼（分派函式加 10 個處理函式）共用 ESI 游標，只能整組改寫；改寫 callee-saved 暫存器的函式在 `protos.h` 宣告 `modify [eax ebx ecx edx <其他>]`（只寫 `[ebx]` 不行）；第 0 章戰場的重繪大宗是 `fd2_tile_blit_24x24_remap`，對齊範圍要涵蓋它；C 版在 ANI `sparse_*`／`palette_load_run_pairs` 筆數為 0 時與原版不同（原版跑 2^32 次），要不要讓 C 版照原版行為由判斷者決定；原版以來源指標 0、`0xA0A0000`、`0xEE0070` 呼叫 `fd2_tile_blit_24x24_remap`（讀低位記憶體當圖塊、工作量隨 BIOS tick 變），找出傳入這些值的呼叫端並寫進該函式的註解與知識庫。
- 手寫組語函式的範圍與寫法依 [長手寫組語本體的寫法](21-long-asm-body-encoding.md)：範圍是所有沒有 `__CHK` 開頭的遊戲函式（候選約 66 個，包含沒有字串指令的尋路與表格取值函式），由判斷者逐一讀 asm 確認；長本體依該票第 4 節的拆段、跳躍與註解規則手寫；關卡失敗時由判斷者決定改 src/ 或新增附 asm 理由的例外紀錄（agent 可自行新增）；尾段合併不為關卡分檔。
- 依 [全域詞彙的寫法慣例與 header 組織](08-vocabulary-conventions.md) 落實的工作排在哪裡、由誰做：四個 header 依子系統拆分與總 header `fd2.h`、Ghidra `/fd2/<子系統>` category 與欄位改名（匈牙利式改小寫底線）、每個 struct 的 `offsetof`／`sizeof` 編譯期斷言、Ghidra 端套用指定大小的 enum 型別、點名腳本改成即時算出封閉事實並檢查 `named_const` 的 `target` 識別字存在、Ghidra 對齊腳本的 enum 對應規則，以及把寫法慣例寫進知識庫成為正式寫作規則；決定紀錄與詞彙補充請求在 repo 的存放位置，請求在平行作業中的序列化，以及審核 agent 的指派方式。
- 依 [三層驗證的最終規格](09-verification-spec.md) 落實的工作排在哪裡、由誰做：
  - 試做工具正式化：整局差分（送鍵 TSR、巨集、快照讀取、涵蓋率、依涵蓋名單挑案例）、函式級模擬差分、逐次呼叫計數、`tools/asm_align/` 的逐條比對關卡，以及改用 TSR 的 `tools/fd2_diff/run_original.py`；`rebuild_info/verification.md` 關卡表與 `rules.md` 時序規則的改寫。
  - 完整案例集的里程碑怎麼切；每次改動 src/ 時各層與計數在什麼時點跑。
  - 靜態 review 對照紀錄、第 2 層輸入清單、各種例外紀錄（暫存全域、非遊戲狀態的堆積區塊）的存放位置與格式。
  - 「只做靜態 review」清單產生後交使用者過目的時點。
