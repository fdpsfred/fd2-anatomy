export const meta = {
  name: 'data-object-design',
  description: '第 2 階段資料物件設計：每個單位一個設計者、另一個審核者，再由單一套用者改 src/ 與 Ghidra 並 commit',
  whenToUse: '先跑 tools/data_design/plan.py，再以 args {plan, concurrency, limit} 啟動；續跑同樣先重跑 plan.py',
  phases: [
    { title: 'Design', detail: '每個單位一個設計者，寫 data/<單位>.md；基礎詞彙單位（value: 種子）先做、一次一個' },
    { title: 'Review', detail: '另一個 agent 審核，退回時交回設計者修改' },
    { title: 'Apply', detail: '同一時間只有一個套用者改 src/、以腳本套用 Ghidra、存檔、匯出快照、commit' },
    { title: 'Ghidra', detail: 'Ghidra 卡死時重啟（一次只有一個，等套用者停下後才重啟）' },
  ],
}

// args: { plan: '<repo>/workspace/data_design/plan/units.wf.js',
//         concurrency: 6 (designers and reviewers at once; the applier is always one),
//         rounds: 3 (design-review rounds before giving up),
//         limit: <optional, the number of units this run takes, in unit order: one batch>,
//         only: <optional [unit]: this run takes exactly these units of the plan (a trial batch)>,
//   Units with a value: seed (base vocabulary: one value defined for every unit) run first, one at
//   a time through design, review and apply; the others start after the last of them ended.
//   Every result carries the agents' own clock readings (seconds) and the output tokens the whole
//   session had spent when each call began and ended (budget.spent(); exact only while one runs).
//         carry: <optional { unit: [issue] }: unfinished units a former run gave up after the last
//               review round, or whose applier was blocked or met an unavoidable change; the designer starts
//               from those issues (a reviewed record is designed and reviewed again; the record file is
//               in the working tree)>,
//         redo: <optional { unit: [issue] }: committed units to revise after the consistency judges
//               (tools/data_design/consistency.wf.js returns this object); plan.py must list them>,
//         dry: <optional test mode, no agent is spawned: { ghidra_down: [unit], partial: [unit],
//               revise: [unit], blocked: [unit], changed: [unit], state: [unit], apply_down: [unit] }
//               make the designer / reviewer / applier of those units answer so (once; revise twice
//               more than rounds allows when listed twice); the result reports the most designers
//               and reviewers at once, the most appliers at once, the restarts and whether one began
//               while an applier ran> }
const data = await workflow({ scriptPath: args.plan })
const N = data.total
const DIR = data.dir
const CAP = args.concurrency || 6
const ROUNDS = args.rounds || 3
const DRY = args.dry || null
const done = new Set(data.done)
const REDO = args.redo || {}
for (const x of Object.keys(REDO)) {
  if (!done.has(x) || !(data.done_commits || {})[x]) throw new Error(`redo: ${x} is not committed`)
  if (!data.units.some(u => u.unit === x)) throw new Error(`redo: ${x} is not in the plan (plan.py --only must list it)`)
}
const CARRY = args.carry || {}
for (const x of Object.keys(CARRY)) {
  if (done.has(x)) throw new Error(`carry: ${x} is committed (use redo)`)
  if (!data.units.some(u => u.unit === x)) throw new Error(`carry: ${x} is not in the plan`)
}
const todo = data.units.filter(u => !done.has(u.unit)).sort((a, b) => a.n - b.n)
const ONLY = args.only || null
for (const x of ONLY || []) if (!todo.some(u => u.unit === x)) throw new Error(`only: ${x} is not an unfinished unit of the plan`)
const isBase = (u) => u.seeds.some(s => s.startsWith('value:'))
// a batch takes the base-vocabulary units first, whatever their place in the list
const queue = [...todo.filter(isBase), ...todo.filter(u => !isBase(u))]
const batch = ONLY ? queue.filter(u => ONLY.includes(u.unit)) : args.limit ? queue.slice(0, args.limit) : queue
const measures = []
const redoUnits = data.units.filter(u => REDO[u.unit])
const results = []
const failed = new Map()
const fullGate = []
let restartGen = 0
let restarting = null
let stopAll = null
let committed = done.size
let applyRunning = null          // the applier's agent call while it runs: a restart waits for it
const dryCalls = new Map()
const carriedSeen = []           // dry: units whose first design prompt carried a former run's issues
let running = 0, maxRunning = 0, applying = 0, maxApplying = 0, restartDuringApply = 0

const RULES = (u) => `## 共同規則

- 不讀 legacy/。workspace/ 只讀下面指名的檔案；自己的暫存檔只能放在 workspace/data_design/tmp/${u.unit}/（多個 agent 同時工作，共用檔名會互相覆寫）。
- 不要直接執行任何 git 指令：其他 agent 在同一個工作目錄工作，stash、checkout、reset、restore、add、commit、clean 都會破壞他們的工作。
- 每一筆語意判斷（版面、欄位切法、名稱、型別與號性、值屬於哪個列舉、要不要具名、標籤去留、紀錄屬於哪個物件）都由你讀過 asm 證據後逐筆決定。不准寫腳本依樣式、名稱、target 文字、欄位或位移篩選、批次產生或套用判斷。腳本只能做純格式工作：例如把你已逐筆讀過並明列的 key 清單與寫法寫成表格、檢查欄數；清單中的每個 key 都必須是你親自列出的，不能由腳本篩出。
- 推論與確定的結論要分開寫：沒有 asm 證據的推論要明說是推論。
- Ghidra MCP 呼叫逾時、連不上，或 unit.py 因連不上 Ghidra 而失敗：不要自己重啟 Ghidra，已寫的檔案保留，立刻結束並回傳 ghidra_down。不熟的 Ghidra MCP function 先讀 ghidra-usage skill。`

