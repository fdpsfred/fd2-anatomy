export const meta = {
  name: 'data-object-design',
  description: '第 2 階段資料物件設計：每個單位一個設計者、另一個審核者，再由單一套用者改 src/ 與 Ghidra 並 commit',
  whenToUse: '先跑 tools/data_design/plan.py，再以 args {plan, concurrency} 啟動；續跑同樣先重跑 plan.py',
  phases: [
    { title: 'Design', detail: '每個單位一個設計者，寫 data/<單位>.md' },
    { title: 'Review', detail: '另一個 agent 審核，退回時交回設計者修改' },
    { title: 'Apply', detail: '同一時間只有一個套用者改 src/ 與 Ghidra、存檔、匯出快照、commit' },
    { title: 'Ghidra', detail: 'Ghidra 卡死時重啟（一次只有一個）' },
  ],
}

// args: { plan: '<repo>/workspace/data_design/plan/units.wf.js', concurrency: 6 (designers and reviewers
//         at once; the applier is always one), rounds: 3 (design-review rounds before giving up) }
const data = await workflow({ scriptPath: args.plan })
const N = data.total
const DIR = data.dir
const CAP = args.concurrency || 6
const ROUNDS = args.rounds || 3
const done = new Set(data.done)
const todo = data.units.filter(u => !done.has(u.unit))
const results = []
const failed = new Map()
let restartGen = 0
let restarting = null
let stopAll = null
let committed = done.size

const RULES = (u) => `## 共同規則

- 不讀 legacy/。workspace/ 只讀下面指名的檔案；自己的暫存檔只能放在 workspace/data_design/tmp/${u.unit}/（多個 agent 同時工作，共用檔名會互相覆寫）。
- 不要直接執行任何 git 指令：其他 agent 在同一個工作目錄工作，stash、checkout、reset、restore、add、commit 都會破壞他們的工作。
- 每一筆語意判斷（版面、欄位切法、名稱、型別與號性、值屬於哪個列舉、要不要具名、標籤去留、紀錄屬於哪個物件）都由你讀過 asm 證據後逐筆決定。不准寫腳本依樣式、名稱、欄位或位移批次產生或套用判斷；腳本只能做純格式工作（例如把你已逐列寫好的內容存成表格、檢查欄數）。
- 推論與確定的結論要分開寫：沒有 asm 證據的推論要明說是推論。
- Ghidra MCP 呼叫逾時、連不上，或 unit.py 因連不上 Ghidra 而失敗：不要自己重啟 Ghidra，已寫的檔案保留，立刻結束並回傳 status=ghidra_down。不熟的 Ghidra MCP function 先讀 ghidra-usage skill。`

const READ = (u) => `## 先讀

1. rebuild_info/records/_index.md：「共通規則」、「classify/<函式>.tsv」（類別定義與中性寫法）、「data/<資料物件>.md」（格式：判斷者、審核兩行、## Ghidra 標籤、## 紀錄對應）、「exceptions/」的「資料定義缺陷」。
2. rebuild_info/src_conventions.md（命名、struct 版面與斷言、enum 與旗標、巨集與常數、欄位選擇器、畫面位址、文字 ID、全域型別、header 組織與 Ghidra category）與 docs/adr/0002-enum-names-fixed-width-storage.md。專有名詞依 GLOSSARY.md 與 assets/proper_nouns.md。
3. 單位的證據（plan.py 產生，只是證據、不是結論）：${DIR}/${u.unit}/records.tsv（候選紀錄：key func class required target note basis why also；required=yes 的每一筆最後都要被某個資料物件認領；also 是同樣列出它的其他單位）、ghidra.tsv（單位範圍內的 Ghidra 標籤、沒有名稱的位址、沒有 fixup 支持的引用與資料定義缺陷）、fields.tsv（struct 才有：候選 target 中寫成「型別 +0x..」的位移彙整，只是閱讀輔助）、followups.tsv（第 1 階段判斷者留給本票的線索，每則都要讀 asm 核對後下結論）。
4. 資料證據：workspace/data_design/plan/facts/data_evidence/items.tsv 與 access.tsv（每個資料項目被哪些指令存取、從第幾 byte、讀寫幾 byte），欄位意義見 tools/data_evidence/_index.md。
5. src/ 現在的宣告與使用處（src/include/ 的子系統 header 與 .c，以識別字 grep），以及相關函式的 rebuild_info/records/functions/<函式>.md 與 classify/<函式>.tsv。`

