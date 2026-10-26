// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 3.
// Every instruction start address in the program (all memory blocks), with the containing
// function name, so the roll-call can check that each basis address a judge cites is a real
// instruction start. Facts only.
// Output: workspace/src_ghidra_refine/rollcall/instr_addrs.tsv (addr <TAB> function <TAB> text)
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import java.io.*;

public class ProtoInstrAddrs extends GhidraScript {
  public void run() throws Exception {
    File dir = new File("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/rollcall");
    dir.mkdirs();
    PrintWriter w = new PrintWriter(new File(dir, "instr_addrs.tsv"), "UTF-8");
    w.println("addr\tfunc\ttext");
    int n = 0;
    for (Instruction ins : currentProgram.getListing().getInstructions(true)) {
      Function f = getFunctionContaining(ins.getAddress());
      w.println(ins.getAddress() + "\t" + (f == null ? "" : f.getName()) + "\t" + ins);
      n++;
    }
    w.close();
    println("instructions=" + n);
  }
}