// designers and reviewers work while the applier writes Ghidra inside one transaction; Ghidra merges
// concurrent transactions, so any call that opens one and rolls it back also discards the applier's
const READ_ONLY_GHIDRA = `Ghidra 只用不開 transaction 的唯讀 MCP 呼叫（例如 disassemble_function、decompile_function、get_assembly_context、get_xrefs_to、read_memory、inspect_memory_content、list_data_items、get_struct_layout、search_*）。不得呼叫會修改或會開 transaction 再回滾的 function，帶 dry_run 也一樣：rename_*、set_*、create_*、delete_*、apply_*、batch_*、add_*、modify_*、remove_*、clear_*、save_*、disassemble_bytes、emulate_*、force_decompile、reanalyze、run_analysis、run_script_inline、run_ghidra_script。套用者同時在一個 transaction 內寫入 Ghidra，Ghidra 會把同時進行的 transaction 合併，任何一方回滾都會連帶丟掉套用者剛寫入的修改。要看還沒反組譯的 byte 用 read_memory 或 inspect_memory_content，自己解讀。`

const CLOCK = `## 計時

開始工作前先執行一次 \`python -c "import time;print(int(time.time()))"\`，結束前再執行一次，把兩個數字原樣回傳（started、ended）。`

const READ = (u) => `## 先讀

1. rebuild_info/records/_index.md：「共通規則」、「classify/<函式>.tsv」（類別定義與中性寫法）、「data/<資料物件>.md」（格式：判斷者、審核兩行、## Ghidra 標籤、## 紀錄對應、## 全域型別、## 重大翻案、## 交出的事項）、「exceptions/」的「資料定義缺陷」。
2. rebuild_info/src_conventions.md（命名、struct 版面與斷言、enum 與旗標、巨集與常數、欄位選擇器、畫面位址、文字 ID、全域型別、header 組織與 Ghidra category）與 docs/adr/0002-enum-names-fixed-width-storage.md。專有名詞依 GLOSSARY.md 與 assets/proper_nouns.md。
3. 單位的證據（plan.py 產生，只是證據、不是結論）：${DIR}/${u.unit}/records.tsv（候選紀錄：key func class required target note basis why also value subject；required=yes 的每一筆最後都要被某個資料物件認領；why 是找到它的種子，keys:<來源> 表示編排者把這筆指派給本單位；also 是同樣列出它的其他單位；value 與 subject 是立即數的值與用途）、groups.tsv（position value count targets keys：有用途的必要立即數依「用途加值」分成的組，每組列出第 1 階段說明的每一種寫法與筆數、全部 key；分組用的是封閉事實，不是結論）、ghidra.tsv（單位範圍內的 Ghidra 標籤、沒有名稱的位址、沒有 fixup 支持的引用與資料定義缺陷）、fields.tsv（struct 才有：候選 target 中寫成「型別 +0x..」的位移彙整，只是閱讀輔助）、followups.tsv（第 1 階段判斷者留給本票的線索，每則都要讀 asm 核對後下結論）。
4. 資料證據：workspace/data_design/plan/facts/data_evidence/items.tsv 與 access.tsv（每個資料項目被哪些指令存取、從第幾 byte、讀寫幾 byte），欄位意義見 tools/data_evidence/_index.md。
5. src/ 現在的宣告與使用處（src/include/ 的子系統 header 與 .c，以識別字 grep），以及相關函式的 rebuild_info/records/functions/<函式>.md 與 classify/<函式>.tsv。已 commit 的其他設計紀錄在 rebuild_info/records/data/，同一個值或名稱別人已定義過時沿用，不另取一套。在這些紀錄的「## 交出的事項」中以本單位的名稱 ${u.unit} 與本單位候選的 key、位址搜尋：別的單位交給本單位的每一項都是線索，讀 asm 核對後處理，並在「## 後續事項」寫下結論（來源紀錄與該項的位址）。全部單位的名稱在 workspace/data_design/plan/units.tsv 與 .scratch/src-ghidra-refine-run/data_units.tsv（後者有每個單位的種子與說明）。`

