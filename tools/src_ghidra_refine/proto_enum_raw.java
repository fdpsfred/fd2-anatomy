// PROTOTYPE (throwaway) -- tickets "runtime_char 完整列舉與逐筆歸類試做", "全集補上 LEA 位移與其他漏收的指令常數".
// Instruction-level enumeration of every memory LOAD/STORE (raw p-code), every immediate
// operand, and every constant inside an address operand that accesses no memory (LEA)
// inside game functions (fd2_* + main).
// Run via mcp__ghidra__run_script_inline (paste the body). Output:
//   workspace/src_ghidra_refine/enum_raw.tsv
// Columns: kind func entry instr ord mnem size leaves_regs leaves_consts is_stack text
//   DISP rows: ord = operand index, size = number of scalars (displacement and/or scale),
//   regs = operand registers, consts = the scalars; is_stack by the same rule as LOAD/STORE.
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
        }
      }
    }
    w.close();
    println("funcs=" + nf + " instrs=" + nins + " LOAD=" + nl + " STORE=" + ns + " ABS=" + na + " IMM=" + ni + " DISP=" + nd + " DISP_stack=" + nds);
  }
}
