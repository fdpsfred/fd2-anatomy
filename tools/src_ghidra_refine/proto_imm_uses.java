// PROTOTYPE (throwaway) -- ticket "立即數全集歸類試做".
// For every immediate operand in game functions (fd2_* + main; same universe as proto_enum_raw.java IMM rows):
//   fixup : the operand bytes are covered by an LE fixup (Ghidra relocation) -> the value is an address
//   mech  : mechanically excluded kinds (stack adjust, __CHK frame size, shift count, RET pop, INT number, port)
//   use   : where the value goes -- op family + subject, found through high p-code at the instruction,
//           a raw scan PUSH -> CALL (stack argument slot), or a raw register scan MOV reg,imm -> first reader
// Also dumps value-flow edges between subjects (store / call argument / return / compare / copy to global)
// so that subjects can be merged into value domains offline.
// Run via mcp__ghidra__run_script_inline. Output: workspace/src_ghidra_refine/imm/imm_uses.tsv, imm/edges.tsv
//
// Subject strings
//   m:g:<global>[+off]          memory at a global
//   m:f:<struct>.<field>[+d]    memory reached through a pointer typed pointer-to-struct
//   m:b:<root>+<off>            memory at <root> + constant, untyped
//   param:<func>#<slot>         function parameter     ret:<func>   return value of a function
//   local:<func>:<name>         local variable without a traceable source
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.data.*;
import ghidra.program.model.address.*;
import ghidra.program.model.reloc.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.scalar.Scalar;
import java.util.*;
import java.io.*;

public class ProtoImmUses extends GhidraScript {
  Listing L;
  String fnName;
  HighFunction hf;

  static String hx(long v) { return "0x" + Long.toHexString(v); }

  String globalName(long off) {
    Address a = toAddr(off);
    Symbol s = getSymbolAt(a);
    if (s != null && !s.getName().startsWith("DAT_")) return s.getName();
    Data d = L.getDataContaining(a);
    if (d != null) {
      Symbol b = getSymbolAt(d.getMinAddress());
      String bn = b != null ? b.getName() : hx(d.getMinAddress().getOffset());
      long delta = off - d.getMinAddress().getOffset();
      return delta == 0 ? bn : bn + "+" + hx(delta);
    }
    return s != null ? s.getName() : hx(off);
  }

  DataType ptrTarget(Varnode v) {
    HighVariable h = v.getHigh();
    if (h == null) return null;
    DataType dt = h.getDataType();
    while (dt instanceof TypeDef) dt = ((TypeDef) dt).getBaseDataType();
    if (!(dt instanceof Pointer)) return null;
    DataType t = ((Pointer) dt).getDataType();
    while (t instanceof TypeDef) t = ((TypeDef) t).getBaseDataType();
    return t;
  }

  String fieldName(Structure st, long off) {
    DataTypeComponent c = st.getComponentContaining((int) off);
    if (c == null) return st.getName() + ".+" + hx(off);
    String n = c.getFieldName() != null ? c.getFieldName() : "field_" + hx(c.getOffset());
    long d = off - c.getOffset();
    return st.getName() + "." + n + (d != 0 ? "+" + hx(d) : "");
  }

  Varnode strip(Varnode v) {
    for (int i = 0; i < 10 && v != null; i++) {
      PcodeOp d = v.getDef();
      if (d == null) break;
      int oc = d.getOpcode();
      if (oc == PcodeOp.CAST || oc == PcodeOp.COPY) v = d.getInput(0); else break;
    }
    return v;
  }

