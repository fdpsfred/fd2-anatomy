// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 2:
// can a strictly defined, instruction-level rule record the ADDRESS SOURCE of every non-stack
// memory access as a fact?  The rule only records where the address comes from; the type of
// the global, the field layout and the meaning of the access stay with the judge.
//
// Per game function (fd2_* + main) an abstract interpretation over the instruction-level
// control flow (raw p-code, no decompiler) tracks every general register as a linear form
//     sum(coef * term) + c
// terms:  G:<addr>  the 4-byte value read directly from static address <addr>
//         A:<addr>  an LE-fixup constant (static address) used as a value
//         O:<ins>:<reg>  an opaque value defined at <ins> (anything not modelled; an index)
//         J:<ins>   induction term created where two paths join with constants differing
//                   (coef = gcd of the differences, c reduced into [0, coef))
//         STK       a value derived from ESP
// Modelled instructions (the fixed patterns): MOV LEA ADD SUB INC DEC SHL IMUL XOR, evaluated
// through their p-code ops COPY INT_ADD INT_SUB INT_MULT(by constant) INT_LEFT(by constant)
// INT_ZEXT/INT_SEXT(4->8) SUBPIECE(8->4, offset 0) INT_XOR(same input -> 0); a direct 4-byte
// static read is a G term.  Every other op output, every other mnemonic's register write,
// partial-register write, register-pointer LOAD and POP gives a fresh O term.  A CALL makes
// every general register a fresh O term (source broken across calls).  Joins: identical forms
// stay; forms differing only in c add/merge a J term; anything else is TOP.  A block entered
// from outside the function body (shared tails, data refs) gets TOP for every register.
//
// Output workspace/src_ghidra_refine/addrsrc/addr_src.tsv, one row per access:
//   kind  LOAD/STORE (register pointer, one row per p-code op), ABSR/ABSW (direct operand),
//         DISP (LEA result)
//   func instr mnem size form item text
// Script arg keep=ESI,EDI,EBP (measurement only): those registers survive a CALL; output
// addr_src_keep.tsv.
// form = the linear form of the pointer (TOP / UNREACHED), item = static data item facts for
// the direct address, the G address, or the A constant: name@start+off/len, or label-before.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.mem.*;
import java.util.*;
import java.io.*;

public class ProtoAddrSource extends GhidraScript {
  static final String[] GP = {"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"};
  static final Set<String> WL = new HashSet<>(Arrays.asList("MOV", "LEA", "ADD", "SUB", "INC", "DEC", "SHL", "IMUL", "XOR"));

  // ---- linear form ----
  static final class V {
    final TreeMap<String, Long> t; final long c; final boolean top;
    V(TreeMap<String, Long> t, long c, boolean top) { this.t = t; this.c = c; this.top = top; }
    static final V TOP = new V(new TreeMap<>(), 0, true);
    static V cst(long c) { return new V(new TreeMap<>(), c, false); }
    static V term(String id) { TreeMap<String, Long> m = new TreeMap<>(); m.put(id, 1L); return new V(m, 0, false); }
    boolean isConst() { return !top && t.isEmpty(); }
    public boolean equals(Object o) { if (!(o instanceof V)) return false; V v = (V) o;
      return top == v.top && (top || (c == v.c && t.equals(v.t))); }
    public int hashCode() { return top ? 1 : t.hashCode() * 31 + Long.hashCode(c); }
    public String toString() {
      if (top) return "TOP";
      StringBuilder s = new StringBuilder();
      for (Map.Entry<String, Long> e : t.entrySet()) { s.append(e.getValue() == 1 ? "" : e.getValue() + "*").append(e.getKey()).append(" + "); }
      s.append(c < 0 ? "-0x" + Long.toHexString(-c) : "0x" + Long.toHexString(c));
      return s.toString();
    }
  }
  static long gcd(long a, long b) { a = Math.abs(a); b = Math.abs(b); while (b != 0) { long r = a % b; a = b; b = r; } return a; }
  static V add(V a, V b) {
    if (a.top || b.top) return V.TOP;
    TreeMap<String, Long> m = new TreeMap<>(a.t);
    for (Map.Entry<String, Long> e : b.t.entrySet()) { long k = m.getOrDefault(e.getKey(), 0L) + e.getValue(); if (k == 0) m.remove(e.getKey()); else m.put(e.getKey(), k); }
    return new V(m, a.c + b.c, false);
  }
  static V mul(V a, long k) {
    if (a.top) return V.TOP;
    TreeMap<String, Long> m = new TreeMap<>();
    if (k != 0) for (Map.Entry<String, Long> e : a.t.entrySet()) m.put(e.getKey(), e.getValue() * k);
    return new V(m, a.c * k, false);
  }
  static V join(V a, V b, String jid) {
    if (a == null) return b; if (b == null) return a;
    if (a.top || b.top) return V.TOP;
    if (a.equals(b)) return a;
    TreeMap<String, Long> ta = new TreeMap<>(a.t), tb = new TreeMap<>(b.t);
    long ja = ta.containsKey(jid) ? ta.remove(jid) : 0, jb = tb.containsKey(jid) ? tb.remove(jid) : 0;
    if (!ta.equals(tb)) return V.TOP;
    long g = gcd(gcd(ja, jb), a.c - b.c);
    if (g == 0) return V.TOP;
    long c = Math.floorMod(a.c, g);
    if (Math.floorMod(b.c, g) != c) return V.TOP;
    ta.put(jid, g);
    return new V(ta, c, false);
  }

