// Coverage facts of FD2.LE: everything needed to show that Ghidra's functions cover all game
// code. Read-only; the program is not modified.
//
// Run through Ghidra MCP (see tools/coverage/_index.md); the only argument is the output
// directory and it is required (the script is copied to ~/ghidra_scripts before it runs, so it
// cannot find the repo from its own path). Refuses any program other than FD2.LE.
//
// The code objects are the LE objects whose flags have the executable bit (0x0004), read from the
// LE object table in the raw file image the LE loader keeps in the ".image" overlay block. Ghidra
// marks no memory block executable, which is why find_code_gaps reports nothing for this program.
//
// Output (UTF-8, LF, tab separated, header line first). Addresses are lowercase hex without 0x.
//
// objects.tsv -- one row per LE object:
//   obj base vsize flags exec block block_start block_size
//   block / block_start / block_size describe the Ghidra memory block containing the object
//   base ("-" when none).
//
// functions.tsv -- one row per function, in entry order:
//   name entry body_min body_max ranges size insns in_code
//   ranges = number of address ranges of the body, size = addresses in the body,
//   insns = instructions in the body, in_code = 1 when the body lies inside the code objects.
//
// runs.tsv -- one row per maximal address range of the code objects that no function body
// contains:
//   start end len prev next
//   prev / next = the function containing the address just before / after the range ("-" when
//   none or outside the code objects).
//
// units.tsv -- one row per code unit of the code objects that is not an instruction lying wholly
// inside a function body:
//   kind start len owner owner_end dtype label bytes text
//   kind      INSN (instruction), DATA (defined data), UNDEF (undefined byte)
//   owner     function containing the first byte ("-" when none); owner_end the one containing
//             the last byte
//   dtype     data type name of a DATA unit ("-" otherwise)
//   label     primary symbol at the unit's start ("-" when none)
//   bytes     the first 16 bytes in hex, followed by ".." when the unit is longer
//   text      the instruction, or the data's value representation
//
// flows.tsv -- one row per flow of a function's instruction whose destination lies outside the
// function's own body, and one row per computed flow with no known destination:
//   kind computed func instr text target tfunc tentry tunit reftype
//   kind      JUMP, CALL, or FALL (fall-through into an address outside the body)
//   computed  1 when the instruction's flow type is computed (indirect)
//   target    destination ("-" for a computed flow with no known destination)
//   tfunc     function containing the destination ("-" when none); tentry = 1 when the
//             destination is that function's entry
//   tunit     what is at the destination: INSN (instruction start), INSN_MID (inside an
//             instruction), DATA (defined data start), DATA_MID, UNDEF, NOCODE (outside the code
//             objects), "-" for no destination
//   reftype   Ghidra reference type of the flow reference ("-" when there is none, e.g. FALL)
//
// refs.tsv -- one row per reference into the code objects that flows.tsv does not already list:
// every non-flow reference, and every flow reference whose source is not inside a function:
//   kind func instr text target tfunc tentry tunit reftype flow fixup unit_fixups
//   kind = REF; flow = 1 for a flow reference; fixup = 1 when a fixup site inside the source
//   code unit stores exactly the target (the source really holds that address), 0 otherwise,
//   "-" for a non-memory source; unit_fixups = number of fixup sites inside the source code
//   unit; func = function containing the source ("-" when none); instr = source address
//   ("-" when the source is not a memory address, e.g. the program entry point); text = the
//   source code unit.
//
// fixups.tsv -- one row per LE fixup site whose target lies in the code objects, i.e. every place
// the program holds the address of something in the code objects (pointer tables, pushed
// callbacks, jump tables, direct operands):
//   site func text target tfunc tentry tunit
//   site = address of the fixed-up dword; func / text = the function and the code unit containing
//   it ("-" when none); target = the dword stored there. A fixup that crosses a page boundary is
//   recorded twice at the same site and gives one row. Every relocation of this program is the
//   32-bit offset type; any other type, or a length other than 1..4, stops the script.
//
// elsewhere.tsv -- one row per instruction outside the code objects:
//   block addr text
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class CoverageFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	// LE format constants: IBM "Linear eXecutable Module Format" (the LX specification; LE shares
	// these fields). Header +0x40 = object table offset (from the header), +0x44 = object count; each
	// object table entry is 24 bytes: virtual size, relocation base, flags, page map index, page count,
	// reserved. Object flag 0x0004 = executable. Fixup source type 0x07 = 32-bit offset. The MZ stub's
	// offset 0x3C holds the new-header offset (DOS MZ format).
	private static final String IMAGE_BLOCK = ".image"; // Ghidra LE loader's raw file image block
	private static final int LE_EXEC_FLAG = 0x0004;
	private static final int LE_OFFSET32_FIXUP = 7;
	private Listing listing;
	private FunctionManager fm;
	private Memory mem;
	private AddressSet code;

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
		listing = currentProgram.getListing();
		fm = currentProgram.getFunctionManager();
		mem = currentProgram.getMemory();
		code = new AddressSet();

		StringBuilder objects = header("obj", "base", "vsize", "flags", "exec", "block",
			"block_start", "block_size");
		readObjects(objects);
		if (code.isEmpty()) {
			throw new IllegalStateException("LE object table has no executable object");
		}

		StringBuilder functions = header("name", "entry", "body_min", "body_max", "ranges", "size",
			"insns", "in_code");
		AddressSet owned = new AddressSet();
		int nf = 0;
		for (Function f : fm.getFunctions(true)) {
			AddressSetView body = f.getBody();
			owned.add(body);
			int insns = 0;
			for (Instruction ins : listing.getInstructions(body, true)) {
				insns++;
			}
			row(functions, f.getName(), hex(f.getEntryPoint()), hex(body.getMinAddress()),
				hex(body.getMaxAddress()), body.getNumAddressRanges(), body.getNumAddresses(), insns,
				code.contains(body) ? 1 : 0);
			nf++;
		}

		StringBuilder runs = header("start", "end", "len", "prev", "next");
		AddressSet unowned = code.subtract(owned);
		for (AddressRange r : unowned.getAddressRanges()) {
			row(runs, hex(r.getMinAddress()), hex(r.getMaxAddress()), r.getLength(),
				ownerName(r.getMinAddress().previous()), ownerName(r.getMaxAddress().next()));
		}

		StringBuilder units = header("kind", "start", "len", "owner", "owner_end", "dtype", "label",
			"bytes", "text");
		int nunits = 0;
		for (CodeUnit cu : listing.getCodeUnits(code, true)) {
			Function first = fm.getFunctionContaining(cu.getMinAddress());
			Function last = fm.getFunctionContaining(cu.getMaxAddress());
			boolean isInsn = cu instanceof Instruction;
			if (isInsn && first != null && first == last) {
				continue;
			}
			String kind = isInsn ? "INSN" : (((Data) cu).isDefined() ? "DATA" : "UNDEF");
			String dtype = "DATA".equals(kind) ? ((Data) cu).getDataType().getName() : "-";
			String text = isInsn ? cu.toString() : ((Data) cu).getDefaultValueRepresentation();
			row(units, kind, hex(cu.getMinAddress()), cu.getLength(), name(first), name(last), dtype,
				label(cu.getMinAddress()), bytes(cu), clean(text));
			nunits++;
		}

		StringBuilder flows = header("kind", "computed", "func", "instr", "text", "target", "tfunc",
			"tentry", "tunit", "reftype");
		int nflows = 0;
		for (Function f : fm.getFunctions(true)) {
			AddressSetView body = f.getBody();
			for (Instruction ins : listing.getInstructions(body, true)) {
				FlowType ft = ins.getFlowType();
				String kind = ft.isCall() ? "CALL" : "JUMP";
				String computed = ft.isComputed() ? "1" : "0";
				Address[] dests = ins.getFlows();
				for (Address t : dests) {
					if (!body.contains(t)) {
						flowRow(flows, kind, computed, f, ins, t, refType(ins, t));
						nflows++;
					}
				}
				if (ft.isComputed() && dests.length == 0) {
					row(flows, kind, computed, f.getName(), hex(ins.getAddress()), clean(ins.toString()),
						"-", "-", "-", "-", "-");
					nflows++;
				}
				Address fall = ins.getFallThrough();
				if (fall != null && !body.contains(fall)) {
					flowRow(flows, "FALL", computed, f, ins, fall, "-");
					nflows++;
				}
			}
		}

		TreeSet<Address> sites = new TreeSet<>();
		Iterator<Relocation> relocs = currentProgram.getRelocationTable().getRelocations();
		while (relocs.hasNext()) {
			Relocation r = relocs.next();
			if (r.getType() != LE_OFFSET32_FIXUP || r.getLength() < 1 || r.getLength() > 4) {
				throw new IllegalStateException("unexpected relocation at " + r.getAddress() + ": type "
					+ r.getType() + " length " + r.getLength());
			}
			sites.add(r.getAddress());
		}

		StringBuilder refs = header("kind", "func", "instr", "text", "target", "tfunc", "tentry",
			"tunit", "reftype", "flow", "fixup", "unit_fixups");
		int nrefs = 0;
		ReferenceManager rm = currentProgram.getReferenceManager();
		AddressIterator dests = rm.getReferenceDestinationIterator(code, true);
		while (dests.hasNext()) {
			Address t = dests.next();
			List<Reference> to = new ArrayList<>();
			for (Reference r : rm.getReferencesTo(t)) {
				to.add(r);
			}
			to.sort(Comparator.comparing(Reference::getFromAddress)
				.thenComparing(r -> r.getReferenceType().getName()));
			for (Reference r : to) {
				Address from = r.getFromAddress();
				boolean memFrom = from.isMemoryAddress();
				Function src = memFrom ? fm.getFunctionContaining(from) : null;
				if (r.getReferenceType().isFlow() && src != null) {
					continue;
				}
				Function tf = fm.getFunctionContaining(t);
				CodeUnit scu = memFrom ? listing.getCodeUnitContaining(from) : null;
				String held = "-", inUnit = "-";
				if (scu != null) {
					int n = 0;
					boolean exact = false;
					for (Address site : sites.subSet(scu.getMinAddress(), true, scu.getMaxAddress(), true)) {
						n++;
						exact |= (mem.getInt(site) & 0xFFFFFFFFL) == t.getOffset();
					}
					held = exact ? "1" : "0";
					inUnit = Integer.toString(n);
				}
				row(refs, "REF", name(src), memFrom ? hex(from) : "-",
					scu == null ? "-" : clean(scu.toString()), hex(t), name(tf), entryFlag(tf, t),
					unitKind(t), r.getReferenceType().getName(), r.getReferenceType().isFlow() ? 1 : 0,
					held, inUnit);
				nrefs++;
			}
		}

		StringBuilder fixups = header("site", "func", "text", "target", "tfunc", "tentry", "tunit");
		int nsites = 0, nfix = 0;
		for (Address site : sites) {
			nsites++;
			Address t = toAddr(mem.getInt(site) & 0xFFFFFFFFL);
			if (!code.contains(t)) {
				continue;
			}
			Function src = fm.getFunctionContaining(site);
			CodeUnit scu = listing.getCodeUnitContaining(site);
			Function tf = fm.getFunctionContaining(t);
			row(fixups, hex(site), name(src), scu == null ? "-" : clean(scu.toString()), hex(t),
				name(tf), entryFlag(tf, t), unitKind(t));
			nfix++;
		}

		StringBuilder elsewhere = header("block", "addr", "text");
		int nelse = 0;
		for (Instruction ins : listing.getInstructions(true)) {
			if (!code.contains(ins.getAddress())) {
				MemoryBlock b = mem.getBlock(ins.getAddress());
				row(elsewhere, b == null ? "-" : b.getName(), hex(ins.getAddress()), clean(ins.toString()));
				nelse++;
			}
		}

		Files.createDirectories(outDir);
		write(outDir, "objects.tsv", objects);
		write(outDir, "functions.tsv", functions);
		write(outDir, "runs.tsv", runs);
		write(outDir, "units.tsv", units);
		write(outDir, "flows.tsv", flows);
		write(outDir, "refs.tsv", refs);
		write(outDir, "fixups.tsv", fixups);
		write(outDir, "elsewhere.tsv", elsewhere);
		println("functions=" + nf + " runs=" + unowned.getNumAddressRanges() + " units=" + nunits
			+ " flows=" + nflows + " refs=" + nrefs + " fixup_sites=" + nsites + " code_fixups=" + nfix
			+ " elsewhere=" + nelse);
	}

	/** Reads the LE object table from the raw image and adds every executable object to code. */
	private void readObjects(StringBuilder out) throws Exception {
		MemoryBlock img = mem.getBlock(IMAGE_BLOCK);
		if (img == null) {
			throw new IllegalStateException("no " + IMAGE_BLOCK + " block holding the raw file image");
		}
		Address b = img.getStart();
		long le = 0;
		if (mem.getShort(b) == 0x5A4D) { // "MZ" stub: LE header offset at 0x3C
			le = mem.getInt(b.add(0x3C)) & 0xFFFFFFFFL;
		}
		Address h = b.add(le);
		if (mem.getByte(h) != 'L' || mem.getByte(h.add(1)) != 'E') {
			throw new IllegalStateException("no LE signature at image offset 0x" + Long.toHexString(le));
		}
		long table = mem.getInt(h.add(0x40)) & 0xFFFFFFFFL; // object table, relative to the header
		int count = mem.getInt(h.add(0x44));
		for (int i = 0; i < count; i++) {
			Address e = h.add(table + 24L * i);
			long vsize = mem.getInt(e) & 0xFFFFFFFFL;
			long base = mem.getInt(e.add(4)) & 0xFFFFFFFFL;
			int flags = mem.getInt(e.add(8));
			boolean exec = (flags & LE_EXEC_FLAG) != 0;
			Address start = toAddr(base);
			MemoryBlock blk = mem.getBlock(start);
			row(out, i + 1, Long.toHexString(base), Long.toHexString(vsize), Integer.toHexString(flags),
				exec ? 1 : 0, blk == null ? "-" : blk.getName(), blk == null ? "-" : hex(blk.getStart()),
				blk == null ? "-" : Long.toHexString(blk.getSize()));
			if (exec && vsize > 0) {
				code.add(start, start.add(vsize - 1));
			}
		}
	}

	private void flowRow(StringBuilder out, String kind, String computed, Function f, Instruction ins,
			Address t, String reftype) {
		Function tf = fm.getFunctionContaining(t);
		row(out, kind, computed, f.getName(), hex(ins.getAddress()), clean(ins.toString()), hex(t),
			name(tf), entryFlag(tf, t), unitKind(t), reftype);
	}

	private String refType(Instruction ins, Address t) {
		for (Reference r : ins.getReferencesFrom()) {
			if (r.getToAddress().equals(t) && r.getReferenceType().isFlow()) {
				return r.getReferenceType().getName();
			}
		}
		return "-";
	}

	private String unitKind(Address t) {
		if (!code.contains(t)) {
			return "NOCODE";
		}
		CodeUnit cu = listing.getCodeUnitContaining(t);
		if (cu instanceof Instruction) {
			return cu.getMinAddress().equals(t) ? "INSN" : "INSN_MID";
		}
		Data d = (Data) cu;
		if (!d.isDefined()) {
			return "UNDEF";
		}
		return d.getMinAddress().equals(t) ? "DATA" : "DATA_MID";
	}

	private String ownerName(Address a) {
		if (a == null || !code.contains(a)) {
			return "-";
		}
		return name(fm.getFunctionContaining(a));
	}

	private String label(Address a) {
		Symbol s = currentProgram.getSymbolTable().getPrimarySymbol(a);
		return s == null ? "-" : clean(s.getName());
	}

	private static String bytes(CodeUnit cu) throws MemoryAccessException {
		int n = Math.min(cu.getLength(), 16);
		byte[] b = new byte[n];
		cu.getBytes(b, 0);
		StringBuilder s = new StringBuilder();
		for (byte x : b) {
			s.append(String.format("%02x", x & 0xFF));
		}
		return cu.getLength() > n ? s + ".." : s.toString();
	}

	private static String entryFlag(Function f, Address t) {
		return f == null ? "-" : (f.getEntryPoint().equals(t) ? "1" : "0");
	}

	private static String name(Function f) {
		return f == null ? "-" : f.getName();
	}

	private static String hex(Address a) {
		return Long.toHexString(a.getOffset());
	}

	private static String clean(String s) {
		return s == null || s.isEmpty() ? "-" : s.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
	}

	private static StringBuilder header(String... cols) {
		return new StringBuilder(String.join("\t", cols)).append('\n');
	}

	private static void row(StringBuilder out, Object... cols) {
		for (int i = 0; i < cols.length; i++) {
			if (i > 0) {
				out.append('\t');
			}
			out.append(cols[i]);
		}
		out.append('\n');
	}

	private static void write(Path dir, String name, StringBuilder s) throws Exception {
		Files.write(dir.resolve(name), s.toString().getBytes(StandardCharsets.UTF_8));
	}
}