  // describe a pointer value as a memory subject (without the "m:" prefix)
  String addr(Varnode p, int depth) {
    if (p == null || depth > 20) return "b:?";
    p = strip(p);
    if (p.isConstant()) return "g:" + globalName(p.getOffset());
    PcodeOp d = p.getDef();
    if (d != null && d.getOpcode() == PcodeOp.PTRSUB) {
      Varnode base = d.getInput(0), c = d.getInput(1);
      if (base.isConstant() && base.getOffset() == 0 && c.isConstant()) return "g:" + globalName(c.getOffset());
      if (base.getAddress().getAddressSpace().getType() == AddressSpace.TYPE_STACK ||
          (base.isRegister() && "ESP".equals(regName(base)))) return "stack";
      DataType t = ptrTarget(base);
      if (t instanceof Structure && c.isConstant()) return "f:" + fieldName((Structure) t, c.getOffset());
      return "b:" + src(base, depth + 1, new HashSet<>()) + "+" + (c.isConstant() ? hx(c.getOffset()) : "?");
    }
    if (d != null && d.getOpcode() == PcodeOp.PTRADD) {
      DataType t = ptrTarget(d.getInput(0));
      if (t instanceof Structure) return "f:" + ((Structure) t).getName() + "[]";
      return addr(d.getInput(0), depth + 1) + "[]";
    }
    if (d != null && d.getOpcode() == PcodeOp.INT_ADD) {
      Varnode a = d.getInput(0), b = d.getInput(1);
      if (b.isConstant()) return "b:" + src(a, depth + 1, new HashSet<>()) + "+" + hx(b.getOffset());
      if (a.isConstant()) return "b:" + src(b, depth + 1, new HashSet<>()) + "+" + hx(a.getOffset());
      return "b:" + src(a, depth + 1, new HashSet<>()) + "+?";
    }
    DataType t = ptrTarget(p);
    if (t instanceof Structure) return "f:" + fieldName((Structure) t, 0);
    return "b:" + src(p, depth + 1, new HashSet<>()) + "+0x0";
  }

  String regName(Varnode v) {
    Register r = currentProgram.getLanguage().getRegister(v.getAddress(), v.getSize());
    return r == null ? "" : r.getName();
  }

  // the source of a value: where it was read from
  String src(Varnode v, int depth, Set<Varnode> seen) {
    if (v == null || depth > 30) return "?";
    if (v.isConstant()) return "const";
    if (!seen.add(v)) return "?";
    if (v.isAddress() && v.getAddress().isMemoryAddress() && !v.getAddress().isStackAddress())
      return "m:g:" + globalName(v.getOffset());
    HighVariable h = v.getHigh();
    PcodeOp d = v.getDef();
    if (d == null) {
      if (h instanceof HighParam) return "param:" + fnName + "#" + ((HighParam) h).getSlot();
      if (h instanceof HighGlobal) return "m:g:" + globalName(h.getRepresentative().getOffset());
      return "local:" + fnName + ":" + (h != null ? h.getName() : "?");
    }
    switch (d.getOpcode()) {
      case PcodeOp.COPY: case PcodeOp.CAST: case PcodeOp.INT_ZEXT: case PcodeOp.INT_SEXT:
      case PcodeOp.SUBPIECE: case PcodeOp.INT_2COMP: case PcodeOp.INT_NEGATE: case PcodeOp.INDIRECT:
        return src(d.getInput(0), depth + 1, seen);
      case PcodeOp.INT_AND: case PcodeOp.INT_OR: case PcodeOp.INT_XOR: case PcodeOp.INT_ADD:
      case PcodeOp.INT_SUB: case PcodeOp.INT_RIGHT: case PcodeOp.INT_SRIGHT: case PcodeOp.INT_LEFT:
      case PcodeOp.INT_MULT: case PcodeOp.INT_DIV: case PcodeOp.INT_SDIV: {
        Varnode a = d.getInput(0), b = d.getInput(1);
        if (b.isConstant()) return src(a, depth + 1, seen);
        if (a.isConstant()) return src(b, depth + 1, seen);
        return "expr:" + d.getMnemonic();
      }
      case PcodeOp.LOAD: return "m:" + addr(d.getInput(1), depth + 1);
      case PcodeOp.CALL: {
        Function c = getFunctionAt(d.getInput(0).getAddress());
        return "ret:" + (c != null ? c.getName() : hx(d.getInput(0).getOffset()));
      }
      case PcodeOp.CALLIND: return "ret:?ind";
      case PcodeOp.MULTIEQUAL: {
        TreeSet<String> s = new TreeSet<>();
        for (Varnode in : d.getInputs()) {
          String r = src(in, depth + 1, seen);
          if (!r.equals("const") && !r.equals("?")) s.add(r);
        }
        if (s.isEmpty()) return "local:" + fnName + ":" + (h != null ? h.getName() : "?");
        return String.join("|", s);
      }
      case PcodeOp.PTRSUB: case PcodeOp.PTRADD: return "ptr:" + addr(v, depth + 1);
      case PcodeOp.PIECE: {
        String lo = src(d.getInput(1), depth + 1, seen);
        if (!lo.equals("const") && !lo.startsWith("expr:") && !lo.equals("?")) return lo;
        return src(d.getInput(0), depth + 1, seen);
      }
      default: return "expr:" + d.getMnemonic();
    }
  }

