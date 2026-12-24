// The references to data items of FD2.LE, one line each. Read-only.
// Arguments: <item list> <output file>. Item list: one "<start> <end>" (8 hex digits, both
// inclusive) per line. Output (UTF-8, LF, tab separated, header first):
//   item from to type func instr     item = start; instr "" when the reference comes from data
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;

public class DataRefs extends GhidraScript {
	@Override
	public void run() throws Exception {
		if (!"FD2.LE".equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName());
		}
		String[] args = getScriptArgs();
		StringBuilder sb = new StringBuilder("item\tfrom\tto\ttype\tfunc\tinstr\n");
		ReferenceManager rm = currentProgram.getReferenceManager();
		int n = 0;
		for (String line : Files.readAllLines(Paths.get(args[0]))) {
			if (line.isBlank()) continue;
			String[] p = line.trim().split(" ");
			AddressSet set = new AddressSet(toAddr(p[0]), toAddr(p[1]));
			AddressIterator it = rm.getReferenceDestinationIterator(set, true);
			while (it.hasNext()) {
				Address to = it.next();
				for (Reference r : rm.getReferencesTo(to)) {
					Function f = getFunctionContaining(r.getFromAddress());
					Instruction i = getInstructionContaining(r.getFromAddress());
					sb.append(p[0]).append('\t').append(r.getFromAddress()).append('\t').append(to)
						.append('\t').append(r.getReferenceType()).append('\t')
						.append(f == null ? "" : f.getName()).append('\t')
						.append(i == null ? "" : i.toString()).append('\n');
					n++;
				}
			}
		}
		Files.write(Paths.get(args[1]), sb.toString().getBytes(StandardCharsets.UTF_8));
		println("refs=" + n);
	}
}
