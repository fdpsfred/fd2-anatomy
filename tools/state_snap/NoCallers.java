// NoCallers.java -- which of the given functions the original FD2.LE can never reach, by its
// reference graph (read only).
//
// args: OUT_PATH NAME[,NAME...]
//
// A function is reachable when a path of references leads to its entry from a root:
//   roots  every program entry point, and every function whose entry is referenced from an
//          address outside all functions (a pointer in data: a call table, a callback stored in a
//          global; such a function can be entered without any CALL the analysis resolved)
//   edges  a reference of any kind (CALL, JMP, a pointer operand) from an instruction inside
//          function F to the entry of function G: F reaching G
// A function with no path is unreachable by the reference graph. Ghidra makes no reference for a
// pointer it never typed (undefined bytes of a table), so every unreachable one is also searched
// for as raw bytes: its entry address as a little-endian dword anywhere in memory. A hit is a
// possible way in that the graph does not show, and the function is not reported unreachable.
//
// Output, one line per name: N name entry refs reachable(0/1) callers(comma-separated or -) raw
//   refs: references to the entry from anywhere (instructions and data)
//   raw:  addresses holding the entry as a dword (searched only when not reachable; - none)

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.symbol.*;
import java.io.*;
import java.util.*;

public class NoCallers extends GhidraScript {
  @Override
  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 2) throw new IllegalArgumentException("args: OUT NAMES");
    FunctionManager fm = currentProgram.getFunctionManager();
    ReferenceManager rm = currentProgram.getReferenceManager();
    Map<Function, Set<Function>> succ = new HashMap<>();
    Deque<Function> todo = new ArrayDeque<>();
    Set<Function> reach = new HashSet<>();
    for (Address e : currentProgram.getSymbolTable().getExternalEntryPointIterator()) {
      Function f = fm.getFunctionAt(e);
      if (f != null && reach.add(f)) todo.add(f);
    }
    for (Function g : fm.getFunctions(true)) {
      for (Reference r : rm.getReferencesTo(g.getEntryPoint())) {
        Function from = fm.getFunctionContaining(r.getFromAddress());
        if (from == null) {
          if (reach.add(g)) todo.add(g);
        } else {
          succ.computeIfAbsent(from, k -> new HashSet<>()).add(g);
        }
      }
    }
    while (!todo.isEmpty()) {
      Function f = todo.poll();
      for (Function g : succ.getOrDefault(f, Collections.emptySet()))
        if (reach.add(g)) todo.add(g);
    }
    StringBuilder sb = new StringBuilder();
    int unreachable = 0;
    for (String name : a[1].split(",")) {
      List<Function> fs = getGlobalFunctions(name);
      if (fs.size() != 1) throw new IllegalArgumentException(name + ": " + fs.size() + " functions");
      Function f = fs.get(0);
      int refs = 0;
      TreeSet<String> callers = new TreeSet<>();
      for (Reference r : rm.getReferencesTo(f.getEntryPoint())) {
        refs++;
        Function from = fm.getFunctionContaining(r.getFromAddress());
        callers.add(from == null ? "@" + r.getFromAddress() : from.getName());
      }
      boolean ok = reach.contains(f);
      TreeSet<String> raw = new TreeSet<>();
      if (!ok) {
        long e = f.getEntryPoint().getOffset();
        byte[] pat = {(byte) e, (byte) (e >> 8), (byte) (e >> 16), (byte) (e >> 24)};
        Memory mem = currentProgram.getMemory();
        Address at = mem.getMinAddress();
        while (at != null) {
          Address hit = mem.findBytes(at, pat, null, true, monitor);
          if (hit == null) break;
          // the .image overlay is the LE file itself, not the loaded program
          if (!hit.getAddressSpace().isOverlaySpace()) raw.add(hit.toString());
          at = hit.next();
        }
        if (raw.isEmpty()) unreachable++;
      }
      sb.append("N\t").append(name).append('\t').append(f.getEntryPoint()).append('\t').append(refs)
        .append('\t').append(ok ? 1 : 0).append('\t')
        .append(callers.isEmpty() ? "-" : String.join(",", callers)).append('\t')
        .append(raw.isEmpty() ? "-" : String.join(",", raw)).append('\n');
    }
    try (Writer w = new OutputStreamWriter(new FileOutputStream(a[0]), "UTF-8")) {
      w.write(sb.toString());
    }
    println("NoCallers names=" + a[1].split(",").length + " unreachable=" + unreachable);
  }
}
