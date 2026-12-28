export const meta = {
  name: 'rewrite-units',
  description: '第 3 階段逐函式改寫：每個單位派一個改寫者，經合併佇列與 Ghidra 對齊佇列（各一次一個）完成',
  whenToUse: '先以 merge_queue.py attribution set 設定署名、跑 tools/rewrite_run/plan.py，再以 args {plan, tickets, concurrency, limit, milestone} 啟動；續跑同樣先重跑 plan.py',
  phases: [
    { title: 'Rewrite', detail: '每個單位一個改寫者，在自己的 worktree 改寫、過關卡、送件' },
    { title: 'Merge', detail: '合併佇列，一次一個' },
    { title: 'Ghidra', detail: 'Ghidra 對齊佇列與詞彙補充請求，一次一個；Ghidra 卡死時重啟' },
    { title: 'Milestone', detail: '每合併滿 milestone 個單位跑一次完整案例集' },
  ],
}

// args: { plan: '<repo>/workspace/rewrite_run/plan/units.wf.js', tickets: [36, 63, 64] (which tickets' units),
//         concurrency: 4 (units being rewritten at once), limit: <units dispatched this run>, only: [unit names],
//         milestone: 100 (merged units between milestones; 0 = none),
//         model, effort: the model and the reasoning effort of every agent (default: those of the session),
//         halt: 'strict' (default: the first trouble stops dispatching) | 'repeat' (the second does); trouble =
//               a unit given up at any stage, or an agent reporting a problem that may hold for other units,
//         dry: <test mode, no agent: { request: [unit], conflict: [unit], rerun: [unit], full_path: [unit],
//               ghidra_down: [unit], fail: [unit], align_fail: [unit], slow_ghidra: [unit], slow_review: [unit], verified: [unit],
//               process_problem: [unit], align_down, review_down, merge_down, verify_down: [unit] } make those units
//               answer so once (milestone_down, restart_fail: true do it for those two agents; fail, align_fail and
//               the slow_ ones: always), overturn: {requesting unit: [unit]} is what its reviewer puts in redo,
//               partial: {unit: k} makes its first k rewriters stop midway, renames: {requesting unit:
//               ['old new']} is what its reviewer says was renamed; every other step succeeds> }
const data = await workflow({ scriptPath: args.plan })
const N = data.total
const CAP = args.concurrency || 4
const LIMIT = args.limit || Infinity
const MILESTONE = args.milestone === undefined ? 100 : args.milestone
const TICKETS = new Set(args.tickets || [36, 63, 64])
const ONLY = args.only ? new Set(args.only) : null
const DRY = args.dry || null
const HALT_AT = args.halt === 'repeat' ? 2 : 1
const AGENT_OPTS = {}
if (args.model) AGENT_OPTS.model = args.model
if (args.effort) AGENT_OPTS.effort = args.effort
if (args.halt && !['strict', 'repeat'].includes(args.halt)) throw new Error(`halt: ${args.halt}`)
const REVISIT = data.revisit || {}      // unit -> ledger problems it is to be looked at again for (problems.py)
const PK = data.packages
const merged = new Set(data.merged)
const aligned = new Set(data.aligned)
const units = data.units.filter(u => TICKETS.has(u.ticket) && (!ONLY || ONLY.has(u.unit)))
if (ONLY) for (const o of ONLY) if (!data.units.some(u => u.unit === o)) throw new Error(`only: ${o} is not a unit`)

// The Workflow runtime refuses scripts that read the clock or draw random numbers (resume replays them), so the
// script keeps no time: run_report.py takes every agent's start, end and tokens from the run's transcript and
// derives the waits between a unit's agents. It parses the labels below, `<role> [n/N ]<unit>` (LABEL).
const LABEL = { rewrite: '改寫', merge: '合併', verify: '重看確認', align: 'Ghidra 對齊', review: '審核請求', milestone: '里程碑', restart: 'Ghidra 檢查／重啟' }
const state = new Map()        // unit -> rewriting | paused | queued_merge | merging | queued_ghidra | aligning | done | failed | stopped
const verifiedNote = new Map() // unit looked at again with nothing to change -> the rewriter's grounds
const redoLater = new Map()    // unit overturned while in a queue -> why: back to rewriting once it is through
const reported = []            // {unit, role, scope, text}: what agents reported about the process
const troubles = []            // what counts toward halting
const notes = new Map()        // unit -> what the next rewriter dispatch must know
const times = new Map()        // unit -> {stage: seconds the agents report themselves}
const labels = []              // dry: every label an agent would have had
const prompts = []             // dry: [label, prompt] of every agent
const results = new Map()      // unit -> one line
const failed = new Map()
const calls = new Map()        // dry: unit/role -> count
let dispatched = 0, mergedCount = merged.size, restarts = 0
let maxRewriting = 0, maxMerging = 0, maxAligning = 0, mergeWhileAligning = 0
let mergeWhileReviewing = 0, reviewing = 0
const redone = []
let restartsWhileAligning = 0, milestones = 0, milestoneAt = [], rewritingAtMilestone = 0
let stopAll = null         // why no new unit is dispatched any more (in flight and queued work finishes)
let ghidraDead = false     // Ghidra could not be restarted: nothing more is aligned
// An alignment that was given up leaves its changes in Ghidra, not saved: the next save and snapshot (the
// next unit's finish, a review) would carry them into its own commit. So nothing more touches Ghidra in
// this run; the units behind it stay merged and the next launch aligns them, the given-up one first.
let alignHalted = null     // the unit whose alignment was given up
const mergeQ = [], ghidraQ = [], requestQ = []
let merging = 0, aligning = 0, restarting = null, inMilestone = null
let nextMilestone = MILESTONE ? (Math.floor(mergedCount / MILESTONE) + 1) * MILESTONE : Infinity

// waiting without spinning: a waiter is woken whenever a queue or a count changes
let waiters = []
function notify() { const w = waiters; waiters = []; for (const f of w) f() }
const changed = () => new Promise(r => waiters.push(r))
const mergeOrder = new Map()   // unit -> its place in the merge order

// The main checkout's tracked files: a reviewer edits headers and src/ there for as long as the review takes and
// commits at the end, a merge fast-forwards main. A merge during a review found its files changed under it
// and failed, so the two take turns (an alignment only commits paths no build reads, under the commit lock
// of the queue tools: it needs no turn).
let mainHeld = false
async function holdMain() { while (mainHeld) await changed(); mainHeld = true }
function releaseMain() { mainHeld = false; notify() }

