// Every piece of user-editable text in FD2.LE, for the English check (tools/english_check/).
// Read-only; the program is not modified.
//
// Run through Ghidra MCP (see tools/english_check/_index.md). Argument: the output directory
// (required; the script is copied to ~/ghidra_scripts before it runs, so it cannot find the repo
// from its own path). Refuses any program other than FD2.LE.
//
// Output: texts.tsv (UTF-8, LF, tab separated, header line "kind\twhere\ttext"; text fields
// escaped: \ -> \\, TAB -> \t, LF -> \n, CR -> \r). Rows are sorted, so the same Ghidra state
// gives the same bytes. Empty texts are not written.
//
//   kind                  where                         text
//   comment:<TYPE>        address                       comment of type PRE/POST/EOL/PLATE/REPEATABLE
//   symbol:<SymbolType>   address                       name of every symbol whose source is not
//                                                       DEFAULT (DEFAULT names are generated from the
//                                                       address), except parameters and locals;
//                                                       external symbols and libraries included
//                                                       (where of a library: "-")
//   param / local         function entry + " " + name   name of every variable stored with the
//                         of the function               function (params, then locals)
//   param-comment /       same                          comment of that variable
//   local-comment
//   tag / tag-comment     tag name                      every function tag
//   category              parent category path          every data type category except the root
//   type                  category path                 name of every data type except pointers and
//                                                       arrays (their names repeat the pointed type)
//   type-description      data type path                description of that data type
//   field / field-comment data type path + " +0x<off>"  defined components of structs and unions
//                         (union: " #<ordinal>")
//   enum-member /         enum path                     member name / member comment
//   enum-member-comment
//   funcdef-comment       function definition path      comment of the definition
//   funcdef-param /       function definition path +    argument name / argument comment
//   funcdef-param-comment " #<ordinal>"
//   equate                value (signed decimal)        every equate
//   bookmark-category /   address + " " + type          every bookmark
//   bookmark
//   block / block-comment block start address           every memory block
//   tree                  "-"                           name of every program tree
//   tree-group /          tree name + ":" + path of     every module and fragment of every
//   tree-group-comment    parent modules ("/" root)     program tree (a group reached by more
//                                                       than one path is written once per path)
//   program               "-"                           name of the program
//   option / option-value option group / group + "."    name and value (as text) of every program
//                         + option name                 option that is not at its default
//   property-map          "-"                           name of every user property map
//   property              address + " " + map name      text of every string property
//
// Also code.tsv (header line "start\tend"): the address ranges that instructions cover, in address
// order, each range the longest run of bytes that belong to instructions (both ends inclusive,
// written as the addresses of the rows above are). The check uses it to tell the text on data
// addresses from the text on code.
//
// The console ends with one "count.<kind>=<n>" line per kind, "code_ranges=<rows>" and "texts=<rows>".
import ghidra.app.script.GhidraScript;
import ghidra.framework.options.Options;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressIterator;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.MemoryBlock;
import ghidra.program.model.symbol.*;
import ghidra.program.model.util.PropertyMapManager;
import ghidra.program.model.util.StringPropertyMap;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;

public class TextFacts extends GhidraScript {
	private static final String EXPECTED_PROGRAM = "FD2.LE";

	private final List<String[]> rows = new ArrayList<>();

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

		comments();
		symbols();
		variables();
		tags();
		categories(currentProgram.getDataTypeManager().getRootCategory());
		dataTypes();
		equates();
		bookmarks();
		blocks();
		trees();
		program();
		properties();

