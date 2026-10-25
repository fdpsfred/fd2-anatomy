// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做".
// Decompile every game function (fd2_* + main); for each high p-code LOAD/STORE record:
//   origin : backward data-flow slice of the pointer reaches a read of the global at ARG
//            (default 0x53a45 = data_fd2_battle_runtime_char_array_ptr)  -> "ground truth" membership
//   cofs   : constant byte offset accumulated on the slice path (field offset = cofs mod stride)
//   auto   : the decompiler resolved the access through a varnode typed as pointer to STRUCT
//            (PTRSUB/PTRADD chain) -> automatic field determination
//   stackp : pointer derives from the stack pointer (pointer to a stack buffer)
// Output: workspace/src_ghidra_refine/enum_high.tsv, roots.txt
// Arg: comma-separated hex seed root globals (default 53a45); globals typed STRUCT* are added as seeds.
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.data.*;
import ghidra.program.model.address.*;
import java.util.*;
import java.io.*;

public class ProtoEnumHigh extends GhidraScript {
  Set<Long> ROOTS = new TreeSet<>();
  long STRIDE = 0x50;
  boolean dyn = false;   // set when the slice adds a non-constant term that is not index*STRIDE
  boolean isStrideIndex(Varnode v) {
    PcodeOp d = v.getDef();
    while (d != null && (d.getOpcode() == PcodeOp.CAST || d.getOpcode() == PcodeOp.COPY)) { v = d.getInput(0); d = v.getDef(); }
    if (d == null) return false;
    if (d.getOpcode() == PcodeOp.INT_MULT)
      for (Varnode in : d.getInputs()) if (in.isConstant() && in.getOffset() % STRIDE == 0) return true;
    return false;
  }
  String STRUCT = "runtime_char";

  // returns constant offset if slice reaches the global read, else null
  Long origin(Varnode v, Set<Varnode> seen, int depth) {
    if (v == null || depth > 60 || !seen.add(v)) return null;
    if (v.isAddress() && v.getAddress().isMemoryAddress() && ROOTS.contains(v.getOffset())) return 0L;
    if (extraRoots.contains(v)) return 0L;
    PcodeOp d = v.getDef();
    if (d == null) return null;
    switch (d.getOpcode()) {
      case PcodeOp.COPY: case PcodeOp.CAST: case PcodeOp.INT_ZEXT: case PcodeOp.INT_SEXT:
        return origin(d.getInput(0), seen, depth + 1);
      case PcodeOp.MULTIEQUAL: case PcodeOp.INDIRECT:
        for (Varnode in : d.getInputs()) { Long r = origin(in, seen, depth + 1); if (r != null) return r; }
        return null;
      case PcodeOp.INT_ADD: case PcodeOp.PTRSUB: {
        Varnode a = d.getInput(0), b = d.getInput(1);
        Long r = origin(a, seen, depth + 1);
        if (r != null) { if (!b.isConstant() && !isStrideIndex(b)) dyn = true; return b.isConstant() ? r + b.getOffset() : r; }
        r = origin(b, seen, depth + 1);
        if (r != null) { if (!a.isConstant() && !isStrideIndex(a)) dyn = true; return a.isConstant() ? r + a.getOffset() : r; }
        return null;
      }
      case PcodeOp.INT_SUB: {
        Long r = origin(d.getInput(0), seen, depth + 1);
        if (r != null && d.getInput(1).isConstant()) return r - d.getInput(1).getOffset();
        return r;
      }
      case PcodeOp.PTRADD: {
        Long r = origin(d.getInput(0), seen, depth + 1);
        if (r == null) return null;
        Varnode i = d.getInput(1), s = d.getInput(2);
        if (!i.isConstant() && s.getOffset() % STRIDE != 0) dyn = true;
        return i.isConstant() ? r + i.getOffset() * s.getOffset() : r;
      }
      case PcodeOp.LOAD: {
        // the global itself is read through LOAD only if the decompiler kept it as pointer deref
        Varnode p = d.getInput(1);
        if (p.isConstant() && ROOTS.contains(p.getOffset())) return 0L;
        return null;
      }
      default: return null;
    }
  }

