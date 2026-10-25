// PROTOTYPE (src-ghidra-refine 05): dump every data_fd2_* label (name, static address) of the
// current program, for proto_emu_compare.py's input-consistency check.  args: <out.tsv>
import ghidra.app.script.GhidraScript;
import ghidra.program.model.symbol.*;
import java.nio.file.*;

public class ProtoDumpDataSymbols extends GhidraScript {
  public void run() throws Exception {
    StringBuilder sb = new StringBuilder();
    for (Symbol s : currentProgram.getSymbolTable().getAllSymbols(false))
      if (s.getName().startsWith("data_fd2_") && s.getSymbolType() == SymbolType.LABEL)
        sb.append(s.getName()).append('\t').append(Long.toHexString(s.getAddress().getOffset())).append('\n');
    Files.write(Paths.get(getScriptArgs()[0]), sb.toString().getBytes());
    println("done");
  }
}
