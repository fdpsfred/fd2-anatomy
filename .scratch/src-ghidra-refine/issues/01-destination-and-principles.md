# 終點與基本原則

Type: grilling
Status: resolved
Blocked by: (none)

## Question

src/ 與 Ghidra 對齊、新 model 的 asm review、可讀性改寫、知識庫翻新這四件事，終點是什麼、真相來源怎麼分工、行為一致以什麼標準驗證、範圍到哪裡？

## Answer

**終點**：一份定案的執行規格，說清楚四件事怎麼做、怎麼驗收：(1) 全域詞彙設計；(2) 逐函式 asm review + 可讀性改寫 + Ghidra 對齊；(3) 以三層驗證證明重建版與原版執行檔行為一致；(4) 知識庫全面翻新。可行性未經證實的部分，先以 prototype / task ticket 驗證後才寫進規格。執行另交 workflow。

**真相來源**
- 行為以原版執行檔（Ghidra 中的 assembly）為準；src/ 任何與 asm 不一致處都改 src/。
- 名稱、型別、註解、struct / enum 以 refine 後的 src/ 為準，Ghidra 跟隨（含命名風格：snake_case，捨棄 Ghidra 現有匈牙利式欄位名）。欄位語意衝突（如 `runtime_char` +0x3C `exp_carry` vs `bMovement_order`）以 asm 證據裁決後兩邊一起改。
- Ghidra plate 與 src/ 函式標頭用同一份文字，src/ 為正本；plate 可附機械產生的 caller 清單。

**忠於原版**：review 發現的行為差異一律改成原版行為，包含玩家沒察覺的差異；原版本身的 bug 照樣保留，只在註解與 `program_info/known_bugs.md` 標明。

**驗收標準**
- 不要求 byte-identical（可讀性改寫必然改變編譯產物）；要求與原版執行檔「行為一致」（見 `GLOSSARY.md`）。
- 驗證分三層：(1) 逐函式靜態 asm review；(2) 函式級模擬差分（原版與重建版在 Ghidra 中以相同輸入／記憶體狀態 emulate 同一函式）；(3) 整局差分（原版與重建版吃相同存檔與輸入，在檢查點比對狀態）。重建版自身的 playthrough golden 只作快速回歸，不能證明行為一致。
- 每個函式必須至少被第 2 或第 3 層驗證過；做不到者列入「只做靜態 review」清單並寫明理由。
- 行為修正與可讀性改寫分開 commit。

**整局差分的輸入**：差分以原版為正解，輸入不必有遊戲目的。三種來源：只按「結束回合」（敵方 AI + 戰鬥結算）、固定種子的結構化隨機選單巨集（我方行動）、以存檔記憶體快照當初始狀態的函式模擬。起點用「戰場開始時」的存檔：以 replay build `INITCH` 跳進各章戰場後在戰場上存檔，原版載入驗證可讀。三種輸入與戰場存檔的產生都必須先驗證全部可行。使用者提供的各章城鎮存檔（混有 2005 修改版與重建版產生者，對差分無影響）收進 `tests/saves/`。

**全域詞彙**：struct、enum、常數、巨集在逐函式處理之前一次性設計好；逐函式處理的 agent 不得自行新增全域詞彙，缺漏一律提出補充請求、集中審核後寫入 header 與 Ghidra。

**完整性保證**：不靠樣式比對。以指令層完整列舉為全集：所有 `fd2_` 函式中存取非堆疊記憶體的 p-code `LOAD` / `STORE`，以及所有立即數運算元；每一筆都必須有歸類紀錄（struct 欄位／陣列元素／常數種類／單純數值）；腳本只做「點名」（每筆是否有歸類），不做判斷。全集本身以 `find_code_gaps` 等確認 Ghidra 已涵蓋全部遊戲程式碼。歸類正確性由 asm review 與差分測試驗證。

**Ghidra 對齊完成標準**：所有 `fd2_` 函式無 `param_N` / `undefined` 參數、回傳型別與 src/ 相同、呼叫慣例正確；漏建的 register 參數補齊；src/ 用到的每個 struct / enum 在 Ghidra 有同名同欄位型別並套用；plate 與 src/ 標頭相同；無 error bookmark。以腳本機械比對 protos.h / types.h / consts.h 與 Ghidra，差異為零。區域變數只要求不是 `iVar` / `uVar` 等自動名稱。

**語言**
- src/ 與 Ghidra 的註解、識別字、型別名一律英文；註解中提到遊戲名詞時直接用中文原名，不翻譯。
- 識別字中的專有名詞：有語意的（法術、道具、職業）用英文意譯，人名採西方原名（地名與沒有可辨識原名者的寫法見「專有名詞識別字對照表定案」），enum 值旁註解中文原名；對照表放置處由「專有名詞識別字對照表定案」改定：規則在 `GLOSSARY.md`，全表在 `assets/proper_nouns.md`。
- 知識庫、`GLOSSARY.md`、`README.md` 維持繁體中文。

**流程順序**：先全域詞彙設計 → 逐函式一次完成 asm review、可讀性改寫、英文標頭、Ghidra 對齊 → 全部完成後翻新知識庫（整個知識庫逐條驗證，不抽驗）。
