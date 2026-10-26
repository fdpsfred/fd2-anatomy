// PROTOTYPE (throwaway) -- ticket "全集加入堆疊存取 key 與框架位移證據".
// Independent ESP tracking, not using Ghidra's stack-frame analysis (no StackReference, no
// CallDepthChangeInfo, no Function purge / stack frame). For every game function (fd2_* + main),
// walk the instructions from the entry over the control flow (fallthrough and jump flows, also
// leaving the function body; flow types and p-code without Ghidra flow overrides), and track register values of the form "entry ESP + k" through each
// instruction's raw p-code (COPY / INT_ADD / INT_SUB with constants; anything else makes the
// output unknown; memory is never tracked). A CALL adds back what its own p-code pushed (4 for CALL, 0 for INT n) plus n after its p-code, n from the callee's RET n (all RET
// instructions reachable from the callee entry without following calls; one value required).
// Indirect CALLs (no flow target) are taken as purge 0 and taint what follows: every code
// location referenced by an LE fixup whose RETs resolve returns with plain RET (measured).
// Assumption written down: after a CALL only ESP (by the rule above) and EBP keep their value.
// For every stack operand of the universe (SLOAD / SSTORE / stack DISP rows of enum_raw.tsv) the
// operand address is evaluated in the state before the instruction.
// Run via run_ghidra_script (copy as ProtoFrameIndep.java). Outputs in workspace/src_ghidra_refine/:
//   frame_indep.tsv  walker host instr opidx esp ebp offset note text
//       walker = the function whose walk reached the instruction, host = Ghidra's function
//       containing it; esp / ebp = value before the instruction relative to the walker's entry
//       ESP ("?" unknown); offset = operand address relative to the walker's entry ESP
//       (return address at 0); note: "idx" when an index register was taken as 0, "ind0" when
//       the value depends on an indirect call taken as purge 0 (see the CALL rule below).
//   frame_indep_exits.tsv  walker from to to_host to_is_entry esp text
//       every control-flow edge (jump or fallthrough, not a call) leaving the walker's body, with
//       ESP after the instruction relative to the walker's entry ESP
//   frame_indep_funcs.tsv  func entry status ret_esp issues facts
//       facts: ebp-frame (COPY EBP <- ESP in the body), esp-lowered-without-store (SUB ESP,imm),
//       callee <name> RET <n> for every callee with a nonzero purge
//       issues: conflicting ESP at a merge, unknown callee purge, unresolved indirect jump,
//       callee without reachable RET, ESP unknown at a RET.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.address.*;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.symbol.FlowType;
import java.util.*;
import java.io.*;

public class ProtoFrameIndep extends GhidraScript {
  static final String TAINT = "taint:indirect-call";
  PrintWriter wx;
  Set<String> exitSeen = new HashSet<>();
  // abstract value: rel=true -> entry ESP + v ; rel=false -> constant v
  static final class Val { final boolean rel; final long v; Val(boolean r, long x) { rel = r; v = x; } }
  Listing L;
  Map<Address, Object> purgeMemo = new HashMap<>();   // Long purge, or String problem

  static String key(Varnode v) { return v.getAddress().getAddressSpace().getName() + ":" + v.getOffset() + ":" + v.getSize(); }

  Val get(Map<String, Val> st, Varnode v) {
    if (v.isConstant()) return new Val(false, (long) (int) v.getOffset());
    return st.get(key(v));
  }

  void setOut(Map<String, Val> st, Varnode o, Val val) {
    if (o.isRegister()) {
      // invalidate tracked registers overlapping the written one
      long a = o.getOffset(), b = a + o.getSize();
      Iterator<Map.Entry<String, Val>> it = st.entrySet().iterator();
      while (it.hasNext()) {
        String[] p = it.next().getKey().split(":");
        if (!p[0].equals(o.getAddress().getAddressSpace().getName())) continue;
        long x = Long.parseLong(p[1]), y = x + Long.parseLong(p[2]);
        if (x < b && a < y) it.remove();
      }
    }
    // only registers and per-instruction uniques are tracked; memory is never tracked
    boolean trk = o.isRegister() || o.isUnique();
    if (val != null && trk && o.getSize() == 4) st.put(key(o), val); else st.remove(key(o));
  }

