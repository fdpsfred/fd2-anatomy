// Executes the operation list of tools/data_design/ghidra_apply.py on FD2.LE inside one
// transaction of its own. It decides nothing: every operation states its target, the script
// compares the target with what Ghidra has and changes only what differs.
//
// Arguments: <operation list (JSON)> <mode> <result file>
//   mode trial  runs every operation, collects the failure of each instead of stopping, and always
//               ends the transaction without committing: the program is left as it was
//   mode apply  stops at the first failing operation and ends the transaction without committing
//               (everything rolled back); commits only when every operation succeeded
// A transaction of a script ended without committing takes the whole script's changes with it
// when the script ends. Never saves the program. Refuses any program other than the one the
// operation list names.
//
// Operation list: {"program": name, "categories": {type name: category of its src/ header},
// "ops": [...]}; every operation has "op" and "source" (where it comes from, for messages):
//   enum       name category size size_fixed members[{name,value}]
//              created, moved into the category or changed in place; size_fixed false keeps the
//              size of an existing enum
//   struct     name category size fields[{offset,size,name,type}]      (in place, not packed)
//   union      name category size fields[{offset,size,name,type}]      (in place, by ordinal)
//   label_delete  addr name
//   label_create  addr name
//   refs_delete_to  addr              every reference to the address
//   ref_delete      from to           every reference from one address to the other
//   data       addr type [name] [split]
//              the type applied at the address; name: the label there gets this name; split: the
//              address may lie inside a data item, which is cleared (every byte it covered must be
//              defined again when the list ends)
//   signature  func count ret params[{index,type}]
//              the listed parameters and return get the type; the size of each must stay, and the
//              calling convention and every storage must come out unchanged; a function Ghidra
//              does not have is a failure
//   fail       when (trial | apply | always)       fails in that mode (tests of the rollback)
// Addresses are 8 hex digits (default space) or <space>::<8 hex digits>. Types are descriptors of
// the grammar of tools/ghidra_align/AlignFacts.java without typedefs; a src/ integer annotated
// with an enum arrives as enum:<name>:<size>.
//
// Result file (UTF-8, LF, tab separated):
//   change <op index> <op> <detail>      a change made (trial: that would be made)
//   problem <op index> <op> <message>    an operation that failed (trial: all of them; apply: the
//                                        first, after which everything is rolled back)
//   note <op index> <op> <message>       something the applier has to know: a member or enum
//                                        constant comment that went away with its name (the text
//                                        is given, to be put back by hand), bytes left undefined
//   result <mode> <committed | rolled-back> changes=<n> problems=<n>
//@category FD2
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.*;

public class GhidraApply extends GhidraScript {
	private static final char T = '\t';
	private DataTypeManager dtm;
	private Listing listing;
	private SymbolTable symbols;
	private final Map<String, String> categories = new HashMap<>();
	private final List<String> out = new ArrayList<>();
	private final Set<String> created = new HashSet<>();   // types this run created (still empty)
	private final Map<Integer, DataType> ensured = new HashMap<>();
	private final AddressSet splitCleared = new AddressSet();
	private final AddressSet otherCleared = new AddressSet();
	private int changes = 0, problems = 0;
	private int cur = -1;
	private String curOp = "";

	@Override
	public void run() throws Exception {
		println("Program: " + currentProgram.getName());
		String[] args = getScriptArgs();
		if (args.length != 3 || !(args[1].equals("trial") || args[1].equals("apply"))) {
			throw new IllegalArgumentException("arguments: <operation list> <trial|apply> <result file>");
		}
		boolean trial = args[1].equals("trial");
		JsonObject plan = JsonParser.parseString(
			new String(Files.readAllBytes(Paths.get(args[0])), StandardCharsets.UTF_8)).getAsJsonObject();
		if (!plan.get("program").getAsString().equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName()
				+ ", the operation list is for " + plan.get("program").getAsString());
		}
		for (Map.Entry<String, JsonElement> e : plan.getAsJsonObject("categories").entrySet()) {
			categories.put(e.getKey(), e.getValue().getAsString());
		}
		JsonArray ops = plan.getAsJsonArray("ops");
		dtm = currentProgram.getDataTypeManager();
		listing = currentProgram.getListing();
		symbols = currentProgram.getSymbolTable();