  static boolean isCmp(int oc) {
    return oc == PcodeOp.INT_EQUAL || oc == PcodeOp.INT_NOTEQUAL || oc == PcodeOp.INT_LESS ||
      oc == PcodeOp.INT_SLESS || oc == PcodeOp.INT_LESSEQUAL || oc == PcodeOp.INT_SLESSEQUAL;
  }

  static boolean match(Varnode c, long v) {
    int sz = Math.min(c.getSize(), 8);
    long m = sz >= 8 ? -1L : (1L << (8 * sz)) - 1;
    return (c.getOffset() & m) == (v & m);
  }

  // classify the use of a constant that is input k of op; returns {op, subject}
  String[] useOf(PcodeOp op, int k, int depth) {
    int oc = op.getOpcode();
    if (oc == PcodeOp.STORE) return new String[]{"store", "m:" + addr(op.getInput(1), 0)};
    // when the constant reached op through a followed variable, the other side may itself be a constant
    // (loop counter compared with its bound): then the subject is the followed variable
    if (isCmp(oc)) {
      Varnode other = op.getInput(1 - k);
      return new String[]{"cmp", src(other.isConstant() ? op.getInput(k) : other, 0, new HashSet<>())};
    }
    String fam = null;
    switch (oc) {
      case PcodeOp.INT_AND: fam = "and"; break;
      case PcodeOp.INT_OR: fam = "or"; break;
      case PcodeOp.INT_XOR: fam = "xor"; break;
      case PcodeOp.INT_ADD: fam = "add"; break;
      case PcodeOp.INT_SUB: fam = "sub"; break;
      case PcodeOp.INT_MULT: fam = "mul"; break;
      case PcodeOp.INT_DIV: case PcodeOp.INT_SDIV: case PcodeOp.INT_REM: case PcodeOp.INT_SREM: fam = "div"; break;
      case PcodeOp.INT_LEFT: case PcodeOp.INT_RIGHT: case PcodeOp.INT_SRIGHT: fam = "shift"; break;
      case PcodeOp.PTRSUB: case PcodeOp.PTRADD: fam = "ptr"; break;
    }
    if (fam != null && op.getNumInputs() >= 2) {
      Varnode other = op.getInput(k == 0 ? 1 : 0);
      return new String[]{fam, src(other.isConstant() ? op.getInput(k) : other, 0, new HashSet<>())};
    }
    if (oc == PcodeOp.CALL) {
      Function c = getFunctionAt(op.getInput(0).getAddress());
      return new String[]{"arg", "param:" + (c != null ? c.getName() : hx(op.getInput(0).getOffset())) + "#" + (k - 1)};
    }
    if (oc == PcodeOp.CALLIND) return new String[]{"arg", "param:?ind#" + (k - 1)};
    if (oc == PcodeOp.RETURN) return new String[]{"ret", "ret:" + fnName};
    Varnode o = op.getOutput();
    if (oc == PcodeOp.COPY && o != null && o.isAddress() && o.getAddress().isMemoryAddress() && !o.getAddress().isStackAddress())
      return new String[]{"store", "m:g:" + globalName(o.getOffset())};
    if ((oc == PcodeOp.COPY || oc == PcodeOp.MULTIEQUAL || oc == PcodeOp.CAST || oc == PcodeOp.INT_ZEXT ||
         oc == PcodeOp.INT_SEXT || oc == PcodeOp.SUBPIECE || oc == PcodeOp.INDIRECT) && o != null && depth < 6) {
      Iterator<PcodeOp> it = o.getDescendants();
      while (it.hasNext()) {
        PcodeOp u = it.next();
        for (int j = 0; j < u.getNumInputs(); j++)
          if (u.getInput(j) == o) {
            String[] r = useOf(u, j, depth + 1);
            if (r != null && !r[0].startsWith("op:")) return r;
          }
      }
      HighVariable h = o.getHigh();
      return new String[]{"local", "local:" + fnName + ":" + (h != null ? h.getName() : "?")};
    }
    return new String[]{"op:" + op.getMnemonic(), ""};
  }

