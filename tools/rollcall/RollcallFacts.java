// Instruction facts the roll-call of the judges' records needs beyond tools/universe/,
// tools/frame/ and tools/evidence/: every instruction start of FD2.LE, the body and own control
// flow of every game function (name starts with "fd2_", or "main"), and every instruction that
// copies a stack address into a register other than ESP. Read-only; the program is not modified.
//
// Run through Ghidra MCP (see tools/rollcall/_index.md); the only argument is the output directory
// and it is required (the script is copied to ~/ghidra_scripts before it runs, so it cannot find
// the repo from its own path). Refuses any program other than FD2.LE.
//
// Output (UTF-8, LF, tab separated, header line first; addresses lowercase 8-digit hex):
//
// instrs.tsv -- every instruction of the program, in address order:
//   instr len func succs text
//   func   the game function whose body holds the instruction; empty for any other instruction
//   succs  game-function instructions only: the instruction's own successors, comma separated --
//          the fall-through, and the jump targets of a jump. The flow type is the instruction's
//          own (InstructionPrototype.getFlowType), not Ghidra's flow override; a CALL is followed
//          by its fall-through (calls are not entered); a terminal instruction (RET) has none; a
//          computed jump, whose targets would be stored references rather than the instruction's
//          own, is "?" (rollcall.py check 1 fails on it).
//
// stackcopy.tsv -- every instruction of a game function body that writes a stack address into a
// general register other than ESP, in address order:
//   func instr regs text
//   The rule uses the raw p-code of the instruction alone (getPcode(false)): a varnode is a stack
//   address when it is ESP (or a part of it), EBP in an EBP-frame function, or the output of an op
//   with such an input; the output of a LOAD is not (it is a value read from memory, not an
//   address), and neither is x XOR x or x - x (always 0, as in XOR EBP,EBP). regs = the general
//   registers other than ESP whose last write in the instruction is a stack address. The stack
//   bases are the same as tools/universe/: an EBP-frame function is one with an instruction
//   whose p-code copies ESP into EBP unchanged (MOV EBP,ESP). No mnemonic is compared.
//
// Console: "instrs=<n> game_instrs=<n> game_funcs=<n> stackcopies=<n>".
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.lang.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.symbol.FlowType;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class RollcallFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private static final Set<String> GENERAL = new HashSet<>(Arrays.asList(
		"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"));
	private Language lang;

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
		lang = currentProgram.getLanguage();
		Listing listing = currentProgram.getListing();
		FunctionManager fm = currentProgram.getFunctionManager();

		Map<Function, Boolean> ebpFrame = new HashMap<>();
		List<Function> games = new ArrayList<>();
		for (Function f : fm.getFunctions(true)) {
			if (!isGame(f.getName())) continue;
			games.add(f);
			boolean fr = false;
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				if (copiesEspToEbp(ins)) { fr = true; break; }
			}
			ebpFrame.put(f, fr);
		}

		StringBuilder instrs = new StringBuilder("instr\tlen\tfunc\tsuccs\ttext\n");
		StringBuilder copies = new StringBuilder("func\tinstr\tregs\ttext\n");
		int n = 0, ng = 0, nc = 0;
		for (Instruction ins : listing.getInstructions(true)) {
			n++;
			Address a = ins.getAddress();
			Function f = fm.getFunctionContaining(a);
			boolean game = f != null && isGame(f.getName()) && f.getBody().contains(a);
			String succs = "";
			if (game) {
				ng++;
				succs = successors(ins);
				String regs = stackCopyRegs(ins, ebpFrame.get(f));
				if (!regs.isEmpty()) {
					nc++;
					copies.append(f.getName()).append('\t').append(hex(a)).append('\t').append(regs)
						.append('\t').append(clean(ins.toString())).append('\n');
				}
			}
			instrs.append(hex(a)).append('\t').append(ins.getLength()).append('\t')
				.append(game ? f.getName() : "").append('\t').append(succs).append('\t')
				.append(clean(ins.toString())).append('\n');
		}
		Path out = Paths.get(args[0]);
		Files.createDirectories(out);
		Files.write(out.resolve("instrs.tsv"), instrs.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(out.resolve("stackcopy.tsv"), copies.toString().getBytes(StandardCharsets.UTF_8));
		println("instrs=" + n + " game_instrs=" + ng + " game_funcs=" + games.size() + " stackcopies=" + nc);
	}

	private static boolean isGame(String name) {
		return name.startsWith("fd2_") || name.equals("main");
	}

	/** The instruction's own successors (no flow override, calls not entered). */
	private static String successors(Instruction ins) {
		FlowType ft = ins.getPrototype().getFlowType(ins.getInstructionContext());
		List<Address> succ = new ArrayList<>();
		if (ft.isTerminal()) {
			// RET: none
		} else if (ft.isJump()) {
			if (ft.isComputed()) return "?";
			succ.addAll(Arrays.asList(ins.getFlows()));
			if (ft.isConditional()) succ.add(ins.getDefaultFallThrough());
		} else {
			succ.add(ins.getDefaultFallThrough());
		}
		StringBuilder s = new StringBuilder();
		for (Address t : succ) {
			if (t == null) continue;
			if (s.length() > 0) s.append(',');
			s.append(hex(t));
		}
		return s.toString();
	}

	private Register base(Varnode v) {
		if (v == null || !v.isRegister()) return null;
		Register r = lang.getRegister(v.getAddress(), v.getSize());
		return r == null ? null : r.getBaseRegister();
	}

	private boolean copiesEspToEbp(Instruction ins) {
		for (PcodeOp op : ins.getPcode(false)) {
			Varnode o = op.getOutput();
			Register ro = base(o), ri = base(op.getNumInputs() > 0 ? op.getInput(0) : null);
			if (op.getOpcode() == PcodeOp.COPY && o.getSize() == 4 && ro != null && ri != null
				&& ro.getName().equals("EBP") && ri.getName().equals("ESP") && op.getInput(0).getSize() == 4) {
				return true;
			}
		}
		return false;
	}

	/** General registers other than ESP the instruction writes with a stack address (rule above). */
	private String stackCopyRegs(Instruction ins, boolean ebpFrame) {
		Set<Varnode> tainted = new HashSet<>();
		Map<String, Boolean> last = new TreeMap<>();   // general register -> its last write is a stack address
		for (PcodeOp op : ins.getPcode(false)) {
			Varnode o = op.getOutput();
			if (o == null) continue;
			boolean t = false;
			int oc = op.getOpcode();
			boolean zero = (oc == PcodeOp.INT_XOR || oc == PcodeOp.INT_SUB) && op.getInput(0).equals(op.getInput(1));
			if (oc != PcodeOp.LOAD && !zero) {
				for (int k = 0; k < op.getNumInputs() && !t; k++) {
					Varnode in = op.getInput(k);
					Register b = base(in);
					if (b != null && (b.getName().equals("ESP") || (ebpFrame && b.getName().equals("EBP")))) t = true;
					else if (tainted.contains(in)) t = true;
				}
			}
			if (t) tainted.add(o);
			else tainted.remove(o);
			Register b = base(o);
			if (b != null && GENERAL.contains(b.getName())) last.put(b.getName(), t);
		}
		List<String> regs = new ArrayList<>();
		for (Map.Entry<String, Boolean> e : last.entrySet()) if (e.getValue()) regs.add(e.getKey());
		return String.join(",", regs);
	}

	private static String hex(Address a) {
		return String.format("%08x", a.getOffset());
	}

	private static String clean(String s) {
		return s.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
	}
}
