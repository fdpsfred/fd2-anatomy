// Writes into FD2.LE what tools/rewrite_run/ghidra_sync.py and rename.py worked out from src/, inside
// one transaction of its own. It decides nothing: every operation states its target, the script
// compares it with what Ghidra has and changes only what differs.
//
// Arguments: <operation list (JSON)> <mode> <result file> [<AlignFacts.java> <facts directory>]
//   mode trial  runs every operation, collects the failure of each instead of stopping, and always
//               ends the transaction without committing: the program is left as it was
//   mode apply  stops at the first failing operation and then ends the transaction without
//               committing (everything rolled back); commits only when every operation succeeded
//   mode probe  like apply, then runs tools/ghidra_align/AlignFacts.java (its path is the 4th
//               argument) into the facts directory on the changed program (the 6th argument, when
//               given, is its function list), and always rolls back
// Never saves the program. Refuses any program other than the one the operation list names.
//
// Operation list: {"program": name, "ops": [...]}; every operation has "op" and "source":
//   function  name cc ret params[{name,type}] varargs plate
//             the function gets the calling convention, return type, parameters (names, types,
//             count; storage assigned by the convention), varargs and plate comment; a function with
//             custom variable storage is refused (the rewriter decides its storage)
//   rename    old new
//             every symbol named old (functions, labels, any namespace), every /fd2 data type named
//             old, every field named old of a /fd2 struct or union and every member named old of a
//             /fd2 enum get the name new, and every comment that writes old as a whole identifier writes new
//             instead; nothing named old is a failure (a comment alone does not count)
//   fail      when (trial | apply | always)       fails in that mode (tests of the rollback)
// Types are descriptors of the grammar of tools/ghidra_align/AlignFacts.java without typedefs; a src/
// integer annotated with an enum arrives as enum:<name>:<size>.
//
// Result file (UTF-8, LF, tab separated):
//   change <op index> <op> <detail>      a change made (trial: that would be made)
//   problem <op index> <op> <message>    an operation that failed
//   result <mode> <committed | rolled-back> changes=<n> problems=<n>
//@category FD2
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import java.io.File;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class GhidraSync extends GhidraScript {
	private static final char T = '\t';
	private DataTypeManager dtm;
	private final List<String> out = new ArrayList<>();
	private int changes = 0, problems = 0;
	private int cur = -1;
	private String curOp = "";

	@Override
	public void run() throws Exception {
		println("Program: " + currentProgram.getName());
		String[] args = getScriptArgs();
		boolean ok = (args.length == 3 && (args[1].equals("trial") || args[1].equals("apply")))
			|| ((args.length == 5 || args.length == 6) && args[1].equals("probe"));
		if (!ok) {
			throw new IllegalArgumentException("arguments: <operation list> <trial|apply> <result file> | "
				+ "<operation list> probe <result file> <AlignFacts.java> <facts dir> [<functions, comma separated>]");
		}
		String mode = args[1];
		boolean trial = mode.equals("trial");
		JsonObject plan = JsonParser.parseString(
			new String(Files.readAllBytes(Paths.get(args[0])), StandardCharsets.UTF_8)).getAsJsonObject();
		if (!plan.get("program").getAsString().equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName()
				+ ", the operation list is for " + plan.get("program").getAsString());
		}
		JsonArray ops = plan.getAsJsonArray("ops");
		dtm = currentProgram.getDataTypeManager();
		boolean commit = false;
		String probeLog = "";
		int tx = currentProgram.startTransaction("rewrite_run GhidraSync (" + mode + ")");
		try {
			boolean stopped = false;
			for (int i = 0; i < ops.size() && !stopped; i++) {
				JsonObject op = ops.get(i).getAsJsonObject();
				cur = i;
				curOp = op.get("op").getAsString();
				try {
					exec(op, trial);
				}
				catch (Exception e) {
					problem(e);
					stopped = !trial;
				}
			}
			if (mode.equals("probe") && problems == 0) {
				try {
					probeLog = runAlignFacts(args[3], args.length == 6 ? new String[] { args[4], args[5] }
						: new String[] { args[4] });
				}
				catch (Exception e) {
					StringWriter sw = new StringWriter();
					e.printStackTrace(new PrintWriter(sw));
					println("probe failed: " + sw);
					throw e;
				}
			}
			commit = mode.equals("apply") && problems == 0;
		}
		finally {
			currentProgram.endTransaction(tx, commit);
		}
		out.add("result" + T + mode + T + (commit ? "committed" : "rolled-back") + T + "changes=" + changes
			+ T + "problems=" + problems);
		Files.write(Paths.get(args[2]), (String.join("\n", out) + "\n").getBytes(StandardCharsets.UTF_8));
		if (!probeLog.isEmpty()) println(probeLog);
		println("ghidra_sync " + mode + ": " + (commit ? "committed" : "rolled back") + ", changes=" + changes
			+ " problems=" + problems);
	}

	/** AlignFacts.java on the program as this transaction has changed it. Ghidra loads a script only
	 *  from a registered script directory, so the caller puts the repo's copy into the user script
	 *  directory (as Ghidra MCP does before it runs any script); it is run by its file name. */
	private String runAlignFacts(String script, String[] alignArgs) throws Exception {
		runScript(new File(script).getName(), alignArgs);
		return "probe facts written to " + alignArgs[0];
	}

	// ---- bookkeeping

	private static String clean(String s) {
		return String.valueOf(s).replace('\t', ' ').replace('\r', ' ').replace('\n', ' ');
	}

	private void change(String detail) {
		changes++;
		out.add("change" + T + cur + T + curOp + T + clean(detail));
	}

	private void problem(Exception e) {
		problems++;
		String m = e.getMessage();
		out.add("problem" + T + cur + T + curOp + T
			+ clean(e instanceof Refused ? m : e.getClass().getSimpleName() + ": " + m));
	}

	private static class Refused extends Exception {
		Refused(String m) {
			super(m);
		}
	}

	private static String str(JsonObject o, String k) {
		return o.get(k).getAsString();
	}

	private void exec(JsonObject op, boolean trial) throws Exception {
		switch (curOp) {
			case "function":
				function(op);
				break;
			case "rename":
				rename(str(op, "old"), str(op, "new"));
				break;
			case "fail": {
				String when = str(op, "when");
				if (when.equals("always") || when.equals(trial ? "trial" : "apply")) {
					throw new Refused("the operation that always fails (" + when + ")");
				}
				break;
			}
			default:
				throw new Refused("unknown operation " + curOp);
		}
	}

	// ---- types (the descriptor rules of tools/data_design/GhidraApply.java)

	private static boolean inFd2(DataType dt) {
		String c = dt.getCategoryPath().getPath();
		return c.equals("/fd2") || c.startsWith("/fd2/");
	}

	private DataType lookup(String kind, String name) throws Refused {
		List<DataType> all = new ArrayList<>();
		dtm.findDataTypes(name, all);
		List<DataType> hit = new ArrayList<>();
		for (DataType dt : all) {
			if (!dt.getName().equals(name)) continue;
			String c = dt.getCategoryPath().getPath();
			if (c.equals("/_le") || c.startsWith("/_le/")) continue;
			boolean k = kind.equals("struct") ? dt instanceof Structure
				: kind.equals("union") ? dt instanceof Union
				: kind.equals("enum") ? dt instanceof ghidra.program.model.data.Enum
				: dt instanceof FunctionDefinition;
			if (k) hit.add(dt);
		}
		if (hit.size() != 1) throw new Refused(hit.size() + " Ghidra " + kind + " types named " + name);
		return hit.get(0);
	}

	private DataType resolve(String d) throws Refused {
		if (d.startsWith("ptr(") && d.endsWith(")")) {
			return new PointerDataType(resolve(d.substring(4, d.length() - 1)), dtm);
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

	private static String stripTd(String d) {
		return d.replaceAll("td:[^=()]*=", "");
	}

	// BEGIN desc (the same text as desc() of tools/ghidra_align/AlignFacts.java)
	static String desc(DataType dt) {
		if (dt == null) return "undef:0";
		if (dt instanceof TypeDef) return "td:" + dt.getName() + "=" + desc(((TypeDef) dt).getDataType());
		if (dt instanceof Pointer) {
			DataType to = ((Pointer) dt).getDataType();
			return "ptr(" + (to == null ? "undef:0" : desc(to)) + ")";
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

	// ---- functions

	private Function function(String name) throws Refused {
		List<Function> fs = currentProgram.getListing().getGlobalFunctions(name);
		if (fs.size() != 1) throw new Refused("Ghidra has " + fs.size() + " functions named " + name);
		return fs.get(0);
	}

	private void function(JsonObject op) throws Exception {
		String name = str(op, "name");
		Function f = function(name);
		if (f.hasCustomVariableStorage()) {
			throw new Refused(name + " uses custom variable storage in Ghidra: the rewriter decides its storage");
		}
		String cc = str(op, "cc");
		DataType ret = resolve(str(op, "ret"));
		JsonArray ps = op.getAsJsonArray("params");
		List<String> names = new ArrayList<>();
		List<DataType> types = new ArrayList<>();
		for (JsonElement pe : ps) {
			JsonObject po = pe.getAsJsonObject();
			names.add(str(po, "name"));
			types.add(resolve(str(po, "type")));
		}
		boolean varargs = op.get("varargs").getAsBoolean();
		List<String> said = new ArrayList<>();
		boolean sigSame = f.getCallingConventionName().equals(cc)
			&& stripTd(desc(f.getReturnType())).equals(desc(ret))
			&& f.getParameterCount() == names.size();
		for (int i = 0; sigSame && i < names.size(); i++) {
			Parameter p = f.getParameter(i);
			sigSame = p.getName().equals(names.get(i)) && p.getSource() != SourceType.DEFAULT
				&& stripTd(desc(p.getDataType())).equals(desc(types.get(i)));
		}
		if (!sigSame) {
			said.add("signature " + f.getCallingConventionName() + " " + f.getSignature().getPrototypeString()
				+ " -> " + cc);
			List<Variable> params = new ArrayList<>();
			for (int i = 0; i < names.size(); i++) {
				params.add(new ParameterImpl(names.get(i), types.get(i), currentProgram, SourceType.USER_DEFINED));
			}
			f.updateFunction(cc, new ReturnParameterImpl(ret, currentProgram), params,
				Function.FunctionUpdateType.DYNAMIC_STORAGE_ALL_PARAMS, true, SourceType.USER_DEFINED);
			if (!f.getCallingConventionName().equals(cc)) {
				throw new Refused(name + ": Ghidra does not know the calling convention " + cc);
			}
		}
		if (f.hasVarArgs() != varargs) {
			said.add("varargs " + f.hasVarArgs() + " -> " + varargs);
			f.setVarArgs(varargs);
		}
		String plate = str(op, "plate");
		Listing listing = currentProgram.getListing();
		String got = listing.getComment(CommentType.PLATE, f.getEntryPoint());
		String now = got == null ? "" : got.replace("\r\n", "\n");
		if (!now.equals(plate)) {
			said.add("plate (" + now.split("\n").length + " -> " + plate.split("\n").length + " lines)");
			listing.setComment(f.getEntryPoint(), CommentType.PLATE, plate);
		}
		if (!said.isEmpty()) change(name + " at " + f.getEntryPoint() + ": " + String.join(", ", said));
	}

	// ---- renames

	private void rename(String oldName, String newName) throws Exception {
		List<String> said = new ArrayList<>();
		List<Symbol> syms = new ArrayList<>();
		for (Symbol s : currentProgram.getSymbolTable().getSymbols(oldName)) syms.add(s);
		for (Symbol s : syms) {
			if (s.getSource() == SourceType.DEFAULT) continue;
			s.setName(newName, SourceType.USER_DEFINED);
			said.add(s.getSymbolType() + " at " + s.getAddress());
		}
		List<DataType> all = new ArrayList<>();
		dtm.getAllDataTypes(all);
		for (DataType dt : all) {
			if (!inFd2(dt)) continue;
			if (dt.getName().equals(oldName)) {
				dt.setName(newName);
				said.add("type " + dt.getPathName());
			}
			if (dt instanceof Composite) {
				for (DataTypeComponent c : ((Composite) dt).getDefinedComponents()) {
					if (oldName.equals(c.getFieldName())) {
						c.setFieldName(newName);
						said.add("field " + dt.getPathName() + "." + newName);
					}
				}
			}
			if (dt instanceof ghidra.program.model.data.Enum) {
				ghidra.program.model.data.Enum e = (ghidra.program.model.data.Enum) dt;
				if (e.contains(oldName)) {
					long v = e.getValue(oldName);
					String cm = e.getComment(oldName);
					e.remove(oldName);
					e.add(newName, v, cm == null ? "" : cm);
					said.add("enum member " + dt.getPathName() + "." + newName);
				}
			}
		}
		if (said.isEmpty()) throw new Refused("nothing in Ghidra is named " + oldName);
		int comments = renameInComments(oldName, newName);
		if (comments > 0) said.add("comments " + comments);
		change(oldName + " -> " + newName + ": " + String.join(", ", said));
	}

	/** Writes newName for every whole identifier oldName in the program's comments; the number changed. */
	private int renameInComments(String oldName, String newName) throws Exception {
		Pattern word = Pattern.compile("(?<![A-Za-z0-9_])" + Pattern.quote(oldName) + "(?![A-Za-z0-9_])");
		Listing listing = currentProgram.getListing();
		List<Address> at = new ArrayList<>();
		AddressIterator it = listing.getCommentAddressIterator(currentProgram.getMemory(), true);
		while (it.hasNext()) at.add(it.next());
		int n = 0;
		for (Address a : at) {
			for (CommentType t : CommentType.values()) {
				String was = listing.getComment(t, a);
				if (was == null || !was.contains(oldName)) continue;
				String now = word.matcher(was).replaceAll(Matcher.quoteReplacement(newName));
				if (now.equals(was)) continue;
				listing.setComment(a, t, now);
				n++;
			}
		}
		return n;
	}
}
