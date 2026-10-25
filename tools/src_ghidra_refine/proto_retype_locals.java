// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做".
// Retype local variables listed in workspace/src_ghidra_refine/retype_list.tsv (func<TAB>var)
// to "runtime_char *". Prints one line per item (n/N) with OK / SKIP reason.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.data.*;
import ghidra.program.model.symbol.SourceType;
import java.util.*;
import java.io.*;

public class ProtoRetypeLocals extends GhidraScript {
  public void run() throws Exception {
    String dir = "C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/";
    List<String[]> items = new ArrayList<>();
    for (String l : java.nio.file.Files.readAllLines(new File(dir + "retype_list.tsv").toPath()))
      if (!l.trim().isEmpty()) items.add(l.split("\t"));
    DataType st = currentProgram.getDataTypeManager().getDataType("/runtime_char");
    DataType pt = currentProgram.getDataTypeManager().getPointer(st);
    DecompInterface di = new DecompInterface();
    di.openProgram(currentProgram);
    Map<String, Function> byName = new HashMap<>();
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) byName.put(f.getName(), f);
    int i = 0, ok = 0;
    for (String[] it : items) {
      i++;
      Function f = byName.get(it[0]);
      String msg;
      if (f == null) msg = "SKIP no function";
      else {
        HighFunction hf = di.decompileFunction(f, 60, monitor).getHighFunction();
        HighSymbol hs = null;
        Iterator<HighSymbol> si = hf.getLocalSymbolMap().getSymbols();
        while (si.hasNext()) { HighSymbol s = si.next(); if (s.getName().equals(it[1])) { hs = s; break; } }
        if (hs == null) msg = "SKIP no symbol";
        else {
          String old = hs.getDataType().getName();
          HighFunctionDBUtil.updateDBVariable(hs, null, pt, SourceType.USER_DEFINED);
          msg = "OK " + old + " -> runtime_char *"; ok++;
        }
      }
      println(i + "/" + items.size() + " " + it[0] + " " + it[1] + " : " + msg);
    }
    di.dispose();
    println("retyped " + ok + "/" + items.size());
  }
}
