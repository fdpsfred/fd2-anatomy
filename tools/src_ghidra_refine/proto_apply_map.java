// PROTOTYPE (src-ghidra-refine 05): shape a raw-imported flat LE image (proto_le_flatten.py)
// into a usable program: split into .objectN blocks from <flat>.objects.json, drop the gaps,
// then create a function at every wlink-map symbol in a code object and a label at every
// symbol in a data object. Segment number in the map (0001/0002) == LE object index.
// args: <flat.bin path> <wlink .map path>
import ghidra.app.script.GhidraScript;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.program.model.address.*;
import ghidra.program.model.mem.*;
import ghidra.program.model.symbol.SourceType;
import ghidra.program.model.listing.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoApplyMap extends GhidraScript {
  public void run() throws Exception {
    String[] a = getScriptArgs();
    String flat = a[0], map = a[1];
    String js = new String(Files.readAllBytes(Paths.get(flat + ".objects.json")));
    Matcher om = Pattern.compile("\"idx\":\\s*(\\d+),\\s*\"base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+)").matcher(js);
    TreeMap<Integer, long[]> objs = new TreeMap<>();
    while (om.find()) objs.put(Integer.parseInt(om.group(1)), new long[]{Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    Memory mem = currentProgram.getMemory();
    AddressSpace sp = currentProgram.getAddressFactory().getDefaultAddressSpace();

    // split the single raw block at every object start / end, then name / delete pieces
    if (mem.getBlocks().length == 1) {
      for (long[] o : objs.values()) {
        for (long cut : new long[]{o[0], o[0] + o[1]}) {
          MemoryBlock b = mem.getBlock(sp.getAddress(cut));
          if (b != null && b.getStart().getOffset() != cut) mem.split(b, sp.getAddress(cut));
        }
      }
      for (MemoryBlock b : mem.getBlocks()) {
        long s = b.getStart().getOffset();
        String name = null;
        for (Map.Entry<Integer, long[]> e : objs.entrySet()) if (e.getValue()[0] == s) name = ".object" + e.getKey();
        if (name == null) { mem.removeBlock(b, monitor); continue; }
        b.setName(name);
        boolean code = name.equals(".object1");
        b.setRead(true); b.setWrite(!code); b.setExecute(code);
      }
    }
    for (MemoryBlock b : mem.getBlocks()) println("block " + b.getName() + " " + b.getStart() + ".." + b.getEnd());

    Pattern p = Pattern.compile("^([0-9a-fA-F]{4}):([0-9a-fA-F]{8})[ +*]\\s+(\\S+)\\s*$");
    int nf = 0, nl = 0, bad = 0;
    List<Address> fns = new ArrayList<>();
    for (String line : Files.readAllLines(Paths.get(map), java.nio.charset.StandardCharsets.ISO_8859_1)) {
      Matcher m = p.matcher(line);
      if (!m.matches()) continue;
      int seg = Integer.parseInt(m.group(1), 16);
      long off = Long.parseLong(m.group(2), 16);
      long[] o = objs.get(seg);
      if (o == null || off > o[1]) { bad++; continue; }
      Address ad = sp.getAddress(o[0] + off);
      String nm = m.group(3);
      createLabel(ad, nm, true, SourceType.IMPORTED);
      nl++;
      if (seg == 1) fns.add(ad);
    }
    for (Address ad : fns) {
      if (getInstructionAt(ad) == null) new DisassembleCommand(ad, null, true).applyTo(currentProgram, monitor);
      if (getFunctionAt(ad) == null && createFunction(ad, null) != null) nf++;
    }
    println("labels=" + nl + " code_symbols=" + fns.size() + " functions_created=" + nf + " unmapped=" + bad);
  }
}
