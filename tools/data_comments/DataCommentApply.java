// Writes the comments of an operation list to FD2.LE, all or nothing. Decides nothing.
// Arguments: <operation list> <trial | apply>. Each line of the list (UTF-8, tab separated, text
// escaped: \\ \t \n):
//   data  <address> <plate>     the address gets this plate ("" = none) and loses every other
//                               comment except the loader's fixup note
//   code  <address> <plate>     only the plate of an instruction address changes ("" = none)
// "data" on an address inside an instruction, "code" on any other address or on a function entry is
// an error; an error or trial mode rolls the transaction back. Never saves the program.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.*;
import java.nio.file.*;
import java.util.Objects;

public class DataCommentApply extends GhidraScript {
	private int changes;

	@Override
	public void run() throws Exception {
		if (!"FD2.LE".equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName());
		}
		String[] args = getScriptArgs();
		boolean apply = args[1].equals("apply");
		if (!apply && !args[1].equals("trial")) throw new IllegalArgumentException(args[1]);
		int tx = currentProgram.startTransaction("data comments");
		boolean ok = false;
		try {
			for (String line : Files.readAllLines(Paths.get(args[0]))) {
				String[] c = line.split("\t", -1);
				if (c.length != 3) throw new IllegalArgumentException("bad line: " + line);
				Address a = currentProgram.getAddressFactory().getAddress(c[1]);
				boolean code = getInstructionContaining(a) != null;
				if (code != c[0].equals("code") || getFunctionAt(a) != null) {
					throw new IllegalStateException(c[0] + " at " + a);
				}
				set(a, CommentType.PLATE, unesc(c[2]));
				if (code) continue;
				for (CommentType t : CommentType.values()) {
					if (t == CommentType.PLATE) continue;
					String old = currentProgram.getListing().getComment(t, a);
					if (old != null && t == CommentType.PRE && old.matches("fixup to -> [0-9a-f]{8}")) continue;
					set(a, t, "");
				}
			}
			ok = true;
		} finally {
			currentProgram.endTransaction(tx, ok && apply);
		}
		println("mode=" + args[1] + " changes=" + changes);
	}

	private void set(Address a, CommentType t, String text) {
		String v = text.isEmpty() ? null : text;
		if (Objects.equals(currentProgram.getListing().getComment(t, a), v)) return;
		currentProgram.getListing().setComment(a, t, v);
		changes++;
	}

	private static String unesc(String s) {
		StringBuilder b = new StringBuilder();
		for (int i = 0; i < s.length(); i++) {
			char c = s.charAt(i);
			if (c != '\\') { b.append(c); continue; }
			char n = s.charAt(++i);
			b.append(n == 'n' ? '\n' : n == 't' ? '\t' : n);
		}
		return b.toString();
	}
}