  // high p-code ops at instruction address whose constant input equals v
  String[] classifyAt(Address at, long v) {
    Iterator<PcodeOpAST> it = hf.getPcodeOps(at);
    String[] best = null;
    while (it.hasNext()) {
      PcodeOpAST op = it.next();
      int oc = op.getOpcode();
      for (int k = 0; k < op.getNumInputs(); k++) {
        Varnode in = op.getInput(k);
        if (!in.isConstant() || !match(in, v)) continue;
        if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
        if (oc == PcodeOp.PTRSUB && k == 0) continue;
        if (oc == PcodeOp.PTRADD && k == 2) continue;
        String[] r = useOf(op, k, 0);
        if (best == null || (best[0].startsWith("op:") && !r[0].startsWith("op:"))) best = r;
      }
    }
    return best;
  }

  // the decompiler may attach the op to a following instruction (a loop-head CMP goes to its Jcc)
  String[] classifyNear(Instruction ins, long v) {
    Instruction x = ins;
    for (int i = 0; i < 3 && x != null; i++, x = x.getNext()) {
      String[] c = classifyAt(x.getAddress(), v);
      if (c != null && !c[0].startsWith("op:")) return c;
      if (ins.getMnemonicString().equals("CMP") && (c = classifyCmpNear(x.getAddress(), v)) != null) return c;
    }
    return null;
  }

  // the decompiler rewrites x > c as c < x etc., so a compare constant may be off by one
  String[] classifyCmpNear(Address at, long v) {
    Iterator<PcodeOpAST> it = hf.getPcodeOps(at);
    while (it.hasNext()) {
      PcodeOpAST op = it.next();
      if (!isCmp(op.getOpcode())) continue;
      for (int k = 0; k < 2; k++) {
        Varnode in = op.getInput(k);
        if (in.isConstant() && (match(in, v + 1) || match(in, v - 1))) return useOf(op, k, 0);
      }
    }
    return null;
  }