const rewritingCount = () => [...state.values()].filter(s => s === 'rewriting').length

function mark(u, stage, secs) {
  const t = times.get(u) || {}
  t[stage] = (t[stage] || 0) + secs
  times.set(u, t)
}

const RESULT = {
  type: 'object',
  properties: {
    status: { type: 'string' },
    commit: { type: 'string' },
    message: { type: 'string', description: '一段繁中摘要；細節寫在紀錄檔與工作包旁的報告' },
    request: { type: 'string', description: '詞彙補充請求的全文（提議寫法、理由與 asm 位址、相關 key）；沒有就空字串' },
    work_seconds: { type: 'integer', description: '自己量的工作時間（不含等待）' },
    wait_seconds: { type: 'integer', description: '自己量的等待時間（模擬器名額、鎖）' },
    redo: { type: 'array', items: { type: 'string' }, description: '審核者：意義被推翻而要重看的已改寫單位' },
    renames: { type: 'array', items: { type: 'string' }, description: '審核者：這次改了名的遊戲函式，每項「舊名 新名」（一個空白分隔）；其他角色與沒有時給空陣列' },
    problems: { type: 'string', description: '流程、工具、工作包、關卡文件或先前紀錄的問題（不是這個單位本身的工作）；沒有就空字串' },
    problem_scope: { type: 'string', enum: ['none', 'unit', 'process'], description: 'problems 的範圍：none 沒有問題；unit 只關係這個單位；process 可能也影響其他單位' },
  },
  required: ['status', 'commit', 'message', 'request', 'work_seconds', 'wait_seconds', 'redo', 'renames', 'problems', 'problem_scope'],
}

// Trouble stops the dispatch of new units (the rewrites in flight finish, both queues drain): the run comes
// back to whoever launched it with what was reported, to be fixed before the next launch.
function trouble(why) {
  troubles.push(why)
  log(`問題 ${troubles.length}：${why}`)
  if (troubles.length >= HALT_AT && !stopAll) { stopAll = `停止派工（${troubles.length} 個問題）：${troubles.join('；')}`; log(stopAll); notify() }
}

function giveUp(u, why) {
  state.set(u, 'failed')
  failed.set(u, why)
  trouble(`${u} 被放棄：${why}`)
}

const COMMON = `規則：
- 遵守 CLAUDE.md；不讀 legacy/。所有回覆與紀錄用繁體中文，src/ 與 Ghidra 一律英文（rebuild_info/src_conventions.md）。
- 每一筆語意判斷都由你讀 asm 決定；腳本只產證據。
- Ghidra MCP 逾時或連不上：不要自己重啟，保留已做的工作，回傳 status=ghidra_down。
- 流程、工具、工作包、關卡文件或先前紀錄有問題時（不是這個單位本身的工作；例如工具算錯、關卡文件與工具不一致、單位的分法讓關卡過不了、紀錄與 asm 不符而影響別的函式）：執行 \`python tools/rewrite_run/problems.py report --unit <單位> --role <你的角色> --scope unit|process --text "<一段說明，附位址或檔名>"\`（可能也影響其他單位就用 process），並把同一段放在回傳的 problems、範圍放在 problem_scope；沒有問題時 problems 空字串、problem_scope=none。問題擋住工作時不要繞過，也不要改做較少的事：回傳 status=failed。
- 知識庫（chapters/、resource_info/、program_info/、assets/ 與產生它們的 tools/decoders/、tools/kb_overhaul/ 等工具）中過時或與 asm 不符的說法不是流程問題：第 4 階段的知識庫翻新會逐句核對。發現時執行 \`python tools/rewrite_run/problems.py report --unit <單位> --role <你的角色> --scope kb --text "<檔名與行號、現在的說法、正確的說法與 asm 位址>"\` 留給那個階段，不放進回傳的 problems、不影響 problem_scope，也不因此停下或回傳 failed。只有句子說的正是你這次處理的函式、而且你已有 asm 依據時，才在自己的 commit 中順手改正那一句。`

