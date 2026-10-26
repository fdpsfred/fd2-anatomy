// PROTOTYPE (throwaway) -- tickets "runtime_char 完整列舉與逐筆歸類試做", "全集補上 LEA 位移與其他漏收的指令常數".
// Instruction-level enumeration of every memory LOAD/STORE (raw p-code), every immediate
// operand, and every constant inside an address operand that accesses no memory (LEA)
// inside game functions (fd2_* + main).
// Run via mcp__ghidra__run_script_inline (paste the body). Output:
//   workspace/src_ghidra_refine/enum_raw.tsv
// Columns: kind func entry instr ord mnem size leaves_regs leaves_consts is_stack text
//   DISP rows: ord = operand index, size = number of scalars (displacement and/or scale),
//   regs = operand registers, consts = the scalars; is_stack by the same rule as LOAD/STORE.
//   SLOAD / SSTORE rows (ticket "全集加入堆疊存取 key 與框架位移證據"): explicit stack memory
//   operands, one row per operand and direction (key S:<instr>:<R|W>); ord = operand index,
//   size = access size, regs / consts = operand objects. Implicit PUSH/POP/CALL/RET accesses
//   are not operands and get no row (they stay as is_stack=1 LOAD/STORE rows).
// Second output: workspace/src_ghidra_refine/frame_ghidra.tsv, one row per SLOAD/SSTORE operand
//   and per stack DISP row, with Ghidra's stack references and CallDepthChangeInfo depth.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.scalar.Scalar;
import java.util.*;
import java.io.*;

