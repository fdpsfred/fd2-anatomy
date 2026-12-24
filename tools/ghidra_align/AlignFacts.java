// Facts of FD2.LE for the Ghidra alignment check (tools/ghidra_align/). Read-only; the program is
// not modified. Covers every game function (name starts with "fd2_", or "main"), every program
// data type outside the loader's /_le category, and every label named data_fd2_*.
//
// Run through Ghidra MCP (see tools/ghidra_align/_index.md). Arguments: the output directory
// (required; the script is copied to ~/ghidra_scripts before it runs, so it cannot find the repo
// from its own path), then optionally a comma separated list of function names to restrict the
// game functions to. Refuses any program other than FD2.LE. Test mode: a second argument of
// "@types" writes only builtin_types.tsv (descriptors of a fixed set of built-in types). A second
// argument of "@data" writes only data_comments.tsv and labels.tsv (nothing is decompiled).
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
//                 constants excluded (also a constant the decompiler builds itself and prints
//                 as one, such as the string argument of builtin_strncpy); locked = 1 when the
//                 decompiler's symbol has its name locked
//   kind = error  the decompiler failed; name = error message
// plates.tsv     entry plate                           plate comment at the entry ("" when none)
// callers.tsv    entry caller site                     every call reference to the entry
// overrides.tsv  entry instr override text             instructions of the function body with a
//                                                      flow override
// instructions.txt                                     address of every instruction in the program
// error_bookmarks.tsv  addr category func comment      every bookmark of type Error in the program
// types.tsv      path kind name category length detail  every struct, union, enum, typedef and
//                                                      function definition (path = category/name)
//   kind            struct | union | enum | typedef | funcdef
//   detail          typedef: signature descriptor of the base type; funcdef: its signature
//                   descriptor; otherwise ""
// fields.tsv     path ordinal offset length name type  defined components of structs and unions
//   name            "" when the component has no field name; type: signature descriptor
// enum_values.tsv  path name value                     value as a signed decimal
// globals.tsv    name addr primary data data_addr type length
//                                                      every label named data_fd2_*
//   data            top: a defined data item starts at the label; component: a component of a
//                   defined data item starts there; inside: the label is inside a data item, not
//                   at the start of any component; none: no defined data contains the label
//   data_addr       start of the top-level defined data item ("" for none)
//   type, length    the item at the label (top / component) or the innermost item containing
//                   it (inside); signature descriptor; "" for none
// data_comments.tsv  addr ctype data data_addr label type text
//                                                      every comment at an address that is not a
//                                                      function entry, the loader's fixup notes
//                                                      ("fixup to -> <address>") excluded
//   ctype           PLATE | PRE | POST | EOL | REPEATABLE
//   data            code when an instruction contains the address, otherwise as in globals.tsv
//   label           primary symbol at the address ("" when none or derived from the address)
//   type            signature descriptor of the item at the address, as in globals.tsv
// labels.tsv     name addr kind data type              every function and every label that is not
//                                                      derived from its address, in the default space
//   kind            function | label; data, type as in data_comments.tsv
//
// Type descriptor grammar (facts only; the Python side decides what matches):
//   void | undef:<len> | bool:<len> | char:<len> | s<len> | u<len> | float:<len>
//   (char is plain char only; uchar / schar are u<len> / s<len>)
//   enum:<name>:<len> | struct:<name> | union:<name> | func:<name>
//   ptr(<descriptor>) (ptr(undef:0) for a bare pointer) | arr(<descriptor>,<count>) | td:<name>=<descriptor> | other:<name>:<len>
//   bits(<descriptor>,<bit offset>,<bit size>)          a bitfield component
// The signature descriptor (types.tsv, fields.tsv, globals.tsv) writes the outermost function
// definition met as fn(<return>;<arg>,<arg>[,...]) instead of func:<name>; definitions nested in
// its return or argument types stay func:<name>.
import ghidra.app.decompiler.*;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressIterator;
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
		if (args.length > 1 && args[1].equals("@data")) {
			StringBuilder comments = dataCommentFacts(), names = labelFacts();
			Files.createDirectories(outDir);
			write(outDir, "data_comments.tsv", comments);
			write(outDir, "labels.tsv", names);
			println("data_comments=" + comments.chars().filter(c -> c == '\n').count());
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
				// A constant the decompiler builds itself (the string argument of builtin_strncpy
				// and the like) is a variable token over a temporary, printed as a constant.
				if (t.getSyntaxType() == ClangToken.CONST_COLOR) continue;
				String name = t.getText();
				HighSymbol hs = hv.getSymbol();
				String key = esc(name) + T + hv.getClass().getSimpleName();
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

		StringBuilder[] typeFacts = typeFacts();
		StringBuilder globals = globalFacts();
		StringBuilder dataComments = dataCommentFacts();
		StringBuilder labels = labelFacts();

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
		write(outDir, "types.tsv", typeFacts[0]);
		write(outDir, "fields.tsv", typeFacts[1]);
		write(outDir, "enum_values.tsv", typeFacts[2]);
		write(outDir, "globals.tsv", globals);
		write(outDir, "data_comments.tsv", dataComments);
		write(outDir, "labels.tsv", labels);
		println("funcs=" + nf + " decompile_failed=" + fail);
	}

	// types.tsv, fields.tsv, enum_values.tsv: every program data type that is a composite, enum,
	// typedef or function definition, except the loader's /_le category and its subcategories.
	private StringBuilder[] typeFacts() {
		StringBuilder types = header("path", "kind", "name", "category", "length", "detail");
		StringBuilder fields = header("path", "ordinal", "offset", "length", "name", "type");
		StringBuilder values = header("path", "name", "value");
		TreeMap<String, DataType> all = new TreeMap<>();
		Iterator<DataType> it = currentProgram.getDataTypeManager().getAllDataTypes();
		while (it.hasNext()) {
			DataType dt = it.next();
			String cat = dt.getCategoryPath().getPath();
			if (cat.equals("/_le") || cat.startsWith("/_le/")) continue;
			if (dt instanceof Composite || dt instanceof ghidra.program.model.data.Enum
					|| dt instanceof TypeDef || dt instanceof FunctionDefinition) {
				all.put(dt.getPathName(), dt);
			}
		}
		for (DataType dt : all.values()) {
			String path = dt.getPathName();
			String kind, detail = "";
			if (dt instanceof Structure) kind = "struct";
			else if (dt instanceof Union) kind = "union";
			else if (dt instanceof ghidra.program.model.data.Enum) kind = "enum";
			else if (dt instanceof TypeDef) {
				kind = "typedef";
				detail = desc(((TypeDef) dt).getDataType(), true);
			} else {
				kind = "funcdef";
				detail = desc(dt, true);
			}
			row(types, path, kind, dt.getName(), dt.getCategoryPath().getPath(), dt.getLength(), detail);
			if (dt instanceof Composite) {
				for (DataTypeComponent c : ((Composite) dt).getDefinedComponents()) {
					String n = c.getFieldName();
					row(fields, path, c.getOrdinal(), c.getOffset(), c.getLength(), n == null ? "" : n,
						desc(c.getDataType(), true));
				}
			}
			if (dt instanceof ghidra.program.model.data.Enum) {
				ghidra.program.model.data.Enum en = (ghidra.program.model.data.Enum) dt;
				String[] names = en.getNames();
				Arrays.sort(names);
				for (String n : names) row(values, path, n, en.getValue(n));
			}
		}
		return new StringBuilder[] { types, fields, values };
	}

	// globals.tsv: every label named data_fd2_* and the defined data at it.
	private StringBuilder globalFacts() {
		Listing listing = currentProgram.getListing();
		TreeMap<String, String> rows = new TreeMap<>();
		SymbolIterator si = currentProgram.getSymbolTable().getAllSymbols(false);  // no dynamic (derived) symbols
		while (si.hasNext()) {
			Symbol s = si.next();
			if (s.getSymbolType() != SymbolType.LABEL || !s.getName().startsWith("data_fd2_")) continue;
			Address a = s.getAddress();
			String state, dataAddr = "", type = "", len = "";
			Data top = listing.getDefinedDataContaining(a);
			if (top == null) {
				state = "none";
			} else {
				Data cur = top;
				while (!cur.getAddress().equals(a)) {
					Data c = cur.getComponentContaining((int) a.subtract(cur.getAddress()));
					if (c == null) break;
					cur = c;
				}
				state = !cur.getAddress().equals(a) ? "inside" : cur == top ? "top" : "component";
				dataAddr = top.getAddress().toString();
				type = desc(cur.getDataType(), true);
				len = String.valueOf(cur.getLength());
			}
			StringBuilder r = new StringBuilder();
			row(r, s.getName(), a, s.isPrimary() ? 1 : 0, state, dataAddr, type, len);
			rows.put(s.getName() + T + a, r.toString());
		}
		StringBuilder sb = header("name", "addr", "primary", "data", "data_addr", "type", "length");
		for (String r : rows.values()) sb.append(r);
		return sb;
	}

	// What is at an address: { state, start of the top-level data, type descriptor }.
	private String[] itemAt(Address a) {
		Listing listing = currentProgram.getListing();
		if (listing.getInstructionContaining(a) != null) return new String[] { "code", "", "" };
		Data top = listing.getDefinedDataContaining(a);
		if (top == null) return new String[] { "none", "", "" };
		Data cur = top;
		while (!cur.getAddress().equals(a)) {
			Data c = cur.getComponentContaining((int) a.subtract(cur.getAddress()));
			if (c == null) break;
			cur = c;
		}
		String state = !cur.getAddress().equals(a) ? "inside" : cur == top ? "top" : "component";
		return new String[] { state, top.getAddress().toString(), desc(cur.getDataType(), true) };
	}

	// data_comments.tsv
	private StringBuilder dataCommentFacts() {
		Listing listing = currentProgram.getListing();
		StringBuilder sb = header("addr", "ctype", "data", "data_addr", "label", "type", "text");
		AddressIterator it = listing.getCommentAddressIterator(currentProgram.getMemory(), true);
		while (it.hasNext()) {
			Address a = it.next();
			if (currentProgram.getFunctionManager().getFunctionAt(a) != null) continue;
			String[] item = itemAt(a);
			Symbol s = currentProgram.getSymbolTable().getPrimarySymbol(a);
			String label = s == null || s.isDynamic() ? "" : s.getName();
			for (CommentType ct : CommentType.values()) {
				String text = listing.getComment(ct, a);
				if (text == null) continue;
				if (ct == CommentType.PRE && text.matches("fixup to -> [0-9a-f]{8}")) continue;
				row(sb, a, ct, item[0], item[1], label, item[2], text);
			}
		}
		return sb;
	}

	// labels.tsv
	private StringBuilder labelFacts() {
		TreeMap<String, String> rows = new TreeMap<>();
		SymbolIterator si = currentProgram.getSymbolTable().getAllSymbols(false);
		while (si.hasNext()) {
			Symbol s = si.next();
			Address a = s.getAddress();
			boolean fn = s.getSymbolType() == SymbolType.FUNCTION;
			if (!fn && s.getSymbolType() != SymbolType.LABEL) continue;
			if (!a.isMemoryAddress() || !a.getAddressSpace().equals(
					currentProgram.getAddressFactory().getDefaultAddressSpace())) continue;
			String[] item = itemAt(a);
			StringBuilder r = new StringBuilder();
			row(r, s.getName(), a, fn ? "function" : "label", item[0], item[2]);
			rows.put(a + "\t" + s.getName(), r.toString());
		}
		StringBuilder sb = header("name", "addr", "kind", "data", "type");
		for (String r : rows.values()) sb.append(r);
		return sb;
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
		// signature descriptors: a function definition, a pointer to it, one nested in another
		FunctionDefinitionDataType inner = new FunctionDefinitionDataType("inner_fn");
		inner.setReturnType(VoidDataType.dataType);
		FunctionDefinitionDataType fn = new FunctionDefinitionDataType("sig_fn");
		fn.setReturnType(IntegerDataType.dataType);
		fn.setArguments(new ParameterDefinition[] {
			new ParameterDefinitionImpl("a", UnsignedCharDataType.dataType, null),
			new ParameterDefinitionImpl("b", new PointerDataType(inner), null) });
		fn.setVarArgs(true);
		row(sb, "sig_fn", desc(fn, true));
		row(sb, "sig_fn *", desc(new PointerDataType(fn), true));
		row(sb, "inner_fn", desc(inner, true));
		row(sb, "inner_fn (plain)", desc(inner));
		Files.createDirectories(outDir);
		write(outDir, "builtin_types.tsv", sb);
		println("types=" + (types.length + 4));
	}

	// Type descriptor; see the grammar at the top of the file.
	static String desc(DataType dt) {
		return desc(dt, false);
	}

	// sig: write the outermost function definition as its signature
	static String desc(DataType dt, boolean sig) {
		if (dt == null) return "undef:0";
		if (dt instanceof TypeDef) {
			return "td:" + dt.getName() + "=" + desc(((TypeDef) dt).getDataType(), sig);
		}
		if (dt instanceof Pointer) {
			DataType to = ((Pointer) dt).getDataType();
			return "ptr(" + (to == null ? "undef:0" : desc(to, sig)) + ")";  // bare "pointer": no pointee type
		}
		if (dt instanceof Array) {
			Array a = (Array) dt;
			return "arr(" + desc(a.getDataType(), sig) + "," + a.getNumElements() + ")";
		}
		if (dt instanceof BitFieldDataType) {
			BitFieldDataType b = (BitFieldDataType) dt;
			return "bits(" + desc(b.getBaseDataType(), sig) + "," + b.getBitOffset() + "," + b.getBitSize() + ")";
		}
		if (sig && dt instanceof FunctionDefinition) {
			FunctionDefinition f = (FunctionDefinition) dt;
			StringBuilder b = new StringBuilder("fn(").append(desc(f.getReturnType())).append(';');
			ParameterDefinition[] args = f.getArguments();
			for (int i = 0; i < args.length; i++) {
				if (i > 0) b.append(',');
				b.append(desc(args[i].getDataType()));
			}
			if (f.hasVarArgs()) b.append(args.length > 0 ? ",..." : "...");
			return b.append(')').toString();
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