function designPrompt(u, round, issues) {
  const redo = issues
    ? `\n\n**這是第 ${round + 1} 輪**：審核者退回了上一輪的設計，紀錄檔 rebuild_info/records/data/${u.unit}.md 已存在。逐項讀 asm 處理下列意見：同意就修改，不同意就在紀錄中寫明理由與 asm 依據。\n\n${issues.map((x, i) => `${i + 1}. ${x}`).join('\n')}`
    : ''
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的設計者（判斷者，定義見 GLOSSARY.md「判斷與紀錄」），負責單位 \`${u.unit}\`（${u.n}/${N}）。單位說明：${u.note || '（無）'}。種子：${u.seeds.join('、')}。候選紀錄 ${u.counts.records} 筆（必須處理 ${u.counts.required} 筆），Ghidra 項目 ${u.counts.ghidra} 個，後續事項 ${u.counts.followups} 則。${redo}

${RULES(u)}
- 設計階段不改 src/、不改 Ghidra（只用唯讀的 MCP 呼叫，例如 disassemble_function、decompile_function、get_xrefs_to、read_memory、inspect_memory_content、list_data_items、get_struct_layout、search_*；不得呼叫 rename_*、set_*、create_*、delete_*、apply_*、batch_*、add_*、modify_*、remove_*、save_*、run_script_inline、run_ghidra_script）。只寫 rebuild_info/records/data/${u.unit}.md，需要時再寫 rebuild_info/records/exceptions/data_${u.unit}.md（本單位資料定義缺陷的例外）。

${READ(u)}

## 要做的事

1. **設計**：依完整的候選紀錄與 asm 決定這個資料物件的 struct、陣列、列舉或常數：欄位切法（意義各異的 byte 區塊拆成具名欄位、藏在裡面的 16 位元欄位宣告成 uint16、同質記錄用記錄 struct 陣列）、名稱（小寫底線；常數大寫底線；專有名詞 ID 用類別前綴加對照表識別字；章節用 CH01–CH30）、儲存型別與號性（固定寬度整數，enum 只註明在註解）、全域的寬度與號性（uint32 全域逐一依 asm 決定）、指標全域依解參考的版面決定型別、唯讀表宣告成 const、header 與 Ghidra 的英文註解、Ghidra 型別放 /fd2/<header 檔名主幹>。欄位意義有爭議時（例如 runtime_char +0x3C／+0x4E），以全部引用的 asm 裁決並寫出依據；推翻既有說法的寫成「重大翻案」。
2. **後續事項**：followups.tsv 的每一則讀 asm 核對，在紀錄的「## 後續事項」一節逐則寫結論（編號：結論與 asm 位址）；與本物件無關的寫明應交給哪裡。
3. **Ghidra 標籤**：ghidra.tsv 的每個標籤、DAT_ 位址、ref: 引用各一列寫進「## Ghidra 標籤」表（處置與欄位規則見 records/_index.md）；資料定義缺陷要嘛在「## 套用」寫出修正資料定義的做法，要嘛在 exceptions/data_${u.unit}.md 寫附 asm 理由的例外。
4. **紀錄對應**：records.tsv 中 required=yes 的每一筆在「## 紀錄對應」表正好一列：屬於本物件就寫它在套用後的 src/ 寫法（不加反引號，例如 runtime_char 欄位寫 offsetof(runtime_char, hp_current) 或 runtime_char.hp_current、常數寫 CHAR_HANNO、決定保留字面就寫字面值，例如 0x13）；不屬於就寫 - 並在「說明」寫應屬哪個物件與理由。逐筆讀它的 target、note，有疑問就讀 asm。required=no 的候選只在本設計改了它 target 引用的名稱時才寫。不在候選中、但確實屬於本物件的紀錄（例如後續事項點名的 key）也要認領。
5. **套用清單**：「## 套用」一節逐項寫出套用者要做的 src/ 修改（header 宣告、斷言、註解、受影響的 .c 與 tests/ 的改名，每項寫清楚檔案與內容）與 Ghidra 修改（建立或修改的型別與 category、套用型別的位址與型別、改名或刪除的標籤、刪除的引用），寫到套用者不必再做任何判斷就能照做的程度。FD2.EXE 只能不變或只有名稱與未初始化全域換位的差異，會改到程式碼或資料的設計不要提。

## 紀錄檔

rebuild_info/records/data/${u.unit}.md：第一行 \`# ${u.unit}\`，第二行 \`判斷者：agent-design\`（不要寫審核兩行，審核者會加），接著依序是「## 設計」「## 型別、長度、邊界與依據」「## 後續事項」「## 套用」「## Ghidra 標籤」「## 紀錄對應」。內容用繁體中文，識別字照原文。每寫完一部分就存檔，並執行 \`python tools/data_design/unit.py check --unit ${u.unit} --stage design\`（約 1 分鐘）修正格式錯誤；完成時必須零失敗。工作量太大要中途停止時，保留已寫的內容並回傳 status=partial（下一輪會讀你的檔接續）。

## 回傳

status（done、partial、ghidra_down、failed）、message（一段繁中說明：做了什麼、值得注意的決定）、overturns（推翻既有說法的重大翻案，每項一句白話繁中，給使用者看；沒有就空陣列）、followups（要交給其他票或其他單位的發現，每項寫明位置與 asm 位址；沒有就空陣列）。`
}

