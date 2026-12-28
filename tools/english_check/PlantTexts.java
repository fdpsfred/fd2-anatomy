// Test helper of tools/english_check/test_english_check.py: writes one marked text into each place
// of FD2.LE that TextFacts.java must collect and that the program has no text in, runs
// TextFacts.java on it, and rolls everything back. Never commits, never saves.
//
// Arguments: the output directory for TextFacts.java. Prints "planted <kind>\t<text>" per text.
//@category FD2
import ghidra.app.script.GhidraScript;
import ghidra.program.model.data.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.util.StringPropertyMap;
import java.util.*;

public class PlantTexts extends GhidraScript {
	private void planted(String kind, String text) {
		println("planted " + kind + "\t" + text);
	}

	@Override
	public void run() throws Exception {
		if (!"FD2.LE".equals(currentProgram.getName())) {
			throw new IllegalStateException("current program is " + currentProgram.getName());
		}
		int tx = currentProgram.startTransaction("english_check PlantTexts");
		try {
			Iterator<DataType> it = currentProgram.getDataTypeManager().getAllDataTypes();
			while (it.hasNext()) {
				DataType d = it.next();
				if (d instanceof FunctionDefinition) {
					((FunctionDefinition) d).setComment("planted funcdef");
					planted("funcdef-comment", "planted funcdef");
					break;
				}
			}
			Function f = currentProgram.getFunctionManager().getFunctions(true).next();
			StringPropertyMap m = currentProgram.getUsrPropertyManager().createStringPropertyMap("planted map");
			m.add(f.getEntryPoint(), "planted property");
			planted("property-map", "planted map");
			planted("property", "planted property");
			// a map of another type holds no text; only its name is collected
			currentProgram.getUsrPropertyManager().createIntPropertyMap("planted int map").add(f.getEntryPoint(), 1);
			planted("property-map", "planted int map");
			currentProgram.getOptions(Program.PROGRAM_INFO).setString("planted option", "planted value");
			planted("option", "planted option");
			planted("option-value", "planted value");
			currentProgram.getExternalManager().addExternalLibraryName("planted_library",
				ghidra.program.model.symbol.SourceType.USER_DEFINED);
			planted("symbol:Library", "planted_library");
			currentProgram.getExternalManager().addExtLocation("planted_library", "planted_label", f.getEntryPoint(),
				ghidra.program.model.symbol.SourceType.USER_DEFINED);
			planted("symbol:Label", "planted_label");
			runScript("TextFacts.java", new String[] { getScriptArgs()[0] });
		}
		finally {
			currentProgram.endTransaction(tx, false);
		}
	}
}
