// Function-level facts of FD2.LE for the Ghidra alignment check (tools/ghidra_align/). Read-only;
// the program is not modified. Covers every game function (name starts with "fd2_", or "main").
//
// Run through Ghidra MCP (see tools/ghidra_align/_index.md). Arguments: the output directory
// (required; the script is copied to ~/ghidra_scripts before it runs, so it cannot find the repo
// from its own path), then optionally a comma separated list of function names to restrict the
// game functions to. Refuses any program other than FD2.LE. Test mode: a second argument of
// "@types" writes only types.tsv (descriptors of a fixed set of built-in types).
//
// Output (UTF-8, LF, tab separated, header line first; text fields escaped: \ -> \\, TAB -> \t,
// LF -> \n, CR -> \r):
//
// functions.tsv  entry name cc varargs custom_storage sig_source ret
//   cc              calling convention name as Ghidra stores it ("unknown" when none)
//   varargs         1 when the signature has varargs
//   custom_storage  1 when the function uses custom variable storage
//   sig_source      SourceType of the signature
//   ret             type descriptor of the return type (grammar below)
// params.tsv     entry ordinal name source storage type
// locals.tsv     entry name source storage type        local variables stored in the database
// decomp.tsv     entry kind name class locked
//   kind = var    a variable shown in the decompiled C (one row per distinct name and class);
//                 class = HighVariable class (HighLocal, HighParam, HighOther, ...), globals and
//                 constants excluded; locked = 1 when the decompiler's symbol has its name locked
//   kind = error  the decompiler failed; name = error message
// plates.tsv     entry plate                           plate comment at the entry ("" when none)
// callers.tsv    entry caller site                     every call reference to the entry
// overrides.tsv  entry instr override text             instructions of the function body with a
//                                                      flow override
// instructions.txt                                     address of every instruction in the program
// error_bookmarks.tsv  addr category func comment      every bookmark of type Error in the program
//
// Type descriptor grammar (facts only; the Python side decides what matches):
//   void | undef:<len> | bool:<len> | char:<len> | s<len> | u<len> | float:<len>
//   (char is plain char only; uchar / schar are u<len> / s<len>)
//   enum:<name>:<len> | struct:<name> | union:<name> | func:<name>
//   ptr(<descriptor>) (ptr(undef:0) for a bare pointer) | arr(<descriptor>,<count>) | td:<name>=<descriptor> | other:<name>:<len>
import ghidra.app.decompiler.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class AlignFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";
	private static final char T = '\t';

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
		if (args.length > 1 && args[1].equals("@types")) {
			builtinTypes(outDir);
			return;
		}
		Set<String> only = null;
		if (args.length > 1 && !args[1].isBlank()) {
			only = new HashSet<>(Arrays.asList(args[1].split(",")));
		}

		StringBuilder funcs = header("entry", "name", "cc", "varargs", "custom_storage", "sig_source", "ret");
		StringBuilder params = header("entry", "ordinal", "name", "source", "storage", "type");
		StringBuilder locals = header("entry", "name", "source", "storage", "type");
		StringBuilder decomp = header("entry", "kind", "name", "class", "locked");
		StringBuilder plates = header("entry", "plate");
		StringBuilder callers = header("entry", "caller", "site");
		StringBuilder overrides = header("entry", "instr", "override", "text");

		Listing listing = currentProgram.getListing();
		FunctionManager fm = currentProgram.getFunctionManager();
		ReferenceManager rm = currentProgram.getReferenceManager();
		DecompInterface di = new DecompInterface();
		di.openProgram(currentProgram);
		int nf = 0, fail = 0;
		for (Function f : fm.getFunctions(true)) {
			String fn = f.getName();
			if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
			if (only != null && !only.contains(fn)) continue;
			nf++;
			Address e = f.getEntryPoint();
			String cc = f.getCallingConventionName();
			row(funcs, e, fn, cc == null ? "unknown" : cc, f.hasVarArgs() ? 1 : 0,
				f.hasCustomVariableStorage() ? 1 : 0, f.getSignatureSource(), desc(f.getReturnType()));
			for (Parameter p : f.getParameters()) {
				row(params, e, p.getOrdinal(), p.getName(), p.getSource(), p.getVariableStorage(),
					desc(p.getDataType()));
			}
			for (Variable v : f.getLocalVariables()) {
				row(locals, e, v.getName(), v.getSource(), v.getVariableStorage(), desc(v.getDataType()));
			}
			String plate = listing.getComment(CommentType.PLATE, e);
			row(plates, e, plate == null ? "" : plate);
			for (Reference r : rm.getReferencesTo(e)) {
				if (!r.getReferenceType().isCall()) continue;
				Function c = fm.getFunctionContaining(r.getFromAddress());
				row(callers, e, c == null ? "" : c.getName(), r.getFromAddress());
			}
			for (Instruction ins : listing.getInstructions(f.getBody(), true)) {
				if (ins.getFlowOverride() != FlowOverride.NONE) {
					row(overrides, e, ins.getAddress(), ins.getFlowOverride(), ins.toString());
				}
			}
			DecompileResults res = di.decompileFunction(f, 120, monitor);
			ClangTokenGroup markup = res.getCCodeMarkup();
			if (res.getHighFunction() == null || markup == null) {
				fail++;
				String msg = res.getErrorMessage();
				row(decomp, e, "error", msg == null ? "no result" : msg.trim(), "", "");
				continue;
			}
			Map<String, String> seen = new TreeMap<>();
			List<ClangNode> toks = new ArrayList<>();
			markup.flatten(toks);
			for (ClangNode n : toks) {
				if (!(n instanceof ClangVariableToken)) continue;
				ClangVariableToken t = (ClangVariableToken) n;
				HighVariable hv = t.getHighVariable();
				if (hv == null || hv instanceof HighGlobal || hv instanceof HighConstant) continue;
				String name = t.getText();
				HighSymbol hs = hv.getSymbol();
				String key = name + T + hv.getClass().getSimpleName();
				// one unlocked occurrence makes the name unlocked
				String locked = (hs != null && hs.isNameLocked()) ? "1" : "0";
				seen.merge(key, locked, (x, y) -> (x.equals("1") && y.equals("1")) ? "1" : "0");
			}
			for (Map.Entry<String, String> s : seen.entrySet()) {
				decomp.append(e).append(T).append("var").append(T).append(s.getKey()).append(T)
					.append(s.getValue()).append('\n');
			}
		}
		di.dispose();

		StringBuilder instrs = new StringBuilder();
		for (Instruction ins : listing.getInstructions(true)) {
			instrs.append(ins.getAddress()).append('\n');
		}
		StringBuilder errors = header("addr", "category", "func", "comment");
		Iterator<Bookmark> bit = currentProgram.getBookmarkManager().getBookmarksIterator(BookmarkType.ERROR);
		while (bit.hasNext()) {
			Bookmark b = bit.next();
			Function c = fm.getFunctionContaining(b.getAddress());
			row(errors, b.getAddress(), b.getCategory(), c == null ? "" : c.getName(), b.getComment());
		}

		Files.createDirectories(outDir);
		write(outDir, "functions.tsv", funcs);
		write(outDir, "params.tsv", params);
		write(outDir, "locals.tsv", locals);
		write(outDir, "decomp.tsv", decomp);
		write(outDir, "plates.tsv", plates);
		write(outDir, "callers.tsv", callers);
		write(outDir, "overrides.tsv", overrides);
		write(outDir, "instructions.txt", instrs);
		write(outDir, "error_bookmarks.tsv", errors);
		println("funcs=" + nf + " decompile_failed=" + fail);
	}

	// Test mode (second argument "@types"): types.tsv with the descriptor of a fixed set of
	// built-in types, so the descriptor rules can be checked without a function using them.
	private void builtinTypes(Path outDir) throws Exception {
		DataType[] types = { ByteDataType.dataType, SignedByteDataType.dataType, CharDataType.dataType,
			UnsignedCharDataType.dataType, SignedCharDataType.dataType, BooleanDataType.dataType,
			ShortDataType.dataType, UnsignedShortDataType.dataType, WordDataType.dataType,
			IntegerDataType.dataType, UnsignedIntegerDataType.dataType, DWordDataType.dataType,
			LongDataType.dataType, UnsignedLongDataType.dataType, Undefined1DataType.dataType,
			Undefined4DataType.dataType, DefaultDataType.dataType, FloatDataType.dataType,
			DoubleDataType.dataType, VoidDataType.dataType,
			new PointerDataType(UnsignedCharDataType.dataType),
			new PointerDataType((DataType) null),
			new TypedefDataType("u8_alias", UnsignedCharDataType.dataType),
			new ArrayDataType(ByteDataType.dataType, 10, 1) };
		StringBuilder sb = header("name", "desc");
		for (DataType t : types) row(sb, t.getName(), desc(t));
		Files.createDirectories(outDir);
		write(outDir, "types.tsv", sb);
		println("types=" + types.length);
	}

	// Type descriptor; see the grammar at the top of the file.
	static String desc(DataType dt) {
		if (dt == null) return "undef:0";
		if (dt instanceof TypeDef) {
			return "td:" + dt.getName() + "=" + desc(((TypeDef) dt).getDataType());
		}
		if (dt instanceof Pointer) {
			DataType to = ((Pointer) dt).getDataType();
			return "ptr(" + (to == null ? "undef:0" : desc(to)) + ")";  // bare "pointer": no pointee type
		}
		if (dt instanceof Array) {
			Array a = (Array) dt;
			return "arr(" + desc(a.getDataType()) + "," + a.getNumElements() + ")";
		}
		if (dt instanceof VoidDataType) return "void";
		if (dt instanceof Undefined || dt instanceof DefaultDataType) return "undef:" + dt.getLength();
		if (dt instanceof ghidra.program.model.data.Enum) return "enum:" + dt.getName() + ":" + dt.getLength();
		if (dt instanceof Structure) return "struct:" + dt.getName();
		if (dt instanceof Union) return "union:" + dt.getName();
		if (dt instanceof FunctionDefinition) return "func:" + dt.getName();
		if (dt instanceof BooleanDataType) return "bool:" + dt.getLength();
		// uchar / schar are subclasses of CharDataType; only plain char stays a char
		if (dt instanceof UnsignedCharDataType) return "u" + dt.getLength();
		if (dt instanceof SignedCharDataType) return "s" + dt.getLength();
		if (dt instanceof CharDataType) return "char:" + dt.getLength();
		if (dt instanceof AbstractIntegerDataType) {
			return (((AbstractIntegerDataType) dt).isSigned() ? "s" : "u") + dt.getLength();
		}
		if (dt instanceof AbstractFloatDataType) return "float:" + dt.getLength();
		return "other:" + dt.getName() + ":" + dt.getLength();
	}

	static String esc(Object o) {
		String s = String.valueOf(o);
		StringBuilder b = new StringBuilder(s.length());
		for (int i = 0; i < s.length(); i++) {
			char c = s.charAt(i);
			switch (c) {
				case '\\': b.append("\\\\"); break;
				case '\t': b.append("\\t"); break;
				case '\n': b.append("\\n"); break;
				case '\r': b.append("\\r"); break;
				default: b.append(c);
			}
		}
		return b.toString();
	}

	static StringBuilder header(String... cols) {
		return new StringBuilder(String.join("\t", cols) + "\n");
	}

	static void row(StringBuilder sb, Object... cols) {
		for (int i = 0; i < cols.length; i++) {
			if (i > 0) sb.append(T);
			sb.append(esc(cols[i]));
		}
		sb.append('\n');
	}

	static void write(Path dir, String name, StringBuilder sb) throws Exception {
		Files.write(dir.resolve(name), sb.toString().getBytes(StandardCharsets.UTF_8));
	}
}