  Val eval(PcodeOp op, Map<String, Val> st) {
    int oc = op.getOpcode();
    if (oc == PcodeOp.COPY) return get(st, op.getInput(0));
    if (oc == PcodeOp.INT_ADD || oc == PcodeOp.INT_SUB || oc == PcodeOp.INT_MULT) {
      Val a = get(st, op.getInput(0)), b = get(st, op.getInput(1));
      if (a == null || b == null) return null;
      if (oc == PcodeOp.INT_ADD) {
        if (a.rel && b.rel) return null;
        return new Val(a.rel || b.rel, (long) (int) (a.v + b.v));
      }
      if (oc == PcodeOp.INT_SUB) {
        if (b.rel && !a.rel) return null;
        return new Val(a.rel && !b.rel, (long) (int) (a.v - b.v));
      }
      if (a.rel || b.rel) return null;
      return new Val(false, (long) (int) (a.v * b.v));
    }
    return null;
  }

  // Run one instruction's p-code on st (registers persist, uniques are per instruction).
  void exec(Instruction ins, Map<String, Val> st) {
    for (PcodeOp op : ins.getPcode(false)) {   // raw semantics, no Ghidra flow override
      Varnode o = op.getOutput();
      if (o == null) continue;
      setOut(st, o, eval(op, st));
    }
    st.keySet().removeIf(k -> k.startsWith("unique:"));
  }

  // purge of a callee: the n of every RET reachable from its entry without following calls
  Object purge(Address entry) {
    if (purgeMemo.containsKey(entry)) return purgeMemo.get(entry);
    Set<Long> ns = new TreeSet<>();
    String prob = null;
    Deque<Address> wl = new ArrayDeque<>(); Set<Address> seen = new HashSet<>();
    wl.add(entry);
    while (!wl.isEmpty()) {
      Address a = wl.poll();
      if (!seen.add(a)) continue;
      Instruction ins = L.getInstructionAt(a);
      if (ins == null) { prob = "no instruction at " + a; break; }
      FlowType ft = rawFlow(ins);
      if (ft.isTerminal()) {
        Scalar s = ins.getNumOperands() > 0 ? ins.getScalar(0) : null;
        ns.add(s == null ? 0L : s.getUnsignedValue());
        continue;
      }
      if (ft.isJump()) {
        Address[] fl = ins.getFlows();
        if (ft.isComputed() && fl.length == 0) prob = "unresolved indirect jump at " + a;
        for (Address t : fl) wl.add(t);
        if (ft.isConditional()) wl.add(ins.getDefaultFallThrough());
        continue;
      }
      Address ff = ins.getDefaultFallThrough();
      if (ff != null) wl.add(ff);
    }
    Object r;
    if (prob != null) r = prob;
    else if (ns.size() == 1) r = ns.iterator().next();
    else if (ns.isEmpty()) r = "no RET";
    else r = "RET n values " + ns;
    purgeMemo.put(entry, r);
    return r;
  }

  // the instruction's own flow type, ignoring any Ghidra flow override (e.g. JMP marked CALL_RETURN)
  FlowType rawFlow(Instruction ins) {
    return ins.getPrototype().getFlowType(ins.getInstructionContext());
  }

  String fmt(Val v) { return v == null ? "?" : (v.rel ? String.valueOf(v.v) : "c" + v.v); }

