export const meta = {
  name: 'classify-universe',
  description: '第 1 階段全集逐筆歸類：依呼叫圖由葉往根，每個處理單位派一個判斷者寫紀錄並 commit',
  whenToUse: '先跑 tools/classify_run/plan.py，再以 args {plan, concurrency, limit} 啟動；續跑同樣先重跑 plan.py',
  phases: [
    { title: 'Classify', detail: '每個單位一個判斷者，callee 單位全部 commit 後才派' },
    { title: 'Ghidra', detail: 'Ghidra 卡死時重啟（一次只有一個）' },
  ],
}

// args: { plan: 'workspace/classify_run/plan/units.wf.js', concurrency: 6, limit: <units to dispatch this run, optional>,
//         redo: <optional committed units to review against the class definitions: dispatched first, again, with
//                the review prompt; a unit waits until every redo unit among its callees has been reviewed>,
//         focus: <optional absolute path of a workflow data script returning {unit: text}: a redo unit listed
//                 there reviews only the matters in its text instead of every record; every unit must be in redo>,
//         dry: <optional test mode, no agent is spawned: { ghidra_down: [unit], partial: [unit], fail: [unit] } make
//               those units answer ghidra_down / partial once, or failed always; every other unit answers done> }
const data = await workflow({ scriptPath: args.plan })
const N = data.total
const CAP = args.concurrency || 6
const LIMIT = args.limit || Infinity
const WL = data.worklist
const units = data.units
const done = new Set(data.done)
const REDO = new Set(args.redo || [])
for (const r of REDO) {
  if (!units.some(u => u.unit === r)) throw new Error(`redo: ${r} is not a unit of the plan`)
  if (!done.has(r)) throw new Error(`redo: ${r} is not committed yet`)
}
const FOCUS = args.focus ? await workflow({ scriptPath: args.focus }) : {}
for (const f of Object.keys(FOCUS)) {
  if (!REDO.has(f)) throw new Error(`focus: ${f} is not in redo`)
  if (typeof FOCUS[f] !== 'string' || !FOCUS[f].trim()) throw new Error(`focus: ${f} has no text`)
}
const redoPending = new Set(REDO)
const dispatchOrder = []
const failed = new Map()
const started = new Set()
const running = new Map()
const results = []
let completed = done.size
let dispatched = 0
let restartGen = 0
let restarting = null
let stopAll = null
const DRY = args.dry || null
const dryCalls = new Map()
const dryOrder = []
let maxRunning = 0

// critical path: a unit with a longer chain of callers above it goes first among the ready ones
const callers = new Map(units.map(u => [u.unit, []]))
for (const u of units) for (const d of u.deps) callers.get(d).push(u.unit)
const height = new Map()
for (const u of [...units].sort((a, b) => b.level - a.level || b.n - a.n)) {
  height.set(u.unit, 1 + Math.max(0, ...callers.get(u.unit).map(c => height.get(c))))
}

const SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['done', 'partial', 'ghidra_down', 'failed'] },
    commit: { type: 'string', description: 'unit.py commit 印出的 commit hash；沒有 commit 時空字串' },
    members_done: { type: 'array', items: { type: 'string' }, description: '紀錄已寫完而且 check 沒有錯的成員' },
    records: { type: 'integer', description: '單位的逐筆歸類筆數' },
    pending: { type: 'integer', description: '待決（needs_callee、needs_review）筆數' },
    message: { type: 'string', description: '一段繁中說明：做了什麼、待決的原因、或失敗／中斷的原因' },
    followups: { type: 'array', items: { type: 'string' },
      description: '要交給後續階段的發現，每項一句繁中並寫明函式與 asm 位址（例如 src/ 的註解、命名或寫法與 asm 不符，callee 的紀錄與 asm 矛盾）；沒有就空陣列' },
  },
  required: ['status', 'commit', 'members_done', 'records', 'pending', 'message', 'followups'],
}