  boolean fromStack(Varnode v, Set<Varnode> seen, int depth) {
    if (v == null || depth > 60 || !seen.add(v)) return false;
    if (v.getAddress().isStackAddress()) return true;
    if (v.isRegister() && v.getHigh() == null) return false;
    PcodeOp d = v.getDef();
    if (d == null) {
      HighVariable h = v.getHigh();
      return false;
    }
    int oc = d.getOpcode();
    if (oc == PcodeOp.PTRSUB) {
      Varnode a = d.getInput(0);
      if (a.isRegister() && a.getDef() == null) {
        String n = currentProgram.getLanguage().getRegister(a.getAddress(), a.getSize()) == null ? "" :
          currentProgram.getLanguage().getRegister(a.getAddress(), a.getSize()).getName();
        if (n.equals("ESP")) return true;
      }
      if (a.isConstant() && a.getOffset() == 0 && d.getInput(1).isConstant()) {
        // PTRSUB(0, off) with stack space? handled via spacebase check below
      }
      if (a.getAddress().getAddressSpace().getType() == AddressSpace.TYPE_STACK) return true;
    }
    if (oc == PcodeOp.LOAD || oc == PcodeOp.CALL || oc == PcodeOp.CALLIND) return false;
    for (Varnode in : d.getInputs()) if (fromStack(in, seen, depth + 1)) return true;
    return false;
  }

  // walk the address computation looking for a varnode typed pointer-to-struct
  String autoStruct(Varnode v, Set<Varnode> seen, int depth) {
    if (v == null || depth > 12 || !seen.add(v)) return null;
    HighVariable h = v.getHigh();
    if (h != null) {
      DataType dt = h.getDataType();
      while (dt instanceof TypeDef) dt = ((TypeDef) dt).getBaseDataType();
      if (dt instanceof Pointer) {
        DataType t = ((Pointer) dt).getDataType();
        while (t instanceof TypeDef) t = ((TypeDef) t).getBaseDataType();
        if (t instanceof Structure) return t.getName();
      }
    }
    PcodeOp d = v.getDef();
    if (d == null) return null;
    int oc = d.getOpcode();
    if (oc == PcodeOp.PTRSUB || oc == PcodeOp.PTRADD || oc == PcodeOp.CAST || oc == PcodeOp.COPY)
      return autoStruct(d.getInput(0), seen, depth + 1);
    return null;
  }

  // diagnostic: describe the pointer's root variable (name:type) for unresolved accesses
  String rootDesc(Varnode v, Set<Varnode> seen, int depth) {
    if (v == null || depth > 12 || !seen.add(v)) return "";
    HighVariable h = v.getHigh();
    String me = "";
    if (h != null && h.getName() != null && !h.getName().equals("UNNAMED"))
      me = h.getName() + ":" + h.getDataType().getName();
    PcodeOp d = v.getDef();
    if (!me.isEmpty() && (d == null || d.getOpcode() == PcodeOp.MULTIEQUAL || h instanceof HighLocal || h instanceof HighParam || h instanceof HighGlobal)) return me;
    if (d == null) return me.isEmpty() ? "?" : me;
    String sub = "";
    for (Varnode in : d.getInputs()) {
      if (in.isConstant()) continue;
      String s = rootDesc(in, seen, depth + 1);
      if (!s.isEmpty()) { sub = s; break; }
    }
    return d.getMnemonic() + "(" + sub + ")";
  }

  // values written into the global (e.g. the malloc result) are also runtime_char base pointers
  Set<Varnode> storedToGlobal(HighFunction hf) {
    Set<Varnode> s = new HashSet<>();
    Iterator<PcodeOpAST> it = hf.getPcodeOps();
    while (it.hasNext()) {
      PcodeOpAST op = it.next();
      Varnode o = op.getOutput();
      if (o != null && o.isAddress() && o.getAddress().isMemoryAddress() && ROOTS.contains(o.getOffset()) && op.getOpcode() == PcodeOp.COPY)
        s.add(op.getInput(0));
      if (op.getOpcode() == PcodeOp.STORE && op.getInput(1).isConstant() && ROOTS.contains(op.getInput(1).getOffset()))
        s.add(op.getInput(2));
    }
    return s;
  }
  Set<Varnode> extraRoots = new HashSet<>();

