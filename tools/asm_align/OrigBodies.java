// OrigBodies.java -- the bodies of named functions of FD2.LE for tools/asm_align (the
// instruction-by-instruction gate). A Ghidra function body is an address set: it can be several
// ranges, and the entry need not be its lowest address; the HTTP get_function_by_address gives
// only its lowest and highest address. Read-only.
//
// args: <program name> <function name>[,<function name>...]
// Console output, one line per requested name, tab-separated, addresses in lower-case hex:
//   BODY    name  entry  lo-hi[,lo-hi...]    every range of the body, hi inclusive, ascending
//   NOFUNC  name                             no function of that name (or more than one)
// then the line "OrigBodies n=<number of BODY lines>". Only the default address space (the LE
// objects) is accepted: a body range elsewhere is an error.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.AddressRange;
import ghidra.program.model.address.AddressSpace;
import ghidra.program.model.listing.Function;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class OrigBodies extends GhidraScript {
  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 2) throw new IllegalArgumentException("usage: OrigBodies <program> <name>[,<name>...]");
    if (!currentProgram.getName().equals(a[0]))
      throw new IllegalStateException("current program is " + currentProgram.getName() + ", not " + a[0]);
    AddressSpace sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    Map<String, List<Function>> byName = new HashMap<>();
    for (Function f : currentProgram.getFunctionManager().getFunctions(true))
      byName.computeIfAbsent(f.getName(), k -> new ArrayList<>()).add(f);
    StringBuilder sb = new StringBuilder();
    int n = 0;
    for (String name : a[1].split(",")) {
      List<Function> fs = byName.get(name);
      if (fs == null || fs.size() != 1) {
        sb.append("NOFUNC\t").append(name).append('\n');
        continue;
      }
      Function f = fs.get(0);
      if (!f.getEntryPoint().getAddressSpace().equals(sp))
        throw new IllegalStateException(name + ": entry " + f.getEntryPoint() + " outside the default space");
      sb.append("BODY\t").append(name).append('\t').append(Long.toHexString(f.getEntryPoint().getOffset())).append('\t');
      boolean first = true;
      for (AddressRange r : f.getBody().getAddressRanges(true)) {
        if (!r.getAddressSpace().equals(sp))
          throw new IllegalStateException(name + ": body range " + r + " outside the default space");
        if (!first) sb.append(',');
        first = false;
        sb.append(Long.toHexString(r.getMinAddress().getOffset())).append('-')
          .append(Long.toHexString(r.getMaxAddress().getOffset()));
      }
      sb.append('\n');
      n++;
    }
    print(sb.toString());
    println("OrigBodies n=" + n);
  }
}