const RESTART_SCHEMA = {
  type: 'object',
  properties: { ok: { type: 'boolean' }, restarted: { type: 'boolean' }, message: { type: 'string' } },
  required: ['ok', 'restarted', 'message'],
}

const RESTART_PROMPT = `FD2 逆向工程專案的全集逐筆歸類 workflow 中，有判斷者回報 Ghidra MCP 逾時或連不上。你的工作只有讓 Ghidra 恢復服務：

1. 先呼叫一次 Ghidra MCP 的 get_current_program_info。如果它正常回應而且回報的程式是 FD2.LE，代表已經恢復（可能是暫時性的），不要重啟，回傳 ok=true、restarted=false。
2. 否則依 CLAUDE.md「可用的工具」中 Ghidra 一項的程序重啟：找出命令列含 ghidra 的那個 javaw.exe 並只結束它（不要結束其他 javaw）→ 帶著環境變數 GHIDRA_MAXMEM=1G 在背景啟動 %USERPROFILE%\\Documents\\ghidra_12.1.2_PUBLIC\\ghidraRun.bat → 等 127.0.0.1:8089 可以連線 → 呼叫 open_program('/FD2.LE') → 再呼叫 get_current_program_info 確認是 FD2.LE。
3. 不要修改 Ghidra 的任何東西、不要存檔、不要動 repo 的任何檔案、不要執行 git。
4. 回傳 ok（Ghidra 是否已能服務 FD2.LE）、restarted（是否真的重啟了）與一句繁中說明。重啟失敗就回傳 ok=false 並說明卡在哪一步。`

