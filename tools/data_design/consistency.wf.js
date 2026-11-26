export const meta = {
  name: 'data-design-consistency',
  description: '第 2 階段跨單位一致性檢查第二層：每個可疑群組派一位判斷者讀該組紀錄與 asm 裁決',
  whenToUse: '每批結束先跑 tools/data_design/consistency.py，再以 args {groups} 啟動',
  phases: [{ title: 'Judge', detail: '每個可疑群組一位判斷者' }],
}

// args: { groups: '<repo>/workspace/data_design/consistency/groups.wf.js', concurrency: 6,
//         dry: <optional test mode: { revise: [group], unable: [group] } answers without spawning an agent> }
const data = await workflow({ scriptPath: args.groups })
const CAP = args.concurrency || 6
const DRY = args.dry || null

const SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['consistent', 'revise', 'unable'] },
    revisions: {
      type: 'array',
      items: {
        type: 'object',
        properties: { unit: { type: 'string' }, issues: { type: 'array', items: { type: 'string' } } },
        required: ['unit', 'issues'],
      },
    },
    note: { type: 'string' },
  },
  required: ['verdict', 'revisions', 'note'],
}

function prompt(g) {
  return `你是 FD2 逆向工程專案第 2 階段「資料物件設計」的一致性判斷者（判斷者的定義見 GLOSSARY.md「判斷與紀錄」）。一致性檢查的腳本找出一組可疑的寫法，只是證據、不是結論；你要讀這一組的紀錄與 asm 後裁決。

## 群組

- 群組：${g.group}（種類 ${g.kind}）
- 說明：${g.detail}
- 牽涉的單位：${g.units.join('、') || '（無，是 header 的定義）'}
- 牽涉的 key：${g.keys.join('、') || '（無）'}

種類的意思：value_names 是同一個值用在同一個位置（同一個函式的同一個參數、同一個欄位或全域）卻有不同寫法；name_values 是同一個識別字寫給了不同的值；enum_twice 是同一個常數名定義在多個 enum（src_conventions：一個 enum 常數名只能屬於一個 enum）。

## 要做的事

1. 讀每個單位的設計紀錄 rebuild_info/records/data/<單位>.md 中與這些 key 有關的部分（「## 紀錄對應」的列與相關設計），以及 ${data.index}（每筆認領的 src/ 寫法、值與用途）。
2. 逐筆讀 key 所在指令的 asm（Ghidra MCP 唯讀呼叫，例如 disassemble_function、decompile_function）與它的歸類紀錄 rebuild_info/records/classify/<函式>.tsv，判斷不同寫法是否各有道理（例如同值但意義不同：一個是旗標、一個是計數）。
3. 裁決：
   - 寫法都成立：verdict=consistent，note 逐項寫理由與 asm 位址。
   - 有寫法要改：verdict=revise，revisions 每個要改的單位一項，issues 每項寫清楚哪個 key、現在的寫法、應改成什麼、asm 位址與理由；note 摘要。
4. 只讀，不改任何檔案、不改 Ghidra、不執行 git。不呼叫會開 transaction 再回滾的 MCP function（disassemble_bytes、emulate_*、run_script_inline 等，帶 dry_run 也一樣）：別的工作可能同時在一個 transaction 內寫入 Ghidra，回滾會連帶丟掉它的修改。Ghidra 不能服務、無法讀 asm 時回傳 verdict=unable、revisions 空陣列，note 寫明原因（這組會在下一次檢查重新派工）。`
}

let slots = CAP
const waiters = []
async function slot(fn) {
  if (slots === 0) await new Promise(res => waiters.push(res))
  else slots--
  try { return await fn() } finally { const w = waiters.shift(); if (w) w(); else slots++ }
}

phase('Judge')
log(`可疑群組 ${data.groups.length} 個${DRY ? '（dry）' : ''}`)
const answers = await Promise.all(data.groups.map(g => slot(async () => {
  let r = null
  if (DRY) {
    await Promise.resolve()
    r = (DRY.revise || []).includes(g.group)
      ? { verdict: 'revise', revisions: g.units.map(u => ({ unit: u, issues: ['dry'] })), note: 'dry' }
      : (DRY.unable || []).includes(g.group) ? { verdict: 'unable', revisions: [], note: 'dry' }
        : { verdict: 'consistent', revisions: [], note: 'dry' }
  } else {
    try { r = await agent(prompt(g), { label: `一致性 ${g.group}`, phase: 'Judge', schema: SCHEMA }) } catch (e) { r = null }
  }
  return { group: g.group, kind: g.kind, detail: g.detail, answer: r }
})))
const judged = answers.filter(a => a.answer && a.answer.verdict !== 'unable')
const redo = {}
for (const a of judged) {
  if (a.answer.verdict !== 'revise') continue
  for (const x of a.answer.revisions) (redo[x.unit] = redo[x.unit] || []).push(...x.issues.map(i => `[${a.group}] ${i}`))
}
log(`裁決 ${judged.length}/${data.groups.length}：一致 ${judged.filter(a => a.answer.verdict === 'consistent').length}，要改 ${judged.filter(a => a.answer.verdict === 'revise').length}`)
return {
  judged: judged.map(a => ({ group: a.group, kind: a.kind, verdict: a.answer.verdict, note: a.answer.note,
    revisions: a.answer.revisions })),
  // no answer or unable to judge (e.g. Ghidra down): not judged, judged again at the next run
  unanswered: answers.filter(a => !a.answer || a.answer.verdict === 'unable')
    .map(a => ({ group: a.group, why: a.answer ? a.answer.note : 'agent 沒有回應' })),
  redo,
}
