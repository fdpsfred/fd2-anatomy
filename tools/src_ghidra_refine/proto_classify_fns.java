// PROTOTYPE (src-ghidra-refine 05): classify every game function (fd2_* + main) by what its
// transitive call closure touches, to estimate which functions suit function-level
// emulation differential.  Per function, own-body features are found by instruction scan:
//   INT n          software interrupt (DOS / BIOS / DPMI: the emulator cannot run it)
//   IO             IN / OUT port instructions (VGA DAC, timer, PIC ...)
//   VGA            an operand 0xA0000 (mode-13h framebuffer base)
//   ICALL          indirect CALL (target not known statically)
// and by callee name:
//   AIL            AIL_* / ail_* vendor audio code
//   HEAP           malloc / free / realloc / calloc
//   CRTIO          CRT file / console I/O (fopen fread fwrite fclose fseek printf ...)
// Features propagate up the call graph (fixpoint); heap functions are leaves (only HEAP
// propagates from them).  A second view stops at vendor/CRT "stub boundaries" (a non-game
// function whose closure has INT / IO / AIL / CRTIO): residual = flags left in game code and
// pure helpers, stubs = the boundary functions an emulation would replace.  Output TSV:
//   name  entry  own_insns  closure_size  flags  int_numbers  residual  stubs
// args: <out.tsv>
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.symbol.*;
import java.nio.file.*;
import java.util.*;

public class ProtoClassifyFns extends GhidraScript {
  static final String[] CRTIO = {"fopen", "fread", "fwrite", "fclose", "fseek", "ftell", "printf",
      "fprintf", "puts", "getch", "kbhit", "open", "read", "write", "close", "lseek", "_dos_"};

  static boolean isGame(String n) { return n.startsWith("fd2_") || n.equals("main"); }

  public void run() throws Exception {
    Listing L = currentProgram.getListing();
    FunctionManager fm = currentProgram.getFunctionManager();
    Map<Function, Set<String>> own = new HashMap<>();
    Map<Function, Set<String>> ints = new HashMap<>();
    Map<Function, Set<Function>> callees = new HashMap<>();
    Map<Function, Integer> insns = new HashMap<>();
    for (Function f : fm.getFunctions(true)) {
      Set<String> fl = new TreeSet<>(), in = new TreeSet<>();
      int n = 0;
      for (Instruction i : L.getInstructions(f.getBody(), true)) {
        n++;
        String m = i.getMnemonicString();
        if (m.equals("INT")) { fl.add("INT"); in.add(i.getDefaultOperandRepresentation(0)); }
        if (m.equals("IN") || m.equals("OUT") || m.startsWith("INS") || m.startsWith("OUTS")) fl.add("IO");
        if (m.equals("CALL") && i.getFlows().length == 0) fl.add("ICALL");
        for (int k = 0; k < i.getNumOperands(); k++)
          for (Object o : i.getOpObjects(k))
            if (o instanceof Scalar && ((Scalar) o).getUnsignedValue() == 0xA0000L) fl.add("VGA");
      }
      String nm = f.getName();
      if (nm.startsWith("AIL_") || nm.toLowerCase().startsWith("ail_") || nm.startsWith("data_ail")) fl.add("AIL");
      if (nm.equals("malloc") || nm.equals("free") || nm.equals("realloc") || nm.equals("calloc") || nm.equals("_nmalloc") || nm.equals("_nfree")) fl.add("HEAP");
      for (String c : CRTIO) if (nm.equals(c) || nm.startsWith(c)) fl.add("CRTIO");
      // __int386x_ reaches _DoINTR_'s INT table by PUSH target / RET, which the call graph
      // cannot see: the interrupt wrappers are marked by name
      if (Set.of("int386", "int386x", "__int386x_", "intdos", "intdosx", "_DoINTR_").contains(nm)) fl.add("INT");
      // fatal exits (runtime-error abort paths, e.g. sprintf > __prtf > __FpAbort): only
      // reached on an error, which emulation reports as a fault; they are leaves flagged FATAL
      if (Set.of("__exit_with_msg", "__FpAbort", "abort", "exit", "_exit", "__exit").contains(nm)) { fl.clear(); in.clear(); fl.add("FATAL"); }
      own.put(f, fl); ints.put(f, in); insns.put(f, n);
      callees.put(f, f.getCalledFunctions(monitor));
    }
    // closure flags + closure size (fixpoint over the call graph)
    Map<Function, Set<String>> cf = new HashMap<>(), ci = new HashMap<>();
    for (Function f : own.keySet()) { cf.put(f, new TreeSet<>(own.get(f))); ci.put(f, new TreeSet<>(ints.get(f))); }
    boolean ch = true;
    while (ch) {
      ch = false;
      for (Function f : own.keySet())
        for (Function g : callees.get(f)) {
          if (!cf.containsKey(g)) continue;
          // heap functions are leaves: their DPMI/DOS calls only run when the heap must grow,
          // which emulation detects dynamically (a fault), so only HEAP propagates
          if (own.get(g).contains("HEAP")) { ch |= cf.get(f).add("HEAP"); continue; }
          if (own.get(g).contains("FATAL")) { ch |= cf.get(f).add("FATAL"); continue; }
          ch |= cf.get(f).addAll(cf.get(g));
          ch |= ci.get(f).addAll(ci.get(g));
        }
    }
    // Stub view: emulation replaces each vendor/CRT function whose closure needs the machine
    // (INT / IO / AIL / CRT I/O) with a recording stub at its entry; game code and pure CRT
    // helpers still run.  residual = what is left once those stubs are in place.
    Set<String> bad = Set.of("INT", "IO", "AIL", "CRTIO");
    StringBuilder sb = new StringBuilder("name\tentry\town_insns\tclosure_size\tflags\tints\tresidual\tstubs\n");
    for (Function f : fm.getFunctions(true)) {
      String nm = f.getName();
      if (!isGame(nm)) continue;
      Set<Function> seen = new HashSet<>(); Deque<Function> q = new ArrayDeque<>(); q.add(f);
      while (!q.isEmpty()) { Function g = q.poll(); if (!seen.add(g)) continue; q.addAll(callees.getOrDefault(g, Set.of())); }
      Set<String> residual = new TreeSet<>(own.get(f)), stubs = new TreeSet<>();
      Set<Function> vis = new HashSet<>(); Deque<Function> w = new ArrayDeque<>(); w.add(f);
      while (!w.isEmpty()) {
        Function g = w.poll(); if (!vis.add(g)) continue;
        for (Function h : callees.getOrDefault(g, Set.of())) {
          if (!cf.containsKey(h)) continue;
          if (isGame(h.getName())) { residual.addAll(own.get(h)); w.add(h); continue; }
          if (own.get(h).contains("HEAP")) { residual.add("HEAP"); continue; }
          if (!Collections.disjoint(cf.get(h), bad)) { stubs.add(h.getName()); continue; }
          // a pure CRT helper's own indirect calls are internal (e.g. __prtf's output
          // callback); only game-code ICALL counts as statically unknown
          for (String x : cf.get(h)) if (!x.equals("ICALL")) residual.add(x);
        }
      }
      sb.append(nm).append('\t').append(f.getEntryPoint()).append('\t').append(insns.get(f)).append('\t')
        .append(seen.size()).append('\t').append(String.join(",", cf.get(f))).append('\t')
        .append(String.join(",", ci.get(f))).append('\t').append(String.join(",", residual)).append('\t')
        .append(String.join(",", stubs)).append('\n');
    }
    Files.write(Paths.get(getScriptArgs()[0]), sb.toString().getBytes());
    println("written " + getScriptArgs()[0]);
  }
}
