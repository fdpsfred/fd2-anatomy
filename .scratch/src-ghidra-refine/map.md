# src/ 與 Ghidra 精煉：對齊、asm review、可讀性、知識庫翻新

Label: wayfinder:map

## Destination

一份定案的執行規格：全域詞彙設計、逐函式 asm review + 可讀性改寫 + Ghidra 對齊、以三層驗證證明重建版與原版執行檔行為一致、知識庫全面翻新——每一項都有明確流程與驗收標準，且其中的可行性都已實際驗證。

## Notes

- 定案的執行規格與實作票在 [src-ghidra-refine-run](../src-ghidra-refine-run/spec.md)。
- 第 3 階段每個函式的測試策略另由 [第 3 階段的有效率測試策略](../phase3-test-efficiency/map.md) 重新規劃；它定案並改寫實作票 34～38 之前，實作票 34 不開始。

- 領域：FD2 逆向工程。開始前讀 `CLAUDE.md`、`README.md`、`GLOSSARY.md`；用詞依 `GLOSSARY.md`（原版執行檔、重建版、行為一致、差分測試）。
- 需要時呼叫的 skill：`ghidra-usage`（不熟的 Ghidra MCP 函式呼叫前必讀，尤其 `emulate_function`）、`fd2-knowledge`。
- 每個 session 開始前確認 Ghidra MCP、DOSBox-X、Watcom 9.5a 可用，不可用就停。
- 長期偏好：驗證不抽驗、逐項完整；未驗證的推論不寫成結論；嚴禁 workaround，必須 root cause；script 與數值即時從 Ghidra / binary 取得，不從知識庫抄；script 放 `tools/<工作名稱>/`、暫存放 `workspace/<工作名稱>/`。
- **語意判斷不交給機械**（最高原則，細節見 [終點與基本原則](issues/01-destination-and-principles.md)）：欄位歸屬、常數種類、要不要具名、名稱、型別、行為是否一致，一律由判斷者（讀過該筆 asm 證據的使用者或 agent）逐筆決定。腳本只能列舉全集、讀出事實當證據、點名、比對、排序分組、量測；規則、樣式、名稱比對、反編譯器型別解析、現有名稱、同組決定都只能當證據，不得寫進歸類紀錄或改動 src/ 與 Ghidra，不得預填答案，不得一次套用到一組。唯一例外是封閉的事實清單（fixup 位址、堆疊調整、`__CHK` 堆疊大小、`RET n`、符合三個條件的直接位址存取、`fix_off32_` 自動標籤的刪除），擴充須經使用者同意。每張 ticket 的設計與結論都要對照這條檢查。
- 規劃為主：ticket 產出決策；prototype / task ticket 可以實際動手，但只為了驗證可行性，不交付最終成果。

## Decisions so far