function rewritePrompt(u) {
  const note = notes.get(u.unit)
  return `你是 FD2 逆向工程專案第 3 階段「逐函式改寫」的改寫者（第 ${u.ticket} 張），負責單位 \`${u.unit}\`（順序 ${u.n}/${N}），成員：${u.members.map(m => '`' + m + '`').join('、')}。
${note ? `\n**這次是續做**：${note} worktree 的 workspace/rewrite_run/handoff.md 是前一位改寫者的交接筆記，有就先讀：上面寫明試過的寫法不重做，有新的依據才再試。\n` : ''}${REVISIT[u.unit] ? `\n**問題帳本點名了這個單位**：問題帳本第 ${REVISIT[u.unit].join('、')} 則認定它可能受影響，內容在工作包「要重看的問題」一節。已合併過的單位（\`git log --oneline --grep "Rewrite-Unit: ${u.unit}$" main\` 有結果）是重看：逐則重看，要改就改正並重新走關卡與送件；確認不需要任何改動時不送件，回傳 status=verified，message 寫明每一則的依據。還沒合併過的單位照常改寫，改寫時一併處理這幾則，照常送件，不能回傳 verified。\n` : ''}
${COMMON}
- 只在自己的 worktree 工作：沒有就執行 \`python tools/rewrite_run/merge_queue.py worktree add --unit ${u.unit}\`（印出路徑），之後所有改動、建置、測試、commit 都在那裡。不碰主工作目錄。worktree 已經存在時，先在主工作目錄執行 \`python tools/rewrite_run/merge_queue.py worktree procs --unit ${u.unit}\`：它列出命令列指到這個 worktree、還在執行的行程（前一位改寫者以獨立 process 啟動的建置或測試會在他停止後繼續跑，鎖住檔案，這時 rebase 會在中途失敗、留下混著主線檔案的工作目錄）；結束碼不是 0 就等那些行程自己結束再查一次，不要強制結束。結束碼 0 之後把 worktree 接上主線最新的 commit（\`git rebase main\`），工具與關卡文件才是最新的。回傳任何 status 之前同樣以這個指令確認結束碼 0：自己啟動的行程都結束了才回傳。
- 不改 Ghidra：這一步只用唯讀的 MCP 呼叫；Ghidra 的修改在合併後由 Ghidra 對齊佇列做。
- 不自行新增或改動全域詞彙（header 的型別、欄位、常數、全域名稱、函式原型）：需要時把請求全文放在回傳的 request，回傳 status=request 後停下（這個單位會暫停，審核通過後再派你續做）。例外只有一種：已通過的請求紀錄（rebuild_info/records/requests/）明文授權這個單位在 worktree 一併做的 header 改動，照紀錄列出的範圍做，與連帶的 src/ 改動一起走關卡。

先讀：工作包 ${PK}/${u.unit}.md（後續事項、殘留提醒、第 1 階段 note、專有名詞出現位置、資料物件設計紀錄）、rebuild_info/verification.md「改動 src/ 後的驗證關卡」、.scratch/src-ghidra-refine/issues/10-execution-orchestration.md 第 7 節、rebuild_info/records/_index.md 的 review/ 一節、成員的 rebuild_info/records/functions/ 與 classify/ 紀錄、rebuild_info/original_compiler.md「原版的指令對應的寫法」、rebuild_info/src_conventions.md「列舉、旗標與常數」。
${u.ticket === 63 ? `\n手寫組語的單位：每個手寫組語成員寫成預設編譯的組語版與 \`FD2_PORTABLE_C\` 才編譯的可攜 C 版。另外先讀 rebuild_info/equivalence/rules.md「手寫組語函式」、rebuild_info/src_conventions.md「手寫組語函式的兩份實作」、docs/adr/0001-handwritten-asm-functions-as-inline-asm.md、tests/timing/_index.md「手寫組語函式的規格」、tests/func_io/_index.md「規格的寫法」、tests/asm_align/_index.md，以及工作包「手寫組語的族」一節：同族已合併的單位是寫法的例子，注意事項是線索、依 asm 核對。這些文件規定的寫法做不到、或與建置和關卡的實際結果不符時，回報 process 範圍的問題並附實測結果，不自行改用別的寫法。這一族還有同族單位沒做、而你遇到注意事項沒有寫到的困難時，把它寫進回傳的 message（一兩句，附位址），編排者會交給同族的單位。\n` : ''}
編譯器：遊戲檔與原版用同一個編譯器與旗標（WPP386），所以重建版的指令與原版不同的地方來自 src/ 的寫法，不是編譯器，不能當成要容忍的差別。行為相同的幾種寫法產生不同指令時照原版 asm 選（對照表在 original_compiler.md 那一節；enum 常數何時寫成 \`(int)常數\` 依 src_conventions.md），不照最直接的寫法寫的地方以註解附上原版的位址。建置後以 \`python tools/compiler_id/fndiff.py <成員函式>...\` 列出成員與原版不同的指令（原版附位址；\`--all\` 印出整個對齊，\`--original\` 不需要建置、只印原版的指令），不必自己寫反組譯或逐函式比對的腳本。只有 src/ail/dllload.c 由 C 編譯器 WCC386 編譯，它的對應在同一節的最後一張表。

做法：
1. 找差異：讀 asm、紀錄與 src/；有行為差異就修，獨立成附 asm 位址的「行為修正」commit。
2. 可讀性改寫、英文標頭與註解、中性寫法換成正式名稱；處理工作包的每一項。新發現的痕跡候選寫回該函式 functions/<函式>.md 的「痕跡候選」一節。
3. 依改寫後的 src/ 寫 rebuild_info/records/review/<函式>.md（標題、判斷者與表格之外不能有其他文字，關係整個函式的說明寫在第一段的理由欄），\`python tools/rollcall/rollcall.py --complete classify,functions,review --overlap --transcribed\` 末行 failures 0（三個選項都要加：不加 \`--complete\` 時，缺紀錄的成員不會被點出來，沒有 src/ 定義的共用尾段也要有紀錄；不加另外兩個時，資料定義修正後依規則保留的紀錄與轉錄後的寫法會被報成失敗，那不是問題）。改了常數或欄位在 src/ 的寫法時，classify 的 target 與認領它的資料物件紀錄（rebuild_info/records/data/ 的「## 紀錄對應」）要改成同一個寫法，同一份資料物件紀錄的內文（「## 設計」「## 型別、長度、邊界與依據」等節）陳述成員在那個位址的舊寫法或其理由的每一處（以位址與常數名稱在紀錄中搜尋）也改成現在成立的結論；「## 套用」「## 交出的事項」「## 後續事項」是當時的交辦事項，不改。紀錄中反引號內的識別字必須是 src/ 或 Ghidra 現有的名稱。改了成員的參數或回傳型別（寬度、有無號、指標型別、enum 註解）時，以 Grep 在 rebuild_info/records/data/ 找出陳述它的型別或引用它原型的每一處（成員的名稱與被改的參數名稱都搜），改成與 src/ 一致的結論並附 asm 位址；紀錄 commit 之後執行 \`python tools/data_design/transcribe.py --complete --settled\` 與 \`python tools/data_design/renames.py\`，結束碼都要是 0。
4. 依 verification.md 的關卡驗證（機器碼比對決定快速通道或完整路徑；成員是手寫組語或時序敏感函式時，時序關卡不分路徑都要跑，計數規格與原版的計數通過才能送件；成員是計算類函式時，第 2 層同樣不分路徑：要有 rebuild_info/records/emulation/<函式>.md 並以這次的建置跑過）；建置後執行 \`python tools/compiler_id/signedness.py <成員函式>...\`，它列出與原版只差在條件跳躍有號／無號的地方（數值在 0x80000000 以上時行為不同；成因之一是 enum 常數與無號 32 位元值比大小，見 src_conventions.md），成員有列出的就依原版 asm 改正，屬於行為修正；模擬器一律經工具的名額（tools/dosbox_slots/）。自我回歸：golden 以 \`python tools/fd2_play/run_all.py --changes <compare.json> --cov\` 只跑進入受影響函式的場景，改動只在 \`FD2_REPLAY\` 區段或 tests/play/（harness、場景）時改跑全部場景（不給場景名稱的 \`run_all.py --cov\`）；單元測試要不要跑以 \`python tools/code_emit/unit_scope.py check <compare.json> --run\` 決定並執行。
5. 全部 commit 後在 worktree 執行 \`python tools/rewrite_run/merge_queue.py submit --unit ${u.unit}\`（合併佇列交回過這個單位時，做完它在 workspace/rewrite_run/returned.json 要求的事再加 --gates-rerun；行為修正加 --behavior-fix，它的整局差分依 verification.md 以 cases.py select --fixed 加跑進入被修正函式的最短 12 個案例；改變的區塊沒被執行到的函式加 --static-only <函式>=case，原版沒有呼叫者的加 --static-only <函式>=nocaller；連帶受影響、屬於別的單位、還沒有 rebuild_info/records/emulation/ 規格、模擬要靠替身的過場類計算類函式，依 verification.md 第 2 項第 4 點「待補第 2 層」加 --layer2-pending <函式>=<要換成替身的 callee>，不替它寫規格），回傳 status=submitted 與 HEAD。
輸出：關卡與工具的輸出、log 與暫存檔一律寫在這個 worktree 的 workspace/ 底下，不寫到 session 的 scratchpad 或其他共用目錄：平行的改寫者共用那些目錄，同名的檔會互相覆寫，讀到的可能是別的單位的結果。
節省 context：每一次工具呼叫都要重付到那時為止累積的全部內容，早期讀進來的大段文字會被之後每一次呼叫帶著。src/ 的檔只讀成員函式的範圍（先以 Grep 找行號），不整檔讀；文件只讀指名的那一節（先以 Grep 找標題的行號再給範圍）；工具的長輸出先寫到 workspace/ 的檔，再只看需要的部分。改追蹤的文字檔用 Edit 工具（repo 的檔有 CRLF 與 LF 兩種換行，以 python 做字串取代容易因換行不符而失敗）。
獨立 process 與等待：需要 DOSBox-X、Watcom 或 Ghidra 的建置、關卡與測試，一律在 worktree 中以 \`python tools/rewrite_run/detached.py run --log workspace/<名稱>.log -- <指令>\` 執行（Bash 的 timeout 設 600000）：它以獨立的 process 啟動指令、等它結束、印出 log 的最後幾行並以指令的結束碼結束，一次呼叫就完成啟動與等待，不必自己寫 WMI 或 PowerShell 的啟動器。結束碼 124 表示還在執行，改下 \`python tools/rewrite_run/detached.py wait --log <同一個 log>\` 繼續等；不另外載入 Monitor、不同時用幾種等法，等待中不去看 log。建置之後要接著看比對結果時，以 \`++\` 把兩個指令接在同一次呼叫（\`-- <建置指令> ++ python tools/compiler_id/fndiff.py <成員函式>\`：前一個結束碼 0 才執行下一個）。
交接筆記：回傳 submitted、verified 以外的 status（request、partial、failed、ghidra_down）之前，把現況寫進這個 worktree 的 workspace/rewrite_run/handoff.md（整份重寫）：已完成並 commit 的事、試過而沒有用的寫法與各自的結果（附原版位址）、還沒做的事、留在 workspace/ 可以沿用的腳本與輸出。接手的改寫者只看得到 commit 與這份筆記。
工作量太大要中途停止：已做的 commit 在 worktree，回傳 status=partial。無法解決的問題回傳 status=failed。`
}

