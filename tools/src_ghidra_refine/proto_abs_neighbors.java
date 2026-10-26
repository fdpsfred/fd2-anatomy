// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 2.
// For every direct static operand (ABSR / ABSW rows of addrsrc/addr_src.tsv, written by
// proto_addr_source.java) list the label at the address and every symbol strictly inside the
// accessed bytes [addr+1, addr+size). Facts only; proto_addr_source_report.py uses them to keep
// the direct-address clause off accesses whose bytes span another symbol.
// Output: workspace/src_ghidra_refine/addrsrc/abs_neighbors.tsv
import ghidra.app.script.GhidraScript;
import ghidra.program.model.symbol.*;
import java.io.*;
import java.util.*;

public class ProtoAbsNeighbors extends GhidraScript {
  public void run() throws Exception {
    String dir = "C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/addrsrc/";
    BufferedReader r = new BufferedReader(new InputStreamReader(new FileInputStream(dir + "addr_src.tsv"), "UTF-8"));
    PrintWriter w = new PrintWriter(new File(dir + "abs_neighbors.tsv"), "UTF-8");
    w.println("kind\tfunc\tinstr\tsize\taddr\tlabel_at\tinner_symbols\ttext");
    String line = r.readLine();
    int n = 0, hit = 0, nolab = 0;
    SymbolTable st = currentProgram.getSymbolTable();
    while ((line = r.readLine()) != null) {
      String[] f = line.split("\t", -1);
      if (!f[0].equals("ABSR") && !f[0].equals("ABSW")) continue;
      n++;
      long a = Long.parseLong(f[5].substring(2), 16);
      int sz = Integer.parseInt(f[4]);
      Symbol at = st.getPrimarySymbol(toAddr(a));
      List<String> inner = new ArrayList<>();
      for (int k = 1; k < sz; k++) for (Symbol s : st.getSymbols(toAddr(a + k))) inner.add(s.getName() + "@+" + k);
      if (!inner.isEmpty()) hit++;
      if (at == null) nolab++;
      w.println(f[0] + "\t" + f[1] + "\t" + f[2] + "\t" + sz + "\t" + Long.toHexString(a) + "\t" +
        (at == null ? "" : at.getName()) + "\t" + String.join(",", inner) + "\t" + f[7]);
    }
    r.close();
    w.close();
    println("abs rows=" + n + " with a symbol strictly inside the accessed bytes=" + hit + " no label at address=" + nolab);
  }
}