function designPrompt(u, round, issues, revisit) {
  const list = (xs) => xs.map((x, i) => `${i + 1}. ${x}`).join('\n')
  const redo = revisit && round === 0
    ? `\n\n**重看已 commit 的設計**：跨單位一致性檢查的判斷者認為這個單位的設計要修改。紀錄檔 rebuild_info/records/data/${u.unit}.md 已 commit；先刪掉第三、四行的審核兩行（修改後要重新審核），逐項讀 asm 處理下列意見：同意就修改設計、紀錄對應與套用清單（套用清單只寫這次相對於已套用狀態要改的部分），不同意就在紀錄中寫明理由與 asm 依據。\n\n${list(issues)}`
    : issues
      ? `\n\n**${round === 0 ? '接續前一次執行' : `這是第 ${round + 1} 輪`}**：${round === 0 ? '前一次執行退回了這個單位的設計（審核者最後一輪的意見，或套用者照紀錄套用時遇到的問題）；檔中若有審核兩行（審核者／審核結果）就刪掉，改過的設計要重新審核。' : '審核者退回了上一輪的設計，'}紀錄檔 rebuild_info/records/data/${u.unit}.md 已存在。逐項讀 asm 處理下列意見：同意就修改，不同意就在紀錄中寫明理由與 asm 依據。\n\n${list(issues)}`
      : `\n\n紀錄檔 rebuild_info/records/data/${u.unit}.md 若已存在（前一位設計者中斷、或 workflow 中斷後續跑），先讀完再接續，已寫好的部分逐項核對後保留；檔中若有審核兩行（審核者／審核結果）就刪掉，改過的設計要重新審核。`
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的設計者（判斷者，定義見 GLOSSARY.md「判斷與紀錄」），負責單位 \`${u.unit}\`（${u.n}/${N}）。單位說明：${u.note || '（無）'}。種子：${u.seeds.join('、') || '（只有編排者指派的 key）'}。候選紀錄 ${u.counts.records} 筆（必須處理 ${u.counts.required} 筆），Ghidra 項目 ${u.counts.ghidra} 個，後續事項 ${u.counts.followups} 則。${redo}

${RULES(u)}
- 設計階段不改 src/、不改 Ghidra。${READ_ONLY_GHIDRA}只寫 rebuild_info/records/data/${u.unit}.md，需要時再寫 rebuild_info/records/exceptions/data_${u.unit}.md（本單位資料定義缺陷的例外）。

${READ(u)}

## 要做的事

1. **設計**：依完整的候選紀錄與 asm 決定這個資料物件的 struct、陣列、列舉或常數：欄位切法（意義各異的 byte 區塊拆成具名欄位、藏在裡面的 16 位元欄位宣告成 uint16、同質記錄用記錄 struct 陣列）、名稱（小寫底線；常數大寫底線；專有名詞 ID 用類別前綴加對照表識別字；章節用 CH01–CH30）、儲存型別與號性（固定寬度整數，enum 只註明在註解）、全域的寬度與號性（uint32 全域逐一依 asm 決定）、指標全域依解參考的版面決定型別、唯讀表宣告成 const、header 與 Ghidra 的英文註解、Ghidra 型別放 /fd2/<header 檔名主幹>。欄位意義有爭議時（例如 runtime_char +0x3C／+0x4E），以全部引用的 asm 裁決並寫出依據。
2. **全域型別**：本單位的每個全域（不論原本是不是 uint32）在「## 全域型別」表各一列：位址、套用後的 src/ 名稱、C 型別、asm 依據。
3. **後續事項**：followups.tsv 的每一則讀 asm 核對，在「## 後續事項」一節逐則寫結論（編號：結論與 asm 位址）；與本物件無關的寫明應交給哪裡。
4. **Ghidra 標籤**：ghidra.tsv 的每個標籤、DAT_ 位址、ref: 引用各一列寫進「## Ghidra 標籤」表（處置與欄位規則見 records/_index.md）；資料定義缺陷要嘛在「## 套用」寫出修正資料定義的做法，要嘛在 exceptions/data_${u.unit}.md 寫附 asm 理由的例外。
5. **決定與紀錄對應**：records.tsv 中 required=yes 的每一筆都要有決定，寫在兩張表，再由工具展開成「## 紀錄對應」（格式見 tools/data_design/decisions.py 開頭的說明）：
   - 「## 決定」表（欄位：位置 | 值 | 筆數 | src/ 寫法 | 依據 | 說明）：groups.tsv 的每一組一列。「位置」照抄該組的 position（其中的 | 寫成 \\|），「值」照抄 value，「筆數」照抄 count（你讀過的成員數；之後這一組的成員數若有變動，決定就要由判斷者重看）。對每一組，你要讀過它全部成員的第 1 階段說明（records.tsv 的 target、note）；說明與多數不同的成員逐筆讀 asm，確認同義就留在本組，不同義就寫進「## 個別決定」。「依據」寫你據以決定的 asm 位址。
   - 「## 個別決定」表（欄位：key | src/ 寫法 | 說明）：沒有組的必要紀錄（記憶體存取類的 struct_field 等、沒有用途資訊的立即數）每筆一列，以及各組中你判定要另外處理的成員。required=no 的候選只在本設計改了它 target 引用的名稱時才寫；不在候選中、但確實屬於本物件的紀錄（例如後續事項點名的 key）也寫在這裡。
   - src/ 寫法：屬於本物件就寫它在套用後的 src/ 寫法（不加反引號，例如 runtime_char.hp_current、offsetof(runtime_char, hp_current)、CHAR_HANNO，決定保留字面就寫字面值，例如 0x13）。不屬於本物件就寫 -，「說明」必須以去處開頭：\`→ <單位名稱>\`（單位清單中已有的單位，不能是自己）加理由；清單中沒有合適的單位時寫 \`→ new:<提議的單位名稱>\` 加理由。整組都不屬於本物件時，「## 決定」那一列就寫 -。
   - 兩張表寫好後執行 \`python tools/data_design/unit.py expand --unit ${u.unit}\`：它把兩張表展開成「## 紀錄對應」（每個 key 一列），並列出還沒有被任何決定涵蓋的必要候選。不要手改「## 紀錄對應」；改決定後重新 expand。
6. **重大翻案與交出的事項**：推翻既有說法（知識庫、src/ 註解、第 1 階段紀錄）的結論逐項寫進「## 重大翻案」，每項一句給使用者看的白話繁中加 asm 位址；要交給其他票或其他單位的發現逐項寫進「## 交出的事項」（位置與 asm 位址）。沒有就寫「無」。這兩節是編排者每批結束時讀的正式紀錄。
7. **套用清單**：「## 套用」一節逐項寫出套用者要做的 src/ 修改（header 宣告、斷言、註解、受影響的 .c 與 tests/ 的改名，每項寫清楚檔案與內容），寫到套用者不必再做任何判斷就能照做的程度。Ghidra 的修改由腳本 tools/data_design/ghidra_apply.py 依 src/ header、「## 全域型別」表與「## Ghidra 標籤」表套用（它做什麼、不做什麼見 tools/data_design/_index.md「ghidra_apply.py」），所以這兩張表與 header 的宣告就是 Ghidra 的套用清單，不必重寫一遍；腳本不做的 Ghidra 修改（例如參數改名、欄位註解、被以值使用的型別改大小）逐項列在「## 套用」底下的「### 手動」小節，每項一個列表項目，寫清楚位址或函式與要做的修改。enum 的大小：參數、回傳或欄位以 \`/* enum X */\` 註明時，先查 Ghidra 中該 enum 現在的大小（新增的成員值也要放得下），與註明的整數寬度不同時腳本不改（不改既有 enum 的大小、不把參數改成不同大小的型別），要依 asm 決定 Ghidra 端的做法（加大 enum、另建型別或保留整數型別只在 src/ 註明），逐項寫進「### 手動」或改寫 src/ 的註明，讓套用不必判斷。FD2.EXE 只能不變或只有名稱與未初始化全域換位的差異，會改到程式碼或資料的設計不要提。
8. **與其他未 commit 單位共用的修改**：同一批的其他設計者同時在寫，各單位的套用順序不固定，所以套用清單不能依賴另一個未 commit 單位先套用，也不能以另一個單位改寫後的文字定位：
   - 兩個以上單位都要用的新定義（enum、struct、常數、include），在每一份用到它的紀錄中寫出逐字相同的整段，套用寫成「檔中還沒有這一段就插在 <固定的錨點> 之前；已有就確認逐字相同後跳過，不同就停下回報 blocked」。錨點選 HEAD 中已有、不會被任何單位改動的一行。開始寫之前先讀其他相關單位現在的紀錄；名稱或分工與它們不同時，以已審核通過的紀錄為準，都沒通過就在「## 交出的事項」交給編排者定案，不要各自改成對方的寫法。
   - 註解等文字有多個單位要改時，每個單位只換自己的那個值（以 HEAD 的文字為準寫出換前與換後），不整段改寫，讓各單位的替換互不重疊、順序無關。
   - 確實只能依賴另一個單位先套用的（例如沿用它新增的常數），在「## 套用」開頭寫明前置單位；套用者在前置單位 commit 前回報 blocked，紀錄不用改。
   - enum 成員的值不能用函式型巨集（例如 \`PIXEL_ADDR\`）：ghidra_apply.py 算不出它的值。要用時把在 Ghidra 建立該 enum 列進「### 手動」，或改寫成只含整數、enum 常數與 object-like 巨集的運算式。

## 紀錄檔

rebuild_info/records/data/${u.unit}.md：第一行 \`# ${u.unit}\`，第二行 \`判斷者：agent-design\`（不要寫審核兩行，審核者會加），接著依序是「## 設計」「## 型別、長度、邊界與依據」「## 全域型別」（沒有全域就省略）「## 後續事項」「## 重大翻案」「## 交出的事項」「## 套用」「## Ghidra 標籤」「## 決定」「## 個別決定」「## 紀錄對應」（最後一節由 unit.py expand 寫）。內容用繁體中文，識別字照原文。每寫完一部分就存檔，並執行 \`python tools/data_design/unit.py check --unit ${u.unit} --stage design\`（事實收集排隊共用，可能要等幾分鐘）修正格式錯誤；完成時必須零失敗。工作量太大要中途停止時，保留已寫的內容並回傳 status=partial（下一位設計者會讀你的檔接續）。

${CLOCK}

## 回傳

只回傳摘要，細節都寫在紀錄檔：status（done、partial、ghidra_down、failed）、started 與 ended（上面量到的兩個數字）、message（兩三句繁中：決定數、個別決定數、退回數、重大翻案與交出事項的數量）。`
}

