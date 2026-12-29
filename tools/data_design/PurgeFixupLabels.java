// Deletes the fix_off32_ labels that are closed facts (tools/data_rollcall/: the name is
// "fix_off32_" plus 8 lowercase hex digits, the source is ANALYSIS, and an LE fixup -- a Ghidra
// relocation -- has its site exactly at the label's address). Every symbol whose name starts with
// "fix_off32_" is checked one by one against the three conditions; a symbol failing any of them is
// left in place and listed for a judge.
//
// Run through Ghidra MCP (tools/data_design/fix_off32_purge.py); arguments: the output directory
// (required: the script is copied to ~/ghidra_scripts before it runs and cannot find the repo
// from its own path), then "apply" to delete (without it nothing is changed). Refuses any program
// other than FD2.LE. Saving the program is the caller's step.
//
// Output (UTF-8, LF, tab separated, header line first), into the output directory:
//   checked.tsv -- every symbol named fix_off32_*, in address order then by name:
//     addr name type source name_ok source_ok fixup_ok closed deleted
//   name_ok / source_ok / fixup_ok   yes or no for each condition; closed is yes when all three
//   hold; deleted is yes when the symbol was deleted by this run
//
// Console: "fix_off32=<n> closed=<n> deleted=<n> kept=<n> mode=<check|apply>".

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.symbol.*;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.regex.Pattern;

public class PurgeFixupLabels extends GhidraScript {

	private static final Pattern NAME = Pattern.compile("^fix_off32_[0-9a-f]{8}$");

	@Override
	public void run() throws Exception {
		String[] args = getScriptArgs();
		if (args.length < 1 || args[0].isBlank()) {
			throw new IllegalArgumentException("the output directory is required");
		}
		if (!"FD2.LE".equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName() + ", not FD2.LE");
		}
		boolean apply = args.length > 1 && "apply".equals(args[1]);
		Path out = Paths.get(args[0]);
		Files.createDirectories(out);
		println("Program: " + currentProgram.getName());

		RelocationTable relocs = currentProgram.getRelocationTable();
		SymbolTable st = currentProgram.getSymbolTable();
		List<Symbol> syms = new ArrayList<>();
		SymbolIterator it = st.getAllSymbols(false);       // stored symbols only, as DataFacts.java
		while (it.hasNext()) {
			Symbol s = it.next();
			if (s.getName().startsWith("fix_off32_")) syms.add(s);
		}
		syms.sort((x, y) -> {
			int c = x.getAddress().compareTo(y.getAddress());
			return c != 0 ? c : x.getName().compareTo(y.getName());
		});

		StringBuilder sb = new StringBuilder("addr\tname\ttype\tsource\tname_ok\tsource_ok\tfixup_ok\tclosed\tdeleted\n");
		int closed = 0, deleted = 0;
		for (Symbol s : syms) {
			monitor.checkCancelled();
			Address a = s.getAddress();
			boolean nameOk = NAME.matcher(s.getName()).matches() && s.getSymbolType() == SymbolType.LABEL;
			boolean sourceOk = s.getSource() == SourceType.ANALYSIS;
			boolean fixupOk = a.isMemoryAddress() && exactSite(relocs, a);
			boolean isClosed = nameOk && sourceOk && fixupOk;
			boolean del = false;
			if (isClosed) {
				closed++;
				if (apply) {
					del = s.delete();
					if (!del) throw new IllegalStateException("could not delete " + s.getName() + " at " + a);
					deleted++;
				}
			}
			sb.append(fmt(a)).append('\t').append(s.getName()).append('\t').append(s.getSymbolType())
				.append('\t').append(s.getSource()).append('\t').append(yn(nameOk)).append('\t')
				.append(yn(sourceOk)).append('\t').append(yn(fixupOk)).append('\t').append(yn(isClosed))
				.append('\t').append(yn(del)).append('\n');
		}
		Files.write(out.resolve("checked.tsv"), sb.toString().getBytes(StandardCharsets.UTF_8));
		println("fix_off32=" + syms.size() + " closed=" + closed + " deleted=" + deleted + " kept="
			+ (syms.size() - deleted) + " mode=" + (apply ? "apply" : "check"));
	}

	/** Some relocation's site is exactly a (the same test as DataFacts.java's fixupAt). */
	private static boolean exactSite(RelocationTable relocs, Address a) {
		Iterator<Relocation> it = relocs.getRelocations(new AddressSet(a, a));
		while (it.hasNext()) {
			if (it.next().getAddress().equals(a)) return true;
		}
		return false;
	}

	private static String yn(boolean b) {
		return b ? "yes" : "no";
	}

	private static String fmt(Address a) {
		String sp = a.getAddressSpace().isOverlaySpace() ? a.getAddressSpace().getName() + "::" : "";
		return sp + String.format("%08x", a.getOffset());
	}
}
