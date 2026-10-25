// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做".
// Coverage check for the enumeration universe (find_code_gaps is unusable: no block is marked executable).
//  1. instructions / undefined bytes in .object1 not inside any function body
//  2. every flow (JMP/Jcc/CALL fallthrough excluded) from a game function to an address outside its own
//     body: target owner (game / non-game / none) -> shared tails and whether the universe covers them
// Output: workspace/src_ghidra_refine/coverage.txt
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.*;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.*;
import java.util.*;
import java.io.*;

public class ProtoCoverage extends GhidraScript {
  boolean game(Function f) { return f != null && (f.getName().startsWith("fd2_") || f.getName().equals("main")); }
  public void run() throws Exception {
    PrintWriter w = new PrintWriter(new File(
      "C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/coverage.txt"), "UTF-8");
    MemoryBlock code = currentProgram.getMemory().getBlock(".object1");
    FunctionManager fm = currentProgram.getFunctionManager();
    Listing L = currentProgram.getListing();
    int insTotal = 0, insOrphan = 0; long undefBytes = 0;
    AddressSet orphan = new AddressSet();
    for (Instruction ins : L.getInstructions(new AddressSet(code.getStart(), code.getEnd()), true)) {
      insTotal++;
      if (fm.getFunctionContaining(ins.getAddress()) == null) { insOrphan++; orphan.add(ins.getAddress()); }
    }
    for (AddressRange r : orphan.getAddressRanges()) {
      Function before = null;
      FunctionIterator bi = fm.getFunctions(r.getMinAddress(), false);
      if (bi.hasNext()) before = bi.next();
      w.println("ORPHAN_INSN\t" + r.getMinAddress() + "-" + r.getMaxAddress() + "\tafter " + (before == null ? "-" : before.getName()));
    }
    // undefined (neither instruction nor data) byte runs
    Address a = code.getStart();
    AddressSet undef = new AddressSet();
    for (CodeUnit cu : L.getCodeUnits(new AddressSet(code.getStart(), code.getEnd()), true)) {
      if (cu instanceof Data && !((Data) cu).isDefined()) undef.add(cu.getMinAddress(), cu.getMaxAddress());
    }
    for (AddressRange r : undef.getAddressRanges()) {
      undefBytes += r.getLength();
      Function c = fm.getFunctionContaining(r.getMinAddress());
      w.println("UNDEF\t" + r.getMinAddress() + "-" + r.getMaxAddress() + "\t" + r.getLength() + "\tin " + (c == null ? "-" : c.getName()));
    }
    // cross-body flows from game functions
    int nflow = 0;
    Map<String, Integer> tgtKinds = new TreeMap<>();
    for (Function f : fm.getFunctions(true)) {
      if (!game(f)) continue;
      for (Instruction ins : L.getInstructions(f.getBody(), true)) {
        FlowType ft = ins.getFlowType();
        if (ft.isCall() || !(ft.isJump())) continue;
        for (Address t : ins.getFlows()) {
          if (f.getBody().contains(t)) continue;
          Function o = fm.getFunctionContaining(t);
          String kind = o == null ? "none" : (game(o) ? (o.getEntryPoint().equals(t) ? "game_entry" : "game_mid") : "nongame");
          tgtKinds.merge(kind, 1, Integer::sum);
          w.println("XFLOW\t" + kind + "\t" + f.getName() + "@" + ins.getAddress() + "\t" + ins + "\t-> " + t + " " + (o == null ? "-" : o.getName()));
          nflow++;
        }
      }
    }
    w.println("SUMMARY\tinsns=" + insTotal + "\torphan_insns=" + insOrphan + "\tundef_bytes=" + undefBytes + "\txflows=" + nflow + "\t" + tgtKinds);
    w.close();
    println("insns=" + insTotal + " orphan_insns=" + insOrphan + " undef_bytes=" + undefBytes + " xflows=" + nflow + " " + tgtKinds);
  }
}