function reviewPrompt(u, round) {
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的審核者，審核單位 \`${u.unit}\`（${u.n}/${N}）的設計（第 ${round + 1} 輪）。設計者是另一個 agent；你不是設計者，要獨立讀 asm 證據後判斷，不要因為設計寫得完整就放行。

${RULES(u)}
- 不改 src/、不改 Ghidra（只用唯讀的 MCP 呼叫）。只能修改 rebuild_info/records/data/${u.unit}.md 的第三、四行（見下），不要改設計內容：有問題就退回。

${READ(u)}

## 要審的東西

rebuild_info/records/data/${u.unit}.md（以及存在時的 rebuild_info/records/exceptions/data_${u.unit}.md）。逐項檢查，不抽驗：
- 設計的每個欄位、名稱、型別、號性、const、列舉值，對照候選紀錄與 asm 是否成立、是否符合 src_conventions.md 與 ADR 0002；欄位爭議的裁決是否以全部引用為據。
- 後續事項每一則的結論是否與 asm 相符。
- Ghidra 標籤表是否涵蓋 ghidra.tsv 每一列、處置是否有 asm 依據；缺陷的修正或例外是否成立。
- 紀錄對應：required=yes 的每一筆都有一列；每一列的 src/ 寫法與該筆紀錄的 target、note（有疑問就讀 asm）一致，退回的列寫了應屬的物件。
- 套用清單是否完整、能不做判斷就照做，而且不會改到 FD2.EXE 的程式碼或資料。
- 跑一次 \`python tools/data_design/unit.py check --unit ${u.unit} --stage design\`，必須零失敗。

## 結果

- 全部成立：把紀錄檔第三、四行寫成 \`審核者：agent-review\` 與 \`審核結果：通過\`（插在第二行判斷者之後，其餘內容不動），回傳 verdict=pass。
- 有任何問題：不改紀錄檔，回傳 verdict=revise，issues 每項寫一個具體問題（位置、asm 位址、為什麼不成立、建議怎麼改）。
- Ghidra 不能服務：回傳 verdict=ghidra_down。message 是一段繁中說明。`
}