  // globals written with a value derived from a root become roots too (fixpoint)
  int discover(List<HighFunction> hfs, PrintWriter log) {
    int added = 0;
    for (HighFunction hf : hfs) {
      extraRoots = storedToGlobal(hf);
      Iterator<PcodeOpAST> it = hf.getPcodeOps();
      while (it.hasNext()) {
        PcodeOpAST op = it.next();
        Varnode dst = null, val = null;
        Varnode o = op.getOutput();
        if (op.getOpcode() == PcodeOp.COPY && o != null && o.isAddress() && o.getAddress().isMemoryAddress()) { dst = o; val = op.getInput(0); }
        if (op.getOpcode() == PcodeOp.STORE && op.getInput(1).isConstant()) { val = op.getInput(2); }
        if (val == null) continue;
        long a = dst != null ? dst.getOffset() : op.getInput(1).getOffset();
        if (ROOTS.contains(a) || val.getSize() != 4) continue;
        Long r = origin(val, new HashSet<>(), 0);
        if (r != null) {
          ROOTS.add(a); added++;
          log.println("ROOT	" + Long.toHexString(a) + "	cofs=" + Long.toHexString(r) + "	from " +
            hf.getFunction().getName() + " @" + op.getSeqnum().getTarget());
        }
      }
    }
    return added;
  }