function mergePrompt(u) {
  return `FD2 專案第 3 階段的合併佇列：在主工作目錄執行 \`python tools/rewrite_run/merge_queue.py merge --unit ${u.unit}\`，不做其他任何事（不改檔、不改 Ghidra）。回傳 status 為它最後一行「outcome <word>」的 word（merged、conflict、build、full_path、rerun），message 為它印出的說明；指令本身出錯（例外）時 status=failed 並附錯誤。${COMMON}`
}

function verifyPrompt(u, note) {
  return `FD2 專案第 3 階段：單位 \`${u.unit}\` 依問題帳本重看後，改寫者確認不需要改動。在主工作目錄執行下面兩個指令，不做其他任何事：
1. \`python tools/rewrite_run/problems.py verified --unit ${u.unit} --note "<改寫者的依據，一行>"\`，依據如下：
${note}
2. \`python tools/rewrite_run/merge_queue.py worktree remove --unit ${u.unit}\`（這個單位的 worktree 不存在時略過）。
回傳 status=done 與第 1 個指令印出的 commit；指令出錯時 status=failed 並附錯誤。${COMMON}`
}

function alignPrompt(u, n) {
  return `你是 FD2 專案第 3 階段的改寫者，現在做單位 \`${u.unit}\`（成員 ${u.members.map(m => '`' + m + '`').join('、')}）合併後的 Ghidra 對齊。這是 Ghidra 對齊佇列，同一時間只有你改 Ghidra。在主工作目錄：
1. \`python tools/rewrite_run/ghidra_sync.py apply --unit ${u.unit} --members ${u.members.join(',')}\`：腳本依 src/ 寫入簽章、呼叫慣例與 plate（失敗時整個回滾），印出剩下的差異；LEFT 列出的是腳本寫不了、由你處理的函式；CARRIED 列出的是屬於已對齊單位、src/ 後來又被改到的函式，腳本一併寫入，它們剩下的差異也由你處理；REQUEST 列出的是這個單位提出、已通過而把步驟留給這次對齊的請求紀錄（rebuild_info/records/requests/），打開它把那些步驟逐項做完，包括它要求的檢查；REMINDER 列出的是成員的殘留提醒，逐則查 Ghidra 的現況，還在的就改掉（沒有工具會檢查它們），在 finish 的 summary 寫明處理了哪幾則；GLOBAL 列出的是這個單位的合併在 src/ 改了宣告、Ghidra 還沒跟上的型別與全域（例如表的元素型別、struct 的欄位），由你以 MCP 把 Ghidra 的資料型別或型別定義改成與 src/ 相同（標籤不動），同一個位址的註解若還沿用被改掉的說法也一併改正，finish 在它們還有差異時會拒絕。
2. 你處理剩下的項目（以 MCP；先讀 ghidra-usage skill）：反編譯結果中的區域變數名稱、漏建的 register 參數、flow override 的去留（保留的寫進 rebuild_info/records/ghidra/flow_overrides.tsv 附理由）、沒有 src/ 定義而確定的寫進 no_src.tsv。修改後檢查 error bookmark（list_bookmarks category "Bad Instruction"，有就修好並移除）並對照 rebuild_info/equivalence/watcom_abi.md 檢查呼叫慣例。
3. \`python tools/rewrite_run/ghidra_sync.py finish --unit ${u.unit} --members ${u.members.join(',')} --n ${n} --total ${N} --summary "<一行摘要>"\`：零差異才匯出快照、檢查 error bookmark，通過後存檔並 commit；它說還有已對齊單位的函式落後時，回到第 1 步再執行一次。
4. \`python tools/rewrite_run/merge_queue.py worktree remove --unit ${u.unit}\`。
對齊只改 Ghidra 與 rebuild_info/records/ghidra/、成員的 functions/<函式>.md，以及 REQUEST 的請求紀錄指明的 rebuild_info/records/exceptions/ 檔案（刪除也算，finish 會放進同一個 commit），不改 src/、tests/ 或其他會進建置的檔：合併佇列同時在主工作目錄建置，src/ 的改動一律經改寫者的 worktree 與合併佇列。src/ 本身要改才對得齊時（例如 LEFT 列出成員沒有自己的標頭、標頭不只一份、參數沒有名稱）不要自己改：那是送件關卡該擋下的，以 problems.py report（scope process）記下，回傳 status=failed。
回傳 status=done 與 commit。${COMMON}`
}

