// Evidence facts of FD2.LE for the immediates and the address sources of the universe (the keys
// of tools/universe/). Read-only: the program is not modified. No row says what a value or an
// access means; every column is an instruction / load-format fact or a decompiler observation.
//
// Run through Ghidra MCP (see tools/evidence/_index.md). Arguments, both required (the script is
// copied to ~/ghidra_scripts before it runs, so it cannot find the repo from its own path):
//   1. output directory
//   2. raw.tsv of tools/universe/ (EnumerateUniverse.java)
// Refuses any program other than FD2.LE.
//
// Output (UTF-8, LF, tab separated, header line first). Addresses are 8-digit lowercase hex as in
// tools/universe/.
//
// imm_raw.tsv -- one row per IMM row of raw.tsv, in raw.tsv order:
//   func instr opidx mnem value size fixup fact op subject how check text
//   (value, size: from the operand objects of the instruction; check carries " released=<n>"
//   and possibly " beyond" for a PUSH argument, see pushUse)
//   fixup   the target of the LE fixup (Ghidra relocation) whose 4 bytes are the operand's bytes
//           (the operand is the last one and fills the instruction's last 4 bytes, and the stored
//           dword equals the value), as describe() below; empty when none
//   fact    the closed instruction-encoding fact of the operand, empty when none:
//             fact_fixup       a fixup covers it (above)
//             fact_stack_adj   operand 1 of an instruction whose operand 0 is ESP and whose
//                              p-code writes ESP = ESP +/- the value (ADD / SUB ESP,imm)
//             fact_chk_stack   operand of a PUSH imm whose fall-through instruction calls __CHK
//             fact_ret_n       operand of a terminal (return) instruction
//   op subject how check   the use site found for an operand with no fact (empty for the
//           others); op = family of the using operation, subject = what the value is used with,
//           how = method, check = decompiler cross-check of a PUSH argument; the methods and the
//           subject syntax are in tools/evidence/fields.md
// edges.tsv -- value-flow edges between non-constant subjects seen in the decompiler output:
//   func instr kind from to       kind = store / arg / ret / cmp
// addr_raw.tsv -- one row per LOAD / STORE / ABSR / ABSW / DISP row of raw.tsv with is_stack = 0,
// in raw.tsv order:
//   kind func instr ord size form terms addr labels inner dynamic item text
//   form    the linear form of the address (LOAD / STORE pointer, DISP = the LEA result), from
//           the abstract interpretation below; TOP = paths disagree, UNREACHED = not reached;
//           for ABSR / ABSW it is A:<address>
//   terms   for each G / A term of the form: <term>=describe(address of the term)
//   addr labels inner dynamic item   ABSR / ABSW only: the address; every stored symbol at it
//           (primary first, then the others by name); every stored symbol at address+1 ..
//           address+size-1 as name@+k; the dynamic symbols Ghidra makes up at those addresses
//           (DAT_ / LAB_ names, name[k] / name+k inside a data item; they are not labels) as
//           name@+k, k = 0 for the address itself; the defined data containing the address as
//           name@start+offset/length:type (empty when there is none)
// funcs.tsv -- one row per game function: func entry instrs reached ext_entries iterations
// chk.tsv -- one row per CALL __CHK in a game function: func instr prev_instr prev_text
// fixups.tsv -- one row per LE fixup (Ghidra relocation) whose site is inside an instruction of a
//   game function: func instr pos stored length text   (pos = site - instruction address,
//   stored = the dword at the site, length = instruction length)
//
// describe(a): the primary symbol at a; else name@start+offset of the defined data containing a;
// else "none".
//
// Abstract interpretation (address forms; facts only, no rule is applied here): per game
// function, over the instruction-level control flow inside the function body (the instruction's
// own flow, not Ghidra's flow override; calls are not entered), every general register is a
// linear form  sum(coef * term) + c  with terms
//   G:<a>        the 4-byte value read directly from static address a
//   A:<a>        a 4-byte constant that an LE fixup inside the instruction stores (a static address)
//   O:<ins>:<x>  an opaque value defined at instruction ins (anything not modelled)
//   J:<ins>:<r>  an unknown integer: how often a path stepped register r before ins, a place where
//                paths join with constants that differ (coef = gcd of the differences, c reduced
//                into [0, coef)). Each register has its own, so two of them never cancel out
//   STK          a value derived from ESP
// Modelled instructions: MOV LEA ADD SUB INC DEC SHL IMUL XOR, through their p-code ops COPY,
// INT_ADD, INT_SUB, INT_MULT by a constant, INT_LEFT by a constant, INT_ZEXT / INT_SEXT 4->8,
// SUBPIECE 8->4 at offset 0, INT_XOR of a varnode with itself, and constant folding of AND / OR /
// XOR. Every other op output, every register written by another instruction, every partial
// register write, every register-pointer LOAD and POP gives a fresh O term; after a CALL every
// general register is a fresh O term; an instruction entered from outside the body (a flow from
// another function, or a fall-through from outside) starts with every register TOP. Joins: equal
// forms stay; forms differing only in c get the J term; anything else is TOP. The J terms are found
// by repeating the pass over the function from its entry: a state is set once per pass, by the first
// path to reach the instruction, and every other path into it must fit; what does not fit sets or
// lowers the J coefficient there, or makes it TOP, for the next pass. The last pass has no misfit.
import ghidra.app.decompiler.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.data.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.pcode.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class EvidenceFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private static final char T = '\t';
	private static final String[] GP = {"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"};
	private static final Set<String> MODELLED = new HashSet<>(Arrays.asList(
		"MOV", "LEA", "ADD", "SUB", "INC", "DEC", "SHL", "IMUL", "XOR"));
	private static final Set<String> SHIFTS = new HashSet<>(Arrays.asList("SHL", "SAL", "SHR", "SAR"));
	private static final Set<String> CALLER_SAVED = new HashSet<>(Arrays.asList("EAX", "ECX", "EDX"));

	private Language lang;
	private Listing listing;
	private Memory mem;
	private RelocationTable relocs;
	private SymbolTable symtab;
	private Address chkEntry;

	// per function, for the use-site finder
	private String fnName;
	private HighFunction hf;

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
		lang = currentProgram.getLanguage();
		listing = currentProgram.getListing();
		mem = currentProgram.getMemory();
		relocs = currentProgram.getRelocationTable();
		symtab = currentProgram.getSymbolTable();
		List<String[]> raw = readRaw(Paths.get(args[1]));
		FunctionManager fm = currentProgram.getFunctionManager();
		for (Function f : fm.getFunctions(true)) if (f.getName().equals("__CHK")) chkEntry = f.getEntryPoint();
		if (chkEntry == null) throw new IllegalStateException("no function named __CHK");

		// rows of raw.tsv by function
		Map<String, List<String[]>> immByFn = new LinkedHashMap<>(), addrByFn = new LinkedHashMap<>();
		for (String[] r : raw) {
			if (r[0].equals("IMM")) immByFn.computeIfAbsent(r[1], k -> new ArrayList<>()).add(r);
			else if (isAddrRow(r)) addrByFn.computeIfAbsent(r[1], k -> new ArrayList<>()).add(r);
		}

		StringBuilder imm = header("func", "instr", "opidx", "mnem", "value", "size", "fixup", "fact", "op",
			"subject", "how", "check", "text");
		StringBuilder edges = header("func", "instr", "kind", "from", "to");
		StringBuilder addr = header("kind", "func", "instr", "ord", "size", "form", "terms", "addr", "labels",
			"inner", "dynamic", "item", "text");
		StringBuilder funcs = header("func", "entry", "instrs", "reached", "ext_entries", "iterations");
		StringBuilder chk = header("func", "instr", "prev_instr", "prev_text");
		StringBuilder fixups = header("func", "instr", "pos", "stored", "length", "text");

		DecompInterface di = new DecompInterface();
		di.openProgram(currentProgram);
		int nf = 0, decompFail = 0, nimm = 0, naddr = 0;
		for (Function f : fm.getFunctions(true)) {
			fnName = f.getName();
			if (!(fnName.startsWith("fd2_") || fnName.equals("main"))) continue;
			nf++;
			DecompileResults res = di.decompileFunction(f, 120, monitor);
			hf = res.getHighFunction();
			if (hf == null) {
				decompFail++;
				println("DECOMPILE_FAILED " + fnName + " " + res.getErrorMessage());
			}
			for (String[] r : immByFn.getOrDefault(fnName, List.of())) { immediate(imm, r); nimm++; }
			if (hf != null) edges(edges);
			Map<Address, Map<String, V>> in = interpret(f, funcs);
			for (String[] r : addrByFn.getOrDefault(fnName, List.of())) { address(addr, r, in); naddr++; }
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				Iterator<Relocation> rit = relocs.getRelocations(new AddressSet(ins.getMinAddress(), ins.getMaxAddress()));
				while (rit.hasNext()) {
					Address site = rit.next().getAddress();
					row(fixups, fnName, ins.getAddress(), site.subtract(ins.getMinAddress()),
						String.format("%08x", mem.getInt(site) & 0xffffffffL), ins.getLength(), ins);
				}
				if (!rawFlow(ins).isCall()) continue;
				Address[] fl = ins.getDefaultFlows();
				if (fl.length != 1 || !fl[0].equals(chkEntry)) continue;
				Instruction pv = listing.getInstructionBefore(ins.getAddress());
				row(chk, fnName, ins.getAddress(), pv == null ? "" : pv.getAddress(), pv == null ? "" : pv.toString());
			}
		}
		di.dispose();
		int want = 0;
		for (String[] r : raw) if (r[0].equals("IMM") || isAddrRow(r)) want++;
		if (nimm + naddr != want) {
			throw new IllegalStateException("raw.tsv rows outside game functions: wrote " + (nimm + naddr) + " of " + want);
		}
		Files.createDirectories(outDir);
		write(outDir, "imm_raw.tsv", imm);
		write(outDir, "edges.tsv", edges);
		write(outDir, "addr_raw.tsv", addr);
		write(outDir, "funcs.tsv", funcs);
		write(outDir, "chk.tsv", chk);
		write(outDir, "fixups.tsv", fixups);
		println("funcs=" + nf + " imm=" + nimm + " addr=" + naddr + " decompile_failed=" + decompFail);
	}

	// ------------------------------------------------------------------------------------------
	// input / output

	private List<String[]> readRaw(Path raw) throws Exception {
		List<String> lines = Files.readAllLines(raw, StandardCharsets.UTF_8);
		String want = "kind\tfunc\tentry\tinstr\tord\tmnem\tsize\tregs\tconsts\tis_stack\ttext\towner";
		if (lines.isEmpty() || !lines.get(0).equals(want)) {
			throw new IllegalArgumentException("not a universe raw.tsv: " + raw);
		}
		List<String[]> out = new ArrayList<>();
		for (String ln : lines.subList(1, lines.size())) out.add(ln.split("\t", -1));
		if (out.isEmpty()) throw new IllegalArgumentException("empty raw.tsv: " + raw);
		return out;
	}

	// raw.tsv columns: 0 kind 1 func 2 entry 3 instr 4 ord 5 mnem 6 size 7 regs 8 consts 9 is_stack 10 text 11 owner
	private static boolean isAddrRow(String[] r) {
		return r[9].equals("0") && (r[0].equals("LOAD") || r[0].equals("STORE") || r[0].equals("ABSR")
			|| r[0].equals("ABSW") || r[0].equals("DISP"));
	}

	private static StringBuilder header(String... cols) {
		return new StringBuilder(String.join("\t", cols)).append('\n');
	}

	private static void row(StringBuilder sb, Object... cols) {
		for (int i = 0; i < cols.length; i++) {
			if (i > 0) sb.append(T);
			sb.append(cols[i]);
		}
		sb.append('\n');
	}

	private static void write(Path dir, String name, StringBuilder sb) throws Exception {
		Files.write(dir.resolve(name), sb.toString().getBytes(StandardCharsets.UTF_8));
	}

	private static String hx(long v) { return "0x" + Long.toHexString(v); }

	/** The scalar of an operand. Instruction.getScalar called before the operand objects of the
	 *  instruction object have been built can report a 32-bit scalar for an imm8 / imm16 operand;
	 *  building them first with getOpObjects makes it agree with the operand objects every time. */
	private static Scalar scalarOf(Instruction ins, int i) {
		Object[] objs = ins.getOpObjects(i);
		Scalar s = ins.getScalar(i);
		if (s != null && (objs.length != 1 || !(objs[0] instanceof Scalar)
			|| ((Scalar) objs[0]).bitLength() != s.bitLength())) {
			throw new IllegalStateException("scalar of operand " + i + " at " + ins.getAddress()
				+ " disagrees with its operand objects");
		}
		return s;
	}

	/** The instruction's own flow type, ignoring any flow override. */
	private static FlowType rawFlow(Instruction ins) {
		return ins.getPrototype().getFlowType(ins.getInstructionContext());
	}

	/** Successors over the instruction's own flow: fall-through and jump targets, never call targets. */
	private static List<Address> successors(Instruction ins) {
		List<Address> s = new ArrayList<>();
		FlowType ft = rawFlow(ins);
		Address fall = ins.getDefaultFallThrough();
		if (fall != null && !ft.isTerminal()) s.add(fall);
		if (!ft.isCall()) s.addAll(Arrays.asList(ins.getDefaultFlows()));
		return s;
	}

	private String describe(long off) {
		Address a = toAddr(off);
		Symbol s = symtab.getPrimarySymbol(a);
		if (s != null) return s.getName();
		Data d = listing.getDataContaining(a);
		if (d != null) {
			Symbol b = symtab.getPrimarySymbol(d.getMinAddress());
			return (b == null ? d.getMinAddress().toString() : b.getName()) + "@" + d.getMinAddress()
				+ "+" + hx(off - d.getMinAddress().getOffset());
		}
		return "none";
	}

	// ------------------------------------------------------------------------------------------
	// immediates

	private void immediate(StringBuilder out, String[] r) {
		Address at = toAddr(r[3]);
		Instruction ins = listing.getInstructionAt(at);
		int opi = Integer.parseInt(r[4]);
		if (ins == null) throw new IllegalStateException("no instruction at " + at);
		Scalar s = scalarOf(ins, opi);
		if (s == null || !Long.toHexString(s.getUnsignedValue()).equals(r[8])) {
			throw new IllegalStateException("operand " + opi + " at " + at + " is not the scalar " + r[8]);
		}
		long v = s.getUnsignedValue();
		String mn = ins.getMnemonicString();
		String fix = fixupOf(ins, opi, v);
		List<String> facts = new ArrayList<>();
		if (!fix.isEmpty()) facts.add("fact_fixup");
		if (isStackAdjust(ins, opi, s)) facts.add("fact_stack_adj");
		if (isChkStack(ins)) facts.add("fact_chk_stack");
		if (rawFlow(ins).isTerminal()) facts.add("fact_ret_n");
		String[] u = {"", "", "", ""};
		if (facts.isEmpty()) u = useSite(ins, opi, s);
		row(out, fnName, at, opi, mn, hx(v), s.bitLength() / 8, fix, String.join(",", facts), u[0], u[1], u[2],
			u[3], ins);
	}

	private String fixupOf(Instruction ins, int opi, long v) {
		if (opi != ins.getNumOperands() - 1) return "";
		Iterator<Relocation> it = relocs.getRelocations(new AddressSet(ins.getMinAddress(), ins.getMaxAddress()));
		String found = "";
		while (it.hasNext()) {
			Relocation rel = it.next();
			long pos = rel.getAddress().subtract(ins.getMinAddress());
			if (pos + 4 != ins.getLength()) continue;
			long stored = 0;
			try {
				stored = mem.getInt(rel.getAddress()) & 0xffffffffL;
			} catch (Exception e) {
				throw new IllegalStateException("cannot read fixup site " + rel.getAddress(), e);
			}
			if (stored == (v & 0xffffffffL)) found = describe(v);
		}
		return found;
	}

	private boolean isStackAdjust(Instruction ins, int opi, Scalar s) {
		if (opi != 1 || ins.getNumOperands() != 2) return false;
		Object[] o0 = ins.getOpObjects(0);
		if (o0.length != 1 || !(o0[0] instanceof Register) || !((Register) o0[0]).getName().equals("ESP")) return false;
		Register esp = lang.getRegister("ESP");
		for (PcodeOp op : ins.getPcode()) {
			Varnode o = op.getOutput();
			int oc = op.getOpcode();
			if (o == null || !o.isRegister() || !o.getAddress().equals(esp.getAddress()) || o.getSize() != 4) continue;
			if (oc != PcodeOp.INT_ADD && oc != PcodeOp.INT_SUB) continue;
			Varnode a = op.getInput(0), b = op.getInput(1);
			if (a.isRegister() && a.getAddress().equals(esp.getAddress()) && b.isConstant()
				&& new Matcher(s, false).test(b)) return true;
		}
		return false;
	}

	private boolean isChkStack(Instruction ins) {
		if (!ins.getMnemonicString().equals("PUSH")) return false;
		Address ft = ins.getDefaultFallThrough();
		Instruction nx = ft == null ? null : listing.getInstructionAt(ft);
		if (nx == null || !rawFlow(nx).isCall()) return false;
		Address[] fl = nx.getDefaultFlows();
		return fl.length == 1 && fl[0].equals(chkEntry);
	}

	/** {op, subject, how, check} of an operand with no closed fact. */
	private String[] useSite(Instruction ins, int opi, Scalar s) {
		if (hf == null) return new String[]{"unmatched", "", "no-decompile", ""};
		String mn = ins.getMnemonicString();
		Matcher m = new Matcher(s, SHIFTS.contains(mn));
		if (mn.equals("PUSH")) return pushUse(ins, m, "push");
		if (mn.equals("MOV") && ins.getOperandType(0) == OperandType.REGISTER) {
			String[] c = classifyAt(ins.getAddress(), m);
			if (c != null && !c[0].startsWith("op:")) return new String[]{c[0], c[1], "direct", ""};
			return regUse(ins, ins.getRegister(0), m);
		}
		String[] c = classifyAt(ins.getAddress(), m);
		if (c != null) return new String[]{c[0], c[1], "direct", ""};
		if ((c = classifyNear(ins, m)) != null) return new String[]{c[0], c[1], "near", ""};
		if ((c = fallback(ins)) != null) return new String[]{c[0], c[1], "fallback", ""};
		return new String[]{"unmatched", "", "none", ""};
	}

	/** Which constants stand for the operand value: the value itself, zero- or sign-extended to
	 *  the constant's size (an imm8 of ADD r32,imm8 is sign-extended), or for a shift count n the
	 *  factor 2^n the decompiler may have turned the shift into. */
	private static final class Matcher {
		final long v, vs; final boolean shift;
		Matcher(Scalar s, boolean shift) {
			this.v = s.getUnsignedValue();
			this.vs = s.getSignedValue();
			this.shift = shift;
		}
		boolean test(Varnode c) {
			if (eq(c, v) || eq(c, vs)) return true;
			return shift && v > 0 && v < 32 && eq(c, 1L << v);
		}
		static boolean eq(Varnode c, long x) {
			int sz = Math.min(c.getSize(), 8);
			long mask = sz >= 8 ? -1L : (1L << (8 * sz)) - 1;
			return (c.getOffset() & mask) == (x & mask);
		}
	}

	// ---- subjects

	private String symName(long off) {
		Address a = toAddr(off);
		Symbol s = symtab.getPrimarySymbol(a);
		if (s != null && !s.getName().startsWith("DAT_")) return s.getName();
		Data d = listing.getDataContaining(a);
		if (d != null) {
			Symbol b = symtab.getPrimarySymbol(d.getMinAddress());
			String bn = b != null ? b.getName() : hx(d.getMinAddress().getOffset());
			long delta = off - d.getMinAddress().getOffset();
			return delta == 0 ? bn : bn + "+" + hx(delta);
		}
		return s != null ? s.getName() : hx(off);
	}

	private static DataType pointee(Varnode v) {
		HighVariable h = v.getHigh();
		if (h == null) return null;
		DataType dt = h.getDataType();
		while (dt instanceof TypeDef) dt = ((TypeDef) dt).getBaseDataType();
		if (!(dt instanceof Pointer)) return null;
		DataType t = ((Pointer) dt).getDataType();
		while (t instanceof TypeDef) t = ((TypeDef) t).getBaseDataType();
		return t;
	}

	private static String fieldName(Structure st, long off) {
		DataTypeComponent c = st.getComponentContaining((int) off);
		if (c == null) return st.getName() + ".+" + hx(off);
		String n = c.getFieldName() != null ? c.getFieldName() : "field_" + hx(c.getOffset());
		long d = off - c.getOffset();
		return st.getName() + "." + n + (d != 0 ? "+" + hx(d) : "");
	}

	private static Varnode strip(Varnode v) {
		for (int i = 0; i < 10 && v != null; i++) {
			PcodeOp d = v.getDef();
			if (d == null) break;
			int oc = d.getOpcode();
			if (oc == PcodeOp.CAST || oc == PcodeOp.COPY) v = d.getInput(0); else break;
		}
		return v;
	}

	private String regName(Varnode v) {
		Register r = lang.getRegister(v.getAddress(), v.getSize());
		return r == null ? "" : r.getName();
	}

	/** A pointer value as a memory subject, without the "m:" prefix. */
	private String memSubject(Varnode p, int depth) {
		if (p == null || depth > 20) return "b:?";
		p = strip(p);
		if (p.isConstant()) return "g:" + symName(p.getOffset());
		PcodeOp d = p.getDef();
		if (d != null && d.getOpcode() == PcodeOp.PTRSUB) {
			Varnode base = d.getInput(0), c = d.getInput(1);
			if (base.isConstant() && base.getOffset() == 0 && c.isConstant()) return "g:" + symName(c.getOffset());
			if (base.getAddress().getAddressSpace().getType() == AddressSpace.TYPE_STACK
				|| (base.isRegister() && "ESP".equals(regName(base)))) return "stack";
			DataType t = pointee(base);
			if (t instanceof Structure && c.isConstant()) return "f:" + fieldName((Structure) t, c.getOffset());
			return "b:" + source(base, depth + 1, new HashSet<>()) + "+" + (c.isConstant() ? hx(c.getOffset()) : "?");
		}
		if (d != null && d.getOpcode() == PcodeOp.PTRADD) {
			DataType t = pointee(d.getInput(0));
			if (t instanceof Structure) return "f:" + ((Structure) t).getName() + "[]";
			return memSubject(d.getInput(0), depth + 1) + "[]";
		}
		if (d != null && d.getOpcode() == PcodeOp.INT_ADD) {
			Varnode a = d.getInput(0), b = d.getInput(1);
			if (b.isConstant()) return "b:" + source(a, depth + 1, new HashSet<>()) + "+" + hx(b.getOffset());
			if (a.isConstant()) return "b:" + source(b, depth + 1, new HashSet<>()) + "+" + hx(a.getOffset());
			return "b:" + source(a, depth + 1, new HashSet<>()) + "+?";
		}
		DataType t = pointee(p);
		if (t instanceof Structure) return "f:" + fieldName((Structure) t, 0);
		return "b:" + source(p, depth + 1, new HashSet<>()) + "+0x0";
	}

	/** Where a value was read from. */
	private String source(Varnode v, int depth, Set<Varnode> seen) {
		if (v == null || depth > 30) return "?";
		if (v.isConstant()) return "const";
		if (!seen.add(v)) return "?";
		if (v.isAddress() && v.getAddress().isMemoryAddress() && !v.getAddress().isStackAddress()) {
			return "m:g:" + symName(v.getOffset());
		}
		HighVariable h = v.getHigh();
		PcodeOp d = v.getDef();
		if (d == null) {
			if (h instanceof HighParam) return "param:" + fnName + "#" + ((HighParam) h).getSlot();
			if (h instanceof HighGlobal) return "m:g:" + symName(h.getRepresentative().getOffset());
			return "local:" + fnName + ":" + (h != null ? h.getName() : "?");
		}
		switch (d.getOpcode()) {
			case PcodeOp.COPY: case PcodeOp.CAST: case PcodeOp.INT_ZEXT: case PcodeOp.INT_SEXT:
			case PcodeOp.SUBPIECE: case PcodeOp.INT_2COMP: case PcodeOp.INT_NEGATE: case PcodeOp.INDIRECT:
				return source(d.getInput(0), depth + 1, seen);
			case PcodeOp.INT_AND: case PcodeOp.INT_OR: case PcodeOp.INT_XOR: case PcodeOp.INT_ADD:
			case PcodeOp.INT_SUB: case PcodeOp.INT_RIGHT: case PcodeOp.INT_SRIGHT: case PcodeOp.INT_LEFT:
			case PcodeOp.INT_MULT: case PcodeOp.INT_DIV: case PcodeOp.INT_SDIV: {
				Varnode a = d.getInput(0), b = d.getInput(1);
				if (b.isConstant()) return source(a, depth + 1, seen);
				if (a.isConstant()) return source(b, depth + 1, seen);
				return "expr:" + d.getMnemonic();
			}
			case PcodeOp.LOAD: return "m:" + memSubject(d.getInput(1), depth + 1);
			case PcodeOp.CALL: {
				Function c = getFunctionAt(d.getInput(0).getAddress());
				return "ret:" + (c != null ? c.getName() : hx(d.getInput(0).getOffset()));
			}
			case PcodeOp.CALLIND: return "ret:?ind";
			case PcodeOp.MULTIEQUAL: {
				TreeSet<String> s = new TreeSet<>();
				for (Varnode in : d.getInputs()) {
					String r = source(in, depth + 1, seen);
					if (!r.equals("const") && !r.equals("?")) s.add(r);
				}
				if (s.isEmpty()) return "local:" + fnName + ":" + (h != null ? h.getName() : "?");
				return String.join("|", s);
			}
			case PcodeOp.PTRSUB: case PcodeOp.PTRADD: return "ptr:" + memSubject(v, depth + 1);
			case PcodeOp.PIECE: {
				String lo = source(d.getInput(1), depth + 1, seen);
				if (!lo.equals("const") && !lo.startsWith("expr:") && !lo.equals("?")) return lo;
				return source(d.getInput(0), depth + 1, seen);
			}
			default: return "expr:" + d.getMnemonic();
		}
	}

	private static boolean isCmp(int oc) {
		return oc == PcodeOp.INT_EQUAL || oc == PcodeOp.INT_NOTEQUAL || oc == PcodeOp.INT_LESS
			|| oc == PcodeOp.INT_SLESS || oc == PcodeOp.INT_LESSEQUAL || oc == PcodeOp.INT_SLESSEQUAL;
	}

	/** {op, subject} of a constant that is input k of op. */
	private String[] useOf(PcodeOp op, int k, int depth) {
		int oc = op.getOpcode();
		if (oc == PcodeOp.STORE) return new String[]{"store", "m:" + memSubject(op.getInput(1), 0)};
		if (isCmp(oc)) {
			// reached through a followed variable, the other side may be a constant too (a loop
			// counter compared with its bound): then the subject is the followed variable
			Varnode other = op.getInput(1 - k);
			return new String[]{"cmp", source(other.isConstant() ? op.getInput(k) : other, 0, new HashSet<>())};
		}
		String fam = null;
		switch (oc) {
			case PcodeOp.INT_AND: fam = "and"; break;
			case PcodeOp.INT_OR: fam = "or"; break;
			case PcodeOp.INT_XOR: fam = "xor"; break;
			case PcodeOp.INT_ADD: fam = "add"; break;
			case PcodeOp.INT_SUB: fam = "sub"; break;
			case PcodeOp.INT_MULT: fam = "mul"; break;
			case PcodeOp.INT_DIV: case PcodeOp.INT_SDIV: case PcodeOp.INT_REM: case PcodeOp.INT_SREM: fam = "div"; break;
			case PcodeOp.INT_LEFT: case PcodeOp.INT_RIGHT: case PcodeOp.INT_SRIGHT: fam = "shift"; break;
			case PcodeOp.PTRSUB: case PcodeOp.PTRADD: fam = "ptr"; break;
			default: break;
		}
		if (fam != null && op.getNumInputs() >= 2) {
			Varnode other = op.getInput(k == 0 ? 1 : 0);
			return new String[]{fam, source(other.isConstant() ? op.getInput(k) : other, 0, new HashSet<>())};
		}
		if (oc == PcodeOp.CALL) {
			Function c = getFunctionAt(op.getInput(0).getAddress());
			return new String[]{"arg", "param:" + (c != null ? c.getName() : hx(op.getInput(0).getOffset())) + "#" + (k - 1)};
		}
		if (oc == PcodeOp.CALLIND) return new String[]{"arg", "param:?ind#" + (k - 1)};
		if (oc == PcodeOp.RETURN) return new String[]{"ret", "ret:" + fnName};
		Varnode o = op.getOutput();
		if (oc == PcodeOp.COPY && o != null && o.isAddress() && o.getAddress().isMemoryAddress()
			&& !o.getAddress().isStackAddress()) return new String[]{"store", "m:g:" + symName(o.getOffset())};
		if ((oc == PcodeOp.COPY || oc == PcodeOp.MULTIEQUAL || oc == PcodeOp.CAST || oc == PcodeOp.INT_ZEXT
			|| oc == PcodeOp.INT_SEXT || oc == PcodeOp.SUBPIECE || oc == PcodeOp.INDIRECT) && o != null && depth < 6) {
			Iterator<PcodeOp> it = o.getDescendants();
			while (it.hasNext()) {
				PcodeOp u = it.next();
				for (int j = 0; j < u.getNumInputs(); j++) {
					if (u.getInput(j) != o) continue;
					String[] r = useOf(u, j, depth + 1);
					if (r != null && !r[0].startsWith("op:")) return r;
				}
			}
			HighVariable h = o.getHigh();
			return new String[]{"local", "local:" + fnName + ":" + (h != null ? h.getName() : "?")};
		}
		return new String[]{"op:" + op.getMnemonic(), ""};
	}

	/** The decompiler ops at an instruction with a constant input standing for the value. */
	private String[] classifyAt(Address at, Matcher m) {
		Iterator<PcodeOpAST> it = hf.getPcodeOps(at);
		String[] best = null;
		while (it.hasNext()) {
			PcodeOpAST op = it.next();
			int oc = op.getOpcode();
			for (int k = 0; k < op.getNumInputs(); k++) {
				Varnode in = op.getInput(k);
				if (!in.isConstant() || !m.test(in)) continue;
				if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
				if (oc == PcodeOp.PTRSUB && k == 0) continue;
				if (oc == PcodeOp.PTRADD && k == 2) continue;
				String[] r = useOf(op, k, 0);
				if (best == null || (best[0].startsWith("op:") && !r[0].startsWith("op:"))) best = r;
			}
		}
		return best;
	}

	/** The decompiler may attach the op to a following instruction (a loop-head CMP to its Jcc),
	 *  and rewrites x > c as c < x, so a compare constant may be off by one. */
	private String[] classifyNear(Instruction ins, Matcher m) {
		List<Instruction> near = new ArrayList<>();
		for (Instruction x = ins; near.size() < 3 && x != null; x = next(x)) near.add(x);
		for (Instruction x : near) {
			String[] c = classifyAt(x.getAddress(), m);
			if (c != null && !c[0].startsWith("op:")) return c;
		}
		if (!ins.getMnemonicString().equals("CMP")) return null;
		for (Instruction x : near) {
			String[] c = cmpNear(x.getAddress(), m);
			if (c != null) return c;
		}
		return null;
	}

	private String[] cmpNear(Address at, Matcher m) {
		Iterator<PcodeOpAST> it = hf.getPcodeOps(at);
		while (it.hasNext()) {
			PcodeOpAST op = it.next();
			if (!isCmp(op.getOpcode())) continue;
			for (int k = 0; k < 2; k++) {
				Varnode in = op.getInput(k);
				if (in.isConstant() && (Matcher.eq(in, m.vs + 1) || Matcher.eq(in, m.vs - 1)
					|| Matcher.eq(in, m.v + 1) || Matcher.eq(in, m.v - 1))) return useOf(op, k, 0);
			}
		}
		return null;
	}

	/** The constant was folded away: the subject of a decompiler op of the same family at the
	 *  instruction, or the instruction's own memory operand. */
	private String[] fallback(Instruction ins) {
		String mn = ins.getMnemonicString();
		String fam = mn.equals("CMP") ? "cmp" : mn.equals("TEST") ? "and"
			: (mn.equals("ADD") || mn.equals("SUB")) ? mn.toLowerCase()
			: mn.equals("IMUL") ? "mul" : (mn.equals("AND") || mn.equals("OR") || mn.equals("XOR")) ? mn.toLowerCase()
			: mn.startsWith("MOV") ? "store" : SHIFTS.contains(mn) ? "shift" : null;
		if (fam == null) return null;
		Iterator<PcodeOpAST> it = hf.getPcodeOps(ins.getAddress());
		while (it.hasNext()) {
			PcodeOpAST op = it.next();
			int oc = op.getOpcode();
			boolean ok = fam.equals("cmp") ? isCmp(oc)
				: fam.equals("and") && mn.equals("TEST") ? (oc == PcodeOp.INT_AND || isCmp(oc))
				: (fam.equals("add") || fam.equals("sub")) ? (oc == PcodeOp.INT_ADD || oc == PcodeOp.INT_SUB
					|| oc == PcodeOp.PTRADD || oc == PcodeOp.PTRSUB)
				: fam.equals("mul") ? (oc == PcodeOp.INT_MULT || oc == PcodeOp.PTRADD)
				: fam.equals("store") ? oc == PcodeOp.STORE
				: fam.equals("shift") ? (oc == PcodeOp.INT_LEFT || oc == PcodeOp.INT_RIGHT || oc == PcodeOp.INT_SRIGHT
					|| oc == PcodeOp.INT_MULT || oc == PcodeOp.INT_DIV || oc == PcodeOp.INT_SDIV)
				: (oc == PcodeOp.INT_AND || oc == PcodeOp.INT_OR || oc == PcodeOp.INT_XOR);
			if (!ok) continue;
			if (oc == PcodeOp.STORE) return new String[]{"store", "m:" + memSubject(op.getInput(1), 0)};
			for (Varnode in : op.getInputs()) {
				if (!in.isConstant()) return new String[]{fam, source(in, 0, new HashSet<>())};
			}
		}
		for (int j = 0; j < ins.getNumOperands(); j++) {
			if (!OperandType.isDynamic(ins.getOperandType(j)) && !OperandType.isAddress(ins.getOperandType(j))) continue;
			String rep = ins.getDefaultOperandRepresentation(j);
			if (rep.contains("ESP") || rep.contains("EBP")) return new String[]{fam, "stack:" + fnName};
			Object[] obs = ins.getOpObjects(j);
			for (Object o : obs) {
				if (o instanceof Address) return new String[]{fam, "m:g:" + symName(((Address) o).getOffset())};
				if (o instanceof Scalar && obs.length == 1) return new String[]{fam, "m:g:" + symName(((Scalar) o).getUnsignedValue())};
			}
		}
		return null;
	}

	/** The next instruction on a straight path: fall-through, or the target of an unconditional jump. */
	private Instruction next(Instruction u) {
		FlowType f = rawFlow(u);
		Address ft = u.getDefaultFallThrough();
		if (ft != null && !f.isTerminal()) return listing.getInstructionAt(ft);
		if (f.isJump() && f.isUnConditional()) {
			Address[] fl = u.getDefaultFlows();
			if (fl.length == 1) return listing.getInstructionAt(fl[0]);
		}
		return null;
	}

	private boolean phiHas(Varnode x, Matcher m, int depth) {
		if (x == null || depth > 8) return false;
		if (x.isConstant()) return m.test(x);
		PcodeOp d = x.getDef();
		if (d == null) return false;
		int oc = d.getOpcode();
		if (oc == PcodeOp.MULTIEQUAL || oc == PcodeOp.COPY || oc == PcodeOp.CAST || oc == PcodeOp.INT_ZEXT
			|| oc == PcodeOp.INT_SEXT || oc == PcodeOp.INDIRECT) {
			for (Varnode in : d.getInputs()) if (phiHas(in, m, depth + 1)) return true;
		}
		return false;
	}

	private static int regParamCount(Function c) {
		int n = 0;
		for (Parameter p : c.getParameters()) if (p.isRegisterVariable()) n++;
		return n;
	}

	/** PUSH at u: count the dwords pushed above it along the straight path (a conditional jump
	 *  passed on the way is noted in how) until a CALL consumes it. Which CALL consumes it comes
	 *  from the callee's stack parameter count in Ghidra's prototype; the dwords a passed-over call
	 *  releases come from the instruction facts: the n of the RET n reachable in the callee, plus
	 *  an ADD ESP,k right after the call (handled as an ADD ESP on the path). The slot is the
	 *  dwords above it plus the callee's register parameters; check = the decompiler's CALL input
	 *  at that slot, and released = the dwords the consuming call releases by those facts. */
	private String[] pushUse(Instruction u, Matcher m, String how) {
		int depth = 0;
		boolean branch = false;
		Instruction x = next(u);
		for (int i = 0; i < 120 && x != null; i++, x = next(x)) {
			String mn = x.getMnemonicString();
			String h = how + (branch ? "-branch" : "");
			FlowType xf = rawFlow(x);
			if (xf.isConditional() && xf.isJump()) branch = true;
			if (mn.equals("PUSH")) depth++;
			else if (mn.equals("POP")) {
				if (--depth < 0) return new String[]{"unmatched", "", h + ":popped@" + x.getAddress(), ""};
			} else if ((mn.equals("ADD") || mn.equals("SUB")) && x.getDefaultOperandRepresentation(0).equals("ESP")
				&& x.getNumOperands() == 2 && OperandType.isScalar(x.getOperandType(1))) {
				long k = scalarOf(x, 1).getSignedValue() / 4;   // an imm8 is sign-extended
				depth += mn.equals("SUB") ? k : -k;
				if (depth < 0) return new String[]{"unmatched", "", h + ":released@" + x.getAddress(), ""};
			} else if (xf.isCall()) {
				Address[] fl = x.getDefaultFlows();
				Function c = fl.length == 1 ? getFunctionAt(fl[0]) : null;
				if (c == null) return new String[]{"arg", "param:?ind#" + depth, h, "indirect"};
				long purge = retPurge(c.getEntryPoint());
				if (purge < 0) return new String[]{"unmatched", "", h + ":purge-unknown@" + c.getName(), ""};
				int nstack = c.getParameterCount() - regParamCount(c);
				if (!c.hasVarArgs() && depth >= nstack) {
					// not ours: the callee takes only the dwords above it; callee-purged ones leave now
					depth -= purge / 4;
					if (depth < 0) return new String[]{"unmatched", "", h + ":purged@" + x.getAddress(), ""};
					continue;
				}
				long released = purge / 4;
				Address fa = x.getDefaultFallThrough();
				Instruction after = fa == null ? null : listing.getInstructionAt(fa);
				if (after != null && after.getMnemonicString().equals("ADD") && after.getNumOperands() == 2
					&& after.getDefaultOperandRepresentation(0).equals("ESP") && OperandType.isScalar(after.getOperandType(1))) {
					released += scalarOf(after, 1).getSignedValue() / 4;
				}
				int slot = depth + regParamCount(c);
				String chk = "no-call-op";
				Iterator<PcodeOpAST> it = hf.getPcodeOps(x.getAddress());
				while (it.hasNext()) {
					PcodeOpAST op = it.next();
					if (op.getOpcode() != PcodeOp.CALL) continue;
					if (slot + 1 < op.getNumInputs()) {
						Varnode in = op.getInput(slot + 1);
						chk = in.isConstant() && m.test(in) ? "same" : phiHas(in, m, 0) ? "merged" : "different";
					} else chk = "no-slot";
				}
				// beyond: by the instruction facts the dwords the consuming call releases do not include ours
				return new String[]{"arg", "param:" + c.getName() + "#" + slot, h,
					chk + " released=" + released + (depth >= released ? " beyond" : "")};
			} else {
				boolean writesEsp = false;
				for (Object o : x.getResultObjects()) {
					if (o instanceof Register && ((Register) o).getBaseRegister().getName().equals("ESP")) writesEsp = true;
				}
				if (writesEsp) return new String[]{"unmatched", "", h + ":esp-written@" + x.getAddress(), ""};
			}
		}
		return new String[]{"unmatched", "", how + (branch ? "-branch" : "") + ":no-call", ""};
	}

	private final Map<Address, Long> purgeMemo = new HashMap<>();

	/** n of every RET n reachable from entry without entering calls (instruction facts only, no
	 *  Ghidra purge): the one value, or -1 when there is none or more than one. */
	private long retPurge(Address entry) {
		Long memo = purgeMemo.get(entry);
		if (memo != null) return memo;
		Set<Long> ns = new TreeSet<>();
		Deque<Address> wl = new ArrayDeque<>();
		Set<Address> seen = new HashSet<>();
		wl.add(entry);
		boolean bad = false;
		while (!wl.isEmpty() && !bad) {
			Address a = wl.poll();
			if (!seen.add(a)) continue;
			Instruction ins = listing.getInstructionAt(a);
			if (ins == null) { bad = true; break; }
			FlowType ft = rawFlow(ins);
			if (ft.isTerminal()) {
				ns.add(ins.getNumOperands() > 0 && OperandType.isScalar(ins.getOperandType(0))
					? scalarOf(ins, 0).getUnsignedValue() : 0L);
				continue;
			}
			if (ft.isJump() && ft.isComputed() && ins.getDefaultFlows().length == 0) { bad = true; break; }
			wl.addAll(successors(ins));
		}
		long r = (bad || ns.size() != 1) ? -1 : ns.iterator().next();
		purgeMemo.put(entry, r);
		return r;
	}

	/** Registers as byte ranges of their base register (AL = EAX byte 0, AH = byte 1). */
	private static boolean overlaps(Register a, Register b) {
		if (!a.getBaseRegister().equals(b.getBaseRegister())) return false;
		long ao = a.getOffset(), bo = b.getOffset();
		return ao < bo + b.getMinimumByteSize() && bo < ao + a.getMinimumByteSize();
	}

	private static boolean covers(Register w, Register r) {
		if (!w.getBaseRegister().equals(r.getBaseRegister())) return false;
		long wo = w.getOffset(), ro = r.getOffset();
		return wo <= ro && ro + r.getMinimumByteSize() <= wo + w.getMinimumByteSize();
	}

	private static boolean anyOverlap(Register r, Set<Register> t) {
		for (Register x : t) if (overlaps(r, x)) return true;
		return false;
	}

	private static boolean reads(Instruction u, Set<Register> t) {
		for (Object o : u.getInputObjects()) if (o instanceof Register && anyOverlap((Register) o, t)) return true;
		return false;
	}

	/** t without the registers that some register written by u covers entirely. */
	private static Set<Register> afterWrites(Instruction u, Set<Register> t) {
		Set<Register> out = new HashSet<>(t);
		for (Object o : u.getResultObjects()) {
			if (o instanceof Register) out.removeIf(r -> covers((Register) o, r));
		}
		return out;
	}

	private static String regKey(Address a, Set<Register> t) {
		TreeSet<String> n = new TreeSet<>();
		for (Register r : t) n.add(r.getName());
		return a + ":" + n;
	}

	private static final java.util.regex.Pattern SCALED = java.util.regex.Pattern.compile("^\\*");

	/** How a followed register appears in the memory operands of u: {"memaddr", operand} when it
	 *  appears unscaled in a memory operand's address (a base, or an index with scale 1),
	 *  {"memindex", operand} when only scaled; null when in none. LEA accesses no memory and is
	 *  not looked at here. */
	private static String[] memUse(Instruction u, Set<Register> t) {
		if (u.getMnemonicString().equals("LEA")) return null;
		String scaled = null;
		for (int j = 0; j < u.getNumOperands(); j++) {
			if (!OperandType.isDynamic(u.getOperandType(j))) continue;
			String rep = u.getDefaultOperandRepresentation(j);
			int lb = rep.indexOf('['), rb = rep.lastIndexOf(']');
			if (lb < 0 || rb < lb) continue;
			String in = rep.substring(lb + 1, rb);
			for (Object o : u.getOpObjects(j)) {
				if (!(o instanceof Register) || !anyOverlap((Register) o, t)) continue;
				String name = ((Register) o).getName();
				int at = -1;
				while ((at = in.indexOf(name, at + 1)) >= 0) {
					boolean startOk = at == 0 || !Character.isLetterOrDigit(in.charAt(at - 1));
					int end = at + name.length();
					boolean endOk = end == in.length() || !Character.isLetterOrDigit(in.charAt(end));
					if (!startOk || !endOk) continue;
					if (SCALED.matcher(in.substring(end)).find()) scaled = rep;
					else return new String[]{"memaddr", rep};
				}
			}
		}
		return scaled == null ? null : new String[]{"memindex", scaled};
	}

	/** MOV reg,imm: follow the register to its first reader, breadth first over every path (the
	 *  instruction's own flow, both sides of a conditional jump, calls not entered). A register
	 *  written over entirely stops being followed; after a CALL only callee-saved ones are kept. */
	private String[] regUse(Instruction ins, Register r0, Matcher m) {
		Deque<Object[]> wl = new ArrayDeque<>();
		Set<String> seen = new HashSet<>();
		TreeSet<String> ends = new TreeSet<>();
		Set<Register> t0 = new HashSet<>();
		t0.add(r0);
		for (Address s0 : successors(ins)) wl.add(new Object[]{s0, t0});
		if (wl.isEmpty()) ends.add("path-end");
		int budget = 400;
		while (!wl.isEmpty()) {
			Object[] st = wl.poll();
			Address a = (Address) st[0];
			@SuppressWarnings("unchecked") Set<Register> t = (Set<Register>) st[1];
			if (!seen.add(regKey(a, t))) continue;
			if (--budget < 0) return new String[]{"unmatched", "", "reg:search-limit", ""};
			Instruction u = listing.getInstructionAt(a);
			if (u == null) { ends.add("no-instruction"); continue; }
			String mn = u.getMnemonicString();
			FlowType ft = rawFlow(u);
			if (ft.isCall()) {
				Address[] fl = u.getDefaultFlows();
				Function c = fl.length == 1 ? getFunctionAt(fl[0]) : null;
				if (c != null) {
					Parameter[] ps = c.getParameters();
					for (int k = 0; k < ps.length; k++) {
						if (ps[k].isRegisterVariable() && anyOverlap(ps[k].getRegister(), t)) {
							return new String[]{"arg", "param:" + c.getName() + "#" + k, "reg", ""};
						}
					}
				}
				Set<Register> kept = new HashSet<>(t);
				kept.removeIf(r -> CALLER_SAVED.contains(r.getBaseRegister().getName()));
				if (kept.isEmpty()) { ends.add("at-call:" + (c != null ? c.getName() : "?ind")); continue; }
				for (Address s1 : successors(u)) wl.add(new Object[]{s1, kept});
				continue;
			}
			if (ft.isTerminal()) {
				for (Register r : t) {
					if (r.getBaseRegister().getName().equals("EAX")) return new String[]{"ret", "ret:" + fnName, "reg", ""};
				}
				ends.add("at-ret");
				continue;
			}
			if (reads(u, t)) {
				if (mn.equals("PUSH")) return pushUse(u, m, "reg+push");
				String[] mu = memUse(u, t);
				if (mu != null) return new String[]{mu[0], mu[1], "reg", ""};
				if (mn.equals("MOV") && u.getNumOperands() == 2 && u.getOperandType(0) == OperandType.REGISTER
					&& u.getOperandType(1) == OperandType.REGISTER && t.contains(u.getRegister(1))) {
					Set<Register> t2 = afterWrites(u, t);
					t2.add(u.getRegister(0));
					for (Address s1 : successors(u)) wl.add(new Object[]{s1, t2});
					continue;
				}
				String[] c = classifyAt(u.getAddress(), m);
				if (c != null) return new String[]{c[0], c[1], "reg", ""};
				if ((c = classifyNear(u, m)) != null) return new String[]{c[0], c[1], "reg-near", ""};
				if ((c = fallback(u)) != null) return new String[]{c[0], c[1], "reg-fallback", ""};
				return new String[]{"unmatched", "", "reg:read-by-" + mn + "@" + u.getAddress(), ""};
			}
			Set<Register> t2 = afterWrites(u, t);
			if (t2.isEmpty()) { ends.add("overwritten"); continue; }
			List<Address> succ = successors(u);
			if (succ.isEmpty()) ends.add("path-end");
			for (Address s1 : succ) wl.add(new Object[]{s1, t2});
		}
		return new String[]{"dead", String.join(",", ends), "reg", ""};
	}

	/** Value-flow edges among non-constant subjects of the current function. */
	private void edges(StringBuilder out) {
		Iterator<PcodeOpAST> it = hf.getPcodeOps();
		while (it.hasNext()) {
			PcodeOpAST op = it.next();
			int oc = op.getOpcode();
			Address at = op.getSeqnum().getTarget();
			Varnode o = op.getOutput();
			if (oc == PcodeOp.STORE && !op.getInput(2).isConstant()) {
				row(out, fnName, at, "store", source(op.getInput(2), 0, new HashSet<>()), "m:" + memSubject(op.getInput(1), 0));
			} else if (oc == PcodeOp.COPY && o.isAddress() && o.getAddress().isMemoryAddress()
				&& !o.getAddress().isStackAddress() && !op.getInput(0).isConstant()) {
				row(out, fnName, at, "store", source(op.getInput(0), 0, new HashSet<>()), "m:g:" + symName(o.getOffset()));
			} else if (oc == PcodeOp.CALL) {
				Function c = getFunctionAt(op.getInput(0).getAddress());
				String cn = c != null ? c.getName() : hx(op.getInput(0).getOffset());
				for (int k = 1; k < op.getNumInputs(); k++) {
					if (!op.getInput(k).isConstant()) {
						row(out, fnName, at, "arg", source(op.getInput(k), 0, new HashSet<>()), "param:" + cn + "#" + (k - 1));
					}
				}
			} else if (oc == PcodeOp.RETURN && op.getNumInputs() > 1 && !op.getInput(1).isConstant()) {
				row(out, fnName, at, "ret", source(op.getInput(1), 0, new HashSet<>()), "ret:" + fnName);
			} else if (isCmp(oc) && !op.getInput(0).isConstant() && !op.getInput(1).isConstant()) {
				row(out, fnName, at, "cmp", source(op.getInput(0), 0, new HashSet<>()), source(op.getInput(1), 0, new HashSet<>()));
			}
		}
	}

	// ------------------------------------------------------------------------------------------
	// address forms

	static final class V {
		final TreeMap<String, Long> t; final long c; final boolean top;
		V(TreeMap<String, Long> t, long c, boolean top) { this.t = t; this.c = c; this.top = top; }
		static final V TOP = new V(new TreeMap<>(), 0, true);
		static V cst(long c) { return new V(new TreeMap<>(), c, false); }
		static V term(String id) { TreeMap<String, Long> m = new TreeMap<>(); m.put(id, 1L); return new V(m, 0, false); }
		boolean isConst() { return !top && t.isEmpty(); }
		@Override public boolean equals(Object o) {
			if (!(o instanceof V)) return false;
			V v = (V) o;
			return top == v.top && (top || (c == v.c && t.equals(v.t)));
		}
		@Override public int hashCode() { return top ? 1 : t.hashCode() * 31 + Long.hashCode(c); }
		@Override public String toString() {
			if (top) return "TOP";
			StringBuilder s = new StringBuilder();
			for (Map.Entry<String, Long> e : t.entrySet()) {
				s.append(e.getValue() == 1 ? "" : e.getValue() + "*").append(e.getKey()).append(" + ");
			}
			s.append(c < 0 ? "-0x" + Long.toHexString(-c) : "0x" + Long.toHexString(c));
			return s.toString();
		}
	}

	private static long gcd(long a, long b) {
		a = Math.abs(a); b = Math.abs(b);
		while (b != 0) { long r = a % b; a = b; b = r; }
		return a;
	}

	private static V add(V a, V b) {
		if (a.top || b.top) return V.TOP;
		TreeMap<String, Long> m = new TreeMap<>(a.t);
		for (Map.Entry<String, Long> e : b.t.entrySet()) {
			long k = m.getOrDefault(e.getKey(), 0L) + e.getValue();
			if (k == 0) m.remove(e.getKey()); else m.put(e.getKey(), k);
		}
		return new V(m, a.c + b.c, false);
	}

	private static V mul(V a, long k) {
		if (a.top) return V.TOP;
		TreeMap<String, Long> m = new TreeMap<>();
		if (k != 0) for (Map.Entry<String, Long> e : a.t.entrySet()) m.put(e.getKey(), e.getValue() * k);
		return new V(m, a.c * k, false);
	}

	/** The form a, reaching a join with J term jid of coefficient g: a without its own jid term, plus
	 *  g * jid, the constant reduced. g = null leaves the form alone, 0 is TOP. */
	private static V atJoin(V a, String jid, Long g) {
		if (g == null || a.top) return a;
		if (g == 0) return V.TOP;
		TreeMap<String, Long> t = new TreeMap<>(a.t);
		t.put(jid, g);
		return new V(t, Math.floorMod(a.c, g), false);
	}

	/** Whether every value of b is a value of the form a held at a join with J term jid: null when it
	 *  is, else the J coefficient that would hold both (0 = none, TOP). */
	private static Long misfit(V a, V b, String jid) {
		if (a.top || a.equals(b)) return null;
		if (b.top) return 0L;
		TreeMap<String, Long> ta = new TreeMap<>(a.t), tb = new TreeMap<>(b.t);
		Long ja = ta.remove(jid), jb = tb.remove(jid);
		if (!ta.equals(tb)) return 0L;
		long have = ja == null ? 0 : ja, g = gcd(gcd(have, jb == null ? 0 : jb), a.c - b.c);
		return g == Math.abs(have) ? null : g;
	}

	private String gpOf(Varnode v) {
		if (!v.isRegister()) return null;
		Register r = lang.getRegister(v.getAddress(), v.getSize());
		if (r == null) return null;
		String n = r.getBaseRegister().getName();
		for (String g : GP) if (g.equals(n)) return n;
		return n.equals("ESP") ? "ESP" : null;
	}

	private boolean full(Varnode v) {
		Register r = lang.getRegister(v.getAddress(), v.getSize());
		return r != null && r.getBaseRegister().equals(r) && v.getSize() == 4;
	}

	private Set<Long> fixupValues(Instruction ins) throws Exception {
		Set<Long> s = new HashSet<>();
		Iterator<Relocation> it = relocs.getRelocations(new AddressSet(ins.getMinAddress(), ins.getMaxAddress()));
		while (it.hasNext()) s.add(mem.getInt(it.next().getAddress()) & 0xffffffffL);
		return s;
	}

	/** One instruction: the state after it. ptrs, when given, gets the pointer form of each
	 *  LOAD / STORE in p-code order; lastGp gets the value written to the last general register. */
	private Map<String, V> step(Instruction ins, Map<String, V> in, List<V> ptrs, V[] lastGp) throws Exception {
		Map<String, V> out = new HashMap<>(in);
		Map<Varnode, V> tmp = new HashMap<>();
		Set<Long> fx = fixupValues(ins);
		String mn = ins.getMnemonicString();
		boolean modelled = MODELLED.contains(mn);
		String ia = ins.getAddress().toString();
		PcodeOp[] ops = ins.getPcode();
		for (int i = 0; i < ops.length; i++) {
			PcodeOp op = ops[i];
			int oc = op.getOpcode();
			V[] x = new V[op.getNumInputs()];
			for (int k = 0; k < x.length; k++) x[k] = val(op.getInput(k), in, tmp, fx, ia);
			if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && ptrs != null) ptrs.add(x[1]);
			Varnode o = op.getOutput();
			if (o == null) continue;
			V r;
			switch (oc) {
				case PcodeOp.COPY: r = x[0]; break;
				case PcodeOp.INT_ADD: r = add(x[0], x[1]); break;
				case PcodeOp.INT_SUB: r = add(x[0], mul(x[1], -1)); break;
				case PcodeOp.INT_MULT: r = x[1].isConst() ? mul(x[0], x[1].c) : x[0].isConst() ? mul(x[1], x[0].c) : null; break;
				case PcodeOp.INT_LEFT: r = (x[1].isConst() && x[1].c >= 0 && x[1].c < 31) ? mul(x[0], 1L << x[1].c) : null; break;
				case PcodeOp.INT_ZEXT: case PcodeOp.INT_SEXT:
					r = (op.getInput(0).getSize() == 4 && o.getSize() == 8) ? x[0] : null; break;
				case PcodeOp.SUBPIECE:
					r = (op.getInput(0).getSize() == 8 && o.getSize() == 4 && op.getInput(1).getOffset() == 0) ? x[0] : null; break;
				case PcodeOp.INT_XOR: r = op.getInput(0).equals(op.getInput(1)) ? V.cst(0) : null; break;
				default: r = null;
			}
			if (r == null && x.length == 2 && x[0].isConst() && x[1].isConst()) {
				long p = x[0].c, q = x[1].c;
				if (oc == PcodeOp.INT_AND) r = V.cst(p & q);
				else if (oc == PcodeOp.INT_OR) r = V.cst(p | q);
				else if (oc == PcodeOp.INT_XOR) r = V.cst(p ^ q);
			}
			if (r == null) r = V.term("O:" + ia + ":" + i);
			if (o.isUnique()) { tmp.put(o, r); continue; }
			String g = gpOf(o);
			if (g == null || g.equals("ESP")) { tmp.put(o, r); continue; }
			V w = (!modelled || !full(o)) ? V.term("O:" + ia + ":" + g) : r;
			out.put(g, w);
			if (lastGp != null) lastGp[0] = w;
		}
		if (rawFlow(ins).isCall()) for (String g : GP) out.put(g, V.term("O:" + ia + ":" + g));
		return out;
	}

	private V val(Varnode v, Map<String, V> in, Map<Varnode, V> tmp, Set<Long> fx, String ia) {
		if (v.isConstant()) {
			long c = v.getOffset();
			if (v.getSize() == 4 && fx.contains(c)) return V.term(String.format("A:%08x", c));
			if (v.getSize() == 4 && c >= 0x80000000L) c -= 0x100000000L;
			return V.cst(c);
		}
		if (v.isUnique()) { V r = tmp.get(v); return r == null ? V.term("O:" + ia + ":u") : r; }
		if (v.isRegister()) {
			V r = tmp.get(v);
			if (r != null) return r;
			String g = gpOf(v);
			if (g == null) return V.term("O:" + ia + ":reg");
			if (g.equals("ESP")) return V.term("STK");
			if (!full(v)) return V.term("O:" + ia + ":part");
			V s = in.get(g);
			return s == null ? V.TOP : s;
		}
		if (v.isAddress() && v.getAddress().isMemoryAddress()) {
			if (v.getSize() == 4) return V.term(String.format("G:%08x", v.getAddress().getOffset()));
			return V.term("O:" + ia + ":mem");
		}
		return V.term("O:" + ia + ":?");
	}

	/** Fixed point over the function body: the state before each reached instruction. */
	private Map<Address, Map<String, V>> interpret(Function f, StringBuilder funcs) throws Exception {
		AddressSetView body = f.getBody();
		Map<Address, Instruction> byA = new HashMap<>();
		List<Instruction> list = new ArrayList<>();
		for (Instruction ins : listing.getInstructions(body, true)) { list.add(ins); byA.put(ins.getAddress(), ins); }
		// instructions entered from outside the body
		Set<Address> ext = new TreeSet<>();
		ReferenceManager rm = currentProgram.getReferenceManager();
		for (Instruction ins : list) {
			Address a = ins.getAddress();
			if (a.equals(f.getEntryPoint())) continue;
			for (Reference r : rm.getReferencesTo(a)) {
				if (r.getReferenceType().isCall()) {
					throw new IllegalStateException("call into the middle of " + fnName + " at " + a);
				}
				if (!body.contains(r.getFromAddress())) ext.add(a);
			}
			Instruction pv = listing.getInstructionBefore(a);
			if (pv != null && !body.contains(pv.getAddress()) && successors(pv).contains(a)) ext.add(a);
		}
		Map<String, V> top = new HashMap<>();
		for (String g : GP) top.put(g, V.TOP);
		TreeSet<Address> roots = new TreeSet<>(ext);
		roots.add(f.getEntryPoint());
		List<Address> order = reversePostorder(roots, byA);
		Map<String, Long> coef = new HashMap<>();   // J term -> its coefficient, 0 = the register is TOP there
		Map<Address, Map<String, V>> inS;
		int iters = 0;
		boolean again;
		do {   // ends: every further pass adds a coefficient or replaces one by a proper divisor or 0
			again = false;
			inS = new HashMap<>();
			Map<String, V> entry = new HashMap<>();
			for (String g : GP) {
				String jid = "J:" + f.getEntryPoint() + ":" + g;
				entry.put(g, atJoin(V.term("O:entry:" + g), jid, coef.get(jid)));
			}
			inS.put(f.getEntryPoint(), entry);
			for (Address a : ext) inS.put(a, top);
			for (Address a : order) {
				Instruction ins = byA.get(a);
				iters++;
				Map<String, V> out = step(ins, inS.get(a), null, null);
				for (Address s : successors(ins)) {
					if (!byA.containsKey(s)) continue;
					Map<String, V> cur = inS.get(s);
					boolean first = cur == null;
					if (first) inS.put(s, cur = new HashMap<>());
					for (String g : GP) {
						String jid = "J:" + s + ":" + g;
						if (first) cur.put(g, atJoin(out.get(g), jid, coef.get(jid)));
						Long k = misfit(cur.get(g), out.get(g), jid);
						if (k != null) { coef.put(jid, k); again = true; }
					}
				}
			}
		} while (again);
		int reached = 0;
		for (Instruction ins : list) if (inS.containsKey(ins.getAddress())) reached++;
		row(funcs, fnName, f.getEntryPoint(), list.size(), reached, ext.size(), iters);
		return inS;
	}

	/** The instructions reached from roots, each after one of its predecessors (but the roots). */
	private static List<Address> reversePostorder(Collection<Address> roots, Map<Address, Instruction> byA) {
		LinkedList<Address> order = new LinkedList<>();
		Set<Address> seen = new HashSet<>();
		for (Address root : roots) {
			if (!seen.add(root)) continue;
			Deque<Address> at = new ArrayDeque<>();
			Deque<Iterator<Address>> rest = new ArrayDeque<>();
			at.push(root);
			rest.push(successors(byA.get(root)).iterator());
			while (!at.isEmpty()) {
				if (!rest.peek().hasNext()) { order.addFirst(at.pop()); rest.pop(); continue; }
				Address s = rest.peek().next();
				if (!byA.containsKey(s) || !seen.add(s)) continue;
				at.push(s);
				rest.push(successors(byA.get(s)).iterator());
			}
		}
		return order;
	}

	private String terms(V v) {
		if (v == null || v.top) return "";
		List<String> s = new ArrayList<>();
		for (String k : v.t.keySet()) {
			if (k.startsWith("G:") || k.startsWith("A:")) s.add(k + "=" + describe(Long.parseLong(k.substring(2), 16)));
		}
		return String.join(" ", s);
	}

	/** One addr_raw.tsv row for a raw.tsv row (LOAD / STORE / ABSR / ABSW / DISP, not stack). The
	 *  kind, size and (direct) address are derived here again from the instruction's p-code at the
	 *  row's ord, not copied from raw.tsv, so that evidence.py can compare the two. */
	private void address(StringBuilder out, String[] r, Map<Address, Map<String, V>> inS) throws Exception {
		Address at = toAddr(r[3]);
		Instruction ins = listing.getInstructionAt(at);
		if (ins == null) throw new IllegalStateException("no instruction at " + at);
		Function host = getFunctionContaining(at);
		Map<String, V> in = inS.get(at);
		int ord = Integer.parseInt(r[4]);
		String kind, size;
		String form, terms = "", addr = "", labels = "", inner = "", dynamic = "", item = "";
		Object[] pf = r[0].equals("DISP") ? null : pcodeAt(ins, ord);
		if (r[0].equals("DISP")) {
			int n = 0;
			for (Object o : ins.getOpObjects(ord)) if (o instanceof Scalar) n++;
			kind = OperandType.isDynamic(ins.getOperandType(ord)) ? "DISP" : "NOT-AN-ADDRESS-OPERAND";
			size = String.valueOf(n);
		} else if (pf == null) {
			kind = "NO-PCODE-AT-ORD";
			size = "";
		} else {
			kind = (String) pf[0];
			size = String.valueOf(pf[1]);
		}
		if (kind.equals("ABSR") || kind.equals("ABSW")) {
			long a = (Long) pf[2];
			int sz = (Integer) pf[1];
			form = String.format("A:%08x", a);
			addr = String.format("%08x", a);
			labels = labelsAt(toAddr(a));
			List<String> inn = new ArrayList<>(), dyn = new ArrayList<>();
			for (int k = 0; k < sz; k++) {
				List<String> names = new ArrayList<>(), dnames = new ArrayList<>();
				for (Symbol sym : symtab.getSymbols(toAddr(a + k))) (sym.isDynamic() ? dnames : names).add(sym.getName());
				Collections.sort(names);
				Collections.sort(dnames);
				if (k > 0) for (String nm : names) inn.add(nm + "@+" + k);
				for (String nm : dnames) dyn.add(nm + "@+" + k);
			}
			inner = String.join(",", inn);
			dynamic = String.join(",", dyn);
			Data d = listing.getDataContaining(toAddr(a));
			if (d != null) {
				Symbol sym = symtab.getPrimarySymbol(d.getMinAddress());
				item = (sym == null ? "" : sym.getName()) + "@" + d.getMinAddress() + "+" + hx(a - d.getMinAddress().getOffset())
					+ "/" + hx(d.getLength()) + ":" + d.getDataType().getName();
			}
		} else if (in == null) {
			form = "UNREACHED";
		} else if (kind.equals("DISP")) {
			V[] last = {null};
			step(ins, in, null, last);
			form = last[0] == null ? "TOP" : last[0].toString();
			terms = terms(last[0]);
		} else if (kind.equals("LOAD") || kind.equals("STORE")) {
			List<V> ptrs = new ArrayList<>();
			step(ins, in, ptrs, null);
			V v = ptrs.get((Integer) pf[3]);
			form = v.toString();
			terms = terms(v);
		} else {
			form = "UNREACHED";
		}
		row(out, kind, host == null ? "" : host.getName(), at, r[4], size, form, terms, addr, labels, inner, dynamic,
			item, ins);
	}

	/** The p-code memory fact with this ord, counted over LOAD / STORE ops and the non-flow ram
	 *  varnodes read and written, in p-code order (the order EnumerateUniverse.java numbers them):
	 *  {kind, size, address (ABSR / ABSW, Long), index among the LOAD / STORE ops (Integer)};
	 *  null when there is none. */
	private static Object[] pcodeAt(Instruction ins, int ord) {
		int o = 0, n = 0;
		for (PcodeOp op : ins.getPcode()) {
			int oc = op.getOpcode();
			if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) {
				int size = oc == PcodeOp.LOAD ? op.getOutput().getSize() : op.getInput(2).getSize();
				if (o++ == ord) return new Object[]{oc == PcodeOp.LOAD ? "LOAD" : "STORE", size, null, n};
				n++;
			}
			for (int k = 0; k < op.getNumInputs(); k++) {
				if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
				if (k == 0 && (oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL)) continue;
				Varnode in = op.getInput(k);
				if (in.isAddress() && in.getAddress().isMemoryAddress() && !in.isRegister()) {
					if (o++ == ord) return new Object[]{"ABSR", in.getSize(), in.getAddress().getOffset(), -1};
				}
			}
			Varnode out = op.getOutput();
			if (out != null && out.isAddress() && out.getAddress().isMemoryAddress() && !out.isRegister()) {
				if (o++ == ord) return new Object[]{"ABSW", out.getSize(), out.getAddress().getOffset(), -1};
			}
		}
		return null;
	}

	/** Stored (not dynamic) symbols at a: the primary first, then the others by name. */
	private String labelsAt(Address a) {
		Symbol p = symtab.getPrimarySymbol(a);
		if (p != null && p.isDynamic()) p = null;
		List<String> rest = new ArrayList<>();
		for (Symbol s : symtab.getSymbols(a)) if (!s.isDynamic() && (p == null || !s.equals(p))) rest.add(s.getName());
		Collections.sort(rest);
		List<String> all = new ArrayList<>();
		if (p != null) all.add(p.getName());
		all.addAll(rest);
		return String.join(",", all);
	}
}