  TreeMap<String, Integer> unmodeled = new TreeMap<>();
  // measurement-only variant: registers a CALL does NOT break (script arg "keep=ESI,EDI,EBP");
  // default empty = the strict rule. Output then goes to addr_src_keep.tsv.
  Set<String> keep = new HashSet<>();
  Language lang; Listing L; Memory mem; RelocationTable rt; SymbolTable st;
  String gpOf(Varnode v) {
    if (!v.isRegister()) return null;
    Register r = lang.getRegister(v.getAddress(), v.getSize());
    if (r == null) return null;
    Register b = r.getBaseRegister();
    String n = b.getName();
    for (String g : GP) if (g.equals(n)) return n;
    return n.equals("ESP") ? "ESP" : null;
  }
  boolean full(Varnode v) { Register r = lang.getRegister(v.getAddress(), v.getSize()); return r != null && r.getBaseRegister().equals(r) && v.getSize() == 4; }

  Set<Long> fixupValues(Instruction ins) throws Exception {
    Set<Long> s = new HashSet<>();
    Iterator<Relocation> it = rt.getRelocations(new AddressSet(ins.getMinAddress(), ins.getMaxAddress()));
    while (it.hasNext()) { Relocation r = it.next(); s.add(mem.getInt(r.getAddress()) & 0xffffffffL); }
    return s;
  }