  // constant folded away: take the subject from a high op of the same family at the instruction,
  // or from the instruction's own memory operand
  String[] fallback(Instruction ins) {
    String mn = ins.getMnemonicString();
    String fam = mn.equals("CMP") ? "cmp" : mn.equals("TEST") ? "and" : (mn.equals("ADD") || mn.equals("SUB")) ? mn.toLowerCase() :
      mn.equals("IMUL") ? "mul" : (mn.equals("AND") || mn.equals("OR") || mn.equals("XOR")) ? mn.toLowerCase() :
      mn.startsWith("MOV") ? "store" : "op:" + mn;
    Iterator<PcodeOpAST> it = hf.getPcodeOps(ins.getAddress());
    while (it.hasNext()) {
      PcodeOpAST op = it.next();
      int oc = op.getOpcode();
      boolean ok = fam.equals("cmp") ? isCmp(oc) :
        fam.equals("and") ? (oc == PcodeOp.INT_AND || isCmp(oc)) :
        (fam.equals("add") || fam.equals("sub")) ? (oc == PcodeOp.INT_ADD || oc == PcodeOp.INT_SUB || oc == PcodeOp.PTRADD || oc == PcodeOp.PTRSUB) :
        fam.equals("mul") ? (oc == PcodeOp.INT_MULT || oc == PcodeOp.PTRADD) :
        fam.equals("store") ? oc == PcodeOp.STORE :
        (oc == PcodeOp.INT_AND || oc == PcodeOp.INT_OR || oc == PcodeOp.INT_XOR);
      if (!ok) continue;
      if (oc == PcodeOp.STORE) return new String[]{"store", "m:" + addr(op.getInput(1), 0)};
      for (Varnode in : op.getInputs())
        if (!in.isConstant()) return new String[]{fam, src(in, 0, new HashSet<>())};
    }
    for (int j = 0; j < ins.getNumOperands(); j++) {
      if (!OperandType.isDynamic(ins.getOperandType(j)) && !OperandType.isAddress(ins.getOperandType(j))) continue;
      String rep = ins.getDefaultOperandRepresentation(j);
      if (rep.contains("ESP") || rep.contains("EBP")) return new String[]{fam, "stack:" + fnName};
      for (Object o : ins.getOpObjects(j))
        if (o instanceof Address) return new String[]{fam, "m:g:" + globalName(((Address) o).getOffset())};
        else if (o instanceof Scalar && !(ins.getOpObjects(j).length > 1)) return new String[]{fam, "m:g:" + globalName(((Scalar) o).getUnsignedValue())};
    }
    return null;
  }

  Instruction next(Instruction u) {
    Address ft = u.getFallThrough();
    if (ft != null) return L.getInstructionAt(ft);
    FlowType f = u.getFlowType();
    if (f.isJump() && f.isUnConditional()) {
      Address[] fl = u.getFlows();
      if (fl.length == 1) return L.getInstructionAt(fl[0]);
    }
    return null;
  }

  // a call input merged from several paths (MULTIEQUAL / casts) that carries the constant on one of them
  boolean phiHas(Varnode x, long v, int depth) {
    if (x == null || depth > 8) return false;
    if (x.isConstant()) return match(x, v);
    PcodeOp d = x.getDef();
    if (d == null) return false;
    int oc = d.getOpcode();
    if (oc == PcodeOp.MULTIEQUAL || oc == PcodeOp.COPY || oc == PcodeOp.CAST || oc == PcodeOp.INT_ZEXT || oc == PcodeOp.INT_SEXT || oc == PcodeOp.INDIRECT) {
      for (Varnode in : d.getInputs()) if (phiHas(in, v, depth + 1)) return true;
    }
    return false;
  }

  int regParamCount(Function c) {
    int n = 0;
    for (Parameter p : c.getParameters()) if (p.isRegisterVariable()) n++;
    return n;
  }

