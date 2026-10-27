// PROTOTYPE (src-ghidra-refine 20): dump the instructions of the named functions in the
// CURRENT program (original FD2.LE or a raw-imported rebuild) in a comparable form, so that
// proto_asmalign_insncmp.py can check the whole-body inline-asm versions instruction by
// instruction against the original. Evidence only; it decides nothing.
//
// Per instruction (address order inside the function body): offset from the entry, length,
// mnemonic and operands as Ghidra prints them, with every number that is an address inside a
// memory block replaced by "<symbol>+<off>" (symbol = nearest label at or below it; for a
// target inside the same function: "F+<off>"). Instruction bytes are printed too (the
// encodings are allowed to differ, e.g. 89 / 8B for reg,reg).
// args: <out.tsv> <name;name;...>
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.mem.*;
import java.io.*;
import java.util.regex.*;

public class ProtoAsmalignInsncmp extends GhidraScript {
  Function cur;

  String symAt(long v) {
    Address a = toAddr(v);
    MemoryBlock blk = currentProgram.getMemory().getBlock(a);
    if (blk == null) return null;
    if (cur.getBody().contains(a)) return "F+" + Long.toHexString(v - cur.getEntryPoint().getOffset());
    SymbolTable st = currentProgram.getSymbolTable();
    for (long d = 0; d < 0x10000 && v - d >= blk.getStart().getOffset(); d++) {
      Symbol s = st.getPrimarySymbol(toAddr(v - d));
      if (s != null && !s.getName().startsWith("LAB_")) return s.getName() + (d == 0 ? "" : "+" + Long.toHexString(d));
    }
    return null;
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    PrintWriter w = new PrintWriter(new FileWriter(a[0]));
    Pattern hex = Pattern.compile("0x([0-9a-fA-F]+)");
    for (String name : a[1].split(";")) {
      java.util.List<Function> fs = getGlobalFunctions(name);
      if (fs.size() != 1) throw new RuntimeException(name + ": " + fs.size() + " functions");
      cur = fs.get(0);
      long base = cur.getEntryPoint().getOffset();
      int n = 0;
      for (Instruction in : currentProgram.getListing().getInstructions(cur.getBody(), true)) {
        String txt = in.toString();
        Matcher m = hex.matcher(txt);
        StringBuffer sb = new StringBuffer();
        while (m.find()) {
          long v = Long.parseLong(m.group(1), 16);
          String s = v >= 0x10000 ? symAt(v) : null;
          m.appendReplacement(sb, Matcher.quoteReplacement(s != null ? s : m.group(0)));
        }
        m.appendTail(sb);
        StringBuilder bytes = new StringBuilder();
        for (byte b : in.getBytes()) bytes.append(String.format("%02x", b & 0xff));
        w.println(name + "\t" + Long.toHexString(in.getAddress().getOffset() - base) + "\t" + in.getLength() + "\t" + sb + "\t" + bytes);
        n++;
      }
      println(name + ": " + n + " instructions, body " + cur.getBody());
    }
    w.close();
  }
}
