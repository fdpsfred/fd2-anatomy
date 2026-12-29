export const meta = {
  name: 'data-comments',
  description: 'Rewrite the comments on data per unit: one agent writes, another reviews every item',
  phases: [{ title: 'Write' }, { title: 'Review' }],
}
// args: { units: [{ id, kind: 'src' | 'ghidra', items: <number to judge> }], lines: [commit trailer lines] }
const MODEL = { model: 'claude-opus-5-6', effort: 'medium' }
const TOOL = 'python tools/data_comments/data_comments.py'

const COMMON = u => `Repository: the current directory (reverse engineering of the DOS game FD2; src/ is the rebuilt C source, Ghidra has the original FD2.LE).
Unit ${u.id}: ${u.items} data items to judge. Evidence file: workspace/data_comments/evidence/${u.id}.md (type, references with their instructions, the present Ghidra comments, the design records that name the item). The rules are the section 資料的註解 of rebuild_info/src_conventions.md; read it first (Grep the heading, read that section only).

How to judge:
- The disassembly is the ground truth. The present comments and Ghidra names were written early and contain mistakes: take nothing from them that you have not confirmed. Confirm each statement at the referencing instructions with the Ghidra MCP tools (load with ToolSearch "select:mcp__ghidra__disassemble_function,mcp__ghidra__read_memory,mcp__ghidra__get_xrefs_to,mcp__ghidra__get_function_by_address,mcp__ghidra__get_assembly_context"), the rewritten src/ function that reads or writes the item, and the named record under rebuild_info/records/data/ (Grep for the item, do not read whole records). Judge every item one by one; no sampling, no script that fills in answers.
- A statement you could not confirm is left out, or written as an inference ("Inferred: ...") when it helps the reader.
- English only; a game proper noun may be written in Chinese when it is in assets/proper_nouns.md. Do not mention previous names, previous comments, tools or the analysis process. Keep it short: most scalars need one to four lines. Lines at most 90 characters.
- Name struct fields, enum constants, functions and globals as they are spelled in src/ now.

Limits: Ghidra is read-only for you (change nothing, do not save). Do not use git yourself. Other agents work in the same directory on other files: edit only what is listed for you. Never read legacy/. Put scratch files in workspace/data_comments/tmp/${u.id}/ only.`

const WHERE = u => u.kind === 'src'
  ? `Where to write: each item is a global defined in the src/ file the evidence file names. In that file, give every listed global its own block comment directly in front of its definition:

/* data_fd2_name @ 0x5ABCD
 *
 * Description. */

Merge what is right in the comments now in front of the definition into it and remove those comments (a comment shared by several globals is divided as the rules say; a comment that belongs to a function or to a local array initializer stays). Change comments only, never code: a check compares the code tokens. Keep the line ends of the file.
If the comment beside the extern declaration in the header (shown in the evidence) is wrong, contains more than the address and one short remark, or contradicts the header comment, do not edit the header file: write the replacement into workspace/data_comments/answers/${u.id}.json as {"extern": {"<name>": "0x5ABCD" or "0x5ABCD  short remark"}} (address in upper case hex, two spaces before the remark). Leave out the ones that are fine.`
  : `Where to write: workspace/data_comments/answers/${u.id}.json, UTF-8, {"plates": {"<8-digit address as in the evidence heading>": "<label> @ 0x<ADDRESS>\\n\\nDescription." or null}}. The address in the title is upper case hex without leading zeros. Every item of the evidence file needs an entry, except those marked "string literal or padding". null = no comment: use it when label, type and references already say everything, for "where: stray" items (always null; if the old text there holds a confirmed fact worth keeping, put it in the plate of the labelled item that contains the address, or report it), and for obsolete placeholders. For "where: code" items (instruction addresses, no data) the plate is free text without the title line, or null.
Vendor data (Miles AIL, Watcom C runtime) needs only what it is and what its values mean, confirmed in the asm. Data that src/ writes differently (initial value of a local array, a slice of an array) names the function and local variable, or the array and index, as spelled in src/ now; find it with Grep.`

const REPORT = {
  type: 'object', required: ['summary', 'issues'],
  properties: {
    summary: { type: 'string' },
    issues: { type: 'array', items: { type: 'object', required: ['where', 'text'], properties: { where: { type: 'string' }, text: { type: 'string' } } },
      description: 'Problems outside the comments: a misleading label or name, a wrong type, a wrong statement in the knowledge base, a suspected behaviour difference. With the asm address that shows it.' },
  },
}
const REVIEW = {
  type: 'object', required: ['done', 'verdicts', 'issues'],
  properties: {
    done: { type: 'boolean', description: 'true when the done command printed "<unit> done"' },
    verdicts: { type: 'array', items: { type: 'object', required: ['addr', 'verdict', 'basis'], properties: {
      addr: { type: 'string', description: '8-digit address' }, verdict: { enum: ['ok', 'fixed'] },
      basis: { type: 'string', description: 'the instruction addresses or bytes you looked at; for fixed also what was wrong' } } } },
    issues: REPORT.properties.issues,
  },
}

const trailer = args.lines.map(l => `--line "${l}"`).join(' ')
const results = await pipeline(
  args.units,
  u => agent(`${COMMON(u)}

You write the comments. ${WHERE(u)}

When all items are written, run \`${TOOL} check ${u.id}\` and correct what it reports until it prints "${u.id}: ok". Do not run any other command of that tool.`,
  { ...MODEL, label: `write:${u.id}`, phase: 'Write', schema: REPORT }),
  async (w, u) => {
    if (!w) return { unit: u.id, error: 'writer failed' }
    const r = await agent(`${COMMON(u)}

Another agent wrote the comments of this unit; you review them. ${WHERE(u)}

For every item that is not a string literal or padding, look at the referencing instructions yourself and try to refute each statement of the new comment: value meaning, unit, range, who writes it and when, index, sizes, addresses quoted, names. Also check that nothing a reader needs is missing, that a null is justified, and that the text follows the rules. Correct what is wrong directly in the same place. Return one verdict per item, with the evidence you looked at.

The writer also reported these problems outside the comments; confirm or drop each and return the confirmed ones together with your own: ${JSON.stringify(w.issues)}

At the end run \`${TOOL} check ${u.id}\`, correct what it reports, then run \`${TOOL} done ${u.id} ${trailer}\` (it commits the src/ files of the unit; if it reports errors, correct them and run it again).`,
    { ...MODEL, label: `review:${u.id}`, phase: 'Review', schema: REVIEW })
    if (!r) return { unit: u.id, error: 'reviewer failed' }
    const n = new Set(r.verdicts.map(v => v.addr)).size
    log(`${u.id}: done=${r.done}, verdicts ${n}/${u.items}, fixed ${r.verdicts.filter(v => v.verdict === 'fixed').length}`)
    return { unit: u.id, done: r.done, missing: Math.max(0, u.items - n), fixed: r.verdicts.filter(v => v.verdict === 'fixed'), issues: r.issues }
  },
)
return results.map((r, i) => r || { unit: args.units[i].id, error: 'dropped' })
