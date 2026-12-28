// Address ranges of the body of every game function of FD2.LE (a name starting with "fd2_", or
// "main"). The tests of tools/worklist/, tools/rollcall/ and tools/data_evidence/ disassemble these
// ranges of the real game file with capstone; tools/english_check/english_check.py takes the range of
// a function from them. With "all" as the second argument every function is written, library functions
// too; tools/kb_rollcall/facts.py uses that. Read-only; the program is not modified.
//
// Run through Ghidra MCP; the first argument is the output file and it is required (the script is
// copied to ~/ghidra_scripts before it runs, so it cannot find the repo from its own path). Refuses
// any program other than FD2.LE.
//
// Output (UTF-8, LF, tab separated, header line first), one row per address range of a body, in
// entry order and then address order:
//   func entry start end
//   start / end = first and last address of the range, lowercase 8-digit hex.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

public class BodyRanges extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";

	@Override
	public void run() throws Exception {
		if (!EXPECTED_PROGRAM.equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName()
				+ ", expected " + EXPECTED_PROGRAM);
		}
		String[] args = getScriptArgs();
		if (args.length == 0 || args[0].isBlank()) {
			throw new IllegalArgumentException("output file argument is required");
		}
		if (args.length > 2 || args.length == 2 && !args[1].equals("all")) {
			throw new IllegalArgumentException("the second argument can only be \"all\"");
		}
		boolean all = args.length == 2;
		StringBuilder s = new StringBuilder("func\tentry\tstart\tend\n");
		int funcs = 0, ranges = 0;
		for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
			String name = f.getName();
			if (!(all || name.startsWith("fd2_") || name.equals("main"))) {
				continue;
			}
			funcs++;
			for (AddressRange r : f.getBody().getAddressRanges()) {
				s.append(name).append('\t').append(hex(f.getEntryPoint())).append('\t')
					.append(hex(r.getMinAddress())).append('\t').append(hex(r.getMaxAddress())).append('\n');
				ranges++;
			}
		}
		Path out = Paths.get(args[0]);
		Files.createDirectories(out.getParent());
		Files.write(out, s.toString().getBytes(StandardCharsets.UTF_8));
		println("funcs=" + funcs + " ranges=" + ranges);
	}

	private static String hex(Address a) {
		return String.format("%08x", a.getOffset());
	}
}