function prompt(u, attempt, redo) {
  const csv = u.members.join(',')
  const deps = u.deps.length ? u.deps.map(d => '`' + d + '`').join('、') : '（無）'
  const focus = FOCUS[u.unit]
  const task = !redo ? ''
    : focus
      ? `\n\n**這次是重看**：這個單位已經 commit 過，成員的紀錄檔都已存在。這次只重看下列事項，每一項都讀 asm 決定是否要改、怎麼改（事項只是待查的線索，不是結論；查過確定原紀錄正確就保留）；其他紀錄不必逐筆重看，但讀 asm 時看到明顯不符的也要修正。下面「做法」的規則同樣適用於修正後的內容。\n\n${focus}`
      : `\n\n**這次是重看**：這個單位已經 commit 過，成員的紀錄檔都已存在，但寫在目前的類別定義之前。你的工作是依 rebuild_info/records/_index.md 的類別定義，逐筆對照 asm 重看成員的每一筆逐筆歸類（class、target、basis、note、range）與函式層級判斷，不符合定義或與 asm 不符的就修正，正確的照原樣保留；不要只為了換說法而改動內容正確的紀錄。下面「做法」的規則同樣適用於修正後的內容。`
  return `你是 FD2 逆向工程專案第 1 階段「全集逐筆歸類」的判斷者（定義見 GLOSSARY.md「判斷與紀錄」），負責處理單位 \`${u.unit}\`（處理順序 ${u.n}/${N}，層級 ${u.level}，第 ${attempt + 1} 次派工）。
成員 ${u.members.length} 個函式：${u.members.map(m => '`' + m + '`').join('、')}。
這個單位等待的 callee 單位（全部已 commit）：${deps}。${task}

## 規則

- Ghidra 只讀不改：只用唯讀的 MCP 呼叫（disassemble_function、decompile_function、get_function_by_address、get_function_callees、get_xrefs_to、get_xrefs_from、read_memory、inspect_memory_content、get_plate_comment、get_comment、list_data_items、get_struct_layout、search_* 之類）。不得呼叫 rename_*、set_*、create_*、delete_*、apply_*、batch_*、add_*、modify_*、remove_*、save_*、run_script_inline、run_ghidra_script、reanalyze 等任何會改變 Ghidra 的呼叫。不熟的 Ghidra MCP function 先讀 ghidra-usage skill。
- 不改 src/ 與任何其他檔案；只寫成員的 rebuild_info/records/classify/<函式>.tsv 與 rebuild_info/records/functions/<函式>.md。不要改其他單位（包括 callee）的紀錄。
- 不要直接執行任何 git 指令：另外最多有 ${CAP - 1} 個判斷者同時在同一個工作目錄工作，git stash、checkout、reset、restore、add、commit 都會破壞他們的工作。commit 只透過下面的 unit.py commit。
- 不讀 legacy/。workspace/ 只讀下面指名的檔案。
- 自己的暫存檔（例如整理列用的文字檔）只能放在 workspace/classify_run/tmp/${u.unit}/，不要寫到 scratchpad 或其他共用位置：多個判斷者同時工作，共用的檔名會互相覆寫。
- 每一筆語意判斷（類別、歸到哪裡、參數意義、是否手寫組語／時序敏感／計算類）都由你讀過該筆的 asm 後逐筆決定。不准寫腳本依樣式、名稱、欄位或位移批次產生或套用歸類；腳本只能做純格式工作（例如把你已逐筆寫好的內容存成 TSV、檢查欄數）。
- Ghidra MCP 呼叫逾時、連不上，或 unit.py 因連不上 Ghidra 而失敗：不要自己重啟 Ghidra。已寫的檔案保留，立刻結束並回傳 status=ghidra_down。

## 先讀

1. rebuild_info/records/_index.md 的「共通規則」與「classify/<函式>.tsv」「functions/<函式>.md」兩節：欄位、封閉的類別清單與每個類別的定義（依定義決定每筆的類別）、函式層級判斷的固定格式。
2. GLOSSARY.md「判斷與紀錄」，以及「手寫組語函式」「時序敏感函式」的定義；「計算類函式」的定義在 records/_index.md。
3. 寫法範例：rebuild_info/records/classify/fd2_debug_print_ans_and_length.tsv 與 rebuild_info/records/functions/fd2_debug_print_ans_and_length.md（類別一律以第 1 點的定義為準）。紀錄內容用繁體中文、中性寫法，識別字照原文。
4. 證據工作清單 ${WL}/units/${u.unit}.tsv（單位的每個 key 一列：指令、框架位移、立即數使用點、位址來源；欄位意義見 tools/worklist/_index.md「輸出」，需要時查 tools/frame/_index.md「輸出」與 tools/evidence/_index.md「立即數」「位址來源」）與上下文 ${WL}/units/${u.unit}.txt（呼叫邊、間接呼叫候選、片段的進入者與 ESP、離開本體與跳進本體的邊、立即數主體的延伸路徑）。這些只是證據：延伸路徑沒有以 asm 驗證，每一步都要自己看 asm。subject 欄的 param:<函式>#<位置> 從 0 起算（#0 是第 1 個參數），跳進別人尾段時尾段推入的 dword 也已算在內。
5. 執行 \`python tools/classify_run/unit.py todo --unit ${u.unit} --members ${csv}\`（約 30 秒）：workspace/classify_run/${u.unit}/todo.tsv 是需要紀錄的每個 key（工作清單中其餘的 key 是封閉事實，絕對不能寫進紀錄），copies.tsv 是每條必須被引用的堆疊位址複製。
6. 每個被成員呼叫的遊戲函式（直接呼叫、間接呼叫的候選）的 rebuild_info/records/functions/<callee>.md，取得參數與回傳值的意義；需要時讀它的 classify/<callee>.tsv。src/ 中成員的對應程式碼可以參考（以函式名 grep），但每筆依據都必須是 asm 指令位址。

## 做法

- 每個成員以 disassemble_function 讀完整 asm（可以用 decompile_function 輔助，但 Ghidra 反編譯對 EAX 的追蹤有系統性錯誤，以 asm 為準）。單位內由葉往根逐個成員處理。
- 逐筆歸類：todo.tsv 中該成員的每個 key 正好一列，不多不少。欄位 \`key class target basis judge note range\`。
  - target 用中性寫法，以位移與意義描述、不取新名稱，例如「runtime_char +0x3C（int16，……）」「隊伍編號，值 3」「框架 −0x14 起 0x14 byte 字元緩衝區的第 0 byte」。引用 src/ 已有的識別字放在反引號內；named_const 的 target 中反引號內的識別字必須存在於 src/ 的 header，不存在就不要加反引號。
  - basis：逗號分隔的指令位址或「位址-位址」範圍，8 位小寫十六進位、不加 0x，每個位址都是指令起點、範圍遞增。judge 寫 agent。note 寫理由。range 只在區塊起點那筆寫（格式見 records/_index.md），沒有就留空。
  - 傳給 callee 的值、callee 的回傳值，依 callee 的 functions/<callee>.md 決定意義；發現 callee 的紀錄與 asm 矛盾時，在自己這筆的 note 寫明矛盾與 asm 位址，不要改 callee 的紀錄。
- 片段與共用尾段：frame 欄以 key 所在函式自己的入口正規化，other_walks 是從每個進入者看的位移；共用尾段上的 key 屬於擁有者，判斷時要看所有進入路徑（上下文列出跳進本體的邊）。
- 待決類別：callee 都已完成，原則上全部決定。讀完 asm 仍無法決定時才用 needs_review，note 寫缺的是什麼證據；needs_callee 只用在被呼叫者沒有紀錄的情況（例如間接呼叫的候選）。
- 函式層級判斷 functions/<函式>.md：六節依序都在，每項一行、結尾是「依據：<位址>」。「參數」每個參數一項（暫存器或入口 ESP +k 的堆疊位置與意義，呼叫慣例見 rebuild_info/equivalence/watcom_abi.md）；三個是／否節正好一項，以「是：」或「否：」開頭加理由；「痕跡候選」只記事實（沒有呼叫者、走不到的分支、寫了沒人讀的欄位等），不分類；沒有內容的節寫「- 無。依據：<位址>」。
- 只以位址傳給 callee 的堆疊實體：callee 那邊（你的成員收到這種指標時）記成「參數 p 指向的區塊 +off」並在參數節寫它的意義；擁有者那邊（你的成員把自己框架內的區塊位址傳出去時）在「只以位址傳出的堆疊實體」一節寫框架位移、長度、是什麼實體、以第幾個參數傳給誰。
- copies.tsv 的每條指令都要被引用：有一筆 key 正好在那條指令上，或某項依據以單一位址寫出它（範圍不算，即使起點或終點就是它）。
- 寫完一個成員的兩個檔就存檔，跑 \`python tools/classify_run/unit.py check --unit ${u.unit} --members ${csv}\` 看它有沒有格式錯（還沒寫的成員會被列為缺檔，這是預期的），再做下一個。單位很大時尤其要逐個成員寫完存檔，不要累積到最後。
- 開始時若發現某些成員的紀錄檔已經存在（之前的判斷者中斷時留下的），先讀它們並逐筆對照 asm 檢查、修正，再繼續其餘成員。

## 完成

${redo
  ? `- 全部成員重看完、check 零失敗後執行：
  \`python tools/classify_run/unit.py commit --redo --unit ${u.unit} --members ${csv} --n ${u.n} --total ${N} --summary "<一行繁中摘要：依定義修正了哪些歸類，或全部維持>"\`
- 成功就回傳 status=done、commit hash、紀錄筆數與待決筆數；紀錄全部維持時 unit.py 印出 unchanged、不產生 commit，這也是完成，回傳 status=done、commit 為空字串，並在 message 說明逐筆重看的結論。`
  : `- 全部成員寫完、check 零失敗後執行：
  \`python tools/classify_run/unit.py commit --unit ${u.unit} --members ${csv} --n ${u.n} --total ${N} --summary "<一行繁中摘要：這個單位在做什麼、值得注意的歸類或待決>"\`
- 成功就回傳 status=done、commit hash、紀錄筆數與待決筆數。`}
- 工作中發現要交給後續階段的事（例如 src/ 的註解、命名或寫法與 asm 不符，callee 的紀錄與 asm 矛盾）列在 followups，每項寫明函式與 asm 位址；沒有就空陣列。
- 工作量太大、必須在完成前停止時：保留已寫的檔，回傳 status=partial 並在 members_done 列出已完成的成員。其他無法解決的問題回傳 status=failed 並說明。`
}

async function restartGhidra(seenGen) {
  if (restartGen !== seenGen) return true            // restarted after this judge began: just retry
  if (restarting) return restarting
  restarting = (async () => {
    let r = null
    try {
      r = DRY ? { ok: true, restarted: true, message: 'dry' }
        : await agent(RESTART_PROMPT, { label: `Ghidra 檢查／重啟 #${restartGen + 1}`, phase: 'Ghidra', schema: RESTART_SCHEMA })
    } catch (e) { r = null }
    restartGen++
    if (!r || !r.ok) {
      stopAll = 'Ghidra 重啟失敗：' + (r ? r.message : 'agent 沒有回應')
      log(stopAll + '；不再派新的單位')
    } else {
      log(`Ghidra ${r.restarted ? '已重啟' : '已恢復，未重啟'}：${r.message}`)
    }
    restarting = null
    return !stopAll
  })()
  return restarting
}