function reviewPrompt(u, round) {
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的審核者，審核單位 \`${u.unit}\`（${u.n}/${N}）的設計（第 ${round + 1} 輪）。設計者是另一個 agent；你不是設計者，要獨立讀 asm 證據後判斷，不要因為設計寫得完整就放行。

${RULES(u)}
- 不改 src/、不改 Ghidra。${READ_ONLY_GHIDRA}只能修改 rebuild_info/records/data/${u.unit}.md 的第三、四行（見下），不要改設計內容：有問題就退回。

${READ(u)}

## 要審的東西

rebuild_info/records/data/${u.unit}.md（以及存在時的 rebuild_info/records/exceptions/data_${u.unit}.md）。逐項檢查，不抽驗：
- 設計的每個欄位、名稱、型別、號性、const、列舉值，對照候選紀錄與 asm 是否成立、是否符合 src_conventions.md 與 ADR 0002；欄位爭議的裁決是否以全部引用為據；與已 commit 的設計紀錄有沒有同值不同名或同名不同義。
- 全域型別：本單位每個全域都有一列，型別與號性有 asm 依據。
- 後續事項每一則的結論是否與 asm 相符；重大翻案與交出的事項是否完整、有 asm 位址。
- Ghidra 標籤表是否涵蓋 ghidra.tsv 每一列、處置是否有 asm 依據；缺陷的修正或例外是否成立。
- 決定與紀錄對應：「## 決定」的每一組，獨立讀過 groups.tsv 中該組全部成員的第 1 階段說明，說明與多數不同的成員逐筆讀 asm，確認留在本組的成員確實同義、寫法成立；「## 個別決定」的每一列，src/ 寫法與該筆紀錄的 target、note（有疑問就讀 asm）一致；退回（-）的列，說明以 \`→ <單位>\` 或 \`→ new:<名稱>\` 開頭，而且去處合理（對照 .scratch/src-ghidra-refine-run/data_units.tsv 的單位說明）。「## 紀錄對應」由工具展開，不必逐列看，check 會比對。
- 套用清單的「### 手動」小節：每項確實是腳本不做的 Ghidra 修改，寫得夠具體。以 \`/* enum X */\` 註明的參數、回傳、欄位與新增的 enum 成員，逐一查 Ghidra 中該 enum 現在的大小：與註明的寬度不同或成員值放不下，而紀錄沒寫 Ghidra 端怎麼處理時退回（腳本不改既有 enum 的大小、不把參數改成不同大小的型別）。
- 套用清單是否完整、能不做判斷就照做，而且不會改到 FD2.EXE 的程式碼或資料。
- 與其他未 commit 單位共用的修改（各單位的套用順序不固定）：兩個以上單位都要用的新定義，在相關紀錄中寫出逐字相同的整段，套用寫成「沒有才插在固定錨點之前、已有就確認逐字相同後跳過」；多個單位要改的註解文字，每個單位只換自己的值（以 HEAD 的文字為準）；確實要依賴另一個單位先套用的，在「## 套用」開頭寫明前置單位；enum 成員的值不用函式型巨集（例如 \`PIXEL_ADDR\`），否則 Ghidra 端的 enum 要列進「### 手動」。相關紀錄名稱或分工互相矛盾、又沒有任何一份已審核通過時，退回並要求設計者在「## 交出的事項」交給編排者定案。
- 跑一次 \`python tools/data_design/unit.py check --unit ${u.unit} --stage design\`，必須零失敗。

## 結果

- 全部成立：把紀錄檔第三、四行寫成 \`審核者：agent-review\` 與 \`審核結果：通過\`（插在第二行判斷者之後，其餘內容不動），回傳 verdict=pass。
- 有任何問題：不改紀錄檔，回傳 verdict=revise，issues 每項寫一個具體問題（位置、asm 位址、為什麼不成立、建議怎麼改）。
- Ghidra 不能服務：回傳 verdict=ghidra_down。

${CLOCK}

只回傳摘要：verdict、issues、started 與 ended（上面量到的兩個數字）、message（一兩句繁中）。`
}

