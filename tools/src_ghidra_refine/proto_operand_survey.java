// PROTOTYPE (throwaway) -- ticket "全集補上 LEA 位移與其他漏收的指令常數".
// Operand census: for every instruction of every game function (fd2_* + main), one row per
// operand with Ghidra's operand-type flags and its operand objects (registers, scalars,
// addresses), plus per-instruction p-code facts (memory LOAD/STORE, non-flow ram varnodes).
// Instructions with zero operands get one row with opidx -1. Pure facts, no classification;
// proto_operand_gaps.py joins this with enum_raw.tsv.
// Run via mcp__ghidra__run_script_inline (paste the body). Output:
//   workspace/src_ghidra_refine/operands.tsv
// Columns: func instr opidx mnem optype objs ldst ramvn text
//   optype  OperandType.toString flags (e.g. "DYN|REG|SCAL", "SCAL", "ADDR|DATA")
//   objs    space-separated: R:<reg>  S:<hex unsigned>  A:<address>  O:<class>
//   ldst    number of LOAD/STORE p-code ops in the instruction
//   ramvn   number of ram (non-register) varnodes outside flow targets and LOAD/STORE space ids
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.*;
import ghidra.program.model.lang.*;
import ghidra.program.model.address.Address;
import ghidra.program.model.scalar.Scalar;
import java.io.*;

public class ProtoOperandSurvey extends GhidraScript {
  public void run() throws Exception {
    File out = new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/operands.tsv");
    PrintWriter w = new PrintWriter(out, "UTF-8");
    w.println("func\tinstr\topidx\tmnem\toptype\tobjs\tldst\tramvn\ttext");
    Listing L = currentProgram.getListing();
    int nf = 0, nins = 0, nrow = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      String fn = f.getName();
      if (!(fn.startsWith("fd2_") || fn.equals("main"))) continue;
      nf++;
      for (Instruction ins : L.getInstructions(f.getBody(), true)) {
        nins++;
        int ldst = 0, ramvn = 0;
        for (PcodeOp op : ins.getPcode()) {
          int oc = op.getOpcode();
          if (oc == PcodeOp.LOAD || oc == PcodeOp.STORE) ldst++;
          for (int k = 0; k < op.getNumInputs(); k++) {
            if ((oc == PcodeOp.LOAD || oc == PcodeOp.STORE) && k == 0) continue;
            if (k == 0 && (oc == PcodeOp.BRANCH || oc == PcodeOp.CBRANCH || oc == PcodeOp.CALL)) continue;
            Varnode in = op.getInput(k);
            if (in.isAddress() && in.getAddress().isMemoryAddress() && !in.isRegister()) ramvn++;
          }
          Varnode o = op.getOutput();
          if (o != null && o.isAddress() && o.getAddress().isMemoryAddress() && !o.isRegister()) ramvn++;
        }
        String head = fn + "\t" + ins.getAddress() + "\t";
        String tail = "\t" + ldst + "\t" + ramvn + "\t" + ins.toString();
        int n = ins.getNumOperands();
        if (n == 0) { w.println(head + "-1\t" + ins.getMnemonicString() + "\t\t" + tail); nrow++; continue; }
        for (int i = 0; i < n; i++) {
          int t = ins.getOperandType(i);
          StringBuilder sb = new StringBuilder();
          Object[] objs = ins.getOpObjects(i);
          if (objs != null) for (Object o : objs) {
            if (sb.length() > 0) sb.append(' ');
            if (o instanceof Register) sb.append("R:").append(((Register) o).getName());
            else if (o instanceof Scalar) sb.append("S:").append(Long.toHexString(((Scalar) o).getUnsignedValue()));
            else if (o instanceof Address) sb.append("A:").append(o.toString());
            else sb.append("O:").append(o.getClass().getSimpleName());
          }
          w.println(head + i + "\t" + ins.getMnemonicString() + "\t" + OperandType.toString(t) + "\t" + sb + tail);
          nrow++;
        }
      }
    }
    w.close();
    println("funcs=" + nf + " instrs=" + nins + " rows=" + nrow);
  }
}