  public void run() throws Exception {
    L = currentProgram.getListing();
    File ws = new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine");
    // stack operands of the universe
    Map<Address, TreeSet<Integer>> sops = new HashMap<>();
    try (BufferedReader br = new BufferedReader(new InputStreamReader(new FileInputStream(new File(ws, "enum_raw.tsv")), "UTF-8"))) {
      String ln = br.readLine();
      while ((ln = br.readLine()) != null) {
        String[] c = ln.split("\t", -1);
        boolean s = c[0].equals("SLOAD") || c[0].equals("SSTORE") || (c[0].equals("DISP") && c[9].equals("1"));
        if (!s) continue;
        sops.computeIfAbsent(toAddr(c[3]), k -> new TreeSet<>()).add(Integer.parseInt(c[4]));
      }
    }
    PrintWriter w = new PrintWriter(new File(ws, "frame_indep.tsv"), "UTF-8");
    w.println("walker\thost\tinstr\topidx\tesp\tebp\toffset\tnote\ttext");
    PrintWriter wf = new PrintWriter(new File(ws, "frame_indep_funcs.tsv"), "UTF-8");
    wf.println("func\tentry\tstatus\tret_esp\tissues\tfacts");
    wx = new PrintWriter(new File(ws, "frame_indep_exits.tsv"), "UTF-8");
    wx.println("walker\tfrom\tto\tto_host\tto_is_entry\tesp\ttext");
    Register esp = currentProgram.getRegister("ESP"), ebp = currentProgram.getRegister("EBP");
    String kESP = "register:" + esp.getOffset() + ":4", kEBP = "register:" + ebp.getOffset() + ":4";
    int nf = 0, nrow = 0, nbad = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      String fn = f.getName();
      if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
      nf++;
      List<String> issues = new ArrayList<>();
      Set<String> rets = new TreeSet<>();
      // static facts of the body: EBP set from ESP (COPY EBP <- ESP), ESP lowered by a constant
      // in an instruction that stores nothing (SUB ESP,imm as opposed to PUSH)
      Set<String> facts = new TreeSet<>();
      for (Instruction bi : L.getInstructions(f.getBody(), true)) {
        boolean store = false, subc = false;
        for (PcodeOp op : bi.getPcode(false)) {
          if (op.getOpcode() == PcodeOp.STORE) store = true;
          Varnode o = op.getOutput();
          if (o == null || !o.isRegister()) continue;
          if (op.getOpcode() == PcodeOp.COPY && o.getOffset() == ebp.getOffset() && o.getSize() == 4 &&
              op.getInput(0).isRegister() && op.getInput(0).getOffset() == esp.getOffset()) facts.add("ebp-frame");
          if (op.getOpcode() == PcodeOp.INT_SUB && o.getOffset() == esp.getOffset() && op.getInput(1).isConstant()) subc = true;
        }
        if (subc && !store) facts.add("esp-lowered-without-store");
      }
      Map<Address, Map<String, Val>> in = new HashMap<>();
      Deque<Address> wl = new ArrayDeque<>();
      Map<String, Val> s0 = new HashMap<>();
      s0.put(kESP, new Val(true, 0));
      in.put(f.getEntryPoint(), s0); wl.add(f.getEntryPoint());
      while (!wl.isEmpty()) {
        Address a = wl.poll();
        Instruction ins = L.getInstructionAt(a);
        if (ins == null) { issues.add("no instruction at " + a); continue; }
        Map<String, Val> st = new HashMap<>(in.get(a));
        FlowType ft = rawFlow(ins);
        List<Address> succ = new ArrayList<>();
        Val espBefore = st.get(kESP);
        exec(ins, st);
        if (ft.isCall()) {
          Address[] fl = ins.getFlows();
          // what the instruction's own p-code pushed (4 = return address of CALL; 0 = INT n,
          // whose IRET restores ESP); the callee then pops that plus its RET n
          Val espAfter = st.get(kESP);
          Long pushed = (espBefore != null && espAfter != null && espBefore.rel && espAfter.rel)
            ? espBefore.v - espAfter.v : null;
          Object p = (fl.length == 1) ? purge(fl[0]) : (pushed != null && pushed == 0 ? Long.valueOf(0) : "indirect call");
          if (fl.length == 0 && pushed != null && pushed == 0) issues.add("software interrupt (no return address pushed) at " + a);
          if (p instanceof Long && (Long) p != 0 && fl.length == 1) {
            Function cf = getFunctionAt(fl[0]);
            facts.add("callee " + (cf == null ? fl[0].toString() : cf.getName()) + " RET " + p);
          }
          if (p instanceof Long) {
            Val keepEbp = st.get(kEBP);
            st.keySet().removeIf(k -> k.startsWith("register:"));
            if (espAfter != null && pushed != null) st.put(kESP, new Val(espAfter.rel, espAfter.v + pushed + (Long) p));
            if (keepEbp != null) st.put(kEBP, keepEbp);
            succ.add(ins.getDefaultFallThrough());
          } else if (fl.length == 0) {
            // indirect call: assumed purge 0 (every fixup-referenced code location whose RETs
            // resolve returns with plain RET); everything derived from it carries the taint
            issues.add("indirect call at " + a + " assumed purge 0");
            Val keepEbp = st.get(kEBP);
            st.keySet().removeIf(k -> k.startsWith("register:"));
            if (espAfter != null && pushed != null) st.put(kESP, new Val(espAfter.rel, espAfter.v + pushed));
            if (keepEbp != null) st.put(kEBP, keepEbp);
            st.put(TAINT, new Val(false, 1));
            succ.add(ins.getDefaultFallThrough());
          } else if (p.equals("no RET")) {
            issues.add("call to callee without reachable RET at " + a + " -> " + fl[0]);
          } else {
            issues.add("callee purge unknown at " + a + ": " + p);
            Val keepEbp = st.get(kEBP);
            st.keySet().removeIf(k -> k.startsWith("register:"));
            if (keepEbp != null) st.put(kEBP, keepEbp);
            succ.add(ins.getDefaultFallThrough());
          }
        } else if (ft.isTerminal()) {
          Val e = in.get(a).get(kESP);
          rets.add(a + "=" + fmt(e));
          if (e == null) issues.add("ESP unknown at RET " + a);
        } else if (ft.isJump()) {
          Address[] fl = ins.getFlows();
          if (ft.isComputed() && fl.length == 0) issues.add("unresolved indirect jump at " + a);
          for (Address t : fl) succ.add(t);
          if (ft.isConditional()) succ.add(ins.getDefaultFallThrough());
        } else {
          succ.add(ins.getDefaultFallThrough());
        }
        for (Address t : succ) {
          if (t == null) continue;
          if (f.getBody().contains(a) && !f.getBody().contains(t)) {
            Function th = getFunctionContaining(t);
            String row = fn + "\t" + a + "\t" + t + "\t" + (th == null ? "-" : th.getName()) + "\t" +
              (th != null && th.getEntryPoint().equals(t) ? 1 : 0) + "\t" + fmt(st.get(kESP)) + "\t" + ins;
            if (exitSeen.add(row)) wx.println(row);
          }
          Map<String, Val> old = in.get(t);
          if (old == null) { in.put(t, new HashMap<>(st)); wl.add(t); continue; }
          // merge: ESP / EBP must agree; other registers keep only equal values
          Val oe = old.get(kESP), ne = st.get(kESP);
          String se = fmt(oe), sn = fmt(ne);
          if (!se.equals(sn)) { issues.add("ESP conflict at " + t + ": " + se + " vs " + sn + " (from " + a + ")"); continue; }
          boolean changed = false;
          Iterator<Map.Entry<String, Val>> it = old.entrySet().iterator();
          while (it.hasNext()) {
            Map.Entry<String, Val> e = it.next();
            if (e.getKey().equals(TAINT)) continue;
            Val nv = st.get(e.getKey());
            if (nv == null || nv.rel != e.getValue().rel || nv.v != e.getValue().v) { it.remove(); changed = true; }
          }
          if (st.containsKey(TAINT) && !old.containsKey(TAINT)) { old.put(TAINT, st.get(TAINT)); changed = true; }
          if (changed) wl.add(t);
        }
      }
      // stack operands reached by this walk
      List<Address> addrs = new ArrayList<>(in.keySet());
      Collections.sort(addrs);
      for (Address a : addrs) {
        TreeSet<Integer> opi = sops.get(a);
        if (opi == null) continue;
        Instruction ins = L.getInstructionAt(a);
        Function host = getFunctionContaining(a);
        Map<String, Val> st = in.get(a);
        for (int i : opi) {
          PcodeOp[] opc = ins.getPcode(i);
          Val v; String note = "";
          if (opc == null || opc.length == 0) {
            Object[] ob = ins.getOpObjects(i);
            Register r = (Register) ob[0];
            v = st.get("register:" + r.getOffset() + ":" + r.getMinimumByteSize());
          } else {
            Map<String, Val> t = new HashMap<>(st);
            for (PcodeOp op : opc) setOut(t, op.getOutput(), eval(op, t));
            v = get(t, opc[opc.length - 1].getOutput());
            if (v == null) {
              // index register(s): evaluate again with every unknown register taken as 0
              Map<String, Val> z = new HashMap<>(st);
              for (PcodeOp op : opc)
                for (Varnode x : op.getInputs())
                  if (x.isRegister() && get(z, x) == null) z.put(key(x), new Val(false, 0));
              for (PcodeOp op : opc) setOut(z, op.getOutput(), eval(op, z));
              Val vz = get(z, opc[opc.length - 1].getOutput());
              if (vz != null && vz.rel) { v = vz; note = "idx"; }
            }
          }
          if (st.containsKey(TAINT)) note = note.isEmpty() ? "ind0" : note + ",ind0";
          w.println(fn + "\t" + (host == null ? "-" : host.getName()) + "\t" + a + "\t" + i + "\t" +
            fmt(st.get(kESP)) + "\t" + fmt(st.get(kEBP)) + "\t" + (v != null && v.rel ? String.valueOf(v.v) : "?") +
            "\t" + note + "\t" + ins);
          nrow++;
        }
      }
      for (String r : rets) if (!r.endsWith("=0")) issues.add("ESP at RET not 0: " + r);
      if (!issues.isEmpty()) nbad++;
      wf.println(fn + "\t" + f.getEntryPoint() + "\t" + (issues.isEmpty() ? "ok" : "issues") + "\t" +
        String.join(",", rets) + "\t" + String.join(" | ", issues) + "\t" + String.join(" | ", facts));
    }
    w.close(); wf.close(); wx.close();
    println("funcs=" + nf + " rows=" + nrow + " funcs_with_issues=" + nbad);
  }
}