function applyPrompt(u, revisit) {
  const again = revisit ? ` --redo ${(data.done_commits || {})[u.unit]}` : ''
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的套用者，負責把已審核通過的單位 \`${u.unit}\`（${u.n}/${N}）套用到 src/ 與 Ghidra 並 commit。${revisit ? '這個單位已經 commit 過，這次是一致性檢查後的重看：只做「## 套用」中這次要改的部分（src/ 與 Ghidra 已是上次套用後的狀態）。' : ''}同一時間只有你在改 src/ 與 Ghidra；其他 agent 只寫自己的紀錄檔。你只手改 src/；Ghidra 由腳本套用。

## 規則

- 只照 rebuild_info/records/data/${u.unit}.md 的「## 套用」做，不另做設計判斷。
- 不要執行任何 git 指令；src/ 的恢復只用 \`python tools/data_design/apply.py reset\`，commit 只透過 unit.py commit。不讀 legacy/。
- Ghidra MCP 逾時或連不上：不要自己重啟，回傳 status=ghidra_down（src/ 的修改不用恢復，下一位套用者會 reset）。呼叫不熟的 Ghidra MCP function 前先讀 ghidra-usage skill。
- 「## 套用」要改其他已 commit 單位的紀錄（rebuild_info/records/data/<另一個單位>.md）時，照清單改，第 5、6 步的 unit.py check 與 unit.py commit 都加上 \`--also <另一個單位>\`（多個以逗號分隔），讓那份紀錄跟著檢查並進同一個 commit；只改清單指名的地方。apply.py reset 不恢復 rebuild_info/，放棄套用時這些紀錄由你照原文改回。
- 放棄套用（status=blocked 或 changed）之前要恢復到開始時的狀態：腳本套用的 Ghidra 修改若已成功，連同「### 手動」的修改逐項改回（腳本失敗時自己會整個回滾，不必改回），其他單位的紀錄若已改就照原文改回，然後 \`python tools/data_design/apply.py reset\` 必須 exit 0（它把 src/ 恢復成 HEAD，並以快照確認 Ghidra 與 HEAD 一致；exit 3 表示 Ghidra 還有沒改回的修改，改回後再跑一次）。改不回來就回傳 status=state。

## 步驟

1. \`python tools/data_design/apply.py begin --unit ${u.unit}\`：確認 src/ 與 Ghidra 都和 HEAD 一致，建置 HEAD 並保留 map。
   - exit 2（src/ 有前一次套用留下的修改）：執行 \`python tools/data_design/apply.py reset\`，exit 0 後再跑一次 begin。
   - exit 3（Ghidra 有任何 commit 都沒描述的修改）：不要嘗試修正，回傳 status=state，message 附上它印出的內容。
2. 照套用清單改 src/（與受影響的 tests/）：header 宣告、每個新欄位的 ASSERT_OFFSET 與大小斷言（數值取原版版面）、英文註解、改名。tests/ 有用到改名的識別字時一併改，並跑 \`python tools/code_emit/build_test.py\`（末行 0 failed）。
3. \`python tools/data_design/apply.py gate\`：
   - grade identical：FD2.EXE 不變。
   - grade eqcheck PASS[...]：逐一檢查 gate.txt 列出的換位全域與每一筆取址使用處，確認都在該全域自己的範圍內（rebuild_info/equivalence/rules.md「相鄰性不變式」），oob_index_audit 沒有越界；然後更新 baseline：tools/src_refine/data/baseline_hash.txt 第一行換成新的 sha256，照檔案中既有的格式在第二行說明之後加一段 \`# ADVANCED <日期>: ...\` 英文說明（改了什麼、換位的全域、檢查結果）與 \`# Prior baseline: <舊 sha>\`，再執行 \`python tools/src_refine/eqcheck.py --gen workspace/fd2_build/exe/out/FD2.EXE\`。日期用 \`python -c "import subprocess;print(subprocess.run(['git','log','-1','--format=%cs'],capture_output=True,text=True).stdout)"\` 印出的日期。
   - grade changed：程式碼或資料變了。讀 asm 與 .obj 反組譯找出原因，調整寫法讓結果回到前兩種；確實無法避免（例如必須改變資料的寫法），就恢復（見規則）並回傳 status=changed，message 寫原因與 asm 位址，由編排者走完整關卡。
   - grade broken：某個檢查工具當掉，沒有判定。回傳 status=failed 附上 gate.txt 的內容。
4. \`python tools/data_design/ghidra_apply.py --unit ${u.unit}\`：依 src/ header（與 HEAD 不同的型別與原型）、紀錄的「## 全域型別」與「## Ghidra 標籤」表，在單一 transaction 內套用 Ghidra，失敗就整個回滾。
   - exit 0：已套用（或無事可做）。記下它印出的「manual items in the record」數字。
   - exit 2：有腳本做不到的項目，什麼都沒改。逐項看它列出的原因：是紀錄的「### 手動」小節已列的項目，就照該小節以 MCP 手動執行，再以 \`python tools/data_design/ghidra_apply.py --unit ${u.unit} --hand-done\` 重跑（它略過這些項目、套用其餘操作；手動小節的項目數不夠時它會拒絕）；是你改的 src/ 有錯，就修正後重跑；紀錄本身要改才能過（設計問題，例如腳本做不到的項目沒有列在手動小節）就恢復並回傳 status=blocked。
   - exit 1：真正套用時失敗，Ghidra 已回滾。讀它回報的那一步，原因同上處理。
   - exit 3：已套用，但與試跑的結果不同（有別人在兩次執行之間改了 Ghidra）。不要繼續，回傳 status=state，message 附上它印出的內容。
   它印出的每一行 note 都要處理：隨舊欄位名丟掉的註解，依紀錄的設計補回（紀錄沒寫該欄位的註解就照原文補回）。然後照紀錄「## 套用」的「### 手動」小節以 MCP 逐項執行其餘項目（沒有這個小節就跳過）。全部做完後執行 \`python tools/data_design/apply.py ghidra\`：它列出和 HEAD 不同的快照檔、每個入口有變的函式（逐一對照 rebuild_info/equivalence/watcom_abi.md 檢查呼叫慣例，錯的修正）與 error bookmark（必須是 0，exit 1 表示有：修正後用 delete_bookmark 移除再跑）。
5. \`python tools/data_design/unit.py check --unit ${u.unit}\`（有改其他單位的紀錄時加 \`--also\`，見規則；final：要求審核兩行、required 候選都已處理、單位的 Ghidra 項目都不再失敗、src/ 寫法的識別字都在 header、全域型別的名稱在 src/ 且是 Ghidra 該位址的標籤）必須零失敗；有失敗就修正你的套用（不是改設計）。
6. \`python tools/data_design/unit.py commit --unit ${u.unit} --n ${u.n} --total ${N}${again} --summary "<一行繁中摘要：設計了什麼、關卡結果>"\`（有改其他單位的紀錄時加 \`--also\`，與第 5 步相同）：它會存 Ghidra、匯出快照（有 error bookmark 就拒絕），並 commit 紀錄、src/、tests/、快照與 baseline，最後印出「committed <hash>」。

${CLOCK}

## 回傳

只回傳摘要：status（done、blocked、changed、state、ghidra_down、failed）、commit（unit.py commit 印出的 hash；done 以外是空字串）、grade（apply.py gate 的 grade）、manual（你以 MCP 手動執行的 Ghidra 修改項數）、started 與 ended（上面量到的兩個數字）、message（兩三句繁中：關卡結果；blocked 寫清單哪裡有錯）。`
}

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'partial', 'ghidra_down', 'failed'] },
    started: { type: 'number' },
    ended: { type: 'number' },
    message: { type: 'string' },
  },
  required: ['status', 'message'],
}
const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'revise', 'ghidra_down'] },
    issues: { type: 'array', items: { type: 'string' } },
    started: { type: 'number' },
    ended: { type: 'number' },
    message: { type: 'string' },
  },
  required: ['verdict', 'issues', 'message'],
}
const APPLY_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'blocked', 'changed', 'state', 'ghidra_down', 'failed'] },
    commit: { type: 'string' },
    grade: { type: 'string' },
    manual: { type: 'number' },
    started: { type: 'number' },
    ended: { type: 'number' },
    message: { type: 'string' },
  },
  required: ['status', 'commit', 'grade', 'message'],
}
const RESTART_SCHEMA = {
  type: 'object',
  properties: { ok: { type: 'boolean' }, restarted: { type: 'boolean' }, message: { type: 'string' } },
  required: ['ok', 'restarted', 'message'],
}
const RESTART_PROMPT = `FD2 逆向工程專案的資料物件設計 workflow 中，有 agent 回報 Ghidra MCP 逾時或連不上。你的工作只有讓 Ghidra 恢復服務：

1. 先呼叫一次 Ghidra MCP 的 get_current_program_info。如果它正常回應而且回報的程式是 FD2.LE，代表已經恢復，不要重啟，回傳 ok=true、restarted=false。
2. 否則依 CLAUDE.md「可用的工具」中 Ghidra 一項的程序重啟：找出命令列含 ghidra 的那個 javaw.exe 並只結束它（不要結束其他 javaw）→ 帶著環境變數 GHIDRA_MAXMEM=1G 在背景啟動 %USERPROFILE%\\Documents\\ghidra_12.1.2_PUBLIC\\ghidraRun.bat → 等 127.0.0.1:8089 可以連線 → 呼叫 open_program('/FD2.LE') → 再呼叫 get_current_program_info 確認是 FD2.LE。
3. 不要修改 Ghidra 的任何東西、不要存檔、不要動 repo 的任何檔案、不要執行 git。
4. 回傳 ok、restarted 與一句繁中說明。重啟失敗就回傳 ok=false 並說明卡在哪一步。`