public class ProtoEnumRaw extends GhidraScript {
  Language lang;
  void leaves(Varnode v, Map<Varnode,PcodeOp> defs, Set<String> regs, List<Long> consts, int depth) {
    if (v == null || depth > 20) return;
    if (v.isConstant()) { consts.add(v.getOffset()); return; }
    if (v.isRegister()) {
      Register r = lang.getRegister(v.getAddress(), v.getSize());
      regs.add(r == null ? v.toString() : r.getName()); return;
    }
    PcodeOp d = defs.get(v);
    if (d == null) { regs.add("?" + v.getAddress().getAddressSpace().getName()); return; }
    for (Varnode in : d.getInputs()) {
      if (d.getOpcode() == PcodeOp.LOAD && in == d.getInput(0)) continue;
      leaves(in, defs, regs, consts, depth + 1);
    }
  }
  public void run() throws Exception {
    lang = currentProgram.getLanguage();
    File out = new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/enum_raw.tsv");
    PrintWriter w = new PrintWriter(out, "UTF-8");
    w.println("kind\tfunc\tentry\tinstr\tord\tmnem\tsize\tregs\tconsts\tis_stack\ttext");
    gw = new PrintWriter(new File(out.getParentFile(), "frame_ghidra.tsv"), "UTF-8");
    gw.println("func\tinstr\topidx\trw\treftype\tstkref\tcd_depth\ttext");
    Listing L = currentProgram.getListing();
    int nf = 0, nl = 0, ns = 0, ni = 0, na = 0, nins = 0, nd = 0, nds = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      String fn = f.getName();
      if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
      nf++;
      // EBP is a general register in Watcom code unless the function sets up a frame (MOV EBP,ESP)
      boolean ebpFrame = false;
      for (Instruction ins : L.getInstructions(f.getBody(), true))
        if (ins.toString().equals("MOV EBP,ESP")) { ebpFrame = true; break; }
      for (Instruction ins : L.getInstructions(f.getBody(), true)) {
        PcodeOp[] ops = ins.getPcode();
        Map<Varnode,PcodeOp> defs = new HashMap<>();
        int ord = 0;
        for (PcodeOp op : ops) {
          int oc = op.getOpcode();
          if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) {
            Varnode ptr = op.getInput(1);
            Set<String> regs = new TreeSet<>(); List<Long> consts = new ArrayList<>();
            leaves(ptr, defs, regs, consts, 0);
            boolean stk = regs.contains("ESP") || regs.contains("SP") || (ebpFrame && regs.contains("EBP"));
            int size = (oc == PcodeOp.LOAD) ? op.getOutput().getSize() : op.getInput(2).getSize();
            StringBuilder cs = new StringBuilder();
            for (Long c : consts) { if (cs.length() > 0) cs.append(','); cs.append(Long.toHexString(c)); }
            w.println((oc == PcodeOp.LOAD ? "LOAD" : "STORE") + "\t" + fn + "\t" + f.getEntryPoint() + "\t" +
              ins.getAddress() + "\t" + ord + "\t" + ins.getMnemonicString() + "\t" + size + "\t" +
              String.join(",", regs) + "\t" + cs + "\t" + (stk ? 1 : 0) + "\t" + ins.toString());
            ord++;
            if (oc == PcodeOp.LOAD) nl++; else ns++;
          }
          // direct (absolute-address) accesses appear as ram-space varnodes, not LOAD/STORE
          for (int k = 0; k < op.getNumInputs(); k++) {
            Varnode in = op.getInput(k);
            if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
            // flow targets are code addresses, not data accesses
            if (k == 0 && (oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL)) continue;
            if (in.isAddress() && in.getAddress().isMemoryAddress() && !in.isRegister()) {
              w.println("ABSR\t" + fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t" + ord + "\t" +
                ins.getMnemonicString() + "\t" + in.getSize() + "\t\t" + in.getAddress() + "\t0\t" + ins.toString());
              ord++; na++;
            }
          }
          Varnode o = op.getOutput();
          if (o != null && o.isAddress() && o.getAddress().isMemoryAddress() && !o.isRegister()) {
            w.println("ABSW\t" + fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t" + ord + "\t" +
              ins.getMnemonicString() + "\t" + o.getSize() + "\t\t" + o.getAddress() + "\t0\t" + ins.toString());
            ord++; na++;
          }
          if (op.getOutput() != null) defs.put(op.getOutput(), op);
        }
        nins++;
        String txt = ins.toString();
        if (txt.startsWith("MOV EBP,ESP") || txt.startsWith("LEAVE") || txt.startsWith("ENTER")) w.println("FRAME\t" + fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t0\t\t0\t\t\t0\t" + txt);
        // immediate operands (explicit scalar operands, not displacements inside memory operands)
        for (int i = 0; i < ins.getNumOperands(); i++) {
          int t = ins.getOperandType(i);
          if (!OperandType.isScalar(t) || OperandType.isDynamic(t)) continue;
          Scalar s = ins.getScalar(i);
          if (s == null) continue;
          w.println("IMM\t" + fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t" + i + "\t" +
            ins.getMnemonicString() + "\t" + s.bitLength() / 8 + "\t\t" + Long.toHexString(s.getUnsignedValue()) +
            "\t0\t" + ins.toString());
          ni++;
        }
        // address operands of an instruction with no memory access at all (in this code: LEA):
        // their displacement / scale is neither a memory access nor an immediate operand
        boolean access = false;
        for (PcodeOp op : ops) {
          int oc = op.getOpcode();
          if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) { access = true; break; }
          for (int k = 0; k < op.getNumInputs(); k++) {
            if (k == 0 && (oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL)) continue;
            Varnode in = op.getInput(k);
            if (in.isAddress() && in.getAddress().isMemoryAddress() && !in.isRegister()) access = true;
          }
          Varnode o = op.getOutput();
          if (o != null && o.isAddress() && o.getAddress().isMemoryAddress() && !o.isRegister()) access = true;
        }
        if (!access) for (int i = 0; i < ins.getNumOperands(); i++) {
          if (!OperandType.isDynamic(ins.getOperandType(i))) continue;
          Set<String> regs = new TreeSet<>(); List<String> sc = new ArrayList<>();
          for (Object ob : ins.getOpObjects(i)) {
            if (ob instanceof Register) regs.add(((Register) ob).getName());
            else if (ob instanceof Scalar) sc.add(Long.toHexString(((Scalar) ob).getUnsignedValue()));
          }
          if (sc.isEmpty()) continue;
          boolean stk = regs.contains("ESP") || regs.contains("SP") || (ebpFrame && regs.contains("EBP"));
          w.println("DISP\t" + fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t" + i + "\t" +
            ins.getMnemonicString() + "\t" + sc.size() + "\t" + String.join(",", regs) + "\t" +
            String.join(",", sc) + "\t" + (stk ? 1 : 0) + "\t" + txt);
          if (stk) nds++; else nd++;
          if (stk) frameRow(gw, f, ins, i, "LEA");
        }
        // explicit memory operands. Operand i's address is the output of its own address
        // p-code (ins.getPcode(i)), or the bare register when it has none ([ESP]). A LOAD/STORE
        // of the instruction belongs to operand i when its pointer is that varnode and the
        // varnode has not been redefined earlier in the instruction by any other op. This
        // excludes the implicit stack accesses of PUSH/POP/CALL/RET (their pointer is ESP after
        // the instruction's own ESP update, or an operand-less ESP).
        for (int i = 0; i < ins.getNumOperands(); i++) {
          if (!OperandType.isDynamic(ins.getOperandType(i))) continue;
          PcodeOp[] opc = ins.getPcode(i);
          Varnode A = null;
          Object[] obs = ins.getOpObjects(i);
          if (opc != null && opc.length > 0) A = opc[opc.length - 1].getOutput();
          else if (obs.length == 1 && obs[0] instanceof Register) {
            Register r = (Register) obs[0];
            A = new Varnode(r.getAddress(), r.getMinimumByteSize());
          }
          if (A == null) { nunres++; continue; }
          List<String> own = new ArrayList<>();
          if (opc != null) for (PcodeOp o : opc) own.add(o.toString());
          boolean redefined = false;
          int rsz = -1, wsz = -1;
          for (PcodeOp op : ops) {
            int oc = op.getOpcode();
            if (!redefined && oc == PcodeOp.LOAD && op.getInput(1).equals(A)) rsz = op.getOutput().getSize();
            if (!redefined && oc == PcodeOp.STORE && op.getInput(1).equals(A)) wsz = op.getInput(2).getSize();
            Varnode o = op.getOutput();
            if (o != null && o.equals(A)) { if (!own.remove(op.toString())) redefined = true; }
          }
          if (rsz < 0 && wsz < 0) continue;  // address-only operand (LEA): DISP rows above
          Set<String> regs = new TreeSet<>(); List<String> sc = new ArrayList<>();
          for (Object ob : obs) {
            if (ob instanceof Register) regs.add(((Register) ob).getName());
            else if (ob instanceof Scalar) sc.add(Long.toHexString(((Scalar) ob).getUnsignedValue()));
          }
          boolean stk = regs.contains("ESP") || regs.contains("SP") || (ebpFrame && regs.contains("EBP"));
          if (!stk) { if (rsz >= 0) nxr++; if (wsz >= 0) nxw++; continue; }
          String tail = "\t" + String.join(",", regs) + "\t" + String.join(",", sc) + "\t1\t" + txt;
          String head = fn + "\t" + f.getEntryPoint() + "\t" + ins.getAddress() + "\t" + i + "\t" + ins.getMnemonicString() + "\t";
          if (rsz >= 0) { w.println("SLOAD\t" + head + rsz + tail); nsr++; }
          if (wsz >= 0) { w.println("SSTORE\t" + head + wsz + tail); nsw++; }
          frameRow(gw, f, ins, i, (rsz >= 0 ? "R" : "") + (wsz >= 0 ? "W" : ""));
        }
      }
    }
    w.close();
    gw.close();
    println("funcs=" + nf + " instrs=" + nins + " LOAD=" + nl + " STORE=" + ns + " ABS=" + na + " IMM=" + ni + " DISP=" + nd + " DISP_stack=" + nds);
    println("explicit stack operands: SLOAD=" + nsr + " SSTORE=" + nsw + "; explicit non-stack operand accesses R=" + nxr + " W=" + nxw + "; dynamic operands with no address varnode=" + nunres);
  }

  // Ghidra's own stack-frame analysis for one stack operand: the stored stack references of the
  // operand (offset relative to the entry ESP, return address at 0) and CallDepthChangeInfo's
  // ESP depth before the instruction. Evidence only; compared against proto_frame_indep.java.
  Function cdFunc = null;
  ghidra.app.cmd.function.CallDepthChangeInfo cd = null;
  PrintWriter gw;
  int nsr = 0, nsw = 0, nxr = 0, nxw = 0, nunres = 0;
  void frameRow(PrintWriter gw, Function f, Instruction ins, int i, String rw) throws Exception {
    if (cdFunc != f) { cdFunc = f; cd = new ghidra.app.cmd.function.CallDepthChangeInfo(f, monitor); }
    StringBuilder so = new StringBuilder();
    for (ghidra.program.model.symbol.Reference r :
         currentProgram.getReferenceManager().getReferencesFrom(ins.getAddress(), i))
      if (r instanceof ghidra.program.model.symbol.StackReference) {
        if (so.length() > 0) so.append(',');
        so.append(((ghidra.program.model.symbol.StackReference) r).getStackOffset());
      }
    int d = cd.getDepth(ins.getAddress());
    gw.println(f.getName() + "\t" + ins.getAddress() + "\t" + i + "\t" + rw + "\t" + ins.getOperandRefType(i) + "\t" +
      so + "\t" + (d == Function.UNKNOWN_STACK_DEPTH_CHANGE || d == Function.INVALID_STACK_DEPTH_CHANGE ? "?" : String.valueOf(d)) + "\t" + ins);
  }
}