async function dryJudge(u) {
  const k = (dryCalls.get(u.unit) || 0) + 1
  dryCalls.set(u.unit, k)
  await Promise.resolve()                          // let the other running units interleave
  const base = { commit: '', members_done: [], records: 0, pending: 0, message: 'dry', followups: [] }
  if ((DRY.fail || []).includes(u.unit)) return { ...base, status: 'failed' }
  if ((DRY.ghidra_down || []).includes(u.unit) && k === 1) return { ...base, status: 'ghidra_down' }
  if ((DRY.partial || []).includes(u.unit) && k === 1) return { ...base, status: 'partial' }
  for (const d of u.deps) if (!calleeDone(d)) throw new Error(`dry: ${u.unit} ran before its callee unit ${d}`)
  dryOrder.push(u.unit)
  return { ...base, status: 'done', commit: 'dry', members_done: u.members }
}

async function runUnit(u) {
  const redo = redoPending.has(u.unit)
  let attempt = 0, failures = 0, ghidraDowns = 0, partials = 0
  while (true) {
    if (stopAll) return
    if (restarting) await restarting
    if (stopAll) return
    const gen = restartGen
    let r = null
    try {
      r = DRY ? await dryJudge(u)
        : await agent(prompt(u, attempt, redo), { label: `${redo ? '重看 ' : ''}${u.n}/${N} ${u.unit}`, phase: 'Classify', schema: SCHEMA })
    } catch (e) { r = null }
    attempt++
    if (r && r.status === 'done') {
      results.push({ n: u.n, unit: u.unit, redo, commit: r.commit, records: r.records, pending: r.pending,
        message: r.message, followups: r.followups || [] })
      if (redo) {
        redoPending.delete(u.unit)
        log(`重看 ${u.unit} 完成：${r.commit ? '已 commit ' + r.commit : '紀錄全部維持，沒有 commit'}（${r.records} 筆，待決 ${r.pending}）`)
      } else {
        done.add(u.unit)
        completed++
        log(`${completed}/${N} ${u.unit} 已 commit ${r.commit}（${r.records} 筆，待決 ${r.pending}）`)
      }
      return
    }
    if (r && r.status === 'ghidra_down') {
      if (++ghidraDowns > 5) { failed.set(u.unit, 'Ghidra 連續 5 次不能服務：' + r.message); break }
      log(`${u.unit}：Ghidra 不能服務（${r.message}）`)
      if (!(await restartGhidra(gen))) return
      continue
    }
    if (r && r.status === 'partial') {
      if (++partials > 6) { failed.set(u.unit, '中斷超過 6 次：' + r.message); break }
      log(`${u.unit}：中斷，已完成 ${r.members_done.length}/${u.members.length} 個成員，重新派工接續`)
      continue
    }
    if (++failures >= 2) { failed.set(u.unit, r ? r.message : 'agent 沒有回應'); break }
    log(`${u.unit}：${r ? '失敗（' + r.message + '）' : 'agent 沒有回應'}，重新派工一次`)
  }
  log(`${u.unit} 放棄：${failed.get(u.unit)}`)
}