const COMMIT_HASH = /^[0-9a-f]{7,40}$/

function dryAnswer(role, u) {
  const k = `${role}:${u.unit}`
  const n = (dryCalls.get(k) || 0) + 1
  dryCalls.set(k, n)
  const on = (key) => (DRY[key] || []).includes(u.unit)
  const times = (key) => (DRY[key] || []).filter(x => x === u.unit).length
  if (role === 'design') {
    if (on('ghidra_down') && n === 1) return { status: 'ghidra_down', message: 'dry' }
    if (on('partial') && n === 1) return { status: 'partial', message: 'dry' }
    return { status: 'done', message: 'dry' }
  }
  if (role === 'review') {
    if (on('revise') && n <= (times('revise') > 1 ? ROUNDS : 1)) return { verdict: 'revise', issues: ['dry'], message: 'dry' }
    return { verdict: 'pass', issues: [], message: 'dry' }
  }
  if (on('apply_down') && n === 1) return { status: 'ghidra_down', commit: '', grade: '', message: 'dry' }
  if (on('blocked')) return { status: 'blocked', commit: '', grade: '', message: 'dry' }
  if (on('changed')) return { status: 'changed', commit: '', grade: 'changed', message: 'dry' }
  if (on('state')) return { status: 'state', commit: '', grade: '', message: 'dry' }
  return { status: 'done', commit: 'abcdef0', grade: 'identical', message: 'dry' }
}