  // PUSH at u: simulate the dwords pushed above it until a CALL consumes it;
  // slot = dwords above it (+ register params of a watcall callee)
  String[] pushUse(Instruction u, long v) {
    int depth = 0;
    Instruction x = next(u);
    for (int i = 0; i < 120 && x != null; i++, x = next(x)) {
      String m = x.getMnemonicString();
      String txt = x.toString();
      if (m.equals("PUSH")) depth++;
      else if (m.equals("POP")) { if (--depth < 0) return new String[]{"push?", "popped", ""}; }
      else if ((m.equals("ADD") || m.equals("SUB")) && x.getDefaultOperandRepresentation(0).equals("ESP") && x.getScalar(1) != null) {
        long k = x.getScalar(1).getUnsignedValue() / 4;
        depth += m.equals("SUB") ? k : -k;
        if (depth < 0) return new String[]{"push?", "popped_by_add", ""};
      }
      else if (txt.contains("ESP") && !txt.contains("[ESP")) return new String[]{"push?", "esp_change:" + txt, ""};
      else if (x.getFlowType().isCall()) {
        Address[] fl = x.getFlows();
        Function c = fl.length == 1 ? getFunctionAt(fl[0]) : null;
        if (c == null) return new String[]{"arg", "param:?ind#" + depth, "push"};
        int nstack = c.getParameterCount() - regParamCount(c);
        if (!c.hasVarArgs() && depth >= nstack) {
          // not ours: the callee takes only the dwords above us; callee-purged args leave now, cdecl ones at ADD ESP
          depth -= c.getStackPurgeSize() > 0 ? c.getStackPurgeSize() / 4 : 0;
          continue;
        }
        int slot = depth + regParamCount(c);
        // cross-check with the decompiler's CALL inputs
        String chk = "push_nohigh";
        Iterator<PcodeOpAST> it = hf.getPcodeOps(x.getAddress());
        while (it.hasNext()) {
          PcodeOpAST op = it.next();
          if (op.getOpcode() != PcodeOp.CALL) continue;
          if (slot + 1 < op.getNumInputs()) {
            Varnode in = op.getInput(slot + 1);
            chk = in.isConstant() && match(in, v) ? "push_ok" : phiHas(in, v, 0) ? "push_phi" : "push_mismatch";
          } else chk = "push_noslot";
        }
        return new String[]{"arg", "param:" + c.getName() + "#" + slot, chk};
      }
    }
    return new String[]{"push?", "nocall", ""};
  }

  static Set<String> CALLER_SAVED = new HashSet<>(Arrays.asList("EAX", "ECX", "EDX"));

  Register base(Register r) { return r.getBaseRegister(); }

  boolean reads(Instruction u, Set<Register> t) {
    for (Object o : u.getInputObjects()) if (o instanceof Register && t.contains(base((Register) o))) return true;
    return false;
  }
  boolean writes(Instruction u, Register r) {
    for (Object o : u.getResultObjects()) if (o instanceof Register && base((Register) o).equals(r)) return true;
    return false;
  }

  // MOV reg,imm: follow the register forward to its first reader
  String[] regUse(Instruction ins, Register r0, long v) {
    Set<Register> t = new HashSet<>();
    t.add(base(r0));
    Instruction u = next(ins);
    for (int i = 0; i < 80 && u != null; i++, u = next(u)) {
      String m = u.getMnemonicString();
      FlowType ft = u.getFlowType();
      if (ft.isCall()) {
        Address[] fl = u.getFlows();
        Function c = fl.length == 1 ? getFunctionAt(fl[0]) : null;
        if (c != null) {
          Parameter[] ps = c.getParameters();
          for (int k = 0; k < ps.length; k++)
            if (ps[k].isRegisterVariable() && t.contains(base(ps[k].getRegister())))
              return new String[]{"arg", "param:" + c.getName() + "#" + k, "reg"};
        }
        t.removeIf(r -> CALLER_SAVED.contains(r.getName()));
        if (t.isEmpty()) return new String[]{"dead", "at_call:" + (c != null ? c.getName() : "?ind"), "reg"};
        continue;
      }
      if (ft.isTerminal()) {
        for (Register r : t) if (r.getName().equals("EAX")) return new String[]{"ret", "ret:" + fnName, "reg"};
        return new String[]{"dead", "at_ret", "reg"};
      }
      if (reads(u, t)) {
        if (m.equals("PUSH")) { String[] p = pushUse(u, v); return new String[]{p[0], p[1], "reg+" + p[2]}; }
        // the value is used as (the base of) a memory address: an absolute address without a fixup
        for (int j = 0; j < u.getNumOperands(); j++)
          if (OperandType.isDynamic(u.getOperandType(j)))
            for (Object o : u.getOpObjects(j))
              if (o instanceof Register && t.contains(base((Register) o))) return new String[]{"memaddr", "abs:" + hx(v), "reg"};
        Object[] res = u.getResultObjects();
        if (m.equals("MOV") && u.getNumOperands() == 2 && u.getOperandType(0) == OperandType.REGISTER &&
            u.getOperandType(1) == OperandType.REGISTER) {
          t.add(base(u.getRegister(0)));
          continue;
        }
        String[] c = classifyAt(u.getAddress(), v);
        if (c != null) return new String[]{c[0], c[1], "reg"};
        if ((c = classifyNear(u, v)) != null) return new String[]{c[0], c[1], "reg_near"};
        if ((c = fallback(u)) != null) return new String[]{c[0], c[1], "reg_fallback"};
        return new String[]{"unmatched", "reg_at:" + m, "reg"};
      }
      for (Register r : new ArrayList<>(t)) if (writes(u, r)) t.remove(r);
      if (t.isEmpty()) return new String[]{"dead", "overwritten", "reg"};
    }
    return new String[]{"dead", "scan_end", "reg"};
  }