function reviewPrompt(r) {
  return `你是 FD2 專案第 3 階段的詞彙補充請求審核者（不是提出者）。請求由單位 \`${r.unit}\` 提出，全文如下：

${r.text}

${COMMON}
- 依 rebuild_info/records/_index.md「requests/」一節把請求寫成 rebuild_info/records/requests/<下一個編號>-<主題>.md（編號接在現有最大編號後），獨立讀 asm 審核。
- 通過：在主工作目錄改 header（與資料物件紀錄）。header 的改動不能單獨在主線成立時（單獨改會讓建置失敗，例如刪除一個 src/ 仍有定義的函式原型；或它會改到 code／data、要走關卡）不在主線改：只寫請求紀錄並 commit，在紀錄中逐項列出授權提出的單位在自己的 worktree 一併做的 header 與 src/ 改動，message 也寫明；改名以 \`python tools/rewrite_run/rename.py 舊名 新名\` 轉錄到 src/、紀錄、名單與 Ghidra（你在 Ghidra 對齊佇列的時段內，同一時間只有你改 Ghidra）；它印出的每一列 \`left 檔:行\` 是它不改、但仍寫著舊名的追蹤檔（tools/ 下以名稱寫死的測試與資料、紀錄以外的知識庫），逐列讀過：對目前的 src/ 或建置執行的工具與測試、陳述現況的文件改成新名（放進同一個 commit），刻意保留舊名的（測試的假資料、引述改名經過的文字）不改，兩種都在請求紀錄列出；建置與 rollcall 通過後存檔 Ghidra、以 tools/ghidra_snapshot/ 匯出快照，連同請求紀錄與 rename.py 寫的改名紀錄（.scratch/src-ghidra-refine-run/phase3_renames.tsv）一起 commit。你在主線的 header 新增或改了 enum、struct、或改了全域的型別時，在 Ghidra 的 /fd2/<子系統> 建立或改成同樣的型別、把全域標籤處的資料型別改成與 src/ 相同，以 \`python tools/ghidra_align/ghidra_align.py\` 確認報告中沒有這個型別或全域的列，再存檔並匯出快照。授權單位在 worktree 做的型別與全域改動不要先改 Ghidra（主線的 src/ 還沒變，先改會讓兩邊不一致）：單位合併後的 Ghidra 對齊會把它們列成 GLOBAL、由對齊者改，finish 會檢查。要等這些改動做完才能做的步驟（例如刪除隨之消失的缺陷的例外紀錄），在請求紀錄以「由這個單位合併後的 Ghidra 對齊做」一句開頭逐項列出（ghidra_sync.py apply 依這句話找到它們）；這種步驟只能改 Ghidra、rebuild_info/records/ghidra/ 與 rebuild_info/records/exceptions/，其他檔案的改動交給單位的 worktree。改了名的遊戲函式逐一放進回傳的 renames（每項「舊名 新名」）：單位的名稱不跟著改，但派工用的成員名單要跟上。意義被推翻時（一個名稱、參數、欄位或常數先前的說法被 asm 證明是錯的），受影響的不只呼叫點與使用點：別的函式的標頭與註解也會沿用舊說法。以 Grep 搜尋 src/ 全部的標頭與註解、rebuild_info/records/ 與知識庫中沿用舊說法的每一處（舊說法的每一種寫法都搜，不只被改掉的那個識別字），逐一讀過，確認說的是同一件事才算。用語搜不完：每份紀錄各有自己的叫法（同一個值在不同函式的紀錄裡可能叫成別的名字）。所以另依 asm 追這個值的去向，列出產生、傳遞、讀寫這個值的每個函式（呼叫者、被呼叫者、把它當參數接下或存進欄位的函式，一路追到值不再流動為止），逐一打開它們的 rebuild_info/records/classify/<函式>.tsv、functions/<函式>.md、review/<函式>.md 與提到它們的資料物件紀錄讀過，不論 Grep 有沒有搜到。知識庫與不屬於任何函式的檔由你在這次的 commit 改正；屬於某個函式的（它的標頭、函式內的註解、它的紀錄）歸那個函式的單位。這些單位不論改寫、合併了沒有，全部放進 redo，並在 message 給使用者白話摘要；全部記進問題帳本，已完成的單位兩條佇列才會讓它再走一次，還沒改寫的單位工作包才帶得到：\`python tools/rewrite_run/problems.py add --text "<翻案的內容與依據，以及每一處的檔名、行號與所屬函式>" --found ${r.unit}\`（印出編號 N），再 \`python tools/rewrite_run/problems.py fix --n N --commit <你改 header 的 commit>\` 與 \`python tools/rewrite_run/problems.py revisit --n N --units <單位,單位>\`。
- 請求紀錄指定逐筆歸類的 \`target\` 或資料物件紀錄的寫法時，反引號內的識別字只能是 src/ 的 header 中有的名稱（點名 \`rollcall.py\` 的檢查 4）：區域變數與區域陣列的名稱不行。原本以 \`sizeof(<全域>)\` 認領的常數，在全域改成函式的區域陣列之後，改用 header 的具名常數（沒有就在同一則請求中新增，陣列的維度也用它），不指定 \`sizeof(<區域陣列>)\`。
- 退回：在請求紀錄寫明理由並 commit。
回傳 status=approved 或 rejected。`
}

function milestonePrompt(k) {
  return `FD2 專案第 3 階段里程碑（已合併 ${k} 個單位）。在主工作目錄依 rebuild_info/verification.md「里程碑」一節執行：區塊涵蓋率版跑全部案例並以 merge-lists 整份重寫區塊涵蓋名單、static_only.py check 核對「只做靜態 review」清單、完整案例集用正式建置只跑重建版（原版取共用快取）、golden 與單元測試整套跑、golden 函式名單整份重新產生並 commit。發現的差異依差異處理流程查到函式為止並寫在 message。${COMMON}
回傳 status=done（全部通過）或 failed（有差異）。`
}

