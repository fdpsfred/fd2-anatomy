// PROTOTYPE (src-ghidra-refine 21 evaluation): dump Ghidra's own disassembly of the CURRENT
// program so proto_asmalign_insncmp_cs.py --xcheck can compare it, instruction by instruction,
// with the capstone decoding of the same bytes. Evidence only; it decides nothing.
//
// Lines (TAB separated):
//   F  name  entry  ranges(a-b,...)              one per function (all functions, or the named ones)
//   I  name  addr  len  bytes  mnemonic  op0<US>op1...  flows(a,...)   one per instruction of that
//      function's body, address order; operands = getDefaultOperandRepresentation; flows = the
//      instruction's flow targets (jump / call destinations) as hex addresses.
// args: <out.tsv> [name;name;...]   (no names = every function of the program)
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import java.io.*;
import java.util.*;

public class ProtoAsmalignInsncmpCsDump extends GhidraScript {
  public void run() throws Exception {
    String[] a = getScriptArgs();
    PrintWriter w = new PrintWriter(new OutputStreamWriter(new FileOutputStream(a[0]), "UTF-8"));
    List<Function> fs = new ArrayList<>();
    if (a.length > 1 && !a[1].isEmpty()) {
      for (String name : a[1].split(";")) {
        List<Function> g = getGlobalFunctions(name);
        if (g.size() != 1) throw new RuntimeException(name + ": " + g.size() + " functions");
        fs.add(g.get(0));
      }
    } else {
      for (Function f : currentProgram.getFunctionManager().getFunctions(true)) fs.add(f);
    }
    long ni = 0;
    for (Function f : fs) {
      StringBuilder rg = new StringBuilder();
      for (AddressRange r : f.getBody()) {
        if (rg.length() > 0) rg.append(",");
        rg.append(Long.toHexString(r.getMinAddress().getOffset())).append("-")
          .append(Long.toHexString(r.getMaxAddress().getOffset()));
      }
      w.println("F\t" + f.getName() + "\t" + Long.toHexString(f.getEntryPoint().getOffset()) + "\t" + rg);
      for (Instruction in : currentProgram.getListing().getInstructions(f.getBody(), true)) {
        StringBuilder by = new StringBuilder();
        for (byte b : in.getBytes()) by.append(String.format("%02x", b & 0xff));
        StringBuilder ops = new StringBuilder();
        for (int i = 0; i < in.getNumOperands(); i++) {
          if (i > 0) ops.append('\u001f');
          ops.append(in.getDefaultOperandRepresentation(i));
        }
        StringBuilder fl = new StringBuilder();
        for (Address t : in.getFlows()) {
          if (fl.length() > 0) fl.append(",");
          fl.append(Long.toHexString(t.getOffset()));
        }
        w.println("I\t" + f.getName() + "\t" + Long.toHexString(in.getAddress().getOffset()) + "\t"
            + in.getLength() + "\t" + by + "\t" + in.getMnemonicString() + "\t" + ops + "\t" + fl);
        ni++;
      }
    }
    w.close();
    println("functions=" + fs.size() + " instructions=" + ni + " -> " + a[0]);
  }
}