  static final Set<String> SHIFTS = new HashSet<>(Arrays.asList("SHL", "SHR", "SAR", "SAL", "ROL", "ROR", "RCL", "RCR", "SHLD", "SHRD"));

  public void run() throws Exception {
    L = currentProgram.getListing();
    RelocationTable rt = currentProgram.getRelocationTable();
    String dir = "C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/imm/";
    new File(dir).mkdirs();
    Function chk = null;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) if (f.getName().equals("__CHK")) chk = f;
    if (chk == null) { println("__CHK not found"); return; }
    DecompInterface di = new DecompInterface();
    di.openProgram(currentProgram);
    PrintWriter w = new PrintWriter(new File(dir + "imm_uses.tsv"), "UTF-8");
    w.println("key\tfunc\tinstr\tmnem\tvalue\tsize\tfixup\tmech\top\tsubject\thow\ttext");
    PrintWriter we = new PrintWriter(new File(dir + "edges.tsv"), "UTF-8");
    we.println("func\tinstr\tkind\tfrom\tto");
    int nf = 0, fail = 0, nimm = 0, nfix = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      fnName = f.getName();
      if (!(fnName.startsWith("fd2_") || fnName.equals("main"))) continue;
      nf++;
      DecompileResults res = di.decompileFunction(f, 60, monitor);
      hf = res.getHighFunction();
      if (hf == null) { fail++; println("DECOMP_FAIL " + fnName); }
      for (Instruction ins : L.getInstructions(f.getBody(), true)) {
        String mn = ins.getMnemonicString();
        for (int i = 0; i < ins.getNumOperands(); i++) {
          int t = ins.getOperandType(i);
          if (!OperandType.isScalar(t) || OperandType.isDynamic(t)) continue;
          Scalar s = ins.getScalar(i);
          if (s == null) continue;
          nimm++;
          long v = s.getUnsignedValue();
          // fixup covering the trailing operand bytes (x86 places the immediate last) with the same value
          String fix = "";
          Iterator<Relocation> rit = rt.getRelocations(new AddressSet(ins.getMinAddress(), ins.getMaxAddress()));
          while (rit.hasNext()) {
            Relocation r = rit.next();
            long pos = r.getAddress().subtract(ins.getMinAddress());
            if (pos + 4 == ins.getLength() && i == ins.getNumOperands() - 1) {
              long stored = ((long) ins.getByte((int) pos) & 0xff) | (((long) ins.getByte((int) pos + 1) & 0xff) << 8) |
                (((long) ins.getByte((int) pos + 2) & 0xff) << 16) | (((long) ins.getByte((int) pos + 3) & 0xff) << 24);
              if (stored == (v & 0xffffffffL)) fix = globalName(v);
            }
          }
          String mech = "";
          String op0 = ins.getDefaultOperandRepresentation(0);
          if ((mn.equals("ADD") || mn.equals("SUB")) && op0.equals("ESP")) mech = "stack_adj";
          else if (mn.startsWith("RET")) mech = "ret_pop";
          else if (mn.equals("ENTER")) mech = "frame";
          else if (SHIFTS.contains(mn)) mech = "shift_count";
          else if (mn.equals("INT")) mech = "int_no";
          else if (mn.equals("IN") || mn.equals("OUT")) mech = "port";
          else if (mn.equals("PUSH")) {
            Instruction nx = next(ins);
            if (nx != null && nx.getFlowType().isCall() && nx.getFlows().length == 1 && nx.getFlows()[0].equals(chk.getEntryPoint())) mech = "chk_frame";
          }
          String[] u = {"", "", ""};
          if (!fix.isEmpty()) { nfix++; u = new String[]{"addr", "", ""}; }
          else if (mech.isEmpty() && hf != null) {
            if (mn.equals("PUSH")) u = pushUse(ins, v);
            else if (mn.equals("MOV") && ins.getOperandType(0) == OperandType.REGISTER) {
              String[] c = classifyAt(ins.getAddress(), v);
              u = (c != null && !c[0].startsWith("op:")) ? new String[]{c[0], c[1], "direct"} : regUse(ins, ins.getRegister(0), v);
            }
            else {
              String[] c = classifyAt(ins.getAddress(), v);
              if (c != null) u = new String[]{c[0], c[1], "direct"};
              else if ((c = classifyNear(ins, v)) != null) u = new String[]{c[0], c[1], "near"};
              else if ((c = fallback(ins)) != null) u = new String[]{c[0], c[1], "fallback"};
              else u = new String[]{"unmatched", "at:" + mn, "direct"};
            }
          }
          w.println("I:" + ins.getAddress() + ":" + i + "\t" + fnName + "\t" + ins.getAddress() + "\t" + mn + "\t" + hx(v) + "\t" +
            s.bitLength() / 8 + "\t" + fix + "\t" + mech + "\t" + u[0] + "\t" + u[1] + "\t" + u[2] + "\t" + ins);
        }
      }
      if (hf == null) continue;
      // value-flow edges among non-constant subjects
      Iterator<PcodeOpAST> it = hf.getPcodeOps();
      while (it.hasNext()) {
        PcodeOpAST op = it.next();
        int oc = op.getOpcode();
        String at = op.getSeqnum().getTarget().toString();
        if (oc == PcodeOp.STORE && !op.getInput(2).isConstant())
          we.println(fnName + "\t" + at + "\tstore\t" + src(op.getInput(2), 0, new HashSet<>()) + "\tm:" + addr(op.getInput(1), 0));
        else if (oc == PcodeOp.COPY && op.getOutput().isAddress() && op.getOutput().getAddress().isMemoryAddress() &&
                 !op.getOutput().getAddress().isStackAddress() && !op.getInput(0).isConstant())
          we.println(fnName + "\t" + at + "\tstore\t" + src(op.getInput(0), 0, new HashSet<>()) + "\tm:g:" + globalName(op.getOutput().getOffset()));
        else if (oc == PcodeOp.CALL) {
          Function c = getFunctionAt(op.getInput(0).getAddress());
          String cn = c != null ? c.getName() : hx(op.getInput(0).getOffset());
          for (int k = 1; k < op.getNumInputs(); k++)
            if (!op.getInput(k).isConstant())
              we.println(fnName + "\t" + at + "\targ\t" + src(op.getInput(k), 0, new HashSet<>()) + "\tparam:" + cn + "#" + (k - 1));
        } else if (oc == PcodeOp.RETURN && op.getNumInputs() > 1 && !op.getInput(1).isConstant())
          we.println(fnName + "\t" + at + "\tret\t" + src(op.getInput(1), 0, new HashSet<>()) + "\tret:" + fnName);
        else if (isCmp(oc) && !op.getInput(0).isConstant() && !op.getInput(1).isConstant())
          we.println(fnName + "\t" + at + "\tcmp\t" + src(op.getInput(0), 0, new HashSet<>()) + "\t" + src(op.getInput(1), 0, new HashSet<>()));
      }
    }
    w.close(); we.close();
    di.dispose();
    println("funcs=" + nf + " decomp_fail=" + fail + " imm=" + nimm + " fixup_imm=" + nfix);
  }
}