// a callee unit is finished when it is committed and, if it is to be reviewed, the review is done
function calleeDone(d) {
  return done.has(d) && !redoPending.has(d)
}

function ready(u) {
  return (!done.has(u.unit) || redoPending.has(u.unit)) && !failed.has(u.unit) && !started.has(u.unit)
    && u.deps.every(calleeDone)
}

phase('Classify')
log(`單位 ${N} 個，已 commit ${done.size} 個；同時 ${CAP} 個判斷者${REDO.size ? `；重看 ${REDO.size} 個已 commit 的單位` : ''}${LIMIT === Infinity ? '' : `，這次最多派 ${LIMIT} 個單位`}`)
while (true) {
  if (!stopAll) {
    const cand = units.filter(ready).sort((a, b) => redoPending.has(b.unit) - redoPending.has(a.unit)
      || height.get(b.unit) - height.get(a.unit) || a.n - b.n)
    for (const u of cand) {
      if (running.size >= CAP || dispatched >= LIMIT) break
      started.add(u.unit)
      dispatchOrder.push(u.unit)
      dispatched++
      running.set(u.unit, runUnit(u).finally(() => running.delete(u.unit)))
      maxRunning = Math.max(maxRunning, running.size)
    }
  }
  if (running.size === 0) break
  await Promise.race(running.values())
}