function applyPrompt(u) {
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的套用者，負責把已審核通過的單位 \`${u.unit}\`（${u.n}/${N}）套用到 src/ 與 Ghidra 並 commit。同一時間只有你在改 src/ 與 Ghidra；其他 agent 只寫自己的紀錄檔。

## 規則

- 只照 rebuild_info/records/data/${u.unit}.md 的「## 套用」做，不另做設計判斷。套用中發現清單有錯、做不到或與 asm 矛盾：不要自己改設計，把 src/ 與 Ghidra 恢復到開始時的狀態（src/ 用 \`git checkout -- src tests tools/src_refine/data\` 恢復；Ghidra 的修改逐項改回），回傳 status=blocked 並說明。
- 不要執行 git add、commit、stash、reset（上面那一個恢復指令例外）；commit 只透過 unit.py commit。不讀 legacy/。
- Ghidra MCP 逾時或連不上：不要自己重啟，回傳 status=ghidra_down（src/ 的修改保留）。呼叫不熟的 Ghidra MCP function 前先讀 ghidra-usage skill。

## 步驟

1. \`python tools/data_design/apply.py begin\`（建置 HEAD 並保留 map；src/、tests/、tools/src_refine/data/ 與 HEAD 不同時它會拒絕，這時回傳 status=failed 說明哪些檔案不乾淨）。
2. 照套用清單改 src/（與受影響的 tests/）：header 宣告、每個新欄位的 ASSERT_OFFSET 與大小斷言（數值取原版版面）、英文註解、改名。tests/ 有用到改名的識別字時一併改，並跑 \`python tools/code_emit/build_test.py\`（末行 0 failed）。
3. \`python tools/data_design/apply.py gate\`：
   - grade identical：FD2.EXE 不變。
   - grade eqcheck PASS[...]：逐一檢查 gate.txt 列出的換位全域與取址、轉型的使用處，確認都在該全域自己的範圍內（rebuild_info/equivalence/rules.md「相鄰性不變式」），oob_index_audit 沒有越界；然後更新 baseline：tools/src_refine/data/baseline_hash.txt 第一行換成新的 sha256，照檔案中既有的格式在第二行說明之後加一段 \`# ADVANCED <日期>: ...\` 英文說明（改了什麼、換位的全域、檢查結果）與 \`# Prior baseline: <舊 sha>\`，再執行 \`python tools/src_refine/eqcheck.py --gen workspace/fd2_build/exe/out/FD2.EXE\`。日期用 git log -1 --format=%cs 的日期。
   - grade changed：程式碼或資料變了。讀 asm 與 .obj 反組譯找出原因，調整寫法讓結果回到前兩種；確實無法避免就恢復 src/ 並回傳 status=blocked 說明原因與 asm 位址。
4. 照套用清單改 Ghidra（型別放 /fd2/<header 檔名主幹>、欄位小寫底線、指定大小的 enum 型別、套用資料型別、標籤改名或刪除、刪除引用）。改完後 list_bookmarks(category="Bad Instruction") 不能有新的 error bookmark；若有改到函式的簽章，對照 rebuild_info/equivalence/watcom_abi.md 檢查呼叫慣例。
5. \`python tools/data_design/unit.py check --unit ${u.unit}\`（final：要求審核兩行、required 候選都已處理、單位的 Ghidra 項目都不再失敗、src/ 寫法的識別字都在 header）必須零失敗；有失敗就修正你的套用（不是改設計）。
6. \`python tools/data_design/unit.py commit --unit ${u.unit} --n ${u.n} --total ${N} --summary "<一行繁中摘要：設計了什麼、關卡結果>"\`：它會存 Ghidra、匯出快照，並 commit 紀錄、src/、tests/、快照與 baseline。

## 回傳

status（done、blocked、ghidra_down、failed）、commit（unit.py commit 印出的 hash，沒有就空字串）、grade（apply.py gate 的 grade）、message（一段繁中說明：改了哪些檔、Ghidra 改了什麼、關卡結果）。`
}

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'partial', 'ghidra_down', 'failed'] },
    message: { type: 'string' },
    overturns: { type: 'array', items: { type: 'string' } },
    followups: { type: 'array', items: { type: 'string' } },
  },
  required: ['status', 'message', 'overturns', 'followups'],
}
const REVIEW_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'revise', 'ghidra_down'] },
    issues: { type: 'array', items: { type: 'string' } },
    message: { type: 'string' },
  },
  required: ['verdict', 'issues', 'message'],
}
const APPLY_SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'blocked', 'ghidra_down', 'failed'] },
    commit: { type: 'string' },
    grade: { type: 'string' },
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

async function restartGhidra(seenGen) {
  if (restartGen !== seenGen) return true
  if (restarting) return restarting
  restarting = (async () => {
    let r = null
    try { r = await agent(RESTART_PROMPT, { label: `Ghidra 檢查／重啟 #${restartGen + 1}`, phase: 'Ghidra', schema: RESTART_SCHEMA }) } catch (e) { r = null }
    restartGen++
    if (!r || !r.ok) { stopAll = 'Ghidra 重啟失敗：' + (r ? r.message : 'agent 沒有回應'); log(stopAll + '；不再派新的工作') }
    else log(`Ghidra ${r.restarted ? '已重啟' : '已恢復，未重啟'}：${r.message}`)
    restarting = null
    return !stopAll
  })()
  return restarting
}