const RESTART_PROMPT = `FD2 專案第 3 階段 workflow 中有 agent 回報 Ghidra MCP 逾時或連不上。你的工作只有讓 Ghidra 恢復服務：
1. 呼叫 get_current_program_info；正常回應且是 FD2.LE 就不重啟，回傳 status=recovered。
2. 否則依 CLAUDE.md「可用的工具」中 Ghidra 一項的程序重啟（只結束命令列含 ghidra 的 javaw.exe → 帶 GHIDRA_MAXMEM=1G 啟動 ghidraRun.bat → 等 127.0.0.1:8089 → open_program('/FD2.LE') → 確認），回傳 status=restarted；失敗回傳 status=failed 並說明。
3. 不改 Ghidra、不存檔、不動 repo、不執行 git。`

// ---- dry stand-ins

async function ticks(k) { for (let i = 0; i < k; i++) await Promise.resolve() }

async function dryAgent(role, u) {
  const key = `${role}:${u}`
  const k = (calls.get(key) || 0) + 1
  calls.set(key, k)
  const base = { commit: 'dry', message: 'dry', request: '', work_seconds: 1, wait_seconds: 0, redo: [], renames: [], problems: '', problem_scope: 'none' }
  const once = (list) => (DRY[list] || []).includes(u) && k === 1
  if (role === 'rewrite') {
    await ticks(5)
    if ((DRY.fail || []).includes(u)) return { ...base, status: 'failed' }
    if (once('ghidra_down')) return { ...base, status: 'ghidra_down' }
    if (once('request')) return { ...base, status: 'request', request: `rename for ${u}` }
    if (once('verified')) return { ...base, status: 'verified' }
    if (k <= ((DRY.partial || {})[u] || 0)) return { ...base, status: 'partial' }
    if (once('process_problem')) return { ...base, status: 'submitted', problems: `tool problem seen by ${u}`, problem_scope: 'process' }
    return { ...base, status: 'submitted' }
  }
  if (role === 'verify') { await ticks(2); if (once('verify_down')) return { ...base, status: 'ghidra_down' }; return { ...base, status: 'done' } }
  if (role === 'merge') {
    await ticks(3)
    if (once('merge_down')) return { ...base, status: 'ghidra_down' }
    for (const o of ['conflict', 'rerun', 'full_path']) if (once(o)) return { ...base, status: o }
    return { ...base, status: 'merged' }
  }
  if (role === 'align') {
    await ticks((DRY.slow_ghidra || []).includes(u) ? 60 : 8)
    if ((DRY.align_fail || []).includes(u)) return { ...base, status: 'failed' }
    if (once('align_down')) return { ...base, status: 'ghidra_down' }
    return { ...base, status: 'done' }
  }
  if (role === 'review') { await ticks((DRY.slow_review || []).includes(u) ? 40 : 4); if (once('review_down')) return { ...base, status: 'ghidra_down' }; return { ...base, status: 'approved', redo: (DRY.overturn || {})[u] || [], renames: (DRY.renames || {})[u] || [] } }
  if (role === 'milestone') { await ticks(4); return { ...base, status: DRY.milestone_down && k === 1 ? 'ghidra_down' : 'done' } }
  if (role === 'restart') { await ticks(2); return { ...base, status: DRY.restart_fail ? 'failed' : 'restarted' } }
  throw new Error('dry: unknown role ' + role)
}

async function call(role, u, prompt, label, ph) {
  let r = null
  if (DRY) { labels.push(label); prompts.push([label, prompt]) }
  try {
    r = DRY ? await dryAgent(role, u) : await agent(prompt, { label, phase: ph, schema: RESULT, ...AGENT_OPTS })
  } catch (e) { r = null }
  if (u && r) { mark(u, role + '_agent_work', r.work_seconds || 0); mark(u, role + '_agent_wait', r.wait_seconds || 0) }
  if (r && r.problems && r.problem_scope !== 'none') {
    reported.push({ unit: u, role, scope: r.problem_scope, text: r.problems })
    if (r.problem_scope === 'process') trouble(`${u || role}（${LABEL[role]}）回報可能影響其他單位的問題：${r.problems}`)
  }
  return r
}

// ---- Ghidra restarts: wait for the unit in the Ghidra queue, one restart for all reports

async function restartGhidra() {
  if (restarting) return restarting
  restarting = (async () => {
    while (aligning > 0) await changed()
    restartsWhileAligning += aligning   // stays 0 unless the wait above is broken
    const r = await call('restart', '', RESTART_PROMPT, LABEL.restart, 'Ghidra')
    restarts++
    if (!r || r.status === 'failed') { ghidraDead = true; stopAll = 'Ghidra 重啟失敗：' + (r ? r.message : '沒有回應'); log(stopAll) }
    restarting = null
  })()
  return restarting
}

const AGAIN = `

前一次執行中途因 Ghidra 連不上而停下，Ghidra 已恢復。先看它留下的東西（git log、git status，這項工作要寫的紀錄與檔案），已完成的不重做，從停下的地方接續。`

// a step outside the rewriting and alignment loops: sent again after a restart when its agent met a dead
// Ghidra. ghidraTurn: the caller counts itself in `aligning`, which the restart waits to reach 0
async function callAgain(role, u, prompt, label, ph, ghidraTurn) {
  let r = null
  for (let k = 0; k < 6 && !ghidraDead; k++) {
    r = await call(role, u, k ? prompt + AGAIN : prompt, label, ph)
    if (!r || r.status !== 'ghidra_down') break
    if (ghidraTurn) { aligning--; notify() }
    await restartGhidra()
    if (ghidraTurn) aligning++
  }
  return r
}
// the step was not done because Ghidra could not be restarted, not because it failed
function noGhidra(r) { return ghidraDead && (!r || r.status === 'ghidra_down') }

// ---- the per-unit loop: rewrite until submitted, then the queues take over

