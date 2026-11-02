// Frame-offset facts of FD2.LE: an independent ESP tracking of every game function (name starts
// with "fd2_", or "main") and, beside it, what Ghidra's own stack-frame analysis says about the
// same operands. Read-only: the program is not modified (the one analysis rerun below happens in a
// transaction ended without commit; when the script itself runs inside an outer transaction, the
// abort takes effect when that one ends, and nothing is read from the program afterwards except
// function names and entries, which the rerun does not change).
//
// Run through Ghidra MCP (see tools/frame/_index.md). Arguments, both required (the script is
// copied to ~/ghidra_scripts before it runs, so it cannot find the repo from its own path):
//   1. output directory
//   2. raw.tsv of tools/universe/ (EnumerateUniverse.java): the stack operands are its SLOAD /
//      SSTORE rows and its DISP rows with is_stack = 1
// Refuses any program other than FD2.LE.
//
// Independent tracking (uses no StackReference, no CallDepthChangeInfo, no Function purge, no
// flow override): from the entry of each game function, walk the instructions over the control
// flow (jumps and fall-through, also outside the function body; calls are not entered) and track
// register values of the form "entry ESP + k" or a constant through each instruction's raw p-code
// (Instruction.getPcode(false)): COPY, INT_ADD, INT_SUB, INT_MULT of known values; anything else
// makes the output unknown; memory is never tracked. Flow types are the instruction's own
// (InstructionPrototype.getFlowType), not Ghidra's flow override.
//   CALL: after the instruction's p-code, ESP gets back what the p-code itself pushed (4 for CALL,
//   0 for INT n) plus the callee's purge; only ESP and EBP keep their value.
//   purge of a code address: n of every RET n reachable from it without entering calls; exactly
//   one value is required, otherwise the purge is unknown.
//   indirect CALL (the instruction's own flow type is computed; a flow reference Ghidra may have
//   stored on it is not used), CALL dword ptr [index*scale + table]: in a relocatable image
//   every stored code address carries an LE fixup, and so does the table address inside the
//   instruction. The table address is the dword stored at the one fixup site inside the call
//   instruction; the candidate targets are the maximal run of fixup sites holding instruction
//   addresses at table + 4k (k = ..., -1, 0, 1, ...) through k = 0. A candidate with no reachable
//   RET never returns and does not count; every other candidate must have a known purge and all
//   of them the same one, which is the call's purge. Everything reached after an indirect call
//   carries note "ind".
//   merge: ESP must agree (a disagreement is an issue and that path stops there); every other
//   register, EBP included, keeps only an equal value.
// Each stack operand reached by the walk is evaluated on the state before its instruction; an
// address with an unknown index register is evaluated again with the index taken as 0 (note
// "idx"). Offsets are relative to the walker's entry ESP (return address at 0).
//
// Output (UTF-8, LF, tab separated, header line first). Addresses are 8-digit lowercase hex as in
// tools/universe/; "?" is an unknown value.
//
// walk.tsv -- one row per (walker, stack operand reached by its walk):
//   walker host instr opidx esp ebp offset note text
//   host = function containing the instruction; esp / ebp = before the instruction; offset = the
//   operand address ("?" when it is not entry ESP + k); note = comma list of idx / ind.
// ghidra.tsv -- one row per stack operand of raw.tsv:
//   host instr opidx rw stkref refs cd_depth override rerun text
//   rw = R / W / RW / LEA; stkref = stack reference offsets Ghidra stored on the operand (comma
//   list, empty when none); refs = the other references of the operand as type:target;
//   cd_depth = CallDepthChangeInfo depth before the instruction; override = flow override;
//   rerun = stack reference offsets after Ghidra's own stack analysis is rerun on the current
//   state (below).
// purges.tsv -- one row per function of the program:
//   func entry stored rerun
//   stored = Function.getStackPurgeSize before the rerun, rerun = after it ("?" unknown).
//
// Analysis rerun: to tell a stored stack reference that is merely stale from one Ghidra's
// analysis does not produce, the script reruns NewFunctionStackAnalysisCmd (the stack analysis
// the x86 "Stack" analyzer applies) on every function of the program, twice in entry order so the
// second pass sees every callee purge the first one set, and reads the stack references and
// purges it leaves. This happens after everything above has been read, inside a transaction that
// is ended without commit, so nothing of it is kept.
// calls.tsv -- one row per (walker, call instruction reached):
//   walker host instr kind target callee pushed purge ghidra_purge esp text
//   kind = direct / indirect / interrupt; callee = function at the target ("-" none);
//   pushed = what the p-code pushed; purge = the purge used (or the problem); ghidra_purge =
//   Function.getStackPurgeSize of the callee ("?" unknown, "-" none); esp = before the call.
// exits.tsv -- one row per (walker, edge leaving the walker's body; jumps and fall-through):
//   walker from to to_host to_is_entry esp to_purge text
//   esp = after the instruction; to_purge = purge of the target ("no RET" when no RET is reachable
//   from it without entering calls)
// funcs.tsv -- one row per game function:
//   func entry rets issues ebp_frame sub_esp
//   rets = RET address=ESP before it, comma list; issues = " | " list (ESP conflict at a merge,
//   unknown purge, call to a callee with no reachable RET, unresolved indirect jump, ESP unknown
//   at a RET, no instruction); ebp_frame = 1 when an instruction copies ESP into EBP; sub_esp =
//   1 when an instruction lowers ESP by a constant without storing (SUB ESP,imm, not PUSH).
// overrides.tsv -- one row per instruction of a game function with a flow override:
//   func instr override raw_flow flow text
// fixup_purge.tsv -- one row per LE fixup site whose stored dword is an instruction start:
//   site target tfunc tentry purge
// tables.tsv -- one row per indirect call instruction reached by a walk:
//   instr host table first last targets purges purge text
//   table = the table address ("-" when the instruction does not hold exactly one fixup);
//   first / last = the run of candidate fixup sites; targets = their count; purges = purge value
//   (or problem) = count, " | " list; purge = the purge the call gets (or the problem).
import ghidra.app.cmd.function.CallDepthChangeInfo;
import ghidra.app.cmd.function.NewFunctionStackAnalysisCmd;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.pcode.*;
import ghidra.program.model.reloc.Relocation;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class FrameFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private static final String IND = "flag:ind";   // state key: reached after an indirect call

	/** Abstract value: rel -> entry ESP + v, otherwise the constant v. */
	private static final class Val {
		final boolean rel;
		final long v;
		Val(boolean rel, long v) { this.rel = rel; this.v = v; }
		boolean same(Val o) { return o != null && o.rel == rel && o.v == v; }
	}

	private Listing listing;
	private FunctionManager fm;
	private String kESP, kEBP;
	private final Map<Address, Object> purgeMemo = new HashMap<>();   // Long, or String problem
	private final TreeMap<Address, Address> fixupAt = new TreeMap<>();   // site -> stored address
	private final Map<Address, String[]> tableMemo = new HashMap<>();   // call -> tables.tsv columns
	private final Map<Address, Object> tablePurge = new HashMap<>();    // call -> Long or problem

	@Override
	public void run() throws Exception {
		if (!EXPECTED_PROGRAM.equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName()
				+ ", expected " + EXPECTED_PROGRAM);
		}
		String[] args = getScriptArgs();
		if (args.length < 2 || args[0].isBlank() || args[1].isBlank()) {
			throw new IllegalArgumentException("arguments: <output directory> <universe raw.tsv>");
		}
		Path outDir = Paths.get(args[0]);
		Map<Address, TreeMap<Integer, String>> sops = readStackOperands(Paths.get(args[1]));
		listing = currentProgram.getListing();
		fm = currentProgram.getFunctionManager();
		Register esp = currentProgram.getRegister("ESP"), ebp = currentProgram.getRegister("EBP");
		kESP = key(esp);
		kEBP = key(ebp);

		StringBuilder fixups = header("site", "target", "tfunc", "tentry", "purge");
		fixupPurges(fixups);

		StringBuilder walk = header("walker", "host", "instr", "opidx", "esp", "ebp", "offset", "note", "text");
		StringBuilder calls = header("walker", "host", "instr", "kind", "target", "callee", "pushed", "purge",
			"ghidra_purge", "esp", "text");
		StringBuilder exits = header("walker", "from", "to", "to_host", "to_is_entry", "esp", "to_purge", "text");
		StringBuilder funcs = header("func", "entry", "rets", "issues", "ebp_frame", "sub_esp");
		StringBuilder overrides = header("func", "instr", "override", "raw_flow", "flow", "text");
		int nf = 0, nwalk = 0;
		for (Function f : fm.getFunctions(true)) {
			if (!isGame(f)) continue;
			nf++;
			nwalk += walkFunction(f, sops, walk, calls, exits, funcs, esp, ebp);
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				if (ins.getFlowOverride() != FlowOverride.NONE) {
					row(overrides, f.getName(), ins.getAddress(), ins.getFlowOverride(), rawFlow(ins),
						ins.getFlowType(), clean(ins.toString()));
				}
			}
		}

		List<Object[]> gRows = ghidraSide(sops);
		Map<Address, Integer> storedPurge = purgeSizes();
		Map<Address, Integer> rerunPurge;
		int tx = currentProgram.startTransaction("FrameFacts analysis rerun (rolled back)");
		try {
			for (int pass = 0; pass < 2; pass++) {
				for (Function f : fm.getFunctions(true)) {
					new NewFunctionStackAnalysisCmd(f.getEntryPoint(), true).applyTo(currentProgram, monitor);
				}
			}
			rerunPurge = purgeSizes();
			for (Object[] r : gRows) r[8] = stackRefs((Address) r[1], (Integer) r[2]);
		} finally {
			currentProgram.endTransaction(tx, false);
		}
		StringBuilder ghidra = header("host", "instr", "opidx", "rw", "stkref", "refs", "cd_depth", "override", "rerun",
			"text");
		for (Object[] r : gRows) row(ghidra, r);
		StringBuilder purges = header("func", "entry", "stored", "rerun");
		for (Function f : fm.getFunctions(true)) {
			Address e = f.getEntryPoint();
			row(purges, f.getName(), e, depth(storedPurge.get(e)), depth(rerunPurge.get(e)));
		}

		Files.createDirectories(outDir);
		write(outDir, "walk.tsv", walk);
		write(outDir, "ghidra.tsv", ghidra);
		write(outDir, "purges.tsv", purges);
		write(outDir, "calls.tsv", calls);
		write(outDir, "exits.tsv", exits);
		write(outDir, "funcs.tsv", funcs);
		write(outDir, "overrides.tsv", overrides);
		write(outDir, "fixup_purge.tsv", fixups);
		StringBuilder tables = header("instr", "host", "table", "first", "last", "targets", "purges", "purge", "text");
		for (String[] r : new TreeMap<>(tableMemo).values()) row(tables, (Object[]) r);
		write(outDir, "tables.tsv", tables);
		println("funcs=" + nf + " walk_rows=" + nwalk + " stack_operands=" + count(sops)
			+ " indirect_calls=" + tableMemo.size());
	}

	// ------------------------------------------------------------------------------------------
	// input

	/** instruction -> operand index -> rw (R / W / RW / LEA). */
	private Map<Address, TreeMap<Integer, String>> readStackOperands(Path raw) throws Exception {
		Map<Address, TreeMap<Integer, String>> m = new HashMap<>();
		List<String> lines = Files.readAllLines(raw, StandardCharsets.UTF_8);
		if (lines.isEmpty() || !lines.get(0).startsWith("kind\tfunc\tentry\tinstr\tord\t")) {
			throw new IllegalArgumentException("not a universe raw.tsv: " + raw);
		}
		List<String> head = Arrays.asList(lines.get(0).split("\t", -1));
		int cKind = head.indexOf("kind"), cInstr = head.indexOf("instr"), cOrd = head.indexOf("ord"),
			cStack = head.indexOf("is_stack");
		for (String ln : lines.subList(1, lines.size())) {
			String[] c = ln.split("\t", -1);
			String k = c[cKind], rw;
			if (k.equals("SLOAD")) rw = "R";
			else if (k.equals("SSTORE")) rw = "W";
			else if (k.equals("DISP") && c[cStack].equals("1")) rw = "LEA";
			else continue;
			Address a = toAddr(c[cInstr]);
			m.computeIfAbsent(a, x -> new TreeMap<>()).merge(Integer.parseInt(c[cOrd]), rw,
				(x, y) -> x.equals("R") && y.equals("W") ? "RW" : x + y);
		}
		if (m.isEmpty()) throw new IllegalArgumentException("no stack operand in " + raw);
		return m;
	}

	// ------------------------------------------------------------------------------------------
	// purge

	/** The instruction's own flow type, ignoring any flow override. */
	private static FlowType rawFlow(Instruction ins) {
		return ins.getPrototype().getFlowType(ins.getInstructionContext());
	}

	/** n of every RET n reachable from entry without entering calls: Long, or a String problem. */
	private Object purge(Address entry) {
		Object memo = purgeMemo.get(entry);
		if (memo != null) return memo;
		Set<Long> ns = new TreeSet<>();
		String prob = null;
		Deque<Address> wl = new ArrayDeque<>();
		Set<Address> seen = new HashSet<>();
		wl.add(entry);
		while (!wl.isEmpty() && prob == null) {
			Address a = wl.poll();
			if (!seen.add(a)) continue;
			Instruction ins = listing.getInstructionAt(a);
			if (ins == null) { prob = "no instruction at " + a; break; }
			FlowType ft = rawFlow(ins);
			if (ft.isTerminal()) {
				Scalar s = ins.getNumOperands() > 0 ? ins.getScalar(0) : null;
				ns.add(s == null ? 0L : s.getUnsignedValue());
				continue;
			}
			if (ft.isJump()) {
				Address[] fl = ins.getFlows();
				if (ft.isComputed() && fl.length == 0) prob = "unresolved indirect jump at " + a;
				wl.addAll(Arrays.asList(fl));
				if (ft.isConditional()) wl.add(ins.getDefaultFallThrough());
				continue;
			}
			Address ff = ins.getDefaultFallThrough();
			if (ff != null) wl.add(ff);
		}
		Object r;
		if (prob != null) r = prob;
		else if (ns.isEmpty()) r = "no RET";
		else if (ns.size() == 1) r = ns.iterator().next();
		else r = "RET n values " + ns;
		purgeMemo.put(entry, r);
		return r;
	}

	/** Records every fixup site and lists the purge of every fixup target that is an instruction. */
	private void fixupPurges(StringBuilder out) throws Exception {
		Memory mem = currentProgram.getMemory();
		Iterator<Relocation> it = currentProgram.getRelocationTable().getRelocations();
		while (it.hasNext()) {
			Address site = it.next().getAddress();
			fixupAt.put(site, toAddr(mem.getInt(site) & 0xFFFFFFFFL));
		}
		for (Map.Entry<Address, Address> e : fixupAt.entrySet()) {
			Address t = e.getValue();
			if (listing.getInstructionAt(t) == null) continue;
			Function tf = fm.getFunctionContaining(t);
			row(out, e.getKey(), t, name(tf), tf == null ? "-" : (tf.getEntryPoint().equals(t) ? 1 : 0), purge(t));
		}
	}

	/** True when site is a fixup site holding an instruction address. */
	private boolean codeSlot(Address site) {
		Address t = fixupAt.get(site);
		return t != null && listing.getInstructionAt(t) != null;
	}

	/** Purge of an indirect call through a table of fixed-up code addresses (rule at the top). */
	private Object indirectPurge(Instruction ins) {
		Address at = ins.getAddress();
		if (tablePurge.containsKey(at)) return tablePurge.get(at);
		SortedMap<Address, Address> inside = fixupAt.subMap(ins.getMinAddress(), ins.getMaxAddress().next());
		String host = name(fm.getFunctionContaining(at));
		Object p;
		if (inside.size() != 1) {
			p = "call holds " + inside.size() + " fixups";
			tableMemo.put(at, new String[] { at.toString(), host, "-", "-", "-", "0", "-", p.toString(),
				clean(ins.toString()) });
			tablePurge.put(at, p);
			return p;
		}
		Address table = inside.values().iterator().next();
		Address first = table, last = table;
		List<Address> run = new ArrayList<>();
		if (codeSlot(table)) {
			while (codeSlot(first.subtract(4))) first = first.subtract(4);
			while (codeSlot(last.add(4))) last = last.add(4);
			for (Address s = first; s.compareTo(last) <= 0; s = s.add(4)) run.add(s);
		}
		Map<String, Integer> dist = new TreeMap<>();
		Set<Long> known = new TreeSet<>();
		String prob = null;
		for (Address s : run) {
			Object q = purge(fixupAt.get(s));
			dist.merge(String.valueOf(q), 1, Integer::sum);
			if (q instanceof Long) known.add((Long) q);
			else if (!q.equals("no RET") && prob == null) prob = "candidate " + fixupAt.get(s) + ": " + q;
		}
		if (run.isEmpty()) p = "table slot holds no fixed-up code address";
		else if (prob != null) p = prob;
		else if (known.isEmpty()) p = "no RET";
		else if (known.size() > 1) p = "candidates disagree " + known;
		else p = known.iterator().next();
		List<String> ds = new ArrayList<>();
		for (Map.Entry<String, Integer> e : dist.entrySet()) ds.add(e.getKey() + "=" + e.getValue());
		tableMemo.put(at, new String[] { at.toString(), host, table.toString(),
			run.isEmpty() ? "-" : first.toString(), run.isEmpty() ? "-" : last.toString(), String.valueOf(run.size()),
			String.join(" | ", ds), String.valueOf(p), clean(ins.toString()) });
		tablePurge.put(at, p);
		return p;
	}

	// ------------------------------------------------------------------------------------------
	// independent ESP tracking

	private int walkFunction(Function f, Map<Address, TreeMap<Integer, String>> sops, StringBuilder walk,
			StringBuilder calls, StringBuilder exits, StringBuilder funcs, Register esp, Register ebp) {
		String fn = f.getName();
		AddressSetView body = f.getBody();
		List<String> issues = new ArrayList<>();
		List<String> rets = new ArrayList<>();
		boolean ebpFrame = false, subEsp = false;
		for (Instruction bi : listing.getInstructions(body, true)) {
			boolean store = false, subc = false;
			for (PcodeOp op : bi.getPcode(false)) {
				if (op.getOpcode() == PcodeOp.STORE) store = true;
				Varnode o = op.getOutput();
				if (o == null || !o.isRegister() || o.getSize() != 4) continue;
				if (op.getOpcode() == PcodeOp.COPY && o.getAddress().equals(ebp.getAddress())
						&& op.getInput(0).isRegister() && op.getInput(0).getAddress().equals(esp.getAddress())
						&& op.getInput(0).getSize() == 4) ebpFrame = true;
				if (op.getOpcode() == PcodeOp.INT_SUB && o.getAddress().equals(esp.getAddress())
						&& op.getInput(1).isConstant()) subc = true;
			}
			if (subc && !store) subEsp = true;
		}

		Map<Address, Map<String, Val>> in = new HashMap<>();
		Deque<Address> wl = new ArrayDeque<>();
		Map<String, Val> s0 = new HashMap<>();
		s0.put(kESP, new Val(true, 0));
		in.put(f.getEntryPoint(), s0);
		wl.add(f.getEntryPoint());
		Map<Address, String> callRows = new TreeMap<>();
		Set<String> exitRows = new TreeSet<>();
		while (!wl.isEmpty()) {
			Address a = wl.poll();
			Instruction ins = listing.getInstructionAt(a);
			if (ins == null) { issues.add("no instruction at " + a); continue; }
			Map<String, Val> st = new HashMap<>(in.get(a));
			FlowType ft = rawFlow(ins);
			List<Address> succ = new ArrayList<>();
			Val espBefore = st.get(kESP);
			exec(ins, st);
			if (ft.isCall()) {
				Address[] fl = ins.getFlows();
				Val espAfter = st.get(kESP);
				Long pushed = (espBefore != null && espAfter != null && espBefore.rel && espAfter.rel)
					? espBefore.v - espAfter.v : null;
				String kind;
				Object p;
				String callee = "-", gp = "-", target = "-";
				if (!ft.isComputed() && fl.length == 1) {
					kind = "direct";
					target = fl[0].toString();
					p = purge(fl[0]);
					Function cf = fm.getFunctionAt(fl[0]);
					if (cf != null) {
						callee = cf.getName();
						gp = depth(cf.getStackPurgeSize());
					}
				} else if (fl.length == 0 && pushed != null && pushed == 0) {
					kind = "interrupt";   // INT n: IRET restores ESP, nothing to purge
					p = 0L;
				} else {
					kind = "indirect";
					p = indirectPurge(ins);
				}
				StringBuilder cr = new StringBuilder();
				row(cr, fn, name(fm.getFunctionContaining(a)), a, kind, target, callee, pushed == null ? "?" : pushed,
					p, gp, fmt(espBefore), clean(ins.toString()));
				callRows.put(a, cr.toString());
				if (p instanceof Long) {
					Val keepEbp = st.get(kEBP);
					boolean ind = st.containsKey(IND) || kind.equals("indirect");
					st.keySet().removeIf(k -> k.startsWith("register:"));
					if (espAfter != null && pushed != null) {
						st.put(kESP, new Val(espAfter.rel, espAfter.v + pushed + (Long) p));
					}
					if (keepEbp != null) st.put(kEBP, keepEbp);
					if (ind) st.put(IND, new Val(false, 1));
					succ.add(ins.getDefaultFallThrough());
				} else if (p.equals("no RET")) {
					// the callee never returns; nothing follows the call
				} else {
					issues.add("purge unknown at " + a + ": " + p);
					Val keepEbp = st.get(kEBP);
					st.keySet().removeIf(k -> k.startsWith("register:"));
					if (keepEbp != null) st.put(kEBP, keepEbp);
					succ.add(ins.getDefaultFallThrough());
				}
			} else if (ft.isTerminal()) {
				Val e = in.get(a).get(kESP);
				rets.add(a + "=" + fmt(e));
				if (e == null) issues.add("ESP unknown at RET " + a);
			} else if (ft.isJump()) {
				Address[] fl = ins.getFlows();
				if (ft.isComputed() && fl.length == 0) issues.add("unresolved indirect jump at " + a);
				succ.addAll(Arrays.asList(fl));
				if (ft.isConditional()) succ.add(ins.getDefaultFallThrough());
			} else {
				succ.add(ins.getDefaultFallThrough());
			}
			for (Address t : succ) {
				if (t == null) continue;
				if (body.contains(a) && !body.contains(t)) {
					Function th = fm.getFunctionContaining(t);
					exitRows.add(fn + "\t" + a + "\t" + t + "\t" + name(th) + "\t"
						+ (th != null && th.getEntryPoint().equals(t) ? 1 : 0) + "\t" + fmt(st.get(kESP)) + "\t"
						+ purge(t) + "\t" + clean(ins.toString()));
				}
				Map<String, Val> old = in.get(t);
				if (old == null) {
					in.put(t, new HashMap<>(st));
					wl.add(t);
					continue;
				}
				if (!fmt(old.get(kESP)).equals(fmt(st.get(kESP)))) {
					issues.add("ESP conflict at " + t + ": " + fmt(old.get(kESP)) + " vs " + fmt(st.get(kESP))
						+ " (from " + a + ")");
					continue;
				}
				boolean changed = false;
				Iterator<Map.Entry<String, Val>> it = old.entrySet().iterator();
				while (it.hasNext()) {
					Map.Entry<String, Val> e = it.next();
					if (e.getKey().equals(IND)) continue;
					if (!e.getValue().same(st.get(e.getKey()))) { it.remove(); changed = true; }
				}
				if (st.containsKey(IND) && !old.containsKey(IND)) { old.put(IND, st.get(IND)); changed = true; }
				if (changed) wl.add(t);
			}
		}
		for (String r : callRows.values()) calls.append(r);
		for (String r : exitRows) exits.append(r).append('\n');

		int n = 0;
		List<Address> addrs = new ArrayList<>(in.keySet());
		Collections.sort(addrs);
		for (Address a : addrs) {
			TreeMap<Integer, String> opi = sops.get(a);
			if (opi == null) continue;
			Instruction ins = listing.getInstructionAt(a);
			Map<String, Val> st = in.get(a);
			for (int i : opi.keySet()) {
				String note = "";
				Val v = operandAddress(ins, i, st, false);
				if (v == null || !v.rel) {
					Val vz = operandAddress(ins, i, st, true);
					if (vz != null && vz.rel) { v = vz; note = "idx"; }
				}
				if (st.containsKey(IND)) note = note.isEmpty() ? "ind" : note + ",ind";
				row(walk, fn, name(fm.getFunctionContaining(a)), a, i, fmt(st.get(kESP)), fmt(st.get(kEBP)),
					v != null && v.rel ? String.valueOf(v.v) : "?", note, clean(ins.toString()));
				n++;
			}
		}
		Collections.sort(rets);
		row(funcs, fn, f.getEntryPoint(), String.join(",", rets), String.join(" | ", issues),
			ebpFrame ? 1 : 0, subEsp ? 1 : 0);
		return n;
	}

	/** Operand i's address on state st; with zeroIdx every unknown register input is taken as 0. */
	private Val operandAddress(Instruction ins, int i, Map<String, Val> st, boolean zeroIdx) {
		PcodeOp[] opc = ins.getPcode(i);
		if (opc == null || opc.length == 0) {
			Object[] ob = ins.getOpObjects(i);
			if (ob.length != 1 || !(ob[0] instanceof Register)) return null;
			Register r = (Register) ob[0];
			Val v = st.get(key(r));
			return v == null && zeroIdx ? null : v;
		}
		Map<String, Val> t = new HashMap<>(st);
		if (zeroIdx) {
			for (PcodeOp op : opc) {
				for (Varnode x : op.getInputs()) {
					if (x.isRegister() && get(t, x) == null) t.put(key(x), new Val(false, 0));
				}
			}
		}
		for (PcodeOp op : opc) setOut(t, op.getOutput(), eval(op, t));
		return get(t, opc[opc.length - 1].getOutput());
	}

	private static String key(Register r) {
		return "register:" + r.getAddress().getOffset() + ":" + r.getMinimumByteSize();
	}

	private static String key(Varnode v) {
		return v.getAddress().getAddressSpace().getName() + ":" + v.getOffset() + ":" + v.getSize();
	}

	private static Val get(Map<String, Val> st, Varnode v) {
		if (v.isConstant()) return new Val(false, (int) v.getOffset());
		return st.get(key(v));
	}

	private static void setOut(Map<String, Val> st, Varnode o, Val val) {
		if (o == null) return;
		if (o.isRegister()) {
			// a write invalidates every tracked register overlapping it
			long a = o.getOffset(), b = a + o.getSize();
			st.keySet().removeIf(k -> {
				String[] p = k.split(":");
				if (!p[0].equals("register")) return false;
				long x = Long.parseLong(p[1]), y = x + Long.parseLong(p[2]);
				return x < b && a < y;
			});
		}
		// only registers and per-instruction uniques are tracked, and only as 32-bit values
		if (val != null && (o.isRegister() || o.isUnique()) && o.getSize() == 4) st.put(key(o), val);
		else st.remove(key(o));
	}

	private static Val eval(PcodeOp op, Map<String, Val> st) {
		int oc = op.getOpcode();
		if (oc == PcodeOp.COPY) return get(st, op.getInput(0));
		if (oc != PcodeOp.INT_ADD && oc != PcodeOp.INT_SUB && oc != PcodeOp.INT_MULT) return null;
		Val a = get(st, op.getInput(0)), b = get(st, op.getInput(1));
		if (a == null || b == null) return null;
		if (oc == PcodeOp.INT_ADD) {
			if (a.rel && b.rel) return null;
			return new Val(a.rel || b.rel, (int) (a.v + b.v));
		}
		if (oc == PcodeOp.INT_SUB) {
			if (b.rel && !a.rel) return null;
			return new Val(a.rel && !b.rel, (int) (a.v - b.v));
		}
		if (a.rel || b.rel) return null;
		return new Val(false, (int) (a.v * b.v));
	}

	/** Runs one instruction's raw p-code on st (registers persist, uniques are per instruction). */
	private static void exec(Instruction ins, Map<String, Val> st) {
		for (PcodeOp op : ins.getPcode(false)) setOut(st, op.getOutput(), eval(op, st));
		st.keySet().removeIf(k -> k.startsWith("unique:"));
	}

	// ------------------------------------------------------------------------------------------
	// Ghidra's own frame analysis

	/** ghidra.tsv rows of the stored state; column 8 (rerun) is filled in later. */
	private List<Object[]> ghidraSide(Map<Address, TreeMap<Integer, String>> sops) throws Exception {
		List<Object[]> out = new ArrayList<>();
		ReferenceManager rm = currentProgram.getReferenceManager();
		Function cdFunc = null;
		CallDepthChangeInfo cd = null;
		List<Address> addrs = new ArrayList<>(sops.keySet());
		Collections.sort(addrs);
		for (Address a : addrs) {
			Instruction ins = listing.getInstructionAt(a);
			Function f = fm.getFunctionContaining(a);
			if (ins == null || f == null) throw new IllegalStateException("stack operand outside a function at " + a);
			if (f != cdFunc) { cdFunc = f; cd = new CallDepthChangeInfo(f, monitor); }
			String depth = depth(cd.getDepth(a));
			for (Map.Entry<Integer, String> e : sops.get(a).entrySet()) {
				List<String> other = new ArrayList<>();
				for (Reference r : rm.getReferencesFrom(a, e.getKey())) {
					if (!(r instanceof StackReference)) other.add(r.getReferenceType() + ":" + r.getToAddress());
				}
				out.add(new Object[] { f.getName(), a, e.getKey(), e.getValue(), stackRefs(a, e.getKey()),
					String.join(",", other), depth, ins.getFlowOverride(), null, clean(ins.toString()) });
			}
		}
		return out;
	}

	/** Stack reference offsets on operand i of the instruction at a, comma list. */
	private String stackRefs(Address a, int i) {
		List<String> so = new ArrayList<>();
		for (Reference r : currentProgram.getReferenceManager().getReferencesFrom(a, i)) {
			if (r instanceof StackReference) so.add(String.valueOf(((StackReference) r).getStackOffset()));
		}
		return String.join(",", so);
	}

	private Map<Address, Integer> purgeSizes() {
		Map<Address, Integer> m = new HashMap<>();
		for (Function f : fm.getFunctions(true)) m.put(f.getEntryPoint(), f.getStackPurgeSize());
		return m;
	}

	private static String depth(Integer d) {
		return d == null || d == Function.UNKNOWN_STACK_DEPTH_CHANGE || d == Function.INVALID_STACK_DEPTH_CHANGE
			? "?" : String.valueOf(d);
	}

	// ------------------------------------------------------------------------------------------
	// helpers

	private static boolean isGame(Function f) {
		return f.getName().startsWith("fd2_") || f.getName().equals("main");
	}

	private static int count(Map<Address, TreeMap<Integer, String>> m) {
		int n = 0;
		for (TreeMap<Integer, String> v : m.values()) n += v.size();
		return n;
	}

	private static String fmt(Val v) {
		return v == null ? "?" : (v.rel ? String.valueOf(v.v) : "c" + v.v);
	}

	private static String name(Function f) {
		return f == null ? "-" : f.getName();
	}

	private static String clean(String s) {
		return s == null || s.isEmpty() ? "-" : s.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
	}

	private static StringBuilder header(String... cols) {
		return new StringBuilder(String.join("\t", cols)).append('\n');
	}

	private static void row(StringBuilder out, Object... cols) {
		for (int i = 0; i < cols.length; i++) {
			if (i > 0) out.append('\t');
			out.append(cols[i]);
		}
		out.append('\n');
	}

	private static void write(Path dir, String name, StringBuilder s) throws Exception {
		Files.write(dir.resolve(name), s.toString().getBytes(StandardCharsets.UTF_8));
	}
}