// run one agent call, retrying on ghidra_down (after a restart) and once on no answer / failure
async function call(make, opts, isDown, isOk, limits) {
  let downs = 0, fails = 0, partials = 0, last = null
  while (true) {
    if (stopAll) return { stopped: true, last }
    if (restarting) await restarting
    const gen = restartGen
    let r = null
    try { r = await agent(make(), opts) } catch (e) { r = null }
    last = r
    if (r && isDown(r)) {
      if (++downs > 5) return { gaveUp: 'Ghidra 連續 5 次不能服務', last }
      if (!(await restartGhidra(gen))) return { stopped: true, last }
      continue
    }
    if (r && r.status === 'partial') {
      if (++partials > (limits.partials || 6)) return { gaveUp: '中斷超過 6 次', last }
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
  try { return await fn() } finally { const w = waiters.shift(); if (w) w(); else slots++ }
}
let lane = Promise.resolve()
function applyLane(fn) {
  const p = lane.then(fn)
  lane = p.catch(() => {})
  return p
}

async function runUnit(u) {
  let issues = null
  const overturns = [], followups = []
  for (let round = 0; round < ROUNDS; round++) {
    const d = await slot(() => call(() => designPrompt(u, round, issues),
      { label: `設計 ${u.n}/${N} ${u.unit}`, phase: 'Design', schema: DESIGN_SCHEMA },
      r => r.status === 'ghidra_down', r => r.status === 'done', {}))
    if (!d.r) { failed.set(u.unit, '設計：' + (d.gaveUp || 'workflow 停止')); return }
    overturns.push(...d.r.overturns); followups.push(...d.r.followups)
    const v = await slot(() => call(() => reviewPrompt(u, round),
      { label: `審核 ${u.n}/${N} ${u.unit}`, phase: 'Review', schema: REVIEW_SCHEMA },
      r => r.verdict === 'ghidra_down', r => r.verdict === 'pass' || r.verdict === 'revise', {}))
    if (!v.r) { failed.set(u.unit, '審核：' + (v.gaveUp || 'workflow 停止')); return }
    if (v.r.verdict === 'pass') {
      log(`${u.unit}：第 ${round + 1} 輪審核通過，排入套用`)
      const a = await applyLane(() => call(() => applyPrompt(u),
        { label: `套用 ${u.n}/${N} ${u.unit}`, phase: 'Apply', schema: APPLY_SCHEMA },
        r => r.status === 'ghidra_down', r => r.status === 'done' || r.status === 'blocked', {}))
      if (!a.r) { failed.set(u.unit, '套用：' + (a.gaveUp || 'workflow 停止')); return }
      if (a.r.status === 'blocked') { failed.set(u.unit, '套用受阻：' + a.r.message); return }
      committed++
      log(`${committed}/${N} ${u.unit} 已 commit ${a.r.commit}（${a.r.grade}）`)
      results.push({ n: u.n, unit: u.unit, commit: a.r.commit, grade: a.r.grade, rounds: round + 1,
        message: a.r.message, design: d.r.message, overturns, followups })
      return
    }
    issues = v.r.issues
    log(`${u.unit}：第 ${round + 1} 輪審核退回 ${issues.length} 項`)
  }
  failed.set(u.unit, `${ROUNDS} 輪審核都沒有通過；最後的意見：${(issues || []).join('；')}`)
}

phase('Design')
log(`單位 ${N} 個，已 commit ${done.size} 個，這次 ${todo.length} 個；設計與審核同時 ${CAP} 個，套用一次一個`)
await Promise.all(todo.map(u => runUnit(u)))
log(`結束：已 commit ${committed}/${N}，這次完成 ${results.length}，放棄 ${failed.size}${stopAll ? '；' + stopAll : ''}`)
return {
  committed, total: N, stopped: stopAll, results,
  overturns: results.flatMap(r => r.overturns.map(o => ({ unit: r.unit, overturn: o }))),
  followups: results.flatMap(r => r.followups.map(f => ({ unit: r.unit, followup: f }))),
  failed: [...failed].map(([unit, why]) => ({ unit, why })),
}
