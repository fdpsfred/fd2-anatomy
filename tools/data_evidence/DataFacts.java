// Data-side facts of FD2.LE for the data evidence list (tools/data_evidence/) and the data
// roll-call (tools/data_rollcall/): every defined data item, every label, every non-flow reference to an address that is not an instruction start,
// every LE fixup outside the instructions, and the memory blocks. Read-only; the program is not
// modified. No row says what a datum is or where a label belongs; every column is a listing,
// symbol-table, reference or load-format fact.
//
// Run through Ghidra MCP (see tools/data_evidence/_index.md); the only argument is the output
// directory and it is required (the script is copied to ~/ghidra_scripts before it runs, so it
// cannot find the repo from its own path). Refuses any program other than FD2.LE.
//
// Output (UTF-8, LF, tab separated, header line first). An address is 8-digit lowercase hex in the
// default space, and <space>::<8-digit hex> in an overlay space (the LE loader's .image block).
//
// items.tsv -- every top-level defined data item (Listing.getDefinedData), in address order:
//   addr len type name func
//   name   the primary symbol at the item's start (empty when there is none)
//   func   the function whose body holds the item (empty when none)
//
// labels.tsv -- every label symbol (SymbolType.LABEL, stored, not dynamic) at a memory address, in
// address order then by name:
//   addr name namespace source primary where item ioff fixup
//   where  code (the start of an instruction), insn (inside an instruction, not at its start),
//          data (inside a defined data item), undef (memory with no defined data and no
//          instruction), unmapped (an address in no memory block)
//   item ioff   the start of the defined data item holding it and the offset from that start
//   fixup  yes when an LE fixup (Ghidra relocation) has its site exactly at the address
//
// refs.tsv -- every non-flow reference whose source is an instruction or a defined data item and
// whose target is a memory address (default or overlay space) that is not the start of an
// instruction, in (source, target, type) order:
//   from to type source from_kind from_unit from_site from_func fixup to_where to_symbol to_dynamic
//   source      the reference's source type (DEFAULT / ANALYSIS / USER_DEFINED / IMPORTED)
//   from_kind   insn / data
//   from_unit   the start of the code unit holding the source address
//   from_site   yes when an LE fixup has its site exactly at the source address
//   from_func   the function whose body holds the source (empty when none)
//   fixup       yes when a fixup site inside the source code unit stores the target's offset as
//               its dword (the rule of tools/coverage/), else no
//   to_where    insn / data / undef / unmapped, as in labels.tsv
//   to_symbol   the primary symbol Ghidra shows at the target (a stored label or function, or a
//               dynamic name such as DAT_xxxxxxxx; empty when none); to_dynamic yes / no
//
// fixups.tsv -- every LE fixup (Ghidra relocation; a site recorded twice is listed once), in site
// order:
//   site stored where item ioff twhere
//   stored   the dword at the site (empty when it cannot be read)
//   where item ioff   the place of the site, as in labels.tsv (insn for a site inside an
//            instruction)
//   twhere   the place of the stored dword taken as an address of the default space (code for
//            the start of an instruction)
//
// blocks.tsv -- every memory block: name start end overlay initialized
//
// Console: "items=<n> labels=<n> refs=<n> fixups=<n> blocks=<n>".
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class DataFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private Listing listing;
	private Memory mem;
	private RelocationTable relocs;
	private SymbolTable symtab;
	private FunctionManager fm;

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
		listing = currentProgram.getListing();
		mem = currentProgram.getMemory();
		relocs = currentProgram.getRelocationTable();
		symtab = currentProgram.getSymbolTable();
		fm = currentProgram.getFunctionManager();

		// items
		StringBuilder items = header("addr", "len", "type", "name", "func");
		int ni = 0;
		for (Data d : listing.getDefinedData(true)) {
			Address a = d.getMinAddress();
			Symbol p = symtab.getPrimarySymbol(a);
			row(items, fmt(a), Integer.toString(d.getLength()), d.getDataType().getName(),
				p == null ? "" : p.getName(), funcName(a));
			ni++;
		}

		// labels
		List<String[]> lrows = new ArrayList<>();
		SymbolIterator sit = symtab.getAllSymbols(false);
		while (sit.hasNext()) {
			Symbol s = sit.next();
			if (s.getSymbolType() != SymbolType.LABEL || s.isDynamic()) continue;
			Address a = s.getAddress();
			if (!a.isMemoryAddress()) continue;
			String[] w = where(a);
			lrows.add(new String[]{fmt(a), s.getName(), s.getParentNamespace().getName(true),
				s.getSource().toString(), s.isPrimary() ? "yes" : "no", w[0], w[1], w[2],
				fixupAt(a) ? "yes" : "no", sortKey(a)});
		}
		lrows.sort(Comparator.comparing((String[] r) -> r[9]).thenComparing(r -> r[1]));
		StringBuilder labels = header("addr", "name", "namespace", "source", "primary", "where", "item", "ioff",
			"fixup");
		for (String[] r : lrows) row(labels, Arrays.copyOf(r, 9));

		// references
		List<String[]> rrows = new ArrayList<>();
		ReferenceManager rm = currentProgram.getReferenceManager();
		AddressIterator srcs = rm.getReferenceSourceIterator(currentProgram.getMemory(), true);
		while (srcs.hasNext()) {
			Address from = srcs.next();
			CodeUnit cu = listing.getCodeUnitContaining(from);
			String fromKind;
			if (cu instanceof Instruction) fromKind = "insn";
			else if (cu instanceof Data && ((Data) cu).isDefined()) fromKind = "data";
			else continue;
			for (Reference r : rm.getReferencesFrom(from)) {
				if (r.getReferenceType().isFlow()) continue;
				Address to = r.getToAddress();
				if (!to.isMemoryAddress() || to.isStackAddress() || to.isRegisterAddress()) continue;
				if (listing.getInstructionAt(to) != null) continue;
				Symbol ps = symtab.getPrimarySymbol(to);
				String[] w = where(to);
				rrows.add(new String[]{fmt(from), fmt(to), r.getReferenceType().getName(), r.getSource().toString(),
					fromKind, fmt(cu.getMinAddress()), fixupAt(from) ? "yes" : "no", funcName(from),
					supported(cu, to) ? "yes" : "no", w[0], ps == null ? "" : ps.getName(),
					ps != null && ps.isDynamic() ? "yes" : "no", sortKey(from) + sortKey(to)});
			}
		}
		rrows.sort(Comparator.comparing((String[] r) -> r[12]).thenComparing(r -> r[2]).thenComparing(r -> r[3]));
		StringBuilder refs = header("from", "to", "type", "source", "from_kind", "from_unit", "from_site", "from_func",
			"fixup", "to_where", "to_symbol", "to_dynamic");
		for (String[] r : rrows) row(refs, Arrays.copyOf(r, 12));

		// fixups
		TreeMap<String, String[]> frows = new TreeMap<>();
		Iterator<Relocation> rit = relocs.getRelocations();
		while (rit.hasNext()) {
			Address site = rit.next().getAddress();
			String[] w = where(site);
			String stored = "", tw = "";
			try {
				long v = mem.getInt(site) & 0xffffffffL;
				stored = String.format("%08x", v);
				tw = where(toAddr(v))[0];
			} catch (MemoryAccessException e) {
				// a site whose dword cannot be read: both columns stay empty
			}
			frows.put(sortKey(site), new String[]{fmt(site), stored, w[0], w[1], w[2], tw});
		}
		StringBuilder fixups = header("site", "stored", "where", "item", "ioff", "twhere");
		for (String[] r : frows.values()) row(fixups, r);

		// blocks
		StringBuilder blocks = header("name", "start", "end", "overlay", "initialized");
		for (MemoryBlock b : mem.getBlocks()) {
			row(blocks, b.getName(), fmt(b.getStart()), fmt(b.getEnd()),
				b.getStart().getAddressSpace().isOverlaySpace() ? "yes" : "no", b.isInitialized() ? "yes" : "no");
		}

		Path out = Paths.get(args[0]);
		Files.createDirectories(out);
		Files.write(out.resolve("items.tsv"), items.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(out.resolve("labels.tsv"), labels.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(out.resolve("refs.tsv"), refs.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(out.resolve("fixups.tsv"), fixups.toString().getBytes(StandardCharsets.UTF_8));
		Files.write(out.resolve("blocks.tsv"), blocks.toString().getBytes(StandardCharsets.UTF_8));
		println("items=" + ni + " labels=" + lrows.size() + " refs=" + rrows.size() + " fixups=" + frows.size()
			+ " blocks=" + mem.getBlocks().length);
	}

	/** {where, item start, offset in the item} of a memory address (see labels.tsv). */
	private String[] where(Address a) {
		if (!mem.contains(a)) return new String[]{"unmapped", "", ""};
		Instruction ins = listing.getInstructionContaining(a);
		if (ins != null) return new String[]{ins.getMinAddress().equals(a) ? "code" : "insn", "", ""};
		Data d = listing.getDefinedDataContaining(a);
		if (d == null) return new String[]{"undef", "", ""};
		Address s = d.getMinAddress();
		return new String[]{"data", fmt(s), "0x" + Long.toHexString(a.subtract(s))};
	}

	/** An LE fixup has its site exactly at a. */
	private boolean fixupAt(Address a) {
		Iterator<Relocation> it = relocs.getRelocations(new AddressSet(a, a));
		while (it.hasNext()) if (it.next().getAddress().equals(a)) return true;
		return false;
	}

	/** A fixup site inside the code unit stores the target's offset as its dword. */
	private boolean supported(CodeUnit cu, Address to) {
		Iterator<Relocation> it = relocs.getRelocations(new AddressSet(cu.getMinAddress(), cu.getMaxAddress()));
		while (it.hasNext()) {
			Address site = it.next().getAddress();
			try {
				if ((mem.getInt(site) & 0xffffffffL) == to.getOffset()) return true;
			} catch (MemoryAccessException e) {
				// a site whose dword cannot be read stores nothing
			}
		}
		return false;
	}

	private String funcName(Address a) {
		Function f = fm.getFunctionContaining(a);
		return f == null ? "" : f.getName();
	}

	private static String fmt(Address a) {
		String h = String.format("%08x", a.getOffset());
		return a.getAddressSpace().isOverlaySpace() ? a.getAddressSpace().getName() + "::" + h : h;
	}

	/** Sorts the default space first, then overlay spaces by name, each by offset. */
	private static String sortKey(Address a) {
		String sp = a.getAddressSpace().isOverlaySpace() ? "1" + a.getAddressSpace().getName() : "0";
		return sp + "|" + String.format("%016x", a.getOffset());
	}

	private static StringBuilder header(String... cols) {
		StringBuilder sb = new StringBuilder();
		sb.append(String.join("\t", cols)).append('\n');
		return sb;
	}

	private static void row(StringBuilder sb, String... cells) {
		for (int i = 0; i < cells.length; i++) {
			if (i > 0) sb.append('\t');
			sb.append(cells[i].replace('\t', ' ').replace('\n', ' ').replace('\r', ' '));
		}
		sb.append('\n');
	}
}