		boolean commit = false;
		int tx = currentProgram.startTransaction("data_design ghidra_apply (" + args[1] + ")");
		try {
			boolean stopped = false;
			// every type of the list exists (possibly empty) before any operation uses one
			for (int i = 0; i < ops.size() && !stopped; i++) {
				JsonObject op = ops.get(i).getAsJsonObject();
				String kind = op.get("op").getAsString();
				if (!(kind.equals("enum") || kind.equals("struct") || kind.equals("union"))) continue;
				at(i, kind);
				try {
					ensured.put(i, ensureType(op, kind));
				}
				catch (Exception e) {
					problem(e);
					stopped = !trial;
				}
			}
			for (int i = 0; i < ops.size() && !stopped; i++) {
				JsonObject op = ops.get(i).getAsJsonObject();
				String kind = op.get("op").getAsString();
				at(i, kind);
				try {
					exec(i, op, kind, trial);
				}
				catch (Exception e) {
					problem(e);
					stopped = !trial;
				}
			}
			if (!stopped) {
				at(ops.size(), "final");
				try {
					finalCheck();
				}
				catch (Exception e) {
					problem(e);
				}
			}
			commit = !trial && problems == 0;
		}
		finally {
			currentProgram.endTransaction(tx, commit);
		}
		out.add("result" + T + args[1] + T + (commit ? "committed" : "rolled-back") + T + "changes=" + changes
			+ T + "problems=" + problems);
		Files.write(Paths.get(args[2]), (String.join("\n", out) + "\n").getBytes(StandardCharsets.UTF_8));
		println("ghidra_apply " + args[1] + ": " + (commit ? "committed" : "rolled back") + ", changes="
			+ changes + " problems=" + problems);
	}

	// ---- bookkeeping

	private void at(int i, String op) {
		cur = i;
		curOp = op;
	}

	private static String clean(String s) {
		return String.valueOf(s).replace('\t', ' ').replace('\r', ' ').replace('\n', ' ');
	}

	private void change(String detail) {
		changes++;
		out.add("change" + T + cur + T + curOp + T + clean(detail));
	}

	private void note(String detail) {
		out.add("note" + T + cur + T + curOp + T + clean(detail));
	}

	private void problem(Exception e) {
		problems++;
		String m = e.getMessage();
		out.add("problem" + T + cur + T + curOp + T
			+ clean(e instanceof Refused ? m : e.getClass().getSimpleName() + ": " + m));
	}

	/** An operation this script does not carry out; the message says why. */
	private static class Refused extends Exception {
		Refused(String m) {
			super(m);
		}
	}

	private void exec(int i, JsonObject op, String kind, boolean trial) throws Exception {
		switch (kind) {
			case "enum":
				if (ensured.containsKey(i)) fillEnum(op, (ghidra.program.model.data.Enum) ensured.get(i));
				break;
			case "struct":
			case "union":
				if (ensured.containsKey(i)) fillComposite(op, (Composite) ensured.get(i));
				break;
			case "label_delete":
				labelDelete(addr(str(op, "addr")), str(op, "name"));
				break;
			case "label_create":
				labelCreate(addr(str(op, "addr")), str(op, "name"));
				break;
			case "refs_delete_to":
				refsDelete(null, addr(str(op, "addr")));
				break;
			case "ref_delete":
				refsDelete(addr(str(op, "from")), addr(str(op, "to")));
				break;
			case "data":
				data(op);
				break;
			case "signature":
				signature(op);
				break;
			case "fail": {
				String when = str(op, "when");
				if (when.equals("always") || when.equals(trial ? "trial" : "apply")) {
					throw new Refused("the operation that always fails (" + when + ")");
				}
				break;
			}
			default:
				throw new Refused("unknown operation " + kind);
		}
	}

	private static String str(JsonObject o, String k) {
		return o.get(k).getAsString();
	}

	private Address addr(String s) throws Refused {
		Address a = null;
		if (s.matches("[0-9a-f]{8}")) {
			a = currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(Long.parseLong(s, 16));
		}
		else if (s.matches("[A-Za-z_.][\\w.]*::[0-9a-f]{8}")) {
			a = currentProgram.getAddressFactory().getAddress(s);
		}
		if (a == null) throw new Refused("bad address " + s);
		return a;
	}

	// ---- types

	private static boolean inLe(DataType dt) {
		String c = dt.getCategoryPath().getPath();
		return c.equals("/_le") || c.startsWith("/_le/");
	}

	/** Every program type of exactly this name outside the loader's /_le. */
	private List<DataType> named(String name) {
		List<DataType> all = new ArrayList<>();
		dtm.findDataTypes(name, all);
		List<DataType> res = new ArrayList<>();
		for (DataType dt : all) {
			if (dt.getName().equals(name) && !inLe(dt)) res.add(dt);
		}
		res.sort(Comparator.comparing(DataType::getPathName));
		return res;
	}

	private static String paths(List<DataType> l) {
		StringBuilder b = new StringBuilder();
		for (DataType dt : l) b.append(b.length() > 0 ? ", " : "").append(dt.getPathName());
		return b.toString();
	}

	private static Class<? extends DataType> kindClass(String kind) {
		switch (kind) {
			case "struct": return Structure.class;
			case "union": return Union.class;
			case "enum": return ghidra.program.model.data.Enum.class;
			default: return FunctionDefinition.class;
		}
	}

	/** The type of a name used in a descriptor: the one in the category of its src/ header, else
	 *  the only one of that name and kind. */
	private DataType lookup(String kind, String name) throws Refused {
		Class<? extends DataType> k = kindClass(kind);
		String cat = categories.get(name);
		if (cat != null) {
			DataType dt = dtm.getDataType(new CategoryPath(cat), name);
			if (dt != null && k.isInstance(dt)) return dt;
		}
		List<DataType> l = new ArrayList<>();
		for (DataType dt : named(name)) {
			if (k.isInstance(dt)) l.add(dt);
		}
		if (l.isEmpty()) throw new Refused("Ghidra has no " + kind + " " + name);
		if (l.size() > 1) throw new Refused(kind + " " + name + " is ambiguous in Ghidra: " + paths(l));
		return l.get(0);
	}

	/** The type of an enum / struct / union operation: the one in its category, else the only one
	 *  of that name anywhere (moved into the category), else a new empty one. */
	private DataType ensureType(JsonObject op, String kind) throws Exception {
		String name = str(op, "name");
		CategoryPath cat = new CategoryPath(str(op, "category"));
		Class<? extends DataType> k = kindClass(kind);
		DataType dt = dtm.getDataType(cat, name);
		if (dt == null) {
			List<DataType> l = named(name);
			if (l.size() > 1) {
				throw new Refused(name + " is not in " + cat + " and is ambiguous elsewhere: " + paths(l));
			}
			if (l.size() == 1) {
				dt = l.get(0);
				if (!k.isInstance(dt)) {
					throw new Refused(dt.getPathName() + " is not a " + kind + " (" + dt.getClass().getSimpleName() + ")");
				}
				String from = dt.getPathName();
				dtm.createCategory(cat).moveDataType(dt, DataTypeConflictHandler.DEFAULT_HANDLER);
				change("moved " + from + " to " + dt.getPathName());
				return dt;
			}
			DataType fresh;
			if (kind.equals("struct")) fresh = new StructureDataType(cat, name, 0, dtm);
			else if (kind.equals("union")) fresh = new UnionDataType(cat, name, dtm);
			else fresh = new EnumDataType(cat, name, op.get("size").getAsInt(), dtm);
			dt = dtm.addDataType(fresh, DataTypeConflictHandler.DEFAULT_HANDLER);
			if (!dt.getCategoryPath().equals(cat) || !dt.getName().equals(name)) {
				throw new Refused("creating " + cat + "/" + name + " gave " + dt.getPathName());
			}
			created.add(dt.getPathName());
			change("created " + kind + " " + dt.getPathName());
			return dt;
		}
		if (!k.isInstance(dt)) {
			throw new Refused(dt.getPathName() + " is not a " + kind + " (" + dt.getClass().getSimpleName() + ")");
		}
		return dt;
	}

	/** A type that exists and changes size is used by value nowhere: every data item, composite
	 *  member, array, typedef and function variable of it would change size with it. */
	private void checkResize(DataType dt, int newLen) throws Refused {
		String what = dt.getPathName() + " changes size " + dt.getLength() + " -> " + newLen + " and is used by value: ";
		for (DataType p : dt.getParents()) {
			if (!(p instanceof Pointer)) throw new Refused(what + "type " + p.getPathName());
		}
		long id = dtm.getID(dt);
		DataIterator it = listing.getDefinedData(true);
		while (it.hasNext()) {
			Data d = it.next();
			if (dtm.getID(d.getDataType()) == id) throw new Refused(what + "data at " + d.getAddress());
		}
		for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
			if (dtm.getID(f.getReturnType()) == id) throw new Refused(what + "return of " + f.getName());
			for (Variable v : f.getAllVariables()) {
				if (dtm.getID(v.getDataType()) == id) {
					throw new Refused(what + "variable " + v.getName() + " of " + f.getName());
				}
			}
		}
	}

	private void fillEnum(JsonObject op, ghidra.program.model.data.Enum e) throws Exception {
		boolean isNew = created.contains(e.getPathName());
		int size = (isNew || op.get("size_fixed").getAsBoolean()) ? op.get("size").getAsInt() : e.getLength();
		long mask = size >= 8 ? -1L : (1L << (8 * size)) - 1;
		List<String> diffs = new ArrayList<>();
		if (e.getLength() != size) diffs.add("size " + e.getLength() + " -> " + size);
		Map<String, Long> want = new LinkedHashMap<>();
		for (JsonElement m : op.getAsJsonArray("members")) {
			JsonObject mo = m.getAsJsonObject();
			String n = str(mo, "name");
			long v = mo.get("value").getAsLong();
			want.put(n, v);
			if (!e.contains(n)) diffs.add("+" + n + "=" + v);
			else if (((e.getValue(n) - v) & mask) != 0) diffs.add(n + " " + e.getValue(n) + " -> " + v);
		}
		for (String n : e.getNames()) {
			if (!want.containsKey(n)) diffs.add("-" + n);
		}
		if (diffs.isEmpty()) return;
		if (!isNew && e.getLength() != size) checkResize(e, size);
		List<String> lost = new ArrayList<>();
		for (String n : e.getNames()) {
			String cm = e.getComment(n);
			if (!want.containsKey(n) && cm != null && !cm.isBlank()) {
				lost.add("enum " + e.getPathName() + " constant " + n + " is gone and its comment with it: " + cm);
			}
		}
		EnumDataType tmp = new EnumDataType(e.getCategoryPath(), e.getName(), size, dtm);
		for (Map.Entry<String, Long> m : want.entrySet()) {
			tmp.add(m.getKey(), m.getValue(), e.contains(m.getKey()) ? e.getComment(m.getKey()) : null);
		}
		e.replaceWith(tmp);
		if (e.getLength() != size || e.getCount() != want.size()) {
			throw new Refused("enum " + e.getPathName() + " did not take the members");
		}
		Collections.sort(diffs);
		change("enum " + e.getPathName() + ": " + String.join(", ", diffs));
		for (String l : lost) note(l);
	}

	private void fillComposite(JsonObject op, Composite c) throws Exception {
		boolean isNew = created.contains(c.getPathName());
		boolean isStruct = c instanceof Structure;
		int size = op.get("size").getAsInt();
		JsonArray fields = op.getAsJsonArray("fields");
		DataTypeComponent[] defined = c.getDefinedComponents();
		Map<Integer, DataTypeComponent> byKey = new HashMap<>();   // struct: offset; union: ordinal
		for (DataTypeComponent dc : defined) {
			byKey.put(isStruct ? dc.getOffset() : dc.getOrdinal(), dc);
		}
		List<String> diffs = new ArrayList<>();
		int have = c.isNotYetDefined() ? 0 : c.getLength();
		if (have != size) diffs.add("size " + have + " -> " + size);
		Set<Integer> used = new HashSet<>();
		DataTypeComponent[] keep = new DataTypeComponent[fields.size()];
		for (int i = 0; i < fields.size(); i++) {
			JsonObject f = fields.get(i).getAsJsonObject();
			int off = f.get("offset").getAsInt();
			int key = isStruct ? off : i;
			String where = isStruct ? "+0x" + Integer.toHexString(off) : "#" + i;
			DataTypeComponent dc = byKey.get(key);
			if (dc == null) {
				diffs.add(where + " +" + str(f, "name"));
				continue;
			}
			used.add(key);
			boolean sameType = dc.getLength() == f.get("size").getAsInt() && !dc.isBitFieldComponent()
				&& same(dc.getDataType(), str(f, "type"));
			if (sameType) keep[i] = dc;
			else diffs.add(where + " " + str(f, "name") + ": type " + dc.getDataType().getName() + " -> " + str(f, "type"));
			if (!str(f, "name").equals(dc.getFieldName())) {
				diffs.add(where + " name " + dc.getFieldName() + " -> " + str(f, "name"));
			}
		}
		for (DataTypeComponent dc : defined) {
			int key = isStruct ? dc.getOffset() : dc.getOrdinal();
			if (!used.contains(key)) {
				diffs.add((isStruct ? "+0x" + Integer.toHexString(dc.getOffset()) : "#" + dc.getOrdinal()) + " -" + dc.getFieldName());
			}
		}
		if (diffs.isEmpty()) return;
		if (!isNew && !c.isNotYetDefined() && c.getLength() != size) checkResize(c, size);

		Composite tmp = isStruct ? new StructureDataType(c.getCategoryPath(), c.getName(), size, dtm)
			: new UnionDataType(c.getCategoryPath(), c.getName(), dtm);
		tmp.setDescription(c.getDescription());
		Set<Integer> commentKept = new HashSet<>();
		for (int i = 0; i < fields.size(); i++) {
			JsonObject f = fields.get(i).getAsJsonObject();
			int len = f.get("size").getAsInt();
			String name = str(f, "name");
			// an unchanged member keeps its type object; a member keeps its comment with its name
			DataType dt = keep[i] != null ? keep[i].getDataType() : resolve(str(f, "type"));
			if (dt.getLength() != len) {
				throw new Refused("member " + name + ": " + dt.getPathName() + " is " + dt.getLength()
					+ " bytes in Ghidra, " + len + " in src/");
			}
			DataTypeComponent old = byKey.get(isStruct ? f.get("offset").getAsInt() : i);
			String comment = old != null && name.equals(old.getFieldName()) ? old.getComment() : null;
			if (comment != null) commentKept.add(isStruct ? old.getOffset() : old.getOrdinal());
			if (isStruct) ((Structure) tmp).replaceAtOffset(f.get("offset").getAsInt(), dt, len, name, comment);
			else tmp.add(dt, len, name, comment);
		}
		c.replaceWith(tmp);
		// what Ghidra now holds is the target
		DataTypeComponent[] now = c.getDefinedComponents();
		boolean ok = now.length == fields.size() && (fields.size() == 0 || c.getLength() == size);
		for (int i = 0; ok && i < now.length; i++) {
			JsonObject f = fields.get(i).getAsJsonObject();
			ok = (!isStruct || now[i].getOffset() == f.get("offset").getAsInt())
				&& now[i].getLength() == f.get("size").getAsInt() && str(f, "name").equals(now[i].getFieldName())
				&& same(now[i].getDataType(), str(f, "type"));
		}
		if (!ok) throw new Refused(c.getPathName() + " did not take the layout of src/");
		change((isStruct ? "struct " : "union ") + c.getPathName() + ": " + String.join("; ", diffs));
		// a comment stays only with a member of the same name at the same place; the others are told
		for (DataTypeComponent dc : defined) {
			String cm = dc.getComment();
			int key = isStruct ? dc.getOffset() : dc.getOrdinal();
			if (cm == null || cm.isBlank() || commentKept.contains(key)) continue;
			note((isStruct ? "struct " : "union ") + c.getPathName() + " "
				+ (isStruct ? "+0x" + Integer.toHexString(dc.getOffset()) : "#" + dc.getOrdinal()) + " "
				+ dc.getFieldName() + ": the member's comment was dropped with its name: " + cm);
		}
	}

	// ---- descriptors

	private static String stripTd(String d) {
		return d.replaceAll("td:[^=()]*=", "");
	}

	/** Whether a Ghidra type is the target descriptor (typedefs transparent; a function definition
	 *  either by its name or by its signature). */
	private static boolean same(DataType dt, String target) {
		return stripTd(desc(dt, true)).equals(target) || stripTd(desc(dt, false)).equals(target);
	}

	/** The Ghidra type of a target descriptor. */
	private DataType resolve(String d) throws Refused {
		if (d.startsWith("ptr(") && d.endsWith(")")) {
			return new PointerDataType(resolve(d.substring(4, d.length() - 1)), dtm);
		}
		if (d.startsWith("arr(") && d.endsWith(")")) {
			int comma = d.lastIndexOf(',');
			DataType el = resolve(d.substring(4, comma));
			int n = Integer.parseInt(d.substring(comma + 1, d.length() - 1));
			if (n <= 0 || el.getLength() <= 0) throw new Refused("array " + d + " has no size");
			return new ArrayDataType(el, n, el.getLength(), dtm);
		}
		switch (d) {
			case "void": return VoidDataType.dataType;
			case "char:1": return CharDataType.dataType;
			case "u1": return UnsignedCharDataType.dataType;
			case "s1": return SignedCharDataType.dataType;
			case "u2": return UnsignedShortDataType.dataType;
			case "s2": return ShortDataType.dataType;
			case "u4": return UnsignedIntegerDataType.dataType;
			case "s4": return IntegerDataType.dataType;
			case "float:4": return FloatDataType.dataType;
			case "float:8": return DoubleDataType.dataType;
			default: break;
		}
		String[] p = d.split(":");
		if (p.length == 3 && p[0].equals("enum")) {
			DataType e = lookup("enum", p[1]);
			if (e.getLength() != Integer.parseInt(p[2])) {
				throw new Refused("enum " + e.getPathName() + " is " + e.getLength() + " bytes in Ghidra, src/ stores it in " + p[2]);
			}
			return e;
		}
		if (p.length == 2 && (p[0].equals("struct") || p[0].equals("union") || p[0].equals("func"))) {
			return lookup(p[0], p[1]);
		}
		throw new Refused("no Ghidra type is built for the descriptor " + d);
	}

	// Type descriptor: the same text as desc() of tools/ghidra_align/AlignFacts.java (a script
	// cannot call another script's code; tools/data_design/test_ghidra_apply.py compares the two).
	// BEGIN desc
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
	// END desc

	static String desc(DataType dt) {
		return desc(dt, false);
	}

	// ---- labels and references

	private List<Symbol> userSymbols(Address a) {
		List<Symbol> l = new ArrayList<>();
		for (Symbol s : symbols.getSymbols(a)) {
			if (!s.isDynamic()) l.add(s);
		}
		return l;
	}

	private Symbol symbolAt(Address a, String name) {
		for (Symbol s : userSymbols(a)) {
			if (s.getName().equals(name)) return s;
		}
		return null;
	}

	/** A name the list gives to one address is at no other address. */
	private void nameIsFree(Address a, String name) throws Refused {
		for (Symbol s : symbols.getGlobalSymbols(name)) {
			if (!s.getAddress().equals(a)) {
				throw new Refused("the name " + name + " is already at " + s.getAddress());
			}
		}
	}

	private void labelDelete(Address a, String name) throws Exception {
		Symbol s = symbolAt(a, name);
		if (s == null) return;
		if (s.getSymbolType() != SymbolType.LABEL) {
			throw new Refused(name + " at " + a + " is a " + s.getSymbolType() + ", not a label");
		}
		if (!s.delete()) throw new Refused("Ghidra did not delete the label " + name + " at " + a);
		change("deleted label " + name + " at " + a);
	}

	private void labelCreate(Address a, String name) throws Exception {
		Symbol s = symbolAt(a, name);
		if (s == null) {
			nameIsFree(a, name);
			s = symbols.createLabel(a, name, SourceType.USER_DEFINED);
			change("created label " + name + " at " + a);
		}
		if (!s.isPrimary()) {
			s.setPrimary();
			change("made " + name + " the primary label at " + a);
		}
	}

	/** The label at the address of a global gets the global's name. */
	private void labelName(Address a, String name) throws Exception {
		Symbol s = symbolAt(a, name);
		if (s == null) {
			nameIsFree(a, name);
			List<Symbol> user = userSymbols(a);
			if (user.size() > 1) {
				StringBuilder b = new StringBuilder();
				for (Symbol u : user) b.append(b.length() > 0 ? ", " : "").append(u.getName());
				throw new Refused(a + " has several labels (" + b + "): which one becomes " + name
					+ " is not decided here (delete the others with rows of the label table)");
			}
			if (user.size() == 1) {
				s = user.get(0);
				if (s.getSymbolType() != SymbolType.LABEL) {
					throw new Refused(s.getName() + " at " + a + " is a " + s.getSymbolType() + ", not a label");
				}
				String old = s.getName();
				s.setName(name, SourceType.USER_DEFINED);
				change("renamed label " + old + " at " + a + " to " + name);
			}
			else {
				s = symbols.createLabel(a, name, SourceType.USER_DEFINED);
				change("created label " + name + " at " + a);
			}
		}
		if (!s.isPrimary()) {
			s.setPrimary();
			change("made " + name + " the primary label at " + a);
		}
	}

	private void refsDelete(Address from, Address to) {
		ReferenceManager rm = currentProgram.getReferenceManager();
		List<Reference> l = new ArrayList<>();
		ReferenceIterator it = rm.getReferencesTo(to);
		while (it.hasNext()) {
			Reference r = it.next();
			if (from == null || r.getFromAddress().equals(from)) l.add(r);
		}
		for (Reference r : l) {
			rm.delete(r);
			change("deleted reference " + r.getFromAddress() + " -> " + r.getToAddress() + " ("
				+ r.getReferenceType() + ", operand " + r.getOperandIndex() + ")");
		}
	}

	// ---- data

	private void data(JsonObject op) throws Exception {
		Address a = addr(str(op, "addr"));
		if (op.has("name")) labelName(a, str(op, "name"));
		String type = str(op, "type");
		boolean split = op.has("split") && op.get("split").getAsBoolean();
		Data curData = listing.getDefinedDataAt(a);
		DataType dt = curData != null && same(curData.getDataType(), type) ? curData.getDataType() : resolve(type);
		int n = dt.getLength();
		if (n <= 0) throw new Refused("the type " + type + " has no fixed size");
		if (curData != null && same(curData.getDataType(), type) && curData.getLength() == n) return;
		Address end = a.addNoWrap(n - 1);
		if (!currentProgram.getMemory().contains(a, end)) {
			throw new Refused(a + ".." + end + " is not inside one memory block");
		}
		AddressSet range = new AddressSet(a, end);
		Instruction ins = listing.getInstructionContaining(a);
		if (ins == null) {
			InstructionIterator ii = listing.getInstructions(range, true);
			ins = ii.hasNext() ? ii.next() : null;
		}
		if (ins != null) throw new Refused(a + ".." + end + " holds the instruction at " + ins.getAddress());
		List<Data> clear = new ArrayList<>();
		List<String> said = new ArrayList<>();
		Data cont = listing.getDefinedDataContaining(a);
		if (cont != null && !cont.getAddress().equals(a)) {
			if (!split) {
				throw new Refused(a + " is inside the data item at " + cont.getAddress() + " ("
					+ cont.getDataType().getName() + "); only a row that splits it may cut it");
			}
			clear.add(cont);
			splitCleared.add(cont.getMinAddress(), cont.getMaxAddress());
			said.add("cut " + cont.getDataType().getName() + " at " + cont.getAddress());
		}
		DataIterator di = listing.getDefinedData(range, true);
		while (di.hasNext()) {
			Data d = di.next();
			// the item at the address itself is the one retyped; an item behind it is absorbed only whole
			if (d.getMaxAddress().compareTo(end) > 0 && !d.getAddress().equals(a)) {
				throw new Refused("the data item at " + d.getAddress() + " (" + d.getDataType().getName()
					+ ") reaches past " + end);
			}
			if (split) splitCleared.add(d.getMinAddress(), d.getMaxAddress());
			else otherCleared.add(d.getMinAddress(), d.getMaxAddress());
			clear.add(d);
			said.add((d.getAddress().equals(a) ? "replaced " : "absorbed ") + d.getDataType().getName() + " at " + d.getAddress());
		}
		for (Data d : clear) {
			listing.clearCodeUnits(d.getMinAddress(), d.getMaxAddress(), false);
		}
		Data made = listing.createData(a, dt);
		if (made.getLength() != n || !same(made.getDataType(), type)) {
			throw new Refused("the data at " + a + " came out as " + made.getDataType().getName());
		}
		change("data at " + a + ": " + type + " (" + n + " bytes)" + (said.isEmpty() ? "" : "; " + String.join(", ", said)));
	}

	/** Every byte of a data item that a split cut is defined again; bytes another retyping left
	 *  undefined are noted. */
	private void finalCheck() throws Refused {
		AddressSet left = undefinedOf(splitCleared);
		AddressSet other = undefinedOf(otherCleared.subtract(splitCleared));
		for (AddressRange r : other) {
			note("left undefined by a smaller type: " + r.getMinAddress() + ".." + r.getMaxAddress());
		}
		if (!left.isEmpty()) {
			StringBuilder b = new StringBuilder();
			for (AddressRange r : left) {
				b.append(b.length() > 0 ? ", " : "").append(r.getMinAddress()).append("..").append(r.getMaxAddress());
			}
			throw new Refused("a split leaves bytes without a type (give every piece its type in the global "
				+ "type table): " + b);
		}
	}

	private AddressSet undefinedOf(AddressSet set) {
		AddressSet left = new AddressSet(set);
		for (AddressRange r : set) {
			Data c = listing.getDefinedDataContaining(r.getMinAddress());
			if (c != null) left.delete(c.getMinAddress(), c.getMaxAddress());
			DataIterator di = listing.getDefinedData(new AddressSet(r), true);
			while (di.hasNext()) {
				Data d = di.next();
				left.delete(d.getMinAddress(), d.getMaxAddress());
			}
		}
		return left;
	}

	// ---- function signatures

	private static String storageOf(Function f) {
		StringBuilder b = new StringBuilder(f.getCallingConventionName() + " custom=" + f.hasCustomVariableStorage()
			+ " ret=" + f.getReturn().getVariableStorage());
		for (Parameter p : f.getParameters()) {
			b.append(" #").append(p.getOrdinal()).append('=').append(p.getVariableStorage());
		}
		return b.toString();
	}

	private void signature(JsonObject op) throws Exception {
		String name = str(op, "func");
		List<Function> fs = listing.getGlobalFunctions(name);
		if (fs.isEmpty()) throw new Refused("Ghidra has no function " + name + ": its enum types are not applied");
		if (fs.size() > 1) throw new Refused("Ghidra has " + fs.size() + " functions named " + name);
		Function f = fs.get(0);
		int count = op.get("count").getAsInt();
		if (f.getParameterCount() != count) {
			throw new Refused(name + " has " + f.getParameterCount() + " parameters in Ghidra, " + count + " in src/");
		}
		String before = storageOf(f);
		List<String> said = new ArrayList<>();
		if (op.has("ret") && !op.get("ret").isJsonNull()) {
			String type = str(op, "ret");
			if (!same(f.getReturnType(), type)) {
				DataType dt = resolve(type);
				if (dt.getLength() != f.getReturnType().getLength()) {
					throw new Refused("return of " + name + ": " + f.getReturnType().getName() + " is "
						+ f.getReturnType().getLength() + " bytes, " + type + " is " + dt.getLength());
				}
				said.add("return " + f.getReturnType().getName() + " -> " + type);
				f.setReturnType(dt, SourceType.USER_DEFINED);
			}
		}
		for (JsonElement pe : op.getAsJsonArray("params")) {
			JsonObject po = pe.getAsJsonObject();
			Parameter p = f.getParameter(po.get("index").getAsInt());
			String type = str(po, "type");
			if (same(p.getDataType(), type)) continue;
			DataType dt = resolve(type);
			if (dt.getLength() != p.getDataType().getLength()) {
				throw new Refused("parameter #" + p.getOrdinal() + " " + p.getName() + " of " + name + ": "
					+ p.getDataType().getName() + " is " + p.getDataType().getLength() + " bytes, " + type + " is "
					+ dt.getLength());
			}
			said.add("#" + p.getOrdinal() + " " + p.getName() + " " + p.getDataType().getName() + " -> " + type);
			p.setDataType(dt, SourceType.USER_DEFINED);
		}
		if (said.isEmpty()) return;
		String after = storageOf(f);
		if (!before.equals(after)) {
			throw new Refused("the types would change the calling convention or a storage of " + name + ": "
				+ before + " -> " + after);
		}
		change("signature of " + name + " at " + f.getEntryPoint() + ": " + String.join(", ", said));
	}
}