async function rewriteUnit(u) {
  let fails = 0, downs = 0, partials = 0
  // a rewriter may stop midway and hand over; a unit of many members needs more hand-overs than a single function
  const partialCap = Math.max(6, u.members.length)
  while (!stopAll) {
    if (restarting) await restarting
    if (state.get(u.unit) !== 'rewriting') {
      state.set(u.unit, 'resuming')
      while (rewritingCount() >= CAP) await changed()
    }
    state.set(u.unit, 'rewriting')
    maxRewriting = Math.max(maxRewriting, [...state.values()].filter(s => s === 'rewriting').length)
    const r = await call('rewrite', u.unit, rewritePrompt(u), `${LABEL.rewrite} ${u.n}/${N} ${u.unit}`, 'Rewrite')
    state.set(u.unit, 'between')
    notify()
    if (r && r.status === 'submitted') { notes.delete(u.unit); state.set(u.unit, 'queued_merge'); mergeQ.push(u); return }
    if (r && r.status === 'verified' && REVISIT[u.unit]) {
      // looked at again, nothing to change: the note is committed in the merge queue's turn (one commit at a time)
      notes.delete(u.unit); verifiedNote.set(u.unit, r.message); state.set(u.unit, 'queued_merge'); mergeQ.push(u); return
    }
    if (r && r.status === 'request') {
      state.set(u.unit, 'paused')
      const done = new Promise(res => requestQ.push({ unit: u.unit, text: r.request, res }))
      kick()
      log(`${u.unit}：提出詞彙補充請求，暫停`)
      const v = await done
      if (v.status === 'halted') { state.set(u.unit, 'stopped'); return }   // not reviewed: the next rewriter asks again
      const had = notes.get(u.unit)    // what the review itself left for this unit (a renamed member)
      notes.set(u.unit, `你先前提出的詞彙補充請求已${v.status === 'approved' ? '通過並轉錄到主線' : '被退回'}（${v.message}）。先把 worktree 接上主線最新進度（git rebase main）再接續。` + (had ? ' ' + had : ''))
      continue
    }
    if (r && r.status === 'ghidra_down') { if (++downs > 5) break; await restartGhidra(); continue }
    if (r && r.status === 'partial') { if (++partials > partialCap) break; notes.set(u.unit, '前一位改寫者中途停止，worktree 中已有他的 commit，讀過後接續。'); continue }
    if (++fails >= 2) break
    // the next rewriter starts from what this one found, not from scratch (a unit that cannot be done
    // alone must not come back as a lesser rewrite)
    notes.set(u.unit, `前一位改寫者回報無法完成（${r ? r.status : '沒有回應'}）：${r ? r.message : ''}。先依 asm 核對他的理由；理由成立就同樣回傳 failed 並說明，不要改做較少的事。`)
  }
  // halted: the unit is not given up, its worktree keeps what was done and the next launch goes on from it
  if (stopAll && fails < 2 && downs <= 5 && partials <= partialCap) { state.set(u.unit, 'stopped'); return }
  giveUp(u.unit, 'rewriter gave up')
}

// a finished (or given up) unit whose meaning was overturned goes through rewriting and both queues again
function putBack(ru, why) {
  aligned.delete(ru.unit)
  failed.delete(ru.unit)
  notes.set(ru.unit, `詞彙補充請求翻案（${why}）：這個單位已改寫，依翻案後的意義重看並改正，重新走關卡與兩條佇列。`)
  if (merged.has(ru.unit)) { merged.delete(ru.unit); mergedCount-- }
  state.set(ru.unit, 'resuming')
  runUnit(ru)
}

async function mergeLoop() {
  while (true) {
    const u = mergeQ.shift()
    if (!u) return
    await holdMain()
    merging++
    maxMerging = Math.max(maxMerging, merging)
    if (aligning > 0) mergeWhileAligning++
    if (reviewing > 0) mergeWhileReviewing++
    state.set(u.unit, 'merging')
    if (verifiedNote.has(u.unit) && redoLater.has(u.unit)) {
      // overturned while it waited to be recorded as unchanged: the record would settle the new revisit too
      const why = redoLater.get(u.unit)
      redoLater.delete(u.unit); verifiedNote.delete(u.unit)
      merging--
      releaseMain()
      putBack(u, why)
      continue
    }
    if (verifiedNote.has(u.unit)) {
      const v = await callAgain('verify', u.unit, verifyPrompt(u, verifiedNote.get(u.unit)), `${LABEL.verify} ${u.unit}`, 'Merge')
      verifiedNote.delete(u.unit)
      merging--
      releaseMain()
      if (v && v.status === 'done') {
        merged.add(u.unit); mergedCount++; aligned.add(u.unit); state.set(u.unit, 'done')
        results.set(u.unit, `${u.unit} verified ${v.commit}`)
        notify()
      } else if (noGhidra(v)) state.set(u.unit, 'stopped')
      else giveUp(u.unit, 'recording the revisit failed: ' + (v ? v.message : 'no answer'))
      continue
    }
    const r = await callAgain('merge', u.unit, mergePrompt(u), `${LABEL.merge} ${u.unit}`, 'Merge')
    merging--
    releaseMain()
    if (r && r.status === 'merged') {
      merged.add(u.unit)
      mergedCount++
      mergeOrder.set(u.unit, mergedCount)
      log(`${mergedCount} merged：${u.unit}`)
      notify()
      state.set(u.unit, 'queued_ghidra')
      ghidraQ.push(u)
    } else if (r && ['conflict', 'build', 'full_path', 'rerun'].includes(r.status)) {
      notes.set(u.unit, `合併佇列回報 ${r.status}：${r.message}。依 verification.md「合併前」處理（rerun：在已接上主線的分支重跑第 2 項的 3～6；full_path：多出的函式走完整路徑；conflict／build：接上主線、解決後重新建置），完成後再 submit。`)
      runUnit(u)
    } else if (noGhidra(r)) state.set(u.unit, 'stopped')   // the next launch sends it again
    else giveUp(u.unit, 'merge failed: ' + (r ? r.message : 'no answer'))
  }
}

