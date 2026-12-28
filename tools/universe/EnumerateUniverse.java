// Instruction-level universe of FD2.LE: every fact the universe keys are built from, for every
// game function (name starts with "fd2_", or "main"). Read-only; the program is not modified.
//
// Run through Ghidra MCP (see tools/universe/_index.md); the only argument is the output
// directory and it is required (the script is copied to ~/ghidra_scripts before it runs, so it
// cannot find the repo from its own path). Refuses any program other than FD2.LE.
//
// Output (UTF-8, LF, tab separated, header line first):
//
// raw.tsv -- one row per fact, in function / instruction / p-code order:
//   kind func entry instr ord mnem size regs consts is_stack text owner
//   LOAD / STORE  a raw p-code LOAD / STORE of the instruction; regs / consts are the leaves of
//                 its pointer expression; size = bytes moved; is_stack = 1 when the leaves
//                 contain ESP (or EBP in a function that executes MOV EBP,ESP); owner = index
//                 of the operand owning it (rule below), -1 when no operand owns it.
//   ABSR / ABSW   a ram varnode read / written directly (absolute address), flow targets of
//                 BRANCH / CBRANCH / CALL excluded; consts = the address.
//   FRAME         an instruction whose p-code copies ESP into EBP (MOV EBP,ESP); a function with
//                 one is an EBP-frame function, where EBP counts as a stack base.
//   IMM           an explicit scalar operand (not dynamic); ord = operand index, size = bytes,
//                 consts = unsigned value.
//   DISP          an address operand of an instruction with no memory access (in this program
//                 only LEA); ord = operand index, size = number of scalars, consts = scalars.
//   SLOAD/SSTORE  an explicit stack memory operand read / written; ord = operand index,
//                 size = access size. The implicit accesses of PUSH / POP / CALL / RET / PUSHAD / POPAD belong to
//                 no operand and get no row (they stay LOAD / STORE rows with is_stack = 1).
//   owner is empty on every row that is not LOAD / STORE.
//
// operands.tsv -- operand census, one row per operand (opidx -1 for an instruction with none):
//   func instr opidx mnem optype objs ldst ramvn absvn wesp mem stack reftype text
//   optype   OperandType.toString flags
//   objs     space separated: R:<reg> S:<hex unsigned> A:<address> O:<class>
//   ldst     number of LOAD / STORE ops in the instruction
//   ramvn    number of non-flow ram varnodes in the instruction; absvn lists their addresses
//   wesp     1 when some p-code op of the instruction writes ESP
//   mem      R / W / RW: directions of the LOAD / STORE this operand owns
//   stack    1 when this operand's registers contain ESP (or EBP in an EBP-frame function)
//   reftype  Ghidra's operand reference type
//
// Operand ownership rule: operand i's address is the output of its own address p-code
// (Instruction.getPcode(i)), or the bare register when it has none ([ESP]). A LOAD / STORE of
// the instruction belongs to operand i when its pointer is that varnode and no other op of the
// instruction has redefined the varnode before it. No mnemonic is compared.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.scalar.Scalar;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class EnumerateUniverse extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private static final char T = '\t';
	private Language lang;
	private Register esp;

	@Override
	public void run() throws Exception {
		if (!EXPECTED_PROGRAM.equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName()
				+ ", expected " + EXPECTED_PROGRAM);
		}
		String[] args = getScriptArgs();
		if (args.length == 0 || args[0].isBlank()) {
			throw new IllegalArgumentException("output directory argument is required");
		}
		Path outDir = Paths.get(args[0]);
		lang = currentProgram.getLanguage();
		esp = lang.getRegister("ESP");

		StringBuilder raw = new StringBuilder(String.join("\t", "kind", "func", "entry", "instr", "ord",
			"mnem", "size", "regs", "consts", "is_stack", "text", "owner") + "\n");
		StringBuilder opr = new StringBuilder(String.join("\t", "func", "instr", "opidx", "mnem", "optype",
			"objs", "ldst", "ramvn", "absvn", "wesp", "mem", "stack", "reftype", "text") + "\n");
		Listing listing = currentProgram.getListing();
		int nf = 0, nins = 0;
		for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
			String fn = f.getName();
			if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
			nf++;
			// EBP is a general register in Watcom code unless the function sets up a frame.
			boolean ebpFrame = false;
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				if (setsFrame(ins)) { ebpFrame = true; break; }
			}
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				nins++;
				instruction(raw, opr, f, ins, ebpFrame);
			}
		}
		Files.createDirectories(outDir);
		Files.write(outDir.resolve("raw.tsv"), raw.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(outDir.resolve("operands.tsv"), opr.toString().getBytes(StandardCharsets.UTF_8));
		println("funcs=" + nf + " instrs=" + nins);
	}

	// One raw.tsv row; the row ends with the owner column.
	private static void row(StringBuilder sb, String kind, String head, Object ord, String mnem, Object size,
			String regs, String consts, int isStack, String txt, String owner) {
		sb.append(kind).append(T).append(head).append(ord).append(T).append(mnem).append(T).append(size)
			.append(T).append(regs).append(T).append(consts).append(T).append(isStack).append(T).append(txt)
			.append(T).append(owner).append('\n');
	}

	private void instruction(StringBuilder raw, StringBuilder opr, Function f, Instruction ins, boolean ebpFrame) {
		String fn = f.getName();
		String txt = ins.toString();
		String mnem = ins.getMnemonicString();
		String head = fn + T + f.getEntryPoint() + T + ins.getAddress() + T;
		PcodeOp[] ops = ins.getPcode();
		int[] owner = owners(ins, ops);

		// p-code memory facts
		Map<Varnode, PcodeOp> defs = new HashMap<>();
		int ord = 0, ldst = 0;
		boolean wesp = false;
		List<String> absvn = new ArrayList<>();
		for (int j = 0; j < ops.length; j++) {
			PcodeOp op = ops[j];
			int oc = op.getOpcode();
			if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) {
				ldst++;
				Set<String> regs = new TreeSet<>();
				List<String> consts = new ArrayList<>();
				leaves(op.getInput(1), defs, regs, consts, 0);
				int size = (oc == PcodeOp.LOAD) ? op.getOutput().getSize() : op.getInput(2).getSize();
				row(raw, oc == PcodeOp.LOAD ? "LOAD" : "STORE", head, ord++, mnem, size, String.join(",", regs),
					String.join(",", consts), isStack(regs, ebpFrame) ? 1 : 0, txt, String.valueOf(owner[j]));
			}
			for (int k = 0; k < op.getNumInputs(); k++) {
				if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;  // space id
				if (k == 0 && isFlow(oc)) continue;  // code address, not a data access
				Varnode in = op.getInput(k);
				if (isRam(in)) {
					absvn.add(in.getAddress().toString());
					row(raw, "ABSR", head, ord++, mnem, in.getSize(), "", in.getAddress().toString(), 0, txt, "");
				}
			}
			Varnode o = op.getOutput();
			if (isRam(o)) {
				absvn.add(o.getAddress().toString());
				row(raw, "ABSW", head, ord++, mnem, o.getSize(), "", o.getAddress().toString(), 0, txt, "");
			}
			if (o != null) {
				defs.put(o, op);
				if (o.isRegister() && o.getAddress().equals(esp.getAddress()) && o.getSize() == esp.getMinimumByteSize()) {
					wesp = true;
				}
			}
		}
		boolean access = ldst > 0 || !absvn.isEmpty();
		if (setsFrame(ins)) {
			row(raw, "FRAME", head, 0, "", 0, "", "", 0, txt, "");
		}

		// explicit scalar operands
		for (int i = 0; i < ins.getNumOperands(); i++) {
			int t = ins.getOperandType(i);
			if (!OperandType.isScalar(t) || OperandType.isDynamic(t)) continue;
			// build the operand objects first: getScalar on an instruction object whose operand
			// objects are not built yet can report a 32-bit scalar for an imm8 / imm16 operand
			Object[] objs = ins.getOpObjects(i);
			Scalar s = ins.getScalar(i);
			if (s == null) continue;
			if (objs.length != 1 || !(objs[0] instanceof Scalar) || ((Scalar) objs[0]).bitLength() != s.bitLength()) {
				throw new IllegalStateException("scalar of operand " + i + " at " + ins.getAddress()
					+ " disagrees with its operand objects");
			}
			row(raw, "IMM", head, i, mnem, s.bitLength() / 8, "", Long.toHexString(s.getUnsignedValue()), 0, txt, "");
		}

		// dynamic operands: address constants of a non-accessing instruction (DISP), and the
		// LOAD / STORE each stack operand owns (SLOAD / SSTORE)
		String[] mem = new String[ins.getNumOperands()];
		boolean[] stk = new boolean[ins.getNumOperands()];
		for (int i = 0; i < ins.getNumOperands(); i++) {
			int rsz = -1, wsz = -1;
			for (int j = 0; j < ops.length; j++) {
				if (owner[j] != i) continue;
				if (ops[j].getOpcode() == PcodeOp.LOAD) rsz = ops[j].getOutput().getSize();
				else wsz = ops[j].getInput(2).getSize();
			}
			mem[i] = (rsz >= 0 ? "R" : "") + (wsz >= 0 ? "W" : "");
			if (!OperandType.isDynamic(ins.getOperandType(i))) continue;
			Set<String> regs = new TreeSet<>();
			List<String> sc = new ArrayList<>();
			for (Object ob : ins.getOpObjects(i)) {
				if (ob instanceof Register) regs.add(((Register) ob).getName());
				else if (ob instanceof Scalar) sc.add(Long.toHexString(((Scalar) ob).getUnsignedValue()));
			}
			stk[i] = isStack(regs, ebpFrame);
			String rs = String.join(",", regs), cs = String.join(",", sc);
			if (!access) {
				if (!sc.isEmpty()) row(raw, "DISP", head, i, mnem, sc.size(), rs, cs, stk[i] ? 1 : 0, txt, "");
				continue;
			}
			if (!stk[i]) continue;
			if (rsz >= 0) row(raw, "SLOAD", head, i, mnem, rsz, rs, cs, 1, txt, "");
			if (wsz >= 0) row(raw, "SSTORE", head, i, mnem, wsz, rs, cs, 1, txt, "");
		}

		// operand census
		String chead = fn + T + ins.getAddress() + T;
		String ctail = T + "" + ldst + T + absvn.size() + T + String.join(",", absvn) + T + (wesp ? 1 : 0) + T;
		int n = ins.getNumOperands();
		if (n == 0) {
			opr.append(chead).append("-1").append(T).append(mnem).append(T).append(T).append(ctail)
				.append(T).append(0).append(T).append(T).append(txt).append('\n');
			return;
		}
		for (int i = 0; i < n; i++) {
			StringBuilder sb = new StringBuilder();
			Object[] objs = ins.getOpObjects(i);
			if (objs != null) for (Object o : objs) {
				if (sb.length() > 0) sb.append(' ');
				if (o instanceof Register) sb.append("R:").append(((Register) o).getName());
				else if (o instanceof Scalar) sb.append("S:").append(Long.toHexString(((Scalar) o).getUnsignedValue()));
				else if (o instanceof Address) sb.append("A:").append(o);
				else sb.append("O:").append(o.getClass().getSimpleName());
			}
			opr.append(chead).append(i).append(T).append(mnem).append(T)
				.append(OperandType.toString(ins.getOperandType(i))).append(T).append(sb).append(ctail)
				.append(mem[i]).append(T).append(stk[i] ? 1 : 0).append(T).append(ins.getOperandRefType(i))
				.append(T).append(txt).append('\n');
		}
	}

	// For each p-code op of the instruction, the index of the operand owning it (LOAD / STORE
	// only), -1 when no operand does.
	private int[] owners(Instruction ins, PcodeOp[] ops) {
		int[] owner = new int[ops.length];
		Arrays.fill(owner, -1);
		for (int i = 0; i < ins.getNumOperands(); i++) {
			if (!OperandType.isDynamic(ins.getOperandType(i))) continue;
			PcodeOp[] own = ins.getPcode(i);
			Varnode a = null;
			Object[] obs = ins.getOpObjects(i);
			if (own != null && own.length > 0) a = own[own.length - 1].getOutput();
			else if (obs != null && obs.length == 1 && obs[0] instanceof Register) {
				Register r = (Register) obs[0];
				a = new Varnode(r.getAddress(), r.getMinimumByteSize());
			}
			if (a == null) {
				throw new IllegalStateException("dynamic operand without an address varnode at "
					+ ins.getAddress() + " op" + i);
			}
			// the operand's own address p-code also appears in the instruction p-code; writing
			// the address varnode there is not a redefinition
			List<String> ownText = new ArrayList<>();
			if (own != null) for (PcodeOp o : own) ownText.add(o.toString());
			boolean redefined = false;
			for (int j = 0; j < ops.length && !redefined; j++) {
				PcodeOp op = ops[j];
				int oc = op.getOpcode();
				if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && op.getInput(1).equals(a)) {
					if (owner[j] >= 0) {
						throw new IllegalStateException("operands " + owner[j] + " and " + i
							+ " own the same p-code op at " + ins.getAddress());
					}
					owner[j] = i;
				}
				Varnode o = op.getOutput();
				if (o != null && o.equals(a) && !ownText.remove(op.toString())) redefined = true;
			}
		}
		return owner;
	}

	// True when some p-code op of the instruction copies ESP into EBP unchanged.
	private boolean setsFrame(Instruction ins) {
		Register ebp = lang.getRegister("EBP");
		for (PcodeOp op : ins.getPcode()) {
			Varnode o = op.getOutput();
			if (op.getOpcode() != PcodeOp.COPY || o == null || !o.isRegister()) continue;
			Varnode in = op.getInput(0);
			if (o.getAddress().equals(ebp.getAddress()) && o.getSize() == ebp.getMinimumByteSize()
				&& in.isRegister() && in.getAddress().equals(esp.getAddress())
				&& in.getSize() == esp.getMinimumByteSize()) {
				return true;
			}
		}
		return false;
	}

	private static boolean isFlow(int oc) {
		return oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL;
	}

	private static boolean isRam(Varnode v) {
		return v != null && v.isAddress() && v.getAddress().isMemoryAddress() && !v.isRegister();
	}

	private static boolean isStack(Set<String> regs, boolean ebpFrame) {
		return regs.contains("ESP") || regs.contains("SP") || (ebpFrame && regs.contains("EBP"));
	}

	// Registers and constants (hex) at the leaves of a varnode's definition tree inside the
	// instruction.
	private void leaves(Varnode v, Map<Varnode, PcodeOp> defs, Set<String> regs, List<String> consts, int depth) {
		if (v == null) return;
		if (depth > 20) throw new IllegalStateException("p-code definition chain deeper than 20");
		if (v.isConstant()) { consts.add(Long.toHexString(v.getOffset())); return; }
		if (v.isRegister()) {
			Register r = lang.getRegister(v.getAddress(), v.getSize());
			regs.add(r == null ? v.toString() : r.getName());
			return;
		}
		PcodeOp d = defs.get(v);
		if (d == null) { regs.add("?" + v.getAddress().getAddressSpace().getName()); return; }
		for (Varnode in : d.getInputs()) {
			if (d.getOpcode() == PcodeOp.LOAD && in == d.getInput(0)) continue;
			leaves(in, defs, regs, consts, depth + 1);
		}
	}
}