async function runAgent(role, u, prompt, opts) {
  if (!DRY) return agent(prompt, opts)
  if (role === 'design' && typeof prompt === 'string' && prompt.includes('**接續前一次執行**')) carriedSeen.push(u.unit)
  // let the other running units interleave: later units design longer and an applier takes long, so
  // that later designers report while earlier units are being applied
  for (let i = 0; i < (role === 'apply' ? 40 : 3 + 8 * (u.n - 1)); i++) await Promise.resolve()
  return dryAnswer(role, u)
}

// the output tokens the session has spent (0 where the runtime has no budget object: the dry tests)
function spent() {
  return typeof budget !== 'undefined' ? budget.spent() : 0
}

async function restartGhidra(seenGen) {
  if (restartGen !== seenGen) return true
  if (restarting) return restarting
  const p = (async () => {
    await Promise.resolve()      // `restarting` is set below before any of this runs
    // never kill Ghidra under a running applier: wait until its call ends (an applier whose Ghidra
    // hangs times out and answers ghidra_down; its unsaved edits die with the restart either way)
    while (applyRunning) await applyRunning.catch(() => {})
    let r = null
    if (applying) restartDuringApply++
    try {
      r = DRY ? { ok: true, restarted: true, message: 'dry' }
        : await agent(RESTART_PROMPT, { label: `Ghidra 檢查／重啟 #${restartGen + 1}`, phase: 'Ghidra', schema: RESTART_SCHEMA })
    } catch (e) { r = null }
    restartGen++
    if (!r || !r.ok) { stopAll = 'Ghidra 重啟失敗：' + (r ? r.message : 'agent 沒有回應'); log(stopAll + '；不再派新的工作') }
    else log(`Ghidra ${r.restarted ? '已重啟' : '已恢復，未重啟'}：${r.message}`)
    return !stopAll
  })()
  restarting = p
  p.finally(() => { if (restarting === p) restarting = null })
  return p
}

// run one agent call, retrying on ghidra_down (after a restart), on partial, and once on no answer / failure
async function call(role, u, make, opts, isDown, isOk) {
  let downs = 0, fails = 0, partials = 0, last = null
  while (true) {
    if (stopAll) return { stopped: true, last }
    if (restarting) await restarting
    if (stopAll) return { stopped: true, last }
    const gen = restartGen
    let r = null
    const spent0 = spent()
    const p = runAgent(role, u, make(), opts).catch(() => null)
    if (role === 'apply') { applyRunning = p; applying++; maxApplying = Math.max(maxApplying, applying) }
    try { r = await p } finally { if (role === 'apply') { applying--; applyRunning = null } }
    last = r
    measures.push({ unit: u.unit, role, answer: r ? (r.status || r.verdict) : 'none', started: r ? r.started || 0 : 0,
      ended: r ? r.ended || 0 : 0, spent_before: spent0, spent_after: spent(), others_running: running + applying,
      manual: r && r.manual !== undefined ? r.manual : null })
    if (r && isDown(r)) {
      if (++downs > 5) return { gaveUp: 'Ghidra 連續 5 次不能服務', last }
      if (!(await restartGhidra(gen))) return { stopped: true, last }
      continue
    }
    if (r && r.status === 'partial') {
      if (++partials > 6) return { gaveUp: '中斷超過 6 次', last }
      log(`${opts.label}：中斷，重新派工接續`)
      continue
    }
    if (r && isOk(r)) return { r }
    if (++fails >= 2) return { gaveUp: r ? r.message : 'agent 沒有回應', last }
    log(`${opts.label}：${r ? '失敗（' + r.message + '）' : 'agent 沒有回應'}，重新派工一次`)
  }
}

// a slot limiter for designers and reviewers, and a single lane for the applier
let slots = CAP
const waiters = []
async function slot(fn) {
  if (slots === 0) await new Promise(res => waiters.push(res))
  else slots--
  running++
  maxRunning = Math.max(maxRunning, running)
  try { return await fn() } finally { running--; const w = waiters.shift(); if (w) w(); else slots++ }
}
let lane = Promise.resolve()
function applyLane(fn) {
  const p = lane.then(fn)
  lane = p.catch(() => {})
  return p
}