		rows.sort((a, b) -> {
			for (int i = 0; i < 3; i++) {
				int c = a[i].compareTo(b[i]);
				if (c != 0) return c;
			}
			return 0;
		});
		StringBuilder sb = new StringBuilder("kind\twhere\ttext\n");
		Map<String, Integer> counts = new TreeMap<>();
		for (String[] r : rows) {
			sb.append(esc(r[0])).append('\t').append(esc(r[1])).append('\t').append(esc(r[2])).append('\n');
			counts.merge(r[0], 1, Integer::sum);
		}
		Files.createDirectories(outDir);
		Files.write(outDir.resolve("texts.tsv"), sb.toString().getBytes(StandardCharsets.UTF_8));
		for (Map.Entry<String, Integer> e : counts.entrySet()) {
			println("count." + e.getKey() + "=" + e.getValue());
		}
		println("code_ranges=" + codeRanges(outDir));
		println("texts=" + rows.size());
	}

	/** Writes code.tsv and returns its row count. */
	private int codeRanges(Path outDir) throws Exception {
		StringBuilder sb = new StringBuilder("start\tend\n");
		int n = 0;
		Address start = null, end = null;
		InstructionIterator it = currentProgram.getListing().getInstructions(true);
		while (it.hasNext()) {
			Instruction ins = it.next();
			Address a = ins.getMinAddress(), z = ins.getMaxAddress();
			if (end != null && a.getAddressSpace().equals(end.getAddressSpace())
					&& a.getOffset() == end.getOffset() + 1) {
				end = z;
				continue;
			}
			if (start != null) {
				sb.append(start).append('\t').append(end).append('\n');
				n++;
			}
			start = a;
			end = z;
		}
		if (start != null) {
			sb.append(start).append('\t').append(end).append('\n');
			n++;
		}
		Files.write(outDir.resolve("code.tsv"), sb.toString().getBytes(StandardCharsets.UTF_8));
		return n;
	}

	private void add(String kind, String where, String text) {
		if (text == null || text.isEmpty()) return;
		rows.add(new String[] { kind, where, text });
	}

	private void comments() {
		Listing listing = currentProgram.getListing();
		AddressIterator it = listing.getCommentAddressIterator(currentProgram.getMemory(), true);
		while (it.hasNext()) {
			Address a = it.next();
			for (CommentType t : CommentType.values()) {
				add("comment:" + t, a.toString(), listing.getComment(t, a));
			}
		}
	}

	private void symbols() {
		for (Symbol s : currentProgram.getSymbolTable().getAllSymbols(true)) {
			SymbolType t = s.getSymbolType();
			if (s.getSource() == SourceType.DEFAULT || t == SymbolType.PARAMETER
					|| t == SymbolType.LOCAL_VAR) {
				continue;
			}
			add("symbol:" + t, s.getAddress().toString(), s.getName());
		}
		// getAllSymbols leaves the external symbols and their libraries out
		for (Symbol s : currentProgram.getSymbolTable().getExternalSymbols()) {
			if (s.getSource() == SourceType.DEFAULT || s.getSymbolType() == SymbolType.LIBRARY) continue;
			add("symbol:" + s.getSymbolType(), s.getAddress().toString(), s.getName());
		}
		for (String name : currentProgram.getExternalManager().getExternalLibraryNames()) {
			if (!Library.UNKNOWN.equals(name)) add("symbol:" + SymbolType.LIBRARY, "-", name);
		}
	}

	private void variables() {
		for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
			String owner = f.getEntryPoint() + " " + f.getName();
			for (Parameter p : f.getParameters()) {
				add("param", owner, p.getName());
				add("param-comment", owner + " " + p.getName(), p.getComment());
			}
			for (Variable v : f.getLocalVariables()) {
				add("local", owner, v.getName());
				add("local-comment", owner + " " + v.getName(), v.getComment());
			}
		}
	}

	private void tags() {
		for (FunctionTag t : currentProgram.getFunctionManager().getFunctionTagManager().getAllFunctionTags()) {
			add("tag", t.getName(), t.getName());
			add("tag-comment", t.getName(), t.getComment());
		}
	}

	private void categories(Category c) {
		for (Category sub : c.getCategories()) {
			add("category", c.getCategoryPathName(), sub.getName());
			categories(sub);
		}
	}

	private void dataTypes() {
		Iterator<DataType> it = currentProgram.getDataTypeManager().getAllDataTypes();
		while (it.hasNext()) {
			DataType d = it.next();
			if (d instanceof Pointer || d instanceof Array) continue;
			String path = d.getPathName();
			add("type", d.getCategoryPath().getPath(), d.getName());
			add("type-description", path, d.getDescription());
			if (d instanceof Composite) {
				boolean union = d instanceof Union;
				for (DataTypeComponent m : ((Composite) d).getDefinedComponents()) {
					String where = path + (union ? " #" + m.getOrdinal()
						: String.format(" +0x%x", m.getOffset()));
					add("field", where, m.getFieldName());
					add("field-comment", where, m.getComment());
				}
			}
			else if (d instanceof ghidra.program.model.data.Enum) {
				ghidra.program.model.data.Enum e = (ghidra.program.model.data.Enum) d;
				for (String n : e.getNames()) {
					add("enum-member", path, n);
					add("enum-member-comment", path + " " + n, e.getComment(n));
				}
			}
			else if (d instanceof FunctionDefinition) {
				add("funcdef-comment", path, ((FunctionDefinition) d).getComment());
				ParameterDefinition[] ps = ((FunctionDefinition) d).getArguments();
				for (int i = 0; i < ps.length; i++) {
					add("funcdef-param", path + " #" + i, ps[i].getName());
					add("funcdef-param-comment", path + " #" + i, ps[i].getComment());
				}
			}
		}
	}

	private void equates() {
		Iterator<Equate> it = currentProgram.getEquateTable().getEquates();
		while (it.hasNext()) {
			Equate e = it.next();
			add("equate", Long.toString(e.getValue()), e.getName());
		}
	}

	private void bookmarks() {
		Iterator<Bookmark> it = currentProgram.getBookmarkManager().getBookmarksIterator();
		while (it.hasNext()) {
			Bookmark b = it.next();
			String where = b.getAddress() + " " + b.getTypeString();
			add("bookmark-category", where, b.getCategory());
			add("bookmark", where, b.getComment());
		}
	}

	private void blocks() {
		for (MemoryBlock b : currentProgram.getMemory().getBlocks()) {
			add("block", b.getStart().toString(), b.getName());
			add("block-comment", b.getStart().toString(), b.getComment());
		}
	}

	private void trees() {
		Listing listing = currentProgram.getListing();
		for (String tree : listing.getTreeNames()) {
			add("tree", "-", tree);
			ProgramModule root = listing.getRootModule(tree);
			add("tree-group", tree + ":", root.getName());
			add("tree-group-comment", tree + ":", root.getComment());
			groups(tree, root, "/");
		}
	}

	private void groups(String tree, ProgramModule module, String path) {
		for (Group g : module.getChildren()) {
			String where = tree + ":" + path;
			add("tree-group", where, g.getName());
			add("tree-group-comment", where + " " + g.getName(), g.getComment());
			if (g instanceof ProgramModule) {
				groups(tree, (ProgramModule) g, path + g.getName() + "/");
			}
		}
	}

	private void program() {
		add("program", "-", currentProgram.getName());
		for (String group : currentProgram.getOptionsNames()) {
			Options o = currentProgram.getOptions(group);
			for (String n : o.getOptionNames()) {
				if (o.isDefaultValue(n)) continue;
				add("option", group, n);
				add("option-value", group + "." + n, o.getValueAsString(n));
			}
		}
	}

	private void properties() {
		PropertyMapManager maps = currentProgram.getUsrPropertyManager();
		Iterator<String> it = maps.propertyManagers();
		while (it.hasNext()) {
			String name = it.next();
			add("property-map", "-", name);
			if (!(maps.getPropertyMap(name) instanceof StringPropertyMap)) continue;
			StringPropertyMap m = maps.getStringPropertyMap(name);
			AddressIterator at = m.getPropertyIterator();
			while (at.hasNext()) {
				Address a = at.next();
				add("property", a + " " + name, m.getString(a));
			}
		}
	}

	static String esc(String s) {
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
}