  // evaluate one instruction: returns out-state; records pointer forms into acc (op index -> form)
  Map<String, V> step(Instruction ins, Map<String, V> in, List<Object[]> acc) throws Exception {
    Map<String, V> st2 = new HashMap<>(in);
    Map<Varnode, V> tmp = new HashMap<>();
    Set<Long> fx = fixupValues(ins);
    String mn = ins.getMnemonicString();
    boolean wl = WL.contains(mn);
    String ia = ins.getAddress().toString();
    PcodeOp[] ops = ins.getPcode();
    for (int i = 0; i < ops.length; i++) {
      PcodeOp op = ops[i];
      int oc = op.getOpcode();
      V[] x = new V[op.getNumInputs()];
      for (int k = 0; k < x.length; k++) x[k] = val(op.getInput(k), in, tmp, fx, ia);
      if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) acc.add(new Object[]{oc == PcodeOp.LOAD ? "LOAD" : "STORE", x[1], op});
      Varnode o = op.getOutput();
      if (o == null) continue;
      V r;
      switch (oc) {
        case PcodeOp.COPY: r = x[0]; break;
        case PcodeOp.INT_ADD: r = add(x[0], x[1]); break;
        case PcodeOp.INT_SUB:
          r = add(x[0], mul(x[1], -1)); break;
        case PcodeOp.INT_MULT:
          r = x[1].isConst() ? mul(x[0], x[1].c) : x[0].isConst() ? mul(x[1], x[0].c) : null; break;
        case PcodeOp.INT_LEFT:
          r = (x[1].isConst() && x[1].c >= 0 && x[1].c < 31) ? mul(x[0], 1L << x[1].c) : null; break;
        case PcodeOp.INT_ZEXT: case PcodeOp.INT_SEXT:
          r = (op.getInput(0).getSize() == 4 && o.getSize() == 8) ? x[0] : null; break;
        case PcodeOp.SUBPIECE:
          r = (op.getInput(0).getSize() == 8 && o.getSize() == 4 && op.getInput(1).getOffset() == 0) ? x[0] : null; break;
        case PcodeOp.INT_XOR:
          r = op.getInput(0).equals(op.getInput(1)) ? V.cst(0) : null; break;
        default: r = null;
      }
      // constant folding of the remaining integer ops (e.g. SHL's count = imm & 0x1f)
      if (r == null && x.length == 2 && x[0].isConst() && x[1].isConst()) {
        long p = x[0].c, q = x[1].c;
        switch (oc) {
          case PcodeOp.INT_AND: r = V.cst(p & q); break;
          case PcodeOp.INT_OR: r = V.cst(p | q); break;
          case PcodeOp.INT_XOR: r = V.cst(p ^ q); break;
          default: break;
        }
      }
      if (r == null && wl && o.getSize() >= 4) unmodeled.merge(mn + " " + op.getMnemonic(), 1, Integer::sum);
      if (r == null) r = V.term("O:" + ia + ":" + i);
      if (o.isUnique()) { tmp.put(o, r); continue; }
      String g = gpOf(o);
      if (g == null || g.equals("ESP")) { tmp.put(o, r); continue; }
      if (!wl || !full(o)) st2.put(g, V.term("O:" + ia + ":" + g));
      else st2.put(g, r);
    }
    if (ins.getFlowType().isCall()) for (String g : GP) if (!keep.contains(g)) st2.put(g, V.term("O:" + ia + ":" + g));
    if (!wl) {  // any register write of a non-modelled instruction is opaque (also catches implicit writes)
      for (PcodeOp op : ops) { Varnode o = op.getOutput(); String g = o == null ? null : gpOf(o);
        if (g != null && !g.equals("ESP")) st2.put(g, V.term("O:" + ia + ":" + g)); }
    }
    return st2;
  }
  V val(Varnode v, Map<String, V> in, Map<Varnode, V> tmp, Set<Long> fx, String ia) {
    if (v.isConstant()) {
      long c = v.getOffset();
      if (v.getSize() == 4 && fx.contains(c)) return V.term(String.format("A:%08x", c));
      if (v.getSize() == 4 && c >= 0x80000000L) c -= 0x100000000L;
      return V.cst(c);
    }
    if (v.isUnique()) { V r = tmp.get(v); return r == null ? V.term("O:" + ia + ":u") : r; }
    if (v.isRegister()) {
      V r = tmp.get(v); if (r != null) return r;
      String g = gpOf(v);
      if (g == null) return V.term("O:" + ia + ":reg");
      if (g.equals("ESP")) return V.term("STK");
      if (!full(v)) return V.term("O:" + ia + ":part");
      V s = in.get(g); return s == null ? V.TOP : s;
    }
    if (v.isAddress() && v.getAddress().isMemoryAddress()) {
      if (v.getSize() == 4) return V.term(String.format("G:%08x", v.getAddress().getOffset()));
      return V.term("O:" + ia + ":mem");
    }
    return V.term("O:" + ia + ":?");
  }

  String item(long a) {
    Address A = toAddr(a);
    Data d = L.getDataContaining(A);
    String exact = "";
    Symbol ex = st.getPrimarySymbol(A);
    if (ex != null) exact = " label=" + ex.getName();
    if (d != null) {
      Symbol s = st.getPrimarySymbol(d.getMinAddress());
      return (s == null ? "unnamed" : s.getName()) + "@" + d.getMinAddress() + "+0x" + Long.toHexString(a - d.getMinAddress().getOffset())
        + "/0x" + Long.toHexString(d.getLength()) + " type=" + d.getDataType().getName() + exact;
    }
    SymbolIterator it = st.getPrimarySymbolIterator(A, false);
    if (it.hasNext()) { Symbol s = it.next();
      return "nodata before=" + s.getName() + "@" + s.getAddress() + "+0x" + Long.toHexString(a - s.getAddress().getOffset()) + exact; }
    return "nodata" + exact;
  }
  String itemsOf(V v) {
    if (v == null || v.top) return "";
    List<String> s = new ArrayList<>();
    for (String k : v.t.keySet()) if (k.startsWith("G:") || k.startsWith("A:")) s.add(k + "=" + item(Long.parseLong(k.substring(2), 16)));
    return String.join(" | ", s);
  }

  public void run() throws Exception {
    lang = currentProgram.getLanguage(); L = currentProgram.getListing(); mem = currentProgram.getMemory();
    rt = currentProgram.getRelocationTable(); st = currentProgram.getSymbolTable();
    File dir = new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/addrsrc");
    dir.mkdirs();
    String sfx = "";
    for (String a : getScriptArgs()) if (a.startsWith("keep=")) { keep.addAll(Arrays.asList(a.substring(5).split(","))); sfx = "_keep"; }
    PrintWriter w = new PrintWriter(new File(dir, "addr_src" + sfx + ".tsv"), "UTF-8");
    w.println("kind\tfunc\tinstr\tmnem\tsize\tform\titem\ttext");
    PrintWriter fw = new PrintWriter(new File(dir, "addr_src" + sfx + "_funcs.tsv"), "UTF-8");
    fw.println("func\tentry\tinstrs\treached\text_entries\titerations");
    ReferenceManager rm = currentProgram.getReferenceManager();
    int nf = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      String fn = f.getName();
      if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
      nf++;
      AddressSetView body = f.getBody();
      List<Instruction> list = new ArrayList<>();
      for (Instruction ins : L.getInstructions(body, true)) list.add(ins);
      // predecessors inside the body; external entry marks
      Map<Address, List<Address>> preds = new HashMap<>();
      Set<Address> ext = new HashSet<>();
      for (Instruction ins : list) {
        FlowType ft = ins.getFlowType();
        List<Address> succ = new ArrayList<>();
        Address fall = ins.getFallThrough();
        if (fall != null) succ.add(fall);
        if (!ft.isCall()) for (Address t : ins.getFlows()) succ.add(t);
        for (Address s : succ) if (body.contains(s)) preds.computeIfAbsent(s, k -> new ArrayList<>()).add(ins.getAddress());
      }
      for (Instruction ins : list) {
        Address a = ins.getAddress();
        if (a.equals(f.getEntryPoint())) continue;
        for (Reference r : rm.getReferencesTo(a)) {
          if (r.getReferenceType().isCall()) continue;  // a call into mid-body would be a function entry; not seen in game code
          if (!body.contains(r.getFromAddress())) ext.add(a);
        }
        Instruction pv = L.getInstructionBefore(a);
        if (pv != null && !body.contains(pv.getAddress()) && a.equals(pv.getFallThrough())) ext.add(a);
      }
      // fixed point
      Map<Address, Map<String, V>> inS = new HashMap<>();
      Map<String, V> entry = new HashMap<>();
      for (String g : GP) entry.put(g, V.term("O:entry:" + g));
      Map<String, V> topS = new HashMap<>();
      for (String g : GP) topS.put(g, V.TOP);
      Map<Address, Instruction> byA = new HashMap<>();
      for (Instruction ins : list) byA.put(ins.getAddress(), ins);
      inS.put(f.getEntryPoint(), entry);
      for (Address a : ext) inS.put(a, new HashMap<>(topS));
      Deque<Address> wq = new ArrayDeque<>(inS.keySet());
      int iters = 0;
      while (!wq.isEmpty()) {
        Address a = wq.poll(); Instruction ins = byA.get(a); if (ins == null) continue;
        iters++;
        if (iters > 2000000) throw new RuntimeException("no fixpoint in " + fn);
        Map<String, V> out = step(ins, inS.get(a), new ArrayList<>());
        List<Address> succ = new ArrayList<>();
        Address fall = ins.getFallThrough();
        if (fall != null) succ.add(fall);
        if (!ins.getFlowType().isCall()) for (Address t : ins.getFlows()) succ.add(t);
        for (Address s : succ) {
          if (!body.contains(s) || !byA.containsKey(s)) continue;
          Map<String, V> cur = inS.get(s);
          Map<String, V> nw = new HashMap<>();
          boolean ch = cur == null;
          for (String g : GP) {
            V j = join(cur == null ? null : cur.get(g), out.get(g), "J:" + s);
            nw.put(g, j);
            if (cur != null && !j.equals(cur.get(g))) ch = true;
          }
          if (ch) { inS.put(s, nw); wq.add(s); }
        }
      }
      int reached = 0;
      for (Instruction ins : list) {
        Map<String, V> in = inS.get(ins.getAddress());
        if (in != null) reached++;
        List<Object[]> acc = new ArrayList<>();
        if (in != null) step(ins, in, acc);
        String head = fn + "\t" + ins.getAddress() + "\t" + ins.getMnemonicString() + "\t";
        // register-pointer LOAD/STORE (stack ones included; the universe decides which are keys)
        if (in == null) {
          for (PcodeOp op : ins.getPcode()) {
            int oc = op.getOpcode();
            if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) w.println((oc == PcodeOp.LOAD ? "LOAD" : "STORE") + "\t" + head + "\tUNREACHED\t\t" + ins);
          }
        } else for (Object[] e : acc) {
          PcodeOp op = (PcodeOp) e[2];
          int sz = op.getOpcode() == PcodeOp.LOAD ? op.getOutput().getSize() : op.getInput(2).getSize();
          V v = (V) e[1];
          w.println(e[0] + "\t" + head + sz + "\t" + v + "\t" + itemsOf(v) + "\t" + ins);
        }
        // direct static operands (same rule as proto_enum_raw.java)
        for (PcodeOp op : ins.getPcode()) {
          int oc = op.getOpcode();
          for (int k = 0; k < op.getNumInputs(); k++) {
            Varnode v = op.getInput(k);
            if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
            if (k == 0 && (oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL)) continue;
            if (v.isAddress() && v.getAddress().isMemoryAddress() && !v.isRegister())
              w.println("ABSR\t" + head + v.getSize() + "\t" + String.format("A:%08x", v.getAddress().getOffset()) + "\t" + item(v.getAddress().getOffset()) + "\t" + ins);
          }
          Varnode o = op.getOutput();
          if (o != null && o.isAddress() && o.getAddress().isMemoryAddress() && !o.isRegister())
            w.println("ABSW\t" + head + o.getSize() + "\t" + String.format("A:%08x", o.getAddress().getOffset()) + "\t" + item(o.getAddress().getOffset()) + "\t" + ins);
        }
        // LEA result
        if (ins.getMnemonicString().equals("LEA")) {
          V r = null;
          if (in != null) {
            Map<String, V> out = step(ins, in, new ArrayList<>());
            String g = gpOf(ins.getPcode()[ins.getPcode().length - 1].getOutput());
            if (g != null && !g.equals("ESP")) r = out.get(g);
            else r = V.TOP;
          }
          w.println("DISP\t" + head + "4\t" + (r == null ? "UNREACHED" : r.toString()) + "\t" + itemsOf(r) + "\t" + ins);
        }
      }
      fw.println(fn + "\t" + f.getEntryPoint() + "\t" + list.size() + "\t" + reached + "\t" + ext.size() + "\t" + iters);
    }
    w.close(); fw.close();
    println("funcs=" + nf);
    println("unmodeled ops in modelled mnemonics (output >= 4 bytes, counted over all fixpoint steps): " + unmodeled);
  }
}