async function apply(u, rounds, revisit) {
  const a = await applyLane(() => call('apply', u, () => applyPrompt(u, revisit),
    { label: `套用 ${u.n}/${N} ${u.unit}`, phase: 'Apply', schema: APPLY_SCHEMA },
    r => r.status === 'ghidra_down',
    r => ['done', 'blocked', 'changed', 'state'].includes(r.status) && (r.status !== 'done' || COMMIT_HASH.test(r.commit))))
  if (!a.r) { if (a.gaveUp) failed.set(u.unit, '套用：' + a.gaveUp); return }   // stopped: not finished
  if (a.r.status === 'state') {
    stopAll = `套用 ${u.unit} 時 src/ 或 Ghidra 與 HEAD 不一致，無法自動恢復：${a.r.message}`
    log(stopAll + '；不再派新的工作，由編排者處理')
    failed.set(u.unit, '狀態不一致：' + a.r.message)
    return
  }
  if (a.r.status === 'blocked') { failed.set(u.unit, '套用受阻：' + a.r.message); return }
  if (a.r.status === 'changed') {
    fullGate.push({ unit: u.unit, why: a.r.message })
    log(`${u.unit}：FD2.EXE 有無法避免的程式碼或資料差異，交編排者走完整關卡`)
    return
  }
  if (!revisit) committed++
  log(`${revisit ? '重看 ' : `${committed}/${N} `}${u.unit} 已 commit ${a.r.commit}（${a.r.grade}）`)
  results.push({ n: u.n, unit: u.unit, redo: !!revisit, commit: a.r.commit, grade: a.r.grade, rounds, message: a.r.message })
}

async function runUnit(u, revisit) {
  if (!revisit && !CARRY[u.unit] && u.stage === 'reviewed') {
    log(`${u.unit}：紀錄已審核通過（續跑），直接排入套用`)
    return apply(u, 0, false)
  }
  let issues = revisit || CARRY[u.unit] || null
  for (let round = 0; round < ROUNDS; round++) {
    const d = await slot(() => call('design', u, () => designPrompt(u, round, issues, revisit),
      { label: `設計 ${u.n}/${N} ${u.unit}`, phase: 'Design', schema: DESIGN_SCHEMA },
      r => r.status === 'ghidra_down', r => r.status === 'done'))
    if (!d.r) { if (d.gaveUp) failed.set(u.unit, '設計：' + d.gaveUp); return }
    const v = await slot(() => call('review', u, () => reviewPrompt(u, round),
      { label: `審核 ${u.n}/${N} ${u.unit}`, phase: 'Review', schema: REVIEW_SCHEMA },
      r => r.verdict === 'ghidra_down', r => r.verdict === 'pass' || r.verdict === 'revise'))
    if (!v.r) { if (v.gaveUp) failed.set(u.unit, '審核：' + v.gaveUp); return }
    if (v.r.verdict === 'pass') {
      log(`${u.unit}：第 ${round + 1} 輪審核通過，排入套用`)
      return apply(u, round + 1, revisit)
    }
    issues = v.r.issues
    log(`${u.unit}：第 ${round + 1} 輪審核退回 ${issues.length} 項`)
  }
  failed.set(u.unit, `${ROUNDS} 輪審核都沒有通過；最後的意見：${(issues || []).join('；')}`)
}

phase('Design')
log(`單位 ${N} 個，已 commit ${done.size} 個，未完成 ${todo.length} 個，這次 ${batch.length} 個${redoUnits.length ? `、重看 ${redoUnits.length} 個` : ''}${DRY ? '（dry）' : ''}；設計與審核同時 ${CAP} 個，套用一次一個`)
const base = batch.filter(isBase), others = batch.filter(u => !isBase(u))
if (base.length) log(`基礎詞彙單位 ${base.length} 個先做、一次一個：${base.map(u => u.unit).join('、')}`)
const baseLeft = todo.filter(u => isBase(u) && !base.includes(u))
if (baseLeft.length && others.length) log(`注意：基礎詞彙單位 ${baseLeft.map(u => u.unit).join('、')} 還沒 commit 也不在這一批；這批的其他單位可能各自定義它們的值`)
for (const u of base) { if (!stopAll) await runUnit(u, null) }
// the other units build on the base vocabulary: they start only when every base unit of the batch is committed
const baseOpen = base.filter(u => !results.some(r => r.unit === u.unit))
if (baseOpen.length && others.length) log(`基礎詞彙單位 ${baseOpen.map(u => u.unit).join('、')} 沒有 commit：這批其餘 ${others.length} 個單位不開始`)
await Promise.all([...redoUnits.map(u => runUnit(u, REDO[u.unit])), ...(baseOpen.length ? [] : others).map(u => runUnit(u, null))])
log(`結束：已 commit ${committed}/${N}，這次完成 ${results.length}，交完整關卡 ${fullGate.length}，放棄 ${failed.size}${stopAll ? '；' + stopAll : ''}`)
const out = {
  committed, total: N, stopped: stopAll, results, full_gate: fullGate,
  failed: [...failed].map(([unit, why]) => ({ unit, why })),
  not_finished: [...redoUnits, ...batch].filter(u => !results.some(r => r.unit === u.unit) && !failed.has(u.unit)
    && !fullGate.some(g => g.unit === u.unit)).map(u => u.unit),
  measures,
  note: '重大翻案與交出的事項在各單位紀錄的「## 重大翻案」「## 交出的事項」兩節',
}
if (DRY) return { dry: true, ...out, max_running: maxRunning, max_applying: maxApplying, restarts: restartGen,
  restart_during_apply: restartDuringApply, carried: carriedSeen, calls: Object.fromEntries([...dryCalls].filter(([, k]) => k > 1)) }
return out