- [終點與基本原則](issues/01-destination-and-principles.md)：行為以原版 asm 為準、標註以 src/ 為準；不求 byte-identical，以三層驗證（靜態 review、函式級模擬差分、整局差分）證明行為一致；完整性靠指令層完整列舉 + 判斷者逐筆歸類 + 機械點名；語意判斷不交給機械，腳本只產生證據；詞彙先設計、之後只能集中審核補充；src/ 與 Ghidra 用英文、遊戲名詞用中文原名。
- [runtime_char 完整列舉與逐筆歸類試做](issues/02-runtime-char-enumeration-prototype.md)：可行。判斷者逐筆歸類約 250 token／筆；位址直接寫在指令裡的存取在三個條件下（位址上有標籤、範圍內沒有其他符號、不在資料項目中段）列為封閉事實，共 4156 筆由腳本記錄；經暫存器的位址來源規則只涵蓋 17%，與「由 G 的型別推欄位」都只當證據；與判斷者紀錄逐筆比對及執行期對照都零不一致；點名腳本以判斷者實際寫出的紀錄檢查決定、依據位址、封閉事實雙向一致與區塊範圍引用，19 種注入錯誤全部擋下。
- [30 章戰場起點存檔的產生與驗證](issues/03-battle-start-saves-feasibility.md)：改走遊戲流程（城鎮存檔 → 出口 → 編成 → 開場 → 系統選單存檔），30 章戰場存檔放 `tests/saves/battle/`，原版與重建版載入後狀態逐 byte 相同；第 7、22 章舊問題是跳章存檔的地圖／圖塊集不一致。
- [整局差分試做](issues/04-whole-game-differential-prototype.md)：可行。兩邊都跑未修改的 FD2.EXE、吃同一份客體內送鍵 TSR 排程（原版不用 autotype），以「邏輯按鍵流」送鍵（被讀走才送下一鍵、被清掉就重送），因為依絕對 tick 送鍵會被重建版 1～2 tick 的速度差加上依等待時間抽亂數的迴圈弄分歧；第 0 章兩份不看狀態的隨機巨集在兩種 cycles 與涵蓋率版下全部檢查點逐 byte 一致；檢查點為行動後的靜置窗口、以已讀鍵數對齊；涵蓋率從快照讀出（4 回合 233／633）；限制是測不到時序類差異，另開票追查。`run_original.py` 一併改用 TSR。
- [函式級模擬差分試做](issues/05-function-emulation-differential-prototype.md)：可行。兩邊各自從同一戰場存檔快照出發、以符號化輸入模擬，比對回傳值、遊戲資料寫入與 live-in 一致性；魔法傷害、命中判定全部一致，AI 評分排除經 asm 確認為純暫存的尋路 step stack 後全部一致；堆積擁有者與指標欄位由判斷者決定（數值相等已實證會誤判），等價例外須逐項附 asm 理由；`IDIV`／`DIV` 在全部亂數呼叫點等價；取得快照依賴穩定送鍵，函式分類只是工作量粗估。
- [專有名詞識別字盤點](issues/06-proper-noun-inventory.md)：446 筆對照表草案完成（中文名由腳本從 FDTXT.DAT 名稱表解出）；規則草案為意譯 + 漢語拼音（無聲調、整名連寫）+ 同名單位依出場陣營加字尾；最大待定點是人名純拼音或還原西方原名；另發現知識庫單位名互換、自創名稱與 src/ 註解名稱錯誤多處。
- [專有名詞識別字對照表定案](issues/07-proper-noun-table-decision.md)：人名地名能辨識西方原名者用原名、其餘用自訂拼寫（拼音作廢）；中文以遊戲字模為正本；`FIEND` 專屬魔神、精靈分 ELF／SPIRIT；全表 446 筆在 `assets/proper_nouns.md`，規則與特例在 `GLOSSARY.md`。
- [城鎮到戰場流程的差分試做](issues/11-town-to-battle-differential-prototype.md)：可行。從城鎮存檔出發，城鎮與編成段送精確按鍵，開場段的 Enter 數由探測定出（兩邊抵達點相同），第 1、16、22 章的戰場檢查點全部欄位逐 byte 一致；檢查點只設在不抽亂數的等待上；堆積區塊要比已配置長度，城鎮階段未寫入的區塊不算狀態；城鎮流程多走 78 個函式，用戰場存檔接續的替代做法不足。
- [立即數全集歸類試做](issues/12-immediate-classification-prototype.md)：證據層可規模化。LE fixup 精確分出位址（371 筆）；其餘 11041 筆數值中 99.3% 能機械找到使用點，依使用點分成 1441 組（前 280 組涵蓋 80%）只當閱讀順序，每筆的常數種類與是否具名由判斷者逐筆決定；有方向的資料流延伸只當參考證據，無方向值域合併連證據都不能當；區域變數組與無身分主體適合在逐函式處理時決定；附候選常數種類清單（筆數為粗估）。
- [原版的自動按鍵注入：停擺根因與 turbo 加速](issues/13-original-unhandled-key-stall.md)：連打停擺是 DOSBox-X autotype 執行緒不加鎖改寫 PIC 事件串列造成的競爭，與 FD2 無關、重建版也會停；autotype 與 autosave 依真實時間，開環按鍵落點隨模擬／真實時間比漂移，turbo 本身不是讀檔失敗的原因；改用依 BIOS tick 送鍵的客體內 TSR（固定 cycles）可連打、可 turbo（2.8～6 倍速），3 回合結果逐 byte 可重現並與 autotype 原版一致。
- [全集補上 LEA 位移與其他漏收的指令常數](issues/14-universe-lea-and-uncovered-constants.md)：運算元普查證明非堆疊的漏收只有 `LEA` 位址運算元，新增 `D:` key 後全集為記憶體 6905、立即數 17489、`LEA` 位移 326；第 02 張 8 個函式補齊 34 筆；欄位引用另有區塊範圍（CRT／字串指令，要展開起點與長度）與堆疊實體兩種形式；欄位選擇器的位移全來自呼叫端立即數。
- [堆疊上的結構與陣列實體是否收進全集](issues/15-stack-instances-in-universe.md)：堆疊存取全部收進全集（`S:` key 3975 筆、堆疊 `LEA` 195 筆收成 `D:`，附框架位移當證據），因為沒有不涉及判斷又不漏的選擇規則；`M:`／`S:` 分界只代表指令上的基底，實際歸屬由判斷者記錄；第 01 張完整性保證已改寫；+0x3C／+0x4E 裁決拆成獨立票，詞彙定案時機交給第 10 張。
- [全集加入堆疊存取 key 與框架位移證據](issues/16-universe-stack-keys-and-frame-offsets.md)：可行。`S:` key 以「運算元自己的位址 varnode 被 LOAD／STORE 使用」的指令事實產生（4392 筆，與普查逐筆一致），全集 29307 筆；框架位移以獨立 ESP 推算為準，Ghidra 的 `CallDepthChangeInfo` 深度與它全部相同，但存下的 stack reference 缺 559 筆、帶索引的 32 筆是錯的；間接呼叫依 fixup 目標全是 `RET` 取清除量 0；13 個片段帶著框架被進入、26 個尾端 `JMP` 有 Ghidra flow override；8 個函式 239 筆 `S:` 已逐筆歸類，約 360 token／筆；堆疊實體可能只以 `MOV reg,ESP` 取位址而沒有 key。
- [重建版與原版的執行速度差異](issues/18-rebuild-speed-difference.md)：重建版系統性變慢，主因是原版手寫組語繪圖函式（`REP STOSB`／`MOVSB`）改寫成逐像素 C 迴圈，戰場每 tick 重繪指令數約 2.6 倍；固定 20000／7800 cycles 下第 0 章 12 個行動累積慢 1.5%／7.4%，狀態仍逐 byte 相同；時序要列入驗收，量測用快照上的逐函式指令計數（指令數與字串重複次數分別比）加邏輯按鍵流的每鍵處理時間差分；對齊方式另開票決定。
- [手寫組語函式的時序對齊方式](issues/19-handwritten-asm-timing-alignment.md)：手寫組語函式一律對齊、不另判時序敏感度；預設編整個本體寫成 `#pragma aux` 的內嵌組語（指令逐條等於原版、助記碼不求 byte 相同、拿掉 `__CHK`），可攜 C 版保留、加 `FD2_PORTABLE_C` 才編；組語版以逐函式指令數與字串重複次數分別相等驗收，C 版以函式級模擬差分驗證；`memset`／`memcpy` 內建展開對不齊、9.5a 沒有組譯器；決定記在 `docs/adr/0001`，計數與時序的可行性另由 [手寫組語對齊的可行性試做](issues/20-handwritten-asm-alignment-prototype.md) 驗證。
- [手寫組語對齊的可行性試做](issues/20-handwritten-asm-alignment-prototype.md)：可行。16 個函式（含整組 ANI 解碼、`fd2_tile_blit_24x24_remap`）的組語版與原版逐條相同，相同輸入下每次呼叫的計數等於原版，走路一步回到 19 tick，片頭解碼計數與輸出相同、C 版 4.7 倍證實第 18 張的推論；C 版以真實輸入差分確認功能等價；改寫 EBX 的函式宣告 `modify [eax ebx ecx edx]`；9.5a 的 aux 區段 127 bytes 上限（可能靜默截斷）、往前條件跳躍只有短跳、同檔尾段合併使逐條比對必須是關卡，長本體寫法另開 [長手寫組語本體的寫法](issues/21-long-asm-body-encoding.md)；剩下 23 個時序鍵交給第 09 張。
- [長手寫組語本體的寫法](issues/21-long-asm-body-encoding.md)：維持手寫「aux 分段 + `db` 跳躍」，不用其他組譯器、不由腳本產生；區段長度上限、註解與標籤寫法、尾段合併條件都已實測成規則；尾段合併不為關卡分檔，關卡改為 capstone、以 bytes 判定、沿控制流比對實際執行的指令序列，版面差異（合併的 `JMP`、走不到的 bytes）須與判斷者附 asm 理由的例外紀錄吻合，每次改動 src/ 後的建置都跑；「手寫組語函式」範圍擴大為所有沒有 `__CHK` 開頭、經判斷者確認的遊戲函式（候選約 66 個）；ADR 0001 已修訂，第 20 張 16 個函式中 2 個多一個走不到的 `RET`。
- [全域詞彙的寫法慣例與 header 組織](issues/08-vocabulary-conventions.md)：欄位、型別、參數在 src/ 與 Ghidra 同名、一律小寫底線；意義各異的 byte 區塊拆成具名欄位（隱藏的 16 位元欄位宣告成 `uint16`），同質記錄用記錄 struct 陣列，每個 struct 加 `offsetof`／`sizeof` 斷言；常數用具名 `enum`、儲存型別用固定寬度整數加註解、Ghidra 端套 enum 型別，旗標用遮罩不用 bitfield（[ADR 0002](../../docs/adr/0002-enum-names-fixed-width-storage.md)，9.5a enum 大小隨值域變動已實測）；欄位選擇器的呼叫端寫 `offsetof`；四個 header 全部依子系統拆分、總 header `fd2.h`、Ghidra category 一對一；決定紀錄只放判斷者的決定，封閉事實由點名腳本即時算出、不進紀錄，`target` 寫 src/ 的實際寫法並檢查識別字存在；詞彙補充請求全部由另一個 agent 審核。
- [三層驗證的最終規格](issues/09-verification-spec.md)：每個函式都做靜態 review（asm 切段對到 src/ 行、點名每條指令有段落）；整局差分執行過即算第 3 層，判斷者認定的計算類函式另做第 2 層，沒走到的列「只做靜態 review」清單不另補；戰場每章結束回合 + 兩個隨機巨集、城鎮到戰場每章一案加城鎮選單巨集，每次改動只跑涵蓋改動函式的最短案例組、完整集在里程碑跑；時序以手寫組語逐條比對（`tools/asm_align/`）與時序敏感 C 函式的逐次呼叫計數驗收，最後 7800 cycles 逐鍵歸因、不設數字門檻；差異由判斷者依 asm 判定，行為修正獨立 commit；CH01 新遊戲與城鎮選單另開 [CH01 新遊戲路徑與城鎮選單巨集的差分試做](issues/22-new-game-and-town-menu-differential-prototype.md)，計時快照另開 [待命快照重繪量差異的原因與計時用快照](issues/23-idle-frame-cost-discrepancy.md)。
- [待命快照重繪量差異的原因與計時用快照](issues/23-idle-frame-cost-discrepancy.md)：第 20 張的「待命」快照其實停在片頭（送鍵用模式 0，讀檔沒發生），戰場指標全是 0，`remap` 從低位記憶體讀圖塊是錯誤狀態下模擬的假象，不是原版行為；遊戲中 `remap` 只畫移動範圍內的格子（每格 byte +3 marker 不是 `0xFF`），一般待命 30 章都不會呼叫；正式計時用 30 章「待命」與「`Esc` `Enter` 顯示移動範圍」兩種快照，每張使用前檢查章節、play-active、指標與 marker 數，時序敏感函式沒被呼叫到的由判斷者補拍狀態。
- [CH01 新遊戲路徑與城鎮選單巨集的差分試做](issues/22-new-game-and-town-menu-differential-prototype.md)：兩塊都可行，各檢查點兩邊逐 byte 相同。CH01 排程是 `esc×6`、主選單靜置、`enter`，再接序章的 `enter×117`（兩邊探測都在第 124 鍵抵達）。城鎮巨集依 src/ 的輸入規則走 18 種「地點 × 服務」組合，隨機鍵不含 Esc、永遠不在出口按 Enter，以 `Esc×8` 退回地點選單，檢查點只設在地點選單上（城鎮裡只有它不抽亂數）；是／否確認框的眨眼計時會跨鍵累積，所以非 Enter 的隨機鍵最多連續 2 個。巨集比單純走出口多涵蓋 55 個函式，種子數不影響涵蓋，每章 1 個種子即可；CH07 改用讓 2 位隊員陣亡的衍生存檔，復活與轉職都實際完成，再多涵蓋 13 個函式；城鎮階段的事件旗標區塊與新遊戲名單 +0～+4 經 asm 判定為堆積殘值。
- [逐函式處理的執行編排](issues/10-execution-orchestration.md)：分五階段——0 工具準備、1 全集逐筆歸類（由葉往根、中性寫法、只讀 Ghidra、workflow 平行）、2 以資料物件為單位設計詞彙（歸類完才設計，[ADR 0003](../../docs/adr/0003-classify-universe-before-vocabulary.md)；FD2.EXE 須不變或只有名稱不同）、3 逐函式改寫（worktree、排隊合併、合併後改 Ghidra、行為修正與可讀性改寫分開 commit、完整案例集在起點／每 100 個函式／結束時跑）、4 知識庫翻新；判斷者全由 agent 擔任，使用者過目三種清單；紀錄放 `rebuild_info/records/`；英文規定以中文對照表檢查腳本當關卡；第 17 張的欄位裁決併入第 2 階段。
- [Ghidra 中 src/ 沒有對應的資料與資料定義缺陷的處置](issues/24-ghidra-data-without-src.md)：172 個 src/ 找不到同名的遊戲資料其實都在 src/（字面值、整塊陣列、區域常數），src/ 不改寫法，由判斷者記下對應並依此取 Ghidra 名稱；資料定義缺陷不影響第 1 階段筆數，與陣列中段標籤一起在第 2 階段由判斷者修正；`fix_off32_` 自動標籤列入封閉事實由腳本刪除；外部函式庫標籤只做英文檢查；紀錄放 `rebuild_info/records/data/`，以資料點名當完成條件，修正後與第 1 階段紀錄重疊時要求一致。
- [知識庫翻新的流程與驗收](issues/25-kb-renewal-process.md)：保留現有文件逐句核對、有錯才改，判斷者全由 agent，每句寫明證據，切段紀錄放 `rebuild_info/records/kb/` 並由點名腳本確認每行涵蓋，大型資料表由判斷者定欄位對應後腳本逐格比對；依 resource_info/、assets/ → program_info/ → cut_content/ → chapters/ → 其餘的順序平行；重複只留正本，對話說話者改成人名，專有名詞與章號錯誤逐處改正，`open_issues.md` 逐筆查證，tools/tests 文件指令實跑，`fd2-knowledge` 保留成攻略本原文；新增 `cut_content/`（殘留內容、空殼、被封住的內容，線索從第 1、3 階段的痕跡候選開始記，逐條獨立驗證，素材從原版遊戲檔產生）；成長數值網頁補上 fdps 版的功能並改讀原版遊戲檔、加自動測試；`src_issues.json` 刪除、存檔檔名改章號、專有名詞出現位置腳本提前到第 0 階段。
- [Ghidra 狀態的文字快照](issues/26-ghidra-text-snapshot.md)：照 fdps-anatomy 的做法，Ghidra 分析狀態以排序穩定的純文字快照進版控並兼作備份（[ADR 0004](../../docs/adr/0004-ghidra-state-as-versioned-text.md)）；第 0 階段移植匯出工具並匯出基準快照，改過 Ghidra 的 commit 一律帶快照，loader 產物排除；第 1 階段結束時快照須與基準逐 byte 相同；第 2、3 階段同一時間只有一個 agent 改 Ghidra，第 3 階段併入合併佇列；中斷續跑時重新匯出、不還原。

## Not yet specified

（沒有。所有規劃項目都已決定，整份執行規格由 Decisions so far 各票組成。）

## Out of scope

- 為擴充內容而做的架構調整（例如章節資料驅動化、外掛點），留待真正開始擴充時另開地圖。
- 修正原版執行檔本身的 bug（如敵人升級 bug）：一律保留原版行為，只在註解與知識庫標明。
- [runtime_char +0x3C／+0x4E 欄位語意裁決](issues/17-runtime-char-field-verdict.md)：裁決要等全集歸類完，屬於執行階段的詞彙設計工作，不在規劃階段試做。
