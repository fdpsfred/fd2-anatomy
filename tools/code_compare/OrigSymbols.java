// OrigSymbols.java -- every function and label of FD2.LE in the default address space (the LE
// objects), with the length of the data item Ghidra defines at that address, for
// tools/code_compare (vs-original). Read-only.
//
// args: <program name>
// Console output, one line per symbol, tab-separated, address in lower-case hex:
//   SYM  name  address  length   length = the defined data item that starts there, 0 when none
// then the line "OrigSymbols n=<number of SYM lines>".
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.listing.Data;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import ghidra.program.model.symbol.SymbolType;

public class OrigSymbols extends GhidraScript {
  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: OrigSymbols <program>");
    if (!currentProgram.getName().equals(a[0]))
      throw new IllegalStateException("current program is " + currentProgram.getName() + ", not " + a[0]);
    AddressSpace sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    StringBuilder sb = new StringBuilder();
    int n = 0;
    SymbolIterator it = currentProgram.getSymbolTable().getAllSymbols(true);
    while (it.hasNext()) {
      Symbol s = it.next();
      SymbolType t = s.getSymbolType();
      if (t != SymbolType.LABEL && t != SymbolType.FUNCTION) continue;
      if (!s.getAddress().getAddressSpace().equals(sp)) continue;
      if (!s.getParentNamespace().isGlobal()) continue;
      Data d = currentProgram.getListing().getDataAt(s.getAddress());
      int len = d == null ? 0 : d.getLength();
      sb.append("SYM\t").append(s.getName()).append('\t')
        .append(Long.toHexString(s.getAddress().getOffset())).append('\t').append(len).append('\n');
      n++;
    }
    print(sb.toString());
    println("OrigSymbols n=" + n);
  }
}
