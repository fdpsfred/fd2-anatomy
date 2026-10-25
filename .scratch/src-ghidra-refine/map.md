# src/ 與 Ghidra 精煉：對齊、asm review、可讀性、知識庫翻新

Label: wayfinder:map

## Destination

一份定案的執行規格：全域詞彙設計、逐函式 asm review + 可讀性改寫 + Ghidra 對齊、以三層驗證證明重建版與原版執行檔行為一致、知識庫全面翻新——每一項都有明確流程與驗收標準，且其中的可行性都已實際驗證。

## Notes

- 領域：FD2 逆向工程。開始前讀 `CLAUDE.md`、`README.md`、`GLOSSARY.md`；用詞依 `GLOSSARY.md`（原版執行檔、重建版、行為一致、差分測試）。
- 需要時呼叫的 skill：`ghidra-usage`（不熟的 Ghidra MCP 函式呼叫前必讀，尤其 `emulate_function`）、`fd2-knowledge`。
- 每個 session 開始前確認 Ghidra MCP、DOSBox-X、Watcom 9.5a 可用，不可用就停。
- 長期偏好：驗證不抽驗、逐項完整；未驗證的推論不寫成結論；嚴禁 workaround，必須 root cause；script 與數值即時從 Ghidra / binary 取得，不從知識庫抄；script 放 `tools/<工作名稱>/`、暫存放 `workspace/<工作名稱>/`。
- **語意判斷不交給機械**（最高原則，細節見 [終點與基本原則](issues/01-destination-and-principles.md)）：欄位歸屬、常數種類、要不要具名、名稱、型別、行為是否一致，一律由判斷者（讀過該筆 asm 證據的使用者或 agent）逐筆決定。腳本只能列舉全集、讀出事實當證據、點名、比對、排序分組、量測；規則、樣式、名稱比對、反編譯器型別解析、現有名稱、同組決定都只能當證據，不得寫進歸類紀錄或改動 src/ 與 Ghidra，不得預填答案，不得一次套用到一組。唯一例外是封閉的事實清單（fixup 位址、堆疊調整、`__CHK` 堆疊大小、`RET n`），擴充須經使用者同意。每張 ticket 的設計與結論都要對照這條檢查。
- 規劃為主：ticket 產出決策；prototype / task ticket 可以實際動手，但只為了驗證可行性，不交付最終成果。

## Decisions so far

- [終點與基本原則](issues/01-destination-and-principles.md)：行為以原版 asm 為準、標註以 src/ 為準；不求 byte-identical，以三層驗證（靜態 review、函式級模擬差分、整局差分）證明行為一致；完整性靠指令層完整列舉 + 判斷者逐筆歸類 + 機械點名；語意判斷不交給機械，腳本只產生證據；詞彙先設計、之後只能集中審核補充；src/ 與 Ghidra 用英文、遊戲名詞用中文原名。
- [runtime_char 完整列舉與逐筆歸類試做](issues/02-runtime-char-enumeration-prototype.md)：可行。raw p-code 為全集（鍵 = 指令位址 + 讀寫），high p-code 回溯 + 不動點找候選根提供歸類證據；型別正確後反編譯器能把 99.3% 的存取顯示成欄位，但只當證據（動態位移處已證實會解析錯），每筆仍由判斷者決定；需特別注意隱藏欄位與動態位移；試做依清單改的 50 個區域變數型別要在逐函式處理時逐一確認；`find_code_gaps` 不能用，自寫涵蓋率檢查確認遊戲碼全覆蓋；+0x3C = 經驗值餘數、+0x4E = 閃避。
- [30 章戰場起點存檔的產生與驗證](issues/03-battle-start-saves-feasibility.md)：改走遊戲流程（城鎮存檔 → 出口 → 編成 → 開場 → 系統選單存檔），30 章戰場存檔放 `tests/saves/battle/`，原版與重建版載入後狀態逐 byte 相同；第 7、22 章舊問題是跳章存檔的地圖／圖塊集不一致。
- [函式級模擬差分試做](issues/05-function-emulation-differential-prototype.md)：可行。重建版以「攤平 LE + wlink map」匯入 Ghidra，全域以符號名對映；兩邊各從載入同一存檔的 DOSBox-X 快照、在執行時位址空間模擬；比對全寫入值（遊戲資料）+ live-in 一致性，`void` 不比 EAX，指標需型別、暫存差異需審核例外清單；三個代表性函式全部一致；641 個遊戲函式中 286 個直接可做、加替身與埠模型 402 個，其餘屬整局差分；瓶頸是開環送鍵取得快照。
- [專有名詞識別字盤點](issues/06-proper-noun-inventory.md)：446 筆對照表草案完成（中文名由腳本從 FDTXT.DAT 名稱表解出）；規則草案為意譯 + 漢語拼音（無聲調、整名連寫）+ 同名單位依出場陣營加字尾；最大待定點是人名純拼音或還原西方原名；另發現知識庫單位名互換、自創名稱與 src/ 註解名稱錯誤多處。
- [專有名詞識別字對照表定案](issues/07-proper-noun-table-decision.md)：人名地名能辨識西方原名者用原名、其餘用自訂拼寫（拼音作廢）；中文以遊戲字模為正本；`FIEND` 專屬魔神、精靈分 ELF／SPIRIT；全表 446 筆在 `assets/proper_nouns.md`，規則與特例在 `GLOSSARY.md`。
- [立即數全集歸類試做](issues/12-immediate-classification-prototype.md)：證據層可規模化。LE fixup 精確分出位址（371 筆）；其餘 11041 筆數值中 99.3% 能機械找到使用點，依使用點分成 1441 組（前 280 組涵蓋 80%）只當閱讀順序，每筆的常數種類與是否具名由判斷者逐筆決定；有方向的資料流延伸只當參考證據，無方向值域合併連證據都不能當；區域變數組與無身分主體適合在逐函式處理時決定；附候選常數種類清單（筆數為粗估）。

## Not yet specified

- 知識庫翻新的流程與驗收：逐條驗證的方法、各資料夾的處理順序、`tools/src_refine/data/src_issues.json` 23 筆 open issue（部分已過時）與 `open_issues.md` 的併入方式；`assets/proper_nouns.md` 的「src／知識庫既有寫法」欄（單位名互換、自創名稱、漏列、非名稱表正名的用字）是現成的修正清單。
- Ghidra 中 src/ 沒有對應的資料（178 個 `data_fd2_` 字串與小陣列、518 個 `data_` 開頭 label）與 8 個共用尾碼片段的處置方式。
- 全域詞彙設計本身的執行方式：逐資料物件套用 runtime_char 試做的列舉 + 歸類 + 點名流程（腳本產生證據：候選根、使用點、反編譯器欄位解析、延伸路徑；判斷者逐筆決定歸屬、型別與常數種類），以及判斷者如何在詞彙階段處理全域／欄位／回傳值的列舉設計，處理順序與 struct 重新設計的時機，待寫法慣例定案後才能具體化。

## Out of scope

- 為擴充內容而做的架構調整（例如章節資料驅動化、外掛點），留待真正開始擴充時另開地圖。
- 修正原版執行檔本身的 bug（如敵人升級 bug）：一律保留原版行為，只在註解與知識庫標明。