const blocked = units.filter(u => !done.has(u.unit) && !failed.has(u.unit)).map(u => u.unit)
const redoLeft = [...redoPending].filter(x => !failed.has(x))
const redone = results.filter(r => r.redo).map(r => r.unit)
log(`結束：已 commit ${completed}/${N}，這次完成 ${results.length - redone.length}${REDO.size ? `，重看完成 ${redone.length}/${REDO.size}` : ''}，放棄 ${failed.size}，未派 ${blocked.length}${redoLeft.length ? `，未重看 ${redoLeft.length}` : ''}${stopAll ? '；' + stopAll : ''}`)
if (DRY) {
  const pos = new Map(dryOrder.map((x, i) => [x, i]))
  const violations = units.filter(u => pos.has(u.unit))
    .flatMap(u => u.deps.filter(d => !(data.done.includes(d) && !REDO.has(d)) && !(pos.get(d) < pos.get(u.unit)))
      .map(d => `${u.unit} before ${d}`))
  return { dry: true, completed, total: N, maxRunning, dispatched, order: dryOrder.length, violations, restarts: restartGen,
    dispatch_head: dispatchOrder.slice(0, REDO.size), redone, redo_not_done: redoLeft,
    calls: Object.fromEntries([...dryCalls].filter(([, k]) => k > 1)),
    failed: [...failed].map(([unit, why]) => ({ unit, why })),
    not_started: blocked }
}
return {
  completed, total: N, stopped: stopAll,
  results,
  followups: results.flatMap(r => r.followups.map(f => ({ unit: r.unit, followup: f }))),
  failed: [...failed].map(([unit, why]) => ({ unit, why })),
  not_started: blocked,
  redo_not_done: redoLeft,
}
