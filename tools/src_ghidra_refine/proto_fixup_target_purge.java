// PROTOTYPE (throwaway) -- ticket "全集加入堆疊存取 key 與框架位移證據".
// Measure the stack purge of every code location an LE fixup points at (the only possible
// targets of an indirect CALL in a relocatable image: an absolute code address must be fixed up).
// Purge = the n of every RET n reachable from the location without following calls (same rule as
// proto_frame_indep.java). Pure measurement, used as evidence for the indirect-call rule there.
// Run via run_ghidra_script (copy as ProtoFixupTargetPurge.java). Output:
//   workspace/src_ghidra_refine/fixup_target_purge.tsv  fixup target in_code func purge
//   summary on the console (purge value x fixup location in code / data, with examples)
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.symbol.FlowType;
import java.util.*;
import java.io.*;

public class ProtoFixupTargetPurge extends GhidraScript {
  Listing L;
  String purge(Address entry) {
    Set<Long> ns = new TreeSet<>(); String prob = null;
    Deque<Address> wl = new ArrayDeque<>(); Set<Address> seen = new HashSet<>(); wl.add(entry);
    while (!wl.isEmpty()) {
      Address a = wl.poll(); if (a == null || !seen.add(a)) continue;
      Instruction ins = L.getInstructionAt(a);
      if (ins == null) { prob = "no instruction at " + a; break; }
      FlowType ft = ins.getFlowType();
      if (ft.isTerminal()) { Scalar s = ins.getNumOperands() > 0 ? ins.getScalar(0) : null; ns.add(s == null ? 0L : s.getUnsignedValue()); continue; }
      if (ft.isJump()) {
        Address[] fl = ins.getFlows();
        if (ft.isComputed() && fl.length == 0) prob = "unresolved indirect jump at " + a;
        for (Address t : fl) wl.add(t);
        if (ft.isConditional()) wl.add(ins.getDefaultFallThrough());
        continue;
      }
      wl.add(ins.getDefaultFallThrough());
    }
    if (prob != null) return prob;
    if (ns.isEmpty()) return "no RET";
    return ns.toString();
  }
  public void run() throws Exception {
    L = currentProgram.getListing();
    PrintWriter w = new PrintWriter(new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/fixup_target_purge.tsv"), "UTF-8");
    w.println("fixup\ttarget\tin_code\tfunc\tpurge");
    Map<String, Integer> dist = new TreeMap<>();
    Map<String, List<String>> ex = new TreeMap<>();
    int n = 0, code = 0;
    Iterator<Relocation> it = currentProgram.getRelocationTable().getRelocations();
    while (it.hasNext()) {
      Relocation r = it.next(); n++;
      Address at = r.getAddress();
      int v;
      try { v = currentProgram.getMemory().getInt(at); } catch (Exception e) { continue; }
      Address t = toAddr(v & 0xffffffffL);
      if (L.getInstructionAt(t) == null) continue;
      code++;
      Function hf = getFunctionContaining(t);
      boolean inCode = L.getInstructionContaining(at) != null;
      String p = purge(t);
      w.println(at + "\t" + t + "\t" + (inCode ? 1 : 0) + "\t" + (hf == null ? "-" : hf.getName()) + "\t" + p);
      String k = (p.startsWith("no instruction") ? "no instruction (path runs into non-code)" : p) + (inCode ? " [fixup in code]" : " [fixup in data]");
      dist.merge(k, 1, Integer::sum);
      ex.computeIfAbsent(k, x -> new ArrayList<>());
      if (ex.get(k).size() < 4) ex.get(k).add(at + "->" + t + "(" + (hf == null ? "-" : hf.getName()) + ")");
    }
    w.close();
    println("fixups=" + n + " pointing at an instruction=" + code);
    for (String k : dist.keySet()) println(dist.get(k) + "  " + k + "  e.g. " + ex.get(k));
  }
}