  // value derived from a LOAD of a root-derived address -> return that LOAD op
  PcodeOp fieldLoad(Varnode v, int depth) {
    if (v == null || depth > 8) return null;
    PcodeOp d = v.getDef();
    if (d == null) return null;
    int oc = d.getOpcode();
    if (oc == PcodeOp.LOAD) return origin(d.getInput(1), new HashSet<>(), 0) != null ? d : null;
    if (oc == PcodeOp.CAST || oc == PcodeOp.COPY || oc == PcodeOp.INT_ZEXT || oc == PcodeOp.INT_SEXT ||
        oc == PcodeOp.SUBPIECE || oc == PcodeOp.INT_AND || oc == PcodeOp.INT_RIGHT || oc == PcodeOp.INT_SRIGHT)
      return fieldLoad(d.getInput(0), depth + 1);
    return null;
  }
  static final int[] CMPOPS = {PcodeOp.INT_EQUAL, PcodeOp.INT_NOTEQUAL, PcodeOp.INT_LESS, PcodeOp.INT_SLESS,
    PcodeOp.INT_LESSEQUAL, PcodeOp.INT_SLESSEQUAL, PcodeOp.INT_AND, PcodeOp.INT_OR, PcodeOp.INT_XOR,
    PcodeOp.INT_ADD, PcodeOp.INT_SUB};

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String seeds = (a.length >= 1 && a[0].length() > 0) ? a[0] : "53a45";
    for (String x : seeds.split(",")) ROOTS.add(Long.parseLong(x.trim(), 16));
    // seed also with every global Ghidra already types as pointer to the struct
    for (Data d : currentProgram.getListing().getDefinedData(true)) {
      DataType dt = d.getDataType();
      if (dt instanceof Pointer && ((Pointer) dt).getDataType() != null && ((Pointer) dt).getDataType().getName().equals(STRUCT))
        ROOTS.add(d.getAddress().getOffset());
    }
    DecompInterface di = new DecompInterface();
    di.openProgram(currentProgram);
    String dir = "C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/";
    PrintWriter log = new PrintWriter(new File(dir + "roots.txt"), "UTF-8");
    for (Long r : ROOTS) log.println("SEED	" + Long.toHexString(r));
    List<HighFunction> hfs = new ArrayList<>();
    int nf = 0, fail = 0, n = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      String fn = f.getName();
      if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
      nf++;
      DecompileResults res = di.decompileFunction(f, 60, monitor);
      if (res.getHighFunction() == null) { fail++; log.println("DECOMP_FAIL	" + fn); continue; }
      hfs.add(res.getHighFunction());
    }
    int iter = 0;
    while (discover(hfs, log) > 0 && iter < 10) iter++;
    log.close();
    PrintWriter w = new PrintWriter(new File(dir + "enum_high.tsv"), "UTF-8");
    w.println("func	instr	kind	size	origin	cofs	auto	stackp	root	dyn");
    for (HighFunction hf : hfs) {
      String fn = hf.getFunction().getName();
      extraRoots = storedToGlobal(hf);
      Iterator<PcodeOpAST> it = hf.getPcodeOps();
      while (it.hasNext()) {
        PcodeOpAST op = it.next();
        int oc = op.getOpcode();
        if (oc != PcodeOp.LOAD && oc != PcodeOp.STORE) continue;
        Varnode p = op.getInput(1);
        int size = oc == PcodeOp.LOAD ? op.getOutput().getSize() : op.getInput(2).getSize();
        dyn = false;
        Long o = origin(p, new HashSet<>(), 0);
        boolean dy = dyn;
        String au = autoStruct(p, new HashSet<>(), 0);
        boolean sp = fromStack(p, new HashSet<>(), 0);
        w.println(fn + "	" + op.getSeqnum().getTarget() + "	" + (oc == PcodeOp.LOAD ? "LOAD" : "STORE") + "	" +
          size + "	" + (o != null ? 1 : 0) + "	" + (o != null ? Long.toHexString(o) : "") + "	" +
          (au == null ? "" : au) + "	" + (sp ? 1 : 0) + "	" +
          ((o != null && au == null) ? rootDesc(p, new HashSet<>(), 0) : "") + "	" + (dy ? 1 : 0));
        n++;
      }
    }
    w.close();
    // immediates tied to a struct field: const operand of compare/mask/arith on a loaded field value,
    // or a constant stored into a field
    PrintWriter wc = new PrintWriter(new File(dir + "enum_const.tsv"), "UTF-8");
    wc.println("func	instr	op	const	field_cofs	field_size");
    for (HighFunction hf : hfs) {
      String fn = hf.getFunction().getName();
      extraRoots = storedToGlobal(hf);
      Iterator<PcodeOpAST> it = hf.getPcodeOps();
      while (it.hasNext()) {
        PcodeOpAST op = it.next();
        int oc = op.getOpcode();
        if (oc == PcodeOp.STORE) {
          Varnode val = op.getInput(2);
          Long o = origin(op.getInput(1), new HashSet<>(), 0);
          if (o != null && val.isConstant())
            wc.println(fn + "	" + op.getSeqnum().getTarget() + "	STORE	" + Long.toHexString(val.getOffset()) + "	" + Long.toHexString(o) + "	" + val.getSize());
          continue;
        }
        boolean cmp = false;
        for (int c : CMPOPS) if (c == oc) cmp = true;
        if (!cmp || op.getNumInputs() != 2) continue;
        Varnode a0 = op.getInput(0), a1 = op.getInput(1);
        Varnode k = a1.isConstant() ? a1 : (a0.isConstant() ? a0 : null);
        Varnode x = k == a1 ? a0 : a1;
        if (k == null) continue;
        PcodeOp ld = fieldLoad(x, 0);
        if (ld == null) continue;
        Long o = origin(ld.getInput(1), new HashSet<>(), 0);
        wc.println(fn + "	" + op.getSeqnum().getTarget() + "	" + op.getMnemonic() + "	" + Long.toHexString(k.getOffset()) + "	" + Long.toHexString(o) + "	" + ld.getOutput().getSize());
      }
    }
    wc.close();
    di.dispose();
    println("funcs=" + nf + " decomp_fail=" + fail + " roots=" + ROOTS.size() + " iters=" + iter + " high_mem_ops=" + n);
  }
}
