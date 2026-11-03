// EmuSymbols.java -- dump the symbol table of FD2.LE for tools/emu (function-level emulation
// differential): the original has no link map, so its function entries, data extents and labels
// come from Ghidra. Read-only.
//
// args: <out.tsv>
// Output, one line per item, tab-separated, static addresses in hex:
//   F name entry            every function
//   D name start length     every defined data item whose primary symbol is not auto-generated
//   L name address          every label that is not auto-generated (source DEFAULT) and not a
//                           loader fixup label (fix_off32_ + 8 hex digits)
// Only the default address space (the LE objects) is listed; the .image overlay is not.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.DataIterator;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SourceType;
import ghidra.program.model.symbol.SymbolType;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;

public class EmuSymbols extends GhidraScript {
  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: EmuSymbols <out.tsv>");
    if (!currentProgram.getName().equals("FD2.LE"))
      throw new IllegalStateException("current program is " + currentProgram.getName() + ", not FD2.LE");
    AddressSpace sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    StringBuilder sb = new StringBuilder();
    int nf = 0, nd = 0, nl = 0;
    for (Function f : currentProgram.getFunctionManager().getFunctions(true)) {
      if (!f.getEntryPoint().getAddressSpace().equals(sp)) continue;
      sb.append("F\t").append(f.getName()).append('\t').append(Long.toHexString(f.getEntryPoint().getOffset())).append('\n');
      nf++;
    }
    DataIterator it = currentProgram.getListing().getDefinedData(true);
    while (it.hasNext()) {
      Data d = it.next();
      if (!d.getAddress().getAddressSpace().equals(sp)) continue;
      Symbol s = d.getPrimarySymbol();
      if (s == null || s.getSource() == SourceType.DEFAULT) continue;
      sb.append("D\t").append(s.getName()).append('\t').append(Long.toHexString(d.getAddress().getOffset()))
        .append('\t').append(Long.toHexString(d.getLength())).append('\n');
      nd++;
    }
    for (Symbol s : currentProgram.getSymbolTable().getAllSymbols(false)) {
      if (s.getSymbolType() != SymbolType.LABEL || s.getSource() == SourceType.DEFAULT) continue;
      if (!s.getAddress().getAddressSpace().equals(sp)) continue;
      if (s.getName().matches("fix_off32_[0-9a-f]{8}")) continue;
      sb.append("L\t").append(s.getName()).append('\t').append(Long.toHexString(s.getAddress().getOffset())).append('\n');
      nl++;
    }
    Files.write(Paths.get(a[0]), sb.toString().getBytes(StandardCharsets.UTF_8));
    println("EmuSymbols functions=" + nf + " data=" + nd + " labels=" + nl);
  }
}