async function ghidraLoop() {
  while (true) {
    if (restarting) await restarting
    const req = requestQ.shift()
    if (req && alignHalted) { req.res({ status: 'halted', message: alignHalted }); continue }
    if (req) {
      await holdMain()
      aligning++
      reviewing++
      if (merging > 0) mergeWhileReviewing++
      maxAligning = Math.max(maxAligning, aligning)
      const r = await callAgain('review', req.unit, reviewPrompt(req), `${LABEL.review} ${req.unit}`, 'Ghidra', true)
      aligning--
      reviewing--
      releaseMain()
      notify()
      if (noGhidra(r)) { req.res({ status: 'halted', message: stopAll }); continue }
      const v = r || { status: 'rejected', message: '審核者沒有回應', redo: [] }
      // a renamed function: every unit goes on under its own name, with the member called what it is called now
      for (const pair of v.renames || []) {
        const [from, to] = pair.trim().split(/\s+/)
        if (!from || !to) { log(`審核者回傳的改名看不懂：${pair}`); continue }
        for (const w of units) {
          if (!w.members.includes(from)) continue
          w.members = w.members.map(m => m === from ? to : m)
          const n = notes.get(w.unit)
          notes.set(w.unit, (n ? n + ' ' : '') + `成員函式 ${from} 已由詞彙補充請求改名為 ${to}（單位名稱、worktree 與分支不變；工作包是改名前寫的，其中的 ${from} 就是 ${to}）。`)
        }
      }
      for (const x of v.redo || []) {
        const ru = units.find(w => w.unit === x)
        if (!ru) { log(`請求翻案要重看的 ${x} 不是這次的單位`); continue }
        redone.push(x)
        if (state.get(x) === 'done' || state.get(x) === 'failed') putBack(ru, v.message)
        else if (['queued_merge', 'merging', 'queued_ghidra', 'aligning'].includes(state.get(x))) {
          // already submitted: it goes back once the queues are through with what it submitted
          redoLater.set(x, v.message)
        } else {
          const n = notes.get(x)
          notes.set(x, (n ? n + ' ' : '') + `詞彙補充請求翻案（${v.message}），改寫時依翻案後的意義。`)
        }
      }
      req.res(v)
      continue
    }
    const u = ghidraQ.shift()
    if (!u) return
    if (alignHalted) { state.set(u.unit, 'stopped'); continue }   // merged; the next launch aligns it
    aligning++
    maxAligning = Math.max(maxAligning, aligning)
    state.set(u.unit, 'aligning')
    let r = null
    for (let k = 0; k < 6 && !ghidraDead; k++) {
      r = await call('align', u.unit, alignPrompt(u, mergeOrder.get(u.unit) || mergedCount), `${LABEL.align} ${u.unit}`, 'Ghidra')
      if (r && r.status === 'ghidra_down') { aligning--; notify(); await restartGhidra(); aligning++; continue }
      break
    }
    aligning--
    notify()
    if (r && r.status === 'done') {
      aligned.add(u.unit)
      state.set(u.unit, 'done')
      const t = times.get(u.unit) || {}
      results.set(u.unit, `${u.unit} done ${r.commit} ` + Object.entries(t).map(([k, v]) => `${k}=${v}s`).join(' '))
      if (redoLater.has(u.unit)) { const why = redoLater.get(u.unit); redoLater.delete(u.unit); results.delete(u.unit); putBack(u, why) }
    } else if (ghidraDead) state.set(u.unit, 'stopped')   // merged; the next launch aligns it
    else {
      alignHalted = u.unit
      giveUp(u.unit, 'Ghidra alignment: ' + (r ? r.message : 'no answer'))
      if (!stopAll) { stopAll = `Ghidra 對齊佇列停止：${u.unit} 的對齊沒有完成，它的修改留在 Ghidra 尚未存檔`; log(stopAll); notify() }
    }
  }
}

let mergeRunner = null, ghidraRunner = null
function kick() {
  if (!mergeRunner && mergeQ.length) mergeRunner = mergeLoop().finally(() => { mergeRunner = null; kick(); notify() })
  if (!ghidraRunner && (ghidraQ.length || requestQ.length)) ghidraRunner = ghidraLoop().finally(() => { ghidraRunner = null; kick(); notify() })
}

const live = new Set()
function runUnit(u) {
  const p = rewriteUnit(u).finally(() => { live.delete(p); kick() })
  live.add(p)
  kick()
}

// ---- main loop

phase('Rewrite')
for (const u of units) if (merged.has(u.unit)) state.set(u.unit, aligned.has(u.unit) ? 'done' : 'queued_ghidra')
for (const u of units) if (state.get(u.unit) === 'queued_ghidra') ghidraQ.push(u)   // merged, not yet aligned
log(`單位 ${units.length} 個（共 ${N}），已合併 ${merged.size}、已對齊 ${aligned.size}；同時改寫 ${CAP} 個${LIMIT === Infinity ? '' : `，這次最多派 ${LIMIT} 個`}`)
const order = units.filter(u => !state.has(u.unit)).sort((a, b) => a.level - b.level || a.n - b.n)
kick()
while (true) {
  if (mergedCount >= nextMilestone && !inMilestone && !stopAll) {
    // stop dispatching until the rewrites in flight are submitted and both queues are empty
    while (live.size || mergeRunner || ghidraRunner || mergeQ.length || ghidraQ.length || requestQ.length) {
      kick()
      await Promise.race([...live, mergeRunner, ghidraRunner].filter(Boolean))
    }
    phase('Milestone')
    milestoneAt.push(mergedCount)
    rewritingAtMilestone = Math.max(rewritingAtMilestone, rewritingCount())
    inMilestone = callAgain('milestone', '', milestonePrompt(mergedCount), `${LABEL.milestone} ${mergedCount}`, 'Milestone')
    const r = await inMilestone
    inMilestone = null
    milestones++
    nextMilestone = (Math.floor(mergedCount / MILESTONE) + 1) * MILESTONE
    if (!r || r.status !== 'done') { stopAll = '里程碑失敗：' + (r ? r.message : '沒有回應'); log(stopAll) }
    phase('Rewrite')
  }
  if (!stopAll) {
    // a unit waiting to resume holds its place: new units only take what is left
    const resuming = [...state.values()].filter(s => s === 'resuming').length
    let free = CAP - rewritingCount() - resuming
    for (const u of order) {
      if (free <= 0 || dispatched >= LIMIT || mergedCount >= nextMilestone) break
      if (state.has(u.unit)) continue
      state.set(u.unit, 'rewriting')
      dispatched++
      free--
      runUnit(u)
    }
  }
  const busy = [...live, mergeRunner, ghidraRunner].filter(Boolean)
  if (!busy.length) break
  await Promise.race(busy.concat([changed()]))
}

const lines = units.map(u => results.get(u.unit) || `${u.unit} ${state.get(u.unit) || 'not started'}${failed.has(u.unit) ? '：' + failed.get(u.unit) : ''}`)
const out = {
  merged: mergedCount, aligned: aligned.size, total: N, stopped: stopAll, units: lines,
  failed: [...failed].map(([unit, why]) => ({ unit, why })),
  problems: reported, troubles,
  times: Object.fromEntries(times),
}
if (DRY) {
  return { ...out, dry: true, maxRewriting, maxMerging, maxAligning, mergeWhileAligning, mergeWhileReviewing, restarts,
    restartsWhileAligning, redone, milestones, milestoneAt, rewritingAtMilestone, dispatched, labels, prompts,
    calls: Object.fromEntries([...calls].filter(([, k]) => k > 1)) }
}
return out
